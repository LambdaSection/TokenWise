# Glossaire TokenWise / OpenQuant — expliqué simplement

Mis à jour : 2026-12-26. Chaque terme = définition simple + exemple concret.
Règle R118 : aucun jargon sans définition.

## Cache sémantique

**C'est quoi** : une mémoire locale de réponses LLM. Avant d'appeler l'API, on
regarde si une question « presque identique » a déjà reçu une réponse dans le
même contexte et récemment.

**Exemple** : à 00:56, le bot demande « dois-je continuer ? » → pas de réponse
en mémoire (miss) → appel API, réponse stockée. À 01:06, même question, même
contexte → réponse relue localement en 0,223 s (hit), coût 0.

- **Hit** = réponse trouvée localement ; aucun appel réseau.
- **Miss** = rien trouvé ; appel API puis stockage de la réponse.
- **TTL** (*time to live*) = durée de vie d'une entrée. En prod : 4 h
  (`EPISODE_SEMANTIC_TTL_H=4`) ; au-delà, l'entrée est ignorée.

## `should_continue`

**C'est quoi** : la méthode du cerveau OpenQuant (`episode/brain.py`) qui
demande au LLM : « le bot doit-il continuer à trader, mettre en pause, ou
arrêter une/all strategies ? ». C'est le **kill switch intelligent**.

**Entrée** : performances par stratégie (`perf_summary`) + erreurs des
dernières 24 h (trading vs techniques).

**Sortie** : JSON `{action: continue|pause|kill_strategy|kill_all, target,
reason, confidence}`.

**Pourquoi cachable** : c'est la méthode la plus répétitive (un appel toutes
les ~10 min) et sa décision ne dépend que de l'état résumé, pas du snapshot
complet.

## Allowlist (liste blanche)

**C'est quoi** : la liste des méthodes autorisées à lire/écrire le cache.
Tout le reste passe directement par l'API.

**Exemple** : en prod `EPISODE_SEMANTIC_METHODS=should_continue`. Donc
`meta_analyze` ou `analyze_market` ne touchent jamais au cache. Pourquoi :
certaines méthodes sont uniques ou sensibles ; les mettre en cache gaspille
du stockage ou risque de resservir une réponse inadaptée. Le suffixe `_sc1`,
`_sc2` (self-consistency) reste autorisé si la méthode de base l'est.

## Bucket (regroupement par régime)

**C'est quoi** : une **plage grossière** pour une valeur numérique, au lieu de
la valeur exacte. Utilisé pour le compteur d'erreurs de trading dans le hash
du `should_continue`.

| Compteur d'erreurs | Bucket |
|---:|---|
| 0 | `none` |
| 1 à 4 | `low` |
| 5 à 19 | `medium` |
| 20 à 49 | `high` |
| 50 et + | `very_high` |

**Exemple** : 47 et 49 → même bucket `high` → même hash → hit possible.
50 → bucket `very_high` → hash différent → nouvel appel API.

**Pourquoi** : le compteur exact grossissait à chaque cycle (7 → 49 → 89 →
111 → 251), donc le hash changeait tout le temps et le cache ne hitait
jamais. Le bucket garde le sens (« beaucoup d'erreurs ») sans casser à chaque
incrément. Si les performances réelles changent, le hash change quand même.

## Hash

**C'est quoi** : une **empreinte numérique** de taille fixe calculée à partir
d'un contenu. Même contenu → même empreinte ; contenu différent (même un seul
caractère) → empreinte différente. Ce n'est ni du chiffrement (on ne peut pas
déchiffrer) ni de la compression.

**Exemple** : SHA-1 de `"abc"` = `a9993e364706816aba3e25717850c26c9cd0d89d`.
Utilisé comme clé d'égalité : « ce contexte est-il exactement le même ? ».
Note : le `hash()` natif de Python n'est pas stable entre processus ; on
utilise donc une vraie fonction comme SHA-1/SHA-256.

## `ctx_hash`

**C'est quoi** : l'empreinte SHA-1 du **contexte de décision**. Pour relire une
réponse en cache, il doit être **strictement identique**.

- Avant : hash du system prompt complet (prix, portefeuille, événements) qui
  changeait chaque cycle → 0 hit.
- Maintenant pour `should_continue` : hash de `perf_summary` + bucket
  d'erreurs de trading (`Brain._trading_errors_bucket`).

## Pourquoi SHA-1 ?

- SHA-1 = fonction de hachage rapide, sortie de 40 caractères hexadécimaux.
- Ici ce n'est **pas une sécurité** : c'est une clé d'égalité locale. Une
  collision SHA-1 n'a pas d'enjeu pour un cache local de décisions.
- **Pourquoi pas autre chose** : MD5 (plus faible/obsolète), SHA-256 (plus
  solide, 64 caractères, coût négligeable), BLAKE2 (moderne/rapide), xxhash
  (très rapide, non cryptographique) feraient aussi l'affaire. SHA-1 était
  déjà présent dans `llm_economy._sha1`. En changer maintenant invaliderait
  les clés existantes sans gain réel ; pour un nouveau projet ou un usage de
  sécurité, préférer SHA-256 ou BLAKE2.
- Ne jamais utiliser SHA-1 pour des mots de passe ou des signatures.

## Embedding

**C'est quoi** : un vecteur de nombres (ici **768 nombres**, 3 072 octets en
float32) qui représente le sens d'un texte. Deux textes proches → vecteurs
proches.

**Modèle actuel** : `GPTCache/paraphrase-albert-onnx` (ALBERT small, tokenizer
`paraphrase-albert-small-v2`, 768 dimensions, chargé en local via ONNX).

**Limite** : le texte est **tronqué à 512 tokens** (au-delà, le modèle ONNX
d'origine plantait). Pour les prompts longs, la fin est ignorée par
l'embedding — d'où l'importance du `ctx_hash` comme garde-fou.

**Y a-t-il meilleur ?** Oui techniquement, mais « meilleur » dépend de la
tâche : modèles multilingues (`intfloat/multilingual-e5-small`,
`paraphrase-multilingual-MiniLM-L12-v2`), plus forts mais plus lourds/lents
sur CPU ; `BAAI/bge-m3` (très fort, long contexte, mais 1024 dims et lourd).
Pour des prompts anglais quasi identiques avec `ctx_hash` strict, le modèle
actuel suffit ; avant de changer, mesurer sur des paires étiquetées
(hit attendu / miss attendu) : qualité, faux hits, RAM, latence.

## Recherche numpy

**C'est quoi** : `numpy` est la bibliothèque Python de calcul sur tableaux de
nombres. Ici, pour chaque candidat SQLite, on calcule la **distance L2²**
( somme des carrés des différences, dimension par dimension ) :

`distance = np.sum((vecteur_stocké - vecteur_question) ** 2)`

On garde le minimum ; si `distance ≤ 0.3` (seuil prod) → hit. 0 = identique.

**Exemple** : vecteurs 2D `[0.10, 0.20]` et `[0.11, 0.19]` → écarts
`[0.01, 0.01]` → carrés `[0.0001, 0.0001]` → distance `0.0002` ≤ 0.3 → hit.
En 768 dimensions, c'est la même formule.

**Pourquoi pas HNSW** : la recherche est une **comparaison linéaire
(balayage)** des lignes filtrées par SQLite (`method`, `ctx_hash`, TTL). Avec
~20 entrées, c'est instantané et simple. HNSW (index approximatif) devient
utile pour des millions de vecteurs, mais l'ancien index global était non
filtré, fragile en multi-processus et mal mappé aux lignes. Si la base
atteint des dizaines de milliers d'entrées, on réévaluera FAISS/HNSW **avec
filtre**.

## Pricing DB TokenWise

**C'est quoi** : la table locale des prix par modèle, dans
`tokenwise/pricing/models.py` (`PRICING_DB`, USD pour 1 million de tokens,
entrées `input`, `output`, `cache_read`, `cache_write`).

**État actuel** : dernière mise à jour **2026-05**, 22 modèles. Il manque les
modèles réellement utilisés : `@cf/openai/gpt-oss-120b` (Cloudflare),
`openai/gpt-oss-120b` (Groq), les prix DeepSeek de décembre 2026, et une
ligne explicite pour Ollama local = 0 $. Un modèle absent fait échouer
`get_pricing()` (ou tombe dans un « closest match » approximatif).

**Mise à jour = quoi faire concrètement** :

1. relever les prix officiels datés (décembre 2026) pour chaque provider
   utilisé ;
2. ajouter/corriger les entrées (prix, provider, source, date) ;
3. ajouter un test par provider et vérifier que les modèles gratuits
   (quota gratuit Groq/Cloudflare/OpenRouter, Ollama local) sont à 0 $ ;
4. relancer les tests et recalculer les coûts évités par le cache.

**Pourquoi c'est important** : sans prix à jour, TokenWise ne peut pas
prouver « ce hit a évité X tokens = Y $ » ni répondre à « 2 $ = combien de
tokens ? ».

## Plafond dur 2 $/mois

**C'est quoi** : la dépense maximale réelle autorisée pour les API LLM
payantes. Mécanismes : crédit prépayé sans auto-top-up (limite physique),
`max_budget` litellm (limite applicative), alerte à 1,50 $, clé DeepSeek
neutralisée dans OpenQuant.

## Free-first

**C'est quoi** : l'ordre de routage qui essaie les modèles gratuits avant le
payant : Groq → Cloudflare → OpenRouter → Ollama local. DeepSeek payant =
plan C.
