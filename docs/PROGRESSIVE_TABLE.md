# Tableau progressif TokenWise — OpenQuant, cache et plafond 2 $

> **STATUT : FIGÉ depuis le 2026-12-28.** Décision utilisateur : on arrête le
> tableau progressif. Ce fichier reste une **archive** ; il n'est plus mis à jour
> ni affiché dans les réponses. La règle R130 a été **supprimée de kuro-rules**
> le 2026-12-28 (fichier de règle, entrée `_metadata.yaml` et cibles générées
> retirés).

Règle appliquée à l'époque : **R130 — Tableau progressif des liens** (règle
kuro-rules supprimée depuis).
Mise à jour : **2026-12-28** (chaque prompt met à jour ce fichier ou indique « table inchangée »).

**Ligne active** : C6 (cache sémantique) validé sur ~48 h → C16 (pricing DB + plafond/alertes).

## Comment lire

- **#** : identifiant stable pour citer une ligne (`C1`, `C2`, ...).
- **Liens** : `→ Cx` = « mène à / alimente » ; `← Cx` = « dépend de ».
- **Preuve** : fichier, test, log ou commande vérifiable (jamais « ça marche »).

## Tableau des liens

| # | Concept | C'est quoi (définition simple) | État | Preuve | Liens | Prochaine étape |
|---|---|---|---|---|---|---|
| C1 | Plafond dur 2 $/mois | Argent réel maximum autorisé pour les API LLM payantes | fait | Solde DeepSeek prépayé 2 $ sans auto-top-up, `max_budget` litellm, alerte 1,50 $ | → C2, C3, C16 | vérifier alerte 1,50 $ |
| C2 | DeepSeek frugal (plan C) | Modèle payant de secours, utilisé seulement si gratuit/local insuffisant | fait (plan C) | Pricing DeepSeek déc. 2026 ; `DEEPSEEK_API_KEY` neutralisée dans OpenQuant | ← C1 ; → C16 | garder la clé hors OpenQuant |
| C3 | Routing free-first | Ordre des modèles gratuits avant le payant : Groq → Cloudflare → OpenRouter → Ollama | fait | `OpenQuant/episode/free_providers.py`, `episode/brain.py`, tests 66 passés | ← C1 ; → C4, C5 | surveiller les 429 Groq |
| C4 | OpenQuant cerveau Episode | Bot de trading qui décide via un LLM (`should_continue`, `meta_analyze`, ...) | fait | `OpenQuant/episode/brain.py` | ← C3 ; → C6 | — |
| C5 | Baseline avant/après routing | Preuve chiffrée du gain : 81 s → 15,5 s, 6,8:1 → 0,4:1 d'échecs | fait | `TokenWise/research/openquant-baseline-2026-12-20.md` §Après routage | ← C3 ; → C14 | — |
| C6 | Cache sémantique | Réutilise localement une réponse si question et contexte sont quasi identiques | fait | `OpenQuant/episode/llm_economy.py` ; 2026-12-28 : 45 entrées / 193 hits cumulés, 393 Ko, zéro HNSW ; depuis le redémarrage : 190 hits / 26 appels API (88 % locaux) | ← C7, C8, C9, C10 ; → C14 | chiffrer le coût évité avec la pricing DB |
| C7 | `ctx_hash` | Empreinte (sha1) du contexte ; identique = seule condition pour relire une réponse stockée | fait | `OpenQuant/episode/brain.py` ligne ~704 ; test `test_ctx_different_miss` | ← C6, C10 ; → C20 | — |
| C8 | Allowlist `EPISODE_SEMANTIC_METHODS` | Liste des méthodes autorisées à utiliser le cache (prod : `should_continue` seulement) | fait | `OpenQuant/.env`, `llm_economy.py::semantic_methods`, tests allowlist | ← C6 ; → C19 | — |
| C9 | Embedding 512 + SQLite/numpy | Vecteur ONNX ALBERT 768d tronqué à 512 tokens, stocké en SQLite, comparaison numpy | fait | `_make_onnx_embed`, tests `test_troncature_et_max_length_512`, `test_persistance_sqlite_sans_hnsw` | ← C6 ; → C19 | — |
| C10 | Hash stable `should_continue` | Hash de `perf_summary` + régime (bucket) d'erreurs de trading, pas le compteur exact | fait | `Brain._trading_errors_bucket`, test `test_trading_errors_bucket_stable` ; 00:56 miss 33,3 s → 01:06 hit 0,223 s ; 45 entrées / 193 hits au 28/12 | ← C6, C7 ; → C6 | — |
| C11 | Reset / backup DB cache | Ancienne base 1 868 lignes / 0 hit archivée avant réinitialisation | fait | `OpenQuant/data/backup-semantic_cache-20261225/` (6,7 Mo + HNSW 3,7 Mo) | ← C6 | — |
| C12 | Règle 130 tableau progressif | Règle kuro-rules : tenir et afficher un tableau des liens à chaque prompt | obsolète | Règle **supprimée de kuro-rules le 2026-12-28** (fichier + `_metadata.yaml` + cibles générées) | → C13 | — |
| C13 | Ce tableau | Fichier vivant qui relie tous les concepts du projet | fait | `TokenWise/docs/PROGRESSIVE_TABLE.md` | ← C12 | mis à jour à chaque prompt |
| C14 | Fiche produit TokenWise v1 | Définition du produit : cockpit local-first de mesure/économie LLM | fait (brouillon à valider) | `TokenWise/docs/PRODUCT_V1.md` | ← C1, C5, C6, C15 | validation utilisateur |
| C15 | TokenWise cockpit | Produit open-source : audit local, détecteurs, plafond, adaptateurs, rapports | en cours | `TokenWise/README.md`, `decision-memo.md`, `docs/PRODUCT_V1.md` | ← C14, C16, C17 | coder audit générique |
| C16 | Pricing DB + plafond/alertes | Base de prix locale à jour et garde-fous de budget | idée | Pricing mai 2026 obsolète (22 modèles, pas Cloudflare/Groq/Ollama) | ← C1, C2 ; → C15 | mettre à jour pricing puis plafond |
| C17 | Ollama local gratuit | Dernier repli gratuit sur la machine (`qwen3:8b`) | configuré | `qwen3:8b` ~3–6 tok/s mesuré | ← C3 ; → C15 | mesurer l'usage réel |
| C18 | Audit serveur 192.168.1.84 | Vérifier les mêmes gaspillages sur le serveur | bloqué | SSH en attente de reconnexion par l'utilisateur | ← C15 | reconnecter le serveur |
| C19 | Tests de non-régression | Preuves que les corrections tiennent | fait | 66 tests passés (`test_llm_economy`, `test_free_fallback_chain`, `test_operational`) | ← C8, C9, C10 | relancer après chaque changement |
| C20 | Explication `ctx_hash` (R118) | Explication simple : empreinte du contexte, doit être identique pour un hit | fait | Réponse du 2026-12-25 (étape par étape) | ← C7 | — |
| C21 | Glossaire TokenWise | Définitions simples : bucket, numpy, allowlist, `should_continue`, hash/SHA-1, embeddings, pricing DB | fait | `TokenWise/docs/GLOSSARY.md` | ← C6, C7, C8, C9, C10, C16, C20 | maintenir à jour avec le code |

## Chaîne active (liens principaux)

```
C1 plafond 2 $ ──► C3 routing free-first ──► C4 OpenQuant ──► C6 cache sémantique
                                                    │               │
                                                    ▼               ├──► C7 ctx_hash ──► C10 hash stable ──► C6 hits
                                              C5 preuve             ├──► C8 allowlist
                                                                    └──► C9 embedding 512 / SQLite
C12 règle 130 ──► C13 ce tableau ──► C14 fiche produit v1 ──► C15 cockpit
C1 ──► C16 pricing/alertes ──► C15        C3 ──► C17 Ollama ──► C15        C15 ──► C18 audit serveur (bloqué)
```

## Journal des mises à jour

- **2026-12-25** : création du tableau ; diagnostic et correction du cache
  sémantique ; règle 130 ajoutée ; fiche produit v1 rédigée.
- **2026-12-26 00:53 UTC** : affinage du hash `should_continue` (bucket
  d'erreurs de trading) et redémarrage contrôlé ; ligne active C10 → C6.
- **2026-12-26 01:06 UTC** : preuve du bucket — appel 00:56 (miss, 33,3 s,
  entrée n°20) puis appel 01:06 (hit, 0,223 s) avec le même `ctx_hash`. Total
  base : 20 entrées `should_continue`, 4 hits, 184 Ko, zéro HNSW.
- **2026-12-26** : ajout du glossaire pédagogique (C21) —
  `docs/GLOSSARY.md` ; aucune modification de code ni de cache.
- **2026-12-28 11:31 UTC** : mesure à ~48 h du cache — 45 entrées, 193 hits
  cumulés, 190 hits / 26 appels API depuis le redémarrage (88 % des
  `should_continue` servis localement), 393 Ko, zéro HNSW. Ligne active
  déplacée vers C16 (pricing DB + plafond/alertes).
