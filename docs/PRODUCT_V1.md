# TokenWise v1 — Fiche produit

**Date** : 2026-12-30
**Statut** : v1 cadrée et publiée (documentation + pricing DB datée) ; code du cockpit v1 en construction ; L2/L4 pas encore prouvés
**Devise** : « Le cockpit local qui montre où part votre budget LLM, puis le fait baisser — sans proxy. »

---

## 1. Problème

Les développeurs et petites équipes qui utilisent des agents IA (bots de trading,
assistants de code, agents de recherche) accumulent des appels LLM sans
visibilité :

- **La dépense est invisible** : on découvre la facture ou le quota grillé
  quand un service tombe (HTTP 402, 429) ou quand la clé est vide.
- **« Configuré ≠ actif »** : un cache sémantique activé peut faire 0 hit
  pendant des jours (cas OpenQuant : 1 868 entrées, 0 hit) ; un routage écrit
  dans un fichier peut échouer 6,8 fois pour 1 succès.
- **Les échecs coûtent du temps et du quota** : 2 377 erreurs HTTP pour 350
  succès en 3 jours sur OpenQuant, latence moyenne ~81 s avant correction.
- **Les outils existants sont soit des proxys lourds, soit des tableaux de
  bord SaaS** qui ne voient pas les logs locaux et ne prouvent pas les
  économies réelles.

## 2. Cible

- **Primaire (v1)** : développeurs indépendants / solo builders / petits
  collectifs qui font tourner des agents IA sur leur machine ou un petit
  serveur (OpenQuant, OpenCode, OpenClaw, scripts Python), avec un budget LLM
  serré (ex. 2 $/mois de crédit prépayé + modèles gratuits + Ollama local).
- **Secondaire** : équipes techniques de 2 à 10 personnes qui veulent un
  rapport clair avant de passer à un plan payant.
- **Pas la cible v1** : grands comptes, équipes FinOps, entreprises qui
  exigent SLA/SOC2 dès le premier jour.

## 3. Promesse

**Un seul cockpit local, branché sur les logs déjà présents, qui :**
1. **audite sans dépenser** (aucun appel API, lecture des logs locaux) ;
2. **explique la dépense et le gaspillage** (preuves avant/après) ;
3. **applique un plafond dur** (prépayé + plafond litellm + alerte) ;
4. **mesure les économies** (cache, routage, contexte, local) au lieu de les
   promettre.

## 4. Positionnement : ce que TokenWise est / n'est pas

| C'est | Ce n'est pas |
|---|---|
| Un cockpit local-first (CLI + tableau de bord local + rapports Markdown) | Un proxy LLM / une passerelle qui s'interpose entre l'app et les modèles |
| Un moteur de mesure et de décision (audit, détecteurs, preuves) | Un framework d'agents ou un routeur maison |
| Un ensemble d'adaptateurs qui lisent les logs d'OpenQuant, OpenCode, OpenClaw, litellm, Ollama | Un SaaS coûteux obligatoire |
| Un gardien du plafond via prépayé + `max_budget` litellm + alertes | Un outil de facturation officiel ou un comptable |

La séparation reste celle décidée le 2026-12-20 : **TokenWise = mesurer,
expliquer, décider ; litellm = appliquer le routing et le plafond ; OpenClaw /
Ollama = fournir les modèles.** Pas de nouveau proxy, pas de nouveau framework.

## 5. Périmètre v0 / v1 / plus tard

| Niveau | Contenu | État |
|---|---|---|
| **v0 (existant)** | Pricing statique de 20+ modèles, estimation, comparaison, suggestions, comptage de tokens, `UsageTracker`, CLI Python | Déjà dans le dépôt (`tokenwise/`), pricing à mettre à jour |
| **v1 (cible de cette fiche)** | Audit local zéro appel API, détecteurs de gaspillage, avant/après, plafond dur + alertes, adaptateurs de logs, **optimiseur de cache sémantique multi-formats** (§6.8), tableau de bord local, fiche cas d'étude OpenQuant | En construction |
| **Plus tard (v2+)** | Offre hébergée optionnelle, multi-utilisateur, tendances historiques longues, intégrations SaaS | Hors v1 |

## 6. Fonctionnalités v1

### 6.1 Audit local « zéro appel API »

- Lit les journaux locaux : `episode/storage/events.jsonl` (OpenQuant),
  `data/token_usage.jsonl`, logs OpenClaw / OpenCode, fichiers de coûts
  litellm.
- Ne fait **aucun** appel réseau : pas de clé API nécessaire pour auditer.
- Sortie : inventaire des appels par modèle, méthode, provider, statut,
  coût estimé, tentatives, latence.

Preuves déjà disponibles : `TokenWise/scripts/audit_local.py`,
`TokenWise/research/audit-local-2026-12-20.md`.

### 6.2 Détecteurs de gaspillage

Chaque détecteur produit une alerte + une preuve + une action chiffrée :

| Détecteur | Condition | Exemple OpenQuant (2026-12-20) |
|---|---|---|
| Modèles morts / sans solde | HTTP 401/402/403/404/410 répétés | 2 282 erreurs mortes en 3 j → 0 après routage |
| Ratio d'échecs | erreurs HTTP / succès > 1 | 6,8 : 1 → 0,4 : 1 puis ~0,4 sur la fenêtre suivante |
| Cache inutile | cache activé mais 0 hit | 1 868 entrées, 0 hit → 19 entrées, 3 hits (avant activation du bucket) |
| Tentatives multiples | succès à l'essai 6+ | essais 6, 9, 11, 12 → essais 1 ou 2 |
| Latence anormale | moyenne > seuil | ~81 s → 12,3 s (should_continue, après routage + bucket) |
| Générateur de bruit | même erreur répétée des centaines de fois | alertes `KILL ALL` répétées à investiguer (hors cache) |
| Plafond proche | dépense > 75 % du plafond | alerte prévue à 1,50 $ pour un plafond de 2 $ |

### 6.3 Avant / après prouvé

Chaque recommandation est accompagnée d'une fenêtre de mesure
`avant / après`, sans dépenser :

- nombre d'appels, d'erreurs, de hits cache ;
- latence moyenne, min, max ;
- coût estimé économisé (tokens × prix de la base de pricing).

### 6.4 Plafond dur et alertes

- Solde prépayé rechargé manuellement (pas d'auto-top-up) : le plafond
  mécanique est le solde.
- Plafond applicatif : `max_budget` litellm (2 $/mois) + alerte à 1,50 $.
- Ceinture de sécurité : `DEEPSEEK_API_KEY` vide dans l'environnement des
  projets qui n'en ont pas besoin (OpenQuant en free-first).
- Alerte Discord / notification locale avant la coupure.

### 6.5 Adaptateurs

| Adaptateur | Source lue | Ce qu'il fournit |
|---|---|---|
| OpenQuant (Episode) | `events.jsonl`, `token_usage.jsonl`, `semantic_cache.db` | appels, échecs, essais, cache hits/miss, latence |
| OpenCode | logs de session / usage locaux | modèles, tokens, coûts estimés |
| OpenClaw | config + logs locaux | provider actif, erreurs, plafond |
| litellm | config `max_budget`, logs/spend | plafond appliqué, dépense cumulée |
| Ollama | logs / API locale (si activée) | requêtes locales gratuites, latence |

### 6.6 Base de pricing

- Base locale versionnée, datée, avec source par modèle.
- **État au 2026-12-30** : base mise à jour dans
  `tokenwise/pricing/models.py` (détail : `docs/PRICING.md`). Modèles
  réellement utilisés ajoutés avec sources datées : `deepseek-flash`
  (DeepSeek V4.1 Flash 1214, tarif peak 0,30 $ / 1,20 $ ; off-peak moitié),
  `deepseek-v4-pro`, Groq `openai/gpt-oss-120b` (0,33 $ / 0,71 $),
  Cloudflare `@cf/openai/gpt-oss-120b` (0,35 $ / 0,75 $), Cohere
  `command-a-03-2025`, OpenRouter free, OpenCode free et Ollama (0 $).
- Les modèles historiques OpenAI / Anthropic / Google / Mistral / Groq
  conservent leurs prix de mai 2026 (sources provider conservées).
- Sans prix à jour, aucun coût calculé n'est digne de confiance : toute
  nouvelle source de logs utilisée en audit doit avoir son prix daté dans la
  DB avant de chiffrer une économie.

### 6.7 Cockpit local

- CLI : `tokenwise audit`, `tokenwise report`, `tokenwise compare`,
  `tokenwise optimize`, `tokenwise models`.
- Tableau de bord local (fichier HTML statique ou petite UI locale) généré
  depuis la base locale ; aucune connexion sortante obligatoire.
- Rapport Markdown exportable (preuves incluses) pour partager ou archiver.

### 6.8 Optimiseur de cache sémantique multi-formats

**Décision utilisateur (2026-12-28)** : TokenWise doit pouvoir optimiser
**tous les types de caches sémantiques** — c'est un vrai différenciateur
produit. Le « tous types » se réalise par **adaptateurs**, pas par une
implémentation universelle : un contrat unique, plusieurs caches réels, chacun
prouvé sur un cas concret.

**Promesse** : détecter, mesurer, diagnostiquer et recommander pour n'importe
quel cache de réponses LLM, **sans s'interposer** dans le chemin d'appel
(TokenWise n'est pas un proxy).

**Contrat d'adaptateur** — chaque cache réel est traduit vers un schéma
normalisé : `namespace/méthode`, `question`, `ctx_hash`, `embedding (modèle,
dimension)`, `réponse`, `modèle source`, `ts`, `hits`, `TTL`, `type d'index`,
`coût estimé`.

**Les 5 étapes (CLI)**

1. `tokenwise cache detect` — repère les signatures (variables d'env, fichiers,
   imports, schémas SQLite/Redis, logs) et identifie le type de cache.
2. `tokenwise cache audit` — **lecture seule** : entrées, hits, taux de hit,
   âge/TTL, taille, répartition par méthode, latence hit/miss, tokens et
   dollars évités.
3. `tokenwise cache diagnose` — applique les causes apprises sur OpenQuant :
   clé de contexte dynamique, allowlist absente, troncature ou erreur
   d'embedding, index non filtré, TTL inadapté, seuil trop strict ou trop
   large, dérive de prompt/modèle non versionnée, démarrage à froid, stockage
   d'échecs.
4. `tokenwise cache recommend` — corrections classées par gain/risque, avec
   patch ou configuration proposée et estimation chiffrée.
5. `tokenwise cache apply` — **optionnel, désactivé par défaut**, par
   adaptateur : dry-run, backup, rollback, validation avant/après.

**Adaptateurs v1 (ordre de priorité)**

| Adaptateur | Source lue | Particularités |
|---|---|---|
| GPTCache / SQLite + ONNX (OpenQuant) | `semantic_cache.db`, logs | **déjà prouvé** : 0 hit/1 868 → 88 % local en 48 h |
| LiteLLM cache (in-memory / Redis) | config + logs | exact-match ou sémantique, TTL |
| LangChain / LlamaIndex cache stores | SQLite / Redis / fichiers | clés souvent trop larges |
| Redis vector / pgvector / Qdrant / Chroma | requêtes lecture seule | index, filtres, dimension |
| Contrat générique JSONL / SQLite | fichiers du projet | caches maison |

**Plus tard** : caches de préfixe Ollama / vLLM, prompt caching des providers
(OpenAI / Anthropic), caches distribués.

**Ce que TokenWise ne fait pas** : pas de proxy, pas d'écriture en production
sans dry-run + backup, pas de promesse « tous les caches » sans adaptateur
testé. Un cache exact-match n'est pas un cache sémantique : TokenWise doit le
distinguer au lieu de le traiter comme tel.

**Preuve déjà disponible** : OpenQuant, 5 causes structurelles identifiées,
1 868 entrées / 0 hit → 45 entrées / 193 hits cumulés, 88 % des
`should_continue` servis localement sur 48 h, 66 tests passés.

## 7. Cas d'étude OpenQuant

### 7.1 Routage (2026-12-20)

| Métrique | Avant (3 j) | Après (2 min 30) |
|---|---:|---:|
| Succès `brain.call.success` | 350 | 10 |
| Erreurs HTTP | 2 377 | 4 (Groq 429) |
| Ratio échecs / succès | ~6,8 : 1 | 0,4 : 1 |
| Tentatives avant succès | 6, 9, 11, 12 | 1 ou 2 |
| Latence moyenne des succès | ~81 s | 15,5 s |
| 410 / 400 / 402 / 404 | 2 282 | 0 |

### 7.2 Cache sémantique (2026-12-24 → 2026-12-26)

Diagnostic : 0 hit sur 1 868 entrées à cause de quatre causes structurelles :

1. `ctx_hash = sha1(system prompt)` contenait le snapshot dynamique → hash
   différent à chaque cycle ;
2. aucune allowlist de méthodes : toutes les méthodes étaient écrites, y
   compris celles jamais relues ;
3. embedding ONNX sans troncature à 512 tokens → exception silencieuse sur les
   prompts longs ;
4. index HNSW global unique (sans filtre méthode) et fragile en multi-processus.

Correction appliquée :

- `EPISODE_SEMANTIC_METHODS=should_continue` (allowlist), TTL 4 h, seuil 0,3 ;
- `ctx_hash` fourni par `should_continue` = hash de `perf_summary` + régime
  d'erreurs de trading (bucket, pas le compteur exact qui grossit à chaque
  cycle) ;
- embedding ONNX tronqué à 512 tokens, stocké en BLOB SQLite, recherche numpy
  filtrée par méthode + `ctx_hash` + TTL, incrément `hits` ;
- plus de HNSW ; base prod sauvegardée puis réinitialisée ;
- 66 tests passent (économie LLM, chaîne gratuite, opérationnel).

Résultat après reset et affinage du hash (bucket d'erreurs de trading) :
20 entrées `should_continue`, **4 hits réels**, base 184 Ko sans HNSW, zéro
erreur d'embedding. Preuve post-bucket (2026-12-26) : appel à 00:56 = miss
(33,3 s, création de l'entrée n°20), appel à 01:06 = **hit en 0,223 s** avec
le même `ctx_hash` malgré un compteur d'erreurs différent. Le hit à froid
(coût d'init ONNX ~41,5 s) reste le seul surcoût, une fois par processus.

Mesure à ~48 h (2026-12-28 11:31 UTC) : **45 entrées**, **193 hits cumulés**,
base 393 Ko, zéro HNSW ; depuis le redémarrage du 26/12 00:53 UTC :
**190 hits pour 26 appels API** sur `should_continue` = **88 % servis
localement** (~7,3 hits par appel API), latence des hits ~0,3–1,4 s. Le cache
sémantique est donc passé de « configuré mais 0 hit » à un levier mesuré.

## 8. Métriques de succès v1

| Métrique | Cible v1 |
|---|---|
| Dépense API mensuelle | ≤ 2 $ (plafond dur) |
| Appels servis localement (cache + Ollama) | mesuré et en hausse ; ≥ 30 % sur les méthodes répétitives |
| Caches audités | taux de hit réel + faux hits mesurés ; 0 écriture non autorisée ; 100 % des recommandations chiffrées |
| Adaptateurs de cache v1 | au moins 2 adaptateurs prouvés sur un cas réel (GPTCache/SQLite, puis LiteLLM) |
| Erreurs HTTP mortes (401/402/403/404/410) | 0 |
| Audit | 0 appel API, < 5 s sur les logs locaux |
| Preuves avant/après | 100 % des recommandations chiffrées |
| Installation / premier rapport | < 10 minutes |

## 9. Architecture simple

```
logs locaux (OpenQuant, OpenCode, OpenClaw, litellm, Ollama)
        │
        ▼
adaptateurs TokenWise ──► base locale (SQLite/JSON)
        │
        ▼
moteur de règles (gaspillage, plafond, pricing)
        │
        ├──► CLI / dashboard local / rapport Markdown
        └──► recommandations appliquées par litellm / .env / prépayé
```

Aucun composant ne s'interpose dans le chemin d'appel LLM en v1 : TokenWise
observe, calcule et recommande ; litellm et le prépayé appliquent.

## 10. Roadmap v1

1. **Pricing DB à jour** — **fait le 2026-12-30** : sources datées par modèle,
   modèles utilisés ajoutés, tests de non-régression (`tests/test_pricing.py`),
   doc `docs/PRICING.md`.
2. **Plafond dur + alertes** : vérifier `max_budget` litellm, solde prépayé,
   alerte 1,50 $, test de non-dépassement.
3. **Optimiseur de cache (§6.8)** : contrat d'adaptateur + `detect` / `audit` /
   `diagnose` / `recommend` en lecture seule, adaptateur GPTCache/SQLite
   (OpenQuant) puis LiteLLM ; `apply` optionnel avec dry-run/backup.
4. **Audit générique zéro appel API** : parseurs OpenQuant / OpenCode /
   OpenClaw / litellm, sortie JSON + Markdown.
5. **Détecteurs de gaspillage** : implémenter la table du §6.2 avec preuves.
6. **Cockpit local** : CLI `audit` / `report` / `cache`, dashboard HTML statique.
7. **Cas d'étude publiable** : OpenQuant avant/après, chiffres reproductibles.
8. **Audit serveur 192.168.1.84** (en attente de reconnexion) : vérifier les
   mêmes gaspillages côté serveur.

## 11. Modèle économique — ce qu'on vend (et ce qu'on ne vend pas)

### En v1 : rien à vendre, le cœur est gratuit

- TokenWise v1 est **open-source sous licence MIT** : pas de SaaS, pas de
  proxy, pas d'abonnement obligatoire, pas de revente de tokens.
- Objectif v1 : prouver l'usage et la valeur (audit local, preuves
  avant/après, plafond dur) et accumuler les preuves terrain.

### Ce qu'on pourra vendre plus tard (v2+, après preuve L4)

| Offre candidate | Contenu | Condition |
|---|---|---|
| Support & intégration | installation des adaptateurs, audit initial, rapport commenté | demande payante prouvée (L4) |
| Cockpit hébergé optionnel | tableau de bord et rapports multi-machines / multi-utilisateurs | idem |
| Intégration sur mesure | adaptateurs de cache / logs spécifiques, formation | idem |

### Ce qu'on ne vendra pas

- Proxy LLM, routeur maison ou framework d'agents.
- SaaS obligatoire ou lock-in propriétaire.
- Promesse d'économies sans mesure avant/après.

**Aucun prix ni revenu n'est validé aujourd'hui.** Première étape : 3 à 5
entretiens L2 (`mom_test_results.md`, `research/open-questions.md`), puis
preuve de willingness-to-pay L4 avant toute offre payante ou communication
commerciale.

## 12. Risques et limites

- **Dépendance aux formats de logs** : chaque projet peut changer son JSONL ;
  les adaptateurs doivent être tolérants et testés.
- **Faux positifs** : un cache à 0 hit peut être normal sur un usage unique ;
  toujours montrer la preuve et le contexte.
- **Sécurité** : les logs peuvent contenir des prompts/clés ; TokenWise reste
  local, ne recopie jamais les secrets dans les rapports, masque les champs
  sensibles.
- **Pricing** : les prix changent ; sans date ni source, une estimation est
  fausse.
- **Ce n'est pas un proxy** : TokenWise ne bloque pas un appel en temps réel
  en v1 ; le plafond dur vient du prépayé et de litellm.
- **Adaptateurs de cache** : schémas et credentials très variables ; lecture
  seule par défaut, aucun secret recopié dans les rapports, `apply` uniquement
  avec dry-run + backup + rollback.
- **« Tous les types de caches »** : la couverture réelle = le nombre
  d'adaptateurs prouvés, pas une promesse ; un cache non testé est signalé
  « non supporté » au lieu d'être deviné.
- **LLM local lent** : Ollama `qwen3:8b` (~3–6 tok/s sur ce CPU) est un repli
  gratuit, pas un remplaçant de la qualité cloud.

## 13. Prochaine étape

1. Vérifier le plafond dur 2 $ + alerte 1,50 $ (état réel litellm + solde
   prépayé), puis retirer `DEEPSEEK_API_KEY` de l'environnement Windows.
2. Coder le contrat d'adaptateur de cache + l'adaptateur GPTCache/SQLite
   (OpenQuant), puis LiteLLM.
3. Lancer les 3 à 5 entretiens L2 avant toute communication commerciale.
