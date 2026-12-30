# Audit local à vide — 2026-12-20

- **Outil** : `scripts/audit_local.py` (0 appel réseau, 0 token, 0 €)
- **Fenêtre** : 30 derniers jours (2026-11-21 → 2026-12-20)
- **Question** : qui consomme du DeepSeek payant sur la machine locale ?

## Résultat court

**Zéro dollar de DeepSeek payant observé en local sur 30 jours.** Le $1/jour ne
vient pas de cette machine : il vient soit du serveur Linux (192.168.1.84,
injoignable aujourd'hui), soit du solde négatif côté compte.

## Tableau (agrégé par source / modèle)

| source | modèle | appels | in | out | cache read | coût |
|---|---|---:|---:|---:|---:|---:|
| opencode | deepseek-v4.1-flash-free | 2 176 | 7 915 477 | 980 755 | 200 580 977 | $0 |
| openquant | openai/gpt-oss-120b (Groq free) | 1 103 | 3 479 758 | 539 235 | — | free tier |
| openquant | nvidia/nemotron-3-ultra-550b:free | 498 | 2 108 623 | 510 224 | — | $0 |
| openquant | @cf/openai/gpt-oss-120b (Cloudflare) | 371 | 1 234 102 | 206 439 | — | free tier |
| kuro | ollama-local | 155 | — | — | — | 172 683 tok, $0 |
| kuro | openrouter/nemotron-3-ultra:free | 53 | — | — | — | 100 949 tok, $0 |
| kuro | cache exact | 25 | — | — | — | 8 873 tok, $0 |
| openquant | command-a-03-2025 (Cohere) | 24 | 90 419 | 3 520 | — | à qualifier |
| openquant | deepseek-chat | 5 | 450 | 280 | — | micro-tests |
| kuro | openrouter/deepseek/deepseek-chat | 2 | — | — | — | 81 tok |
| openquant | deepseek-flash | 1 | 10 | 10 | — | micro-test |
| kuro | pollinations | 3 | — | — | — | 1 652 tok, $0 |
| openclaw (local) | deepseek-chat | 2 | 60 196 | 805 | 64 768 | hors fenêtre (sept/oct) |

## Ce que ça dit

1. **OpenCode (cette machine) = 96 % de cache hit** : 200,6 M lus en cache pour
   7,9 M d'input réel, sur 2 176 appels. C'est le modèle de référence à copier :
   sessions longues, préfixe stable, modèle gratuit.
2. **OpenQuant tourne déjà en gratuit** : Groq `gpt-oss-120b`, OpenRouter
   `:free`, Cloudflare `@cf/…`, et `EPISODE_LLM_PROVIDER=opencode` dans `.env`.
   Les seuls appels DeepSeek = 6 micro-tests (740 tokens au total).
3. **kuro_llm** : chaîne OpenRouter/gratuit → Groq → DeepSeek → Ollama. DeepSeek
   n'a été appelé que 2 fois (0,005 $) depuis toujours. Le cache exact absorbe
   une partie du volume.
4. **OpenClaw Windows local** : aucune activité depuis 30 jours, aucun process,
   aucune tâche planifiée. 2 complétions `deepseek-chat` seulement (28/09 et
   06/10) avant la coupure.

## Fuites latentes (à corriger avant de recharger $2)

| # | Fuite | État | Action |
|---|---|---|---|
| L1 | `~/.openclaw/openclaw.json` : modèle primaire = `deepseek/deepseek-chat`, plugin deepseek activé | inactif aujourd'hui (pas de process) mais prêt à repartir | passer le primaire sur un modèle local Ollama, ou retirer le plugin deepseek |
| L2 | OpenQuant `episode/brain.py` : DeepSeek documenté « primaire » (contré aujourd'hui par le solde à −$0,01 → 402) | masqué par le 402 | vérifier avant recharge : si DeepSeek redevient joignable, ~100–500 k tokens/j pourraient repartir sur le payant |
| L3 | `kuro_llm.py` : DeepSeek 3e maillon | seulement si OpenRouter + Groq tombent | garder, mais ajouter un garde-fou budget |
| L4 | Clé `DEEPSEEK_API_KEY` présente dans l'env machine | appelable par tout script | couper/remplacer la clé locale si on ne veut aucun risque |

## Hors périmètre (à faire au retour du serveur)

- Le serveur Linux `192.168.1.84` était injoignable (timeout SSH).
- C'est là que tourne la gateway OpenClaw de prod + litellm (heartbeat 30 min,
  crons) : c'est le suspect n°1 pour le $1/jour.
- Dès qu'il répond : lancer le même audit sur ses logs (litellm + sessions
  OpenClaw + crons), puis comparer avec la conso du dashboard DeepSeek.

## Repro

```bash
python scripts/audit_local.py --days 30
python scripts/audit_local.py --days 30 --json
```
