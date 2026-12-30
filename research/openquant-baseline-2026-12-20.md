# OpenQuant (cerveau Episode) — baseline 2026-12-20

Premier cas d'étude de TokenWise. Source : `OpenQuant/episode/storage/events.jsonl`
(3 derniers jours : 2026-12-17 → 2026-12-20) + `data/token_usage.jsonl`.
Aucun appel réseau.

## Constat : la chaîne de modèles du bot est en fin de vie

| Métrique (3 j) | Valeur |
|---|---:|
| `brain.call.success` | 350 |
| `brain.call.http_error` | 2 377 |
| Ratio échecs / succès | **~6,8 : 1** |
| Tentatives avant succès | 6, 9, 11, 12 (jamais 1 !) |
| Latence moyenne des succès | ~81 s |

### Codes HTTP des échecs

| Code | Nb | Cause probable |
|---|---:|---|
| 410 Gone | 837 | `muse-spark-1.3-contributor` (710) — modèle retiré d'OpenCode Zen |
| 400 Bad Request | 783 | `deepseek-flash` (707) — payload refusé par Zen |
| 402 Payment Required | 538 | `deepseek-v4-pro` direct (354) — clé sans solde |
| 404 Not Found | 124 | `gemini-3.8-flash` (124) — modèle inexistant |
| 429 Too Many Requests | 94 | quota free tier |
| 504 | 1 | timeout gateway |

### Modèles qui répondent vraiment (succès)

| Modèle | Succès |
|---|---:|
| `openai/gpt-oss-120b` (Groq) | 226 |
| `@cf/openai/gpt-oss-120b` (Cloudflare) | 92 |
| `nvidia/nemotron-3-ultra-550b-a55b:free` | 32 |

Tous les succès arrivent après avoir brûlé 5 à 11 tentatives sur des modèles
morts ou sans solde.

## Autres signaux

- **Cache sémantique : 0 hit** (`brain.cache.hit` absent sur 3 j) alors que
  `EPISODE_SEMANTIC_CACHE=1` et `data/semantic_cache.db` fait 6 Mo.
- **Compaction** : 355 `brain.prompt.compact` et 287 `context.compressed` —
  la compression de contexte est déjà active.
- **DeepSeek direct** : tenté 354 fois en 3 j (402), jamais utilisé.

## Lire ça comme le Plan B (TokenWise)

Ce que le bot consomme n'est pas de l'argent ($0), c'est du **temps et du quota** :
~7 échecs par succès. Trois leviers à appliquer, dans cet ordre :

1. **Routage** — nettoyer la chaîne : supprimer les modèles 410/404/400 morts
   et le secours DeepSeek direct (L2). Garder Groq gpt-oss-120b, Cloudflare,
   OpenRouter nemotron, local. Objectif : succès à l'essai 1.
2. **Cache** — comprendre les 0 hits du cache sémantique (clé de hash, seuil,
   écriture) ; c'est le levier « compression de cache ».
3. **Contexte / RAG** — la compaction tourne déjà ; expérimenter la
   compression (LLMLingua-like / résumés) et le RAG borné sur les papiers
   (`paper_fulltext`) en dernier.

## Rappel budget

Le bot reste sur free chain + local. DeepSeek est réservé au plan C
($2/mois, OpenClaw), et la clé DeepSeek ne doit plus être visible de son
process (`DEEPSEEK_API_KEY=` vide dans OpenQuant/.env, redémarrage des daemons).

## Après nettoyage du routage (2026-12-20, 20:48)

Modifications appliquées (sauvegarde `.env.bak-20261220-tokenwise` incluse) :

- `OpenQuant/.env` : `EPISODE_FREE_FIRST=1`, `EPISODE_FREE_ORDER=groq,cloudflare,openrouter`,
  `DEEPSEEK_API_KEY=` vide, `EPISODE_LLM_MODEL_FALLBACK=` vide,
  `MIROFISH_LLM_PROVIDER=groq`.
- `episode/free_providers.py` : filtre/ordre optionnel via `EPISODE_FREE_ORDER`.
- `episode/brain.py` : mode free-first (la chaîne gratuite devient l'unique route
  cloud, primaire/fallback/DeepSeek direct écartés), ceinture de sécurité
  `DEEPSEEK_API_KEY=""` en free-first, breaker immédiat sur statuts morts
  (401/402/403/404/410). Le local Ollama reste le dernier repli.
- `mirofish/swarm.py` : même filtre `EPISODE_FREE_ORDER` sur sa chaîne de repli.
- Tests : 44 + 75 + 77 passés (routage, free chain, MiroFish, économie LLM, opérationnel).
- Daemons redémarrés à 20:46 (watchdog + daemon_v2) ; MiroFish healthy `provider=groq`.

### Avant / après (fenêtre de vérification 20:48–20:50:30)

| Métrique | Avant (3 j) | Après (2 min 30) |
|---|---:|---:|
| Succès `brain.call.success` | 350 | 10 |
| Erreurs HTTP | 2 377 | 4 (uniquement Groq 429) |
| Ratio échecs / succès | ~6,8 : 1 | 0,4 : 1 |
| Tentatives avant succès | 6, 9, 11, 12 | 1 ou 2 |
| Latence moyenne des succès | ~81 s | **15,5 s** (min 7,2 s ; max 38,5 s) |
| 410 / 400 / 402 / 404 | 2 282 | **0** |

Détail : Groq a renvoyé 4×429 au redémarrage (rafale de requêtes), le
circuit-breaker s'est ouvert après 2 hits et toutes les requêtes suivantes
sont passées directement à Cloudflare `@cf/openai/gpt-oss-120b` (essai 1,
~12 s). Aucun appel aux modèles morts ni à DeepSeek direct.

Point de vigilance : `DEEPSEEK_API_KEY` existe encore dans l'environnement
utilisateur Windows (L4) ; OpenQuant le neutralise à l'import en free-first,
mais les autres projets qui lisent cette variable ne sont pas encore couverts.

## Diagnostic cache sémantique (2026-12-24, lecture seule)

Base `data/semantic_cache.db` : **1 859 entrées, 0 hit** (6,5 Mo SQLite +
3,7 Mo index HNSW). Répartition : `meta_analyze` 1 284 lignes pour
**1 284 `ctx_hash` distincts** ; `propose_adjustment` 106/106 ;
`daily_digest` 104/104 ; etc. Aucune ligne n'a jamais été relue.

Cause structurelle : `SemanticCache.get()` exige **à la fois**
1. une similarité sémantique sous `max_dist=0.3` (très strict) sur la question,
2. un `ctx_hash` **strictement identique** du system prompt,
3. un âge < 24 h.

Or le system prompt contient le snapshot de contexte dynamique (portefeuille,
prix, événements) et `_ctx_hash = sha1(system)` change donc à chaque cycle ;
les questions contiennent aussi des valeurs uniques (prix, taille, P&L du
trade). Le cache est donc **écrit en permanence sans jamais pouvoir être lu** :
~10 Mo de disque et des embeddings à chaque appel pour 0 économie.

Leçon TokenWise : « configuré ≠ actif ». Un détecteur de gaspillage doit
mesurer le taux de hit réel, le coût du cache et calculer les tokens évités,
puis proposer de cibler uniquement les méthodes réellement répétitives (ou
d'assouplir la clé de contexte sans compromettre la sûreté des décisions).

## Correction du cache sémantique (2026-12-25 → 2026-12-26)

### Ce qui a été corrigé (code)

- `OpenQuant/episode/llm_economy.py` :
  - embedding ONNX local **tronqué à 512 tokens** (`encode_plus(..., padding="max_length", truncation=True, max_length=512)`) → plus d'`InvalidArgument` silencieux sur les prompts longs ;
  - stockage de l'embedding en BLOB float32 dans SQLite (`sem_cache.embedding`, migration `ALTER TABLE` si absent), recherche numpy L2² filtrée par méthode + `ctx_hash` + TTL, incrément `hits` ;
  - **suppression de HNSW** (index partagé fragile en multi-processus, sans filtre de méthode) ;
  - liste blanche `EPISODE_SEMANTIC_METHODS` (vide = toutes pour rétrocompatibilité tests ; prod = `should_continue`) ; les suffixes self-consistency `_scN` restent couverts ;
  - initialisation ONNX **paresseuse** : SQLite au démarrage, modèle chargé seulement au premier appel d'une méthode autorisée ;
  - SQLite avec `timeout=10` et journal WAL.
- `OpenQuant/episode/brain.py` :
  - `_call(..., cache_ctx=None)` et `_self_consistent_call(..., cache_ctx=None)` acceptent un hash de contexte fourni par l'appelant ;
  - `should_continue` fournit un hash d'état stable : `perf_summary` + **régime (bucket)** d'erreurs de trading (`none`, `low` < 5, `medium` < 20, `high` < 50, `very_high` ≥ 50), au lieu du système prompt complet ou du compteur exact.
- `OpenQuant/.env` : `EPISODE_SEMANTIC_CACHE=1`, `EPISODE_SEMANTIC_METHODS=should_continue`, `EPISODE_SEMANTIC_TTL_H=4` (sauvegarde `.env.bak-20261224-tokenwise`).
- Tests : `test_llm_economy.py` enrichi (isolation par méthode, allowlist, persistance SQLite sans HNSW, plus proche vecteur, troncature 512, `cache_ctx` transmis, bucket d'erreurs stable). `tests/conftest.py` isole les variables sémantiques. Total : **66 tests passés** (`test_llm_economy.py`, `test_free_fallback_chain.py`, `test_operational.py`).

### Reset et preuves

- Ancienne base archivée dans `OpenQuant/data/backup-semantic_cache-20261225/` :
  `semantic_cache.db` 6 733 824 octets (1 868 lignes, 0 hit) + `semantic_cache.hnsw` 3 741 188 octets, supprimés de `data/`.
- Après redémarrage contrôlé du 2026-12-25 20:54 UTC (~2 h d'observation) :
  - base neuve = 19 lignes, **toutes `should_continue`**, **3 hits réels** (13,6 % des 22 appels `should_continue` : 19 succès API + 3 hits) ;
  - embedding stocké = 3 072 octets par ligne (768 float32), poids total 176 Ko, plus de `.hnsw` ;
  - latence des hits : 0,255 s et 0,208 s après le premier hit à froid (66,3 s, dont ~41,5 s d'init ONNX et embed à ~0,2–0,3 s) ;
  - zéro erreur `sem_cache` / `InvalidArgument` / `token_type_ids` dans les logs.
- Constat complémentaire : le compteur exact d'erreurs de trading grossissait à chaque cycle (7 → 49 → 89 → 111 → 251), ce qui rendait le `ctx_hash` unique à chaque appel après 22:40. D'où l'affinage du 2026-12-26 (bucket d'erreurs) et le redémarrage contrôlé de 00:53 UTC. Mesure embedding ONNX sur les prompts réels : distance L2² entre deux prompts `should_continue` ne différant que par le compteur = **0,0000** (le prompt dépasse 512 tokens, la ligne des erreurs est tronquée dans l'embedding) — le `ctx_hash` par bucket reste donc le seul garde-fou de régime, et il est stable.
- Vérification post-bucket (2026-12-26) : appel `should_continue` à 00:56:11 = miss (33,26 s, création de l'entrée n°20, `ctx_hash` c897b760) ; appel suivant à 01:06:08 = **hit en 0,223 s** sur cette même entrée, sans appel réseau. État final de la base : 20 entrées `should_continue`, 4 hits, 184 320 octets, aucun `.hnsw`. Total sur la base neuve : 4 hits / 24 appels `should_continue` (16,7 %), et 1 hit / 2 appels depuis le redémarrage post-bucket (50 %).
- Mesure à ~48 h (2026-12-28 11:31 UTC) : base = **45 entrées `should_continue`, 193 hits cumulés**, 393 216 octets, aucun `.hnsw`. Depuis le redémarrage du 2026-12-26 00:53 UTC : **190 hits pour 26 appels API** (216 événements `should_continue`) = **88 % servis localement**, ~7,3 hits par appel API, latence des hits ~0,3–1,4 s. Processus actifs et MiroFish `healthy` (`provider=groq`). Le cache est validé comme levier réel ; prochaine étape = chiffrer le coût évité avec la pricing DB à jour.

### Lecture TokenWise

Le détecteur « cache configuré mais inactif » a fonctionné : il a révélé un
cache qui écrivait 1 868 réponses sans jamais en relire une. La correction
montre aussi qu'un **taux de hit réel** est une métrique produit, pas un
détail technique : sans mesure, on ne voit ni le gaspillage, ni le fait que le
compteur d'erreurs casse à nouveau les hits.
