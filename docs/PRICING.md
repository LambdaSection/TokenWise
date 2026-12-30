# Pricing DB TokenWise — c'est quoi et ce qu'elle contient

**Mise à jour** : 2026-12-30
**Fichier source** : `tokenwise/pricing/models.py`

## C'est quoi ?

Le **pricing DB** est une base locale de prix (pas une API, pas une facture) :

- un prix par modèle LLM, en **USD pour 1 million de tokens** ;
- quatre colonnes : `input`, `output`, `cache_read`, `cache_write` ;
- une **date de vérification** (`as_of`) et une **source** par modèle actif ;
- utilisée par `CostEngine`, `Optimizer`, la CLI (`tokenwise models`,
  `estimate`, `compare`, `optimize`) et, plus tard, les rapports d'audit /
  cache pour chiffrer les économies.

Sans date ni source, un prix est vite faux : la DB est donc versionnée et
datée. Dernière mise à jour : **2026-12-30**.

## Modèles actifs vérifiés le 2026-12-30 (USD / 1M tokens)

| Modèle | Provider | Input | Output | Cache read | Source |
|---|---|---:|---:|---:|---|
| `deepseek-flash` (V4.1 Flash 1214, peak) | DeepSeek | 0,30 | 1,20 | 0,006 | api-docs.deepseek.com/quick_start/pricing/ |
| `deepseek-v4.1-flash` (alias) | DeepSeek | 0,30 | 1,20 | 0,006 | idem |
| `deepseek-v4-flash` (ancien nom, servi par V4.1 Flash) | DeepSeek | 0,30 | 1,20 | 0,006 | idem |
| `deepseek-v4-pro` (peak) | DeepSeek | 1,32 | 3,96 | 0,044 | idem |
| `openai/gpt-oss-120b` | Groq | 0,33 | 0,71 | 0,17 | console.groq.com/docs/model/openai/gpt-oss-120b |
| `@cf/openai/gpt-oss-120b` | Cloudflare | 0,35 | 0,75 | — | developers.cloudflare.com/workers-ai/platform/pricing/ |
| `command-a-03-2025` | Cohere | 2,50 | 10,00 | — | cohere.com/pricing |
| `nvidia/nemotron-3-ultra-550b:free` | OpenRouter | 0 | 0 | 0 | openrouter.ai/models |
| `openrouter/nemotron-3-ultra:free` | OpenRouter | 0 | 0 | 0 | openrouter.ai/models |
| `deepseek-v4.1-flash-free` | OpenCode | 0 | 0 | 0 | opencode.ai |
| `ollama-local`, `qwen3:8b` | Ollama | 0 | 0 | 0 | local (aucun appel API) |

Notes DeepSeek : les tarifs ci-dessus sont les **tarifs peak** (01:00–04:00
et 06:00–10:00 UTC, lun–ven). En off-peak, ils sont divisés par deux
(ex. `deepseek-flash` : 0,15 / 0,60 ; cache hit 0,003). On garde le tarif peak
pour une estimation conservatrice.

Les noms legacy `deepseek-chat` et `deepseek-reasoner` (retirés le
2026-07-24) restent dans la DB pour chiffrer les anciens logs, avec leur
prix de mai 2026.

## Ce qui reste en legacy (mai 2026)

Les modèles OpenAI / Anthropic / Google / Mistral / Groq historiques
conservent leurs prix de mai 2026 : ils ne sont pas utilisés dans les logs
récents d'OpenQuant et n'ont pas été revérifiés un par un. Chaque entrée
porte néanmoins la source provider et sa date.

## Mettre à jour un prix

1. Vérifier la page officielle du provider (date + montants).
2. Mettre à jour `PRICING_DB` et `PRICING_META` (`source`, `as_of`) dans
   `tokenwise/pricing/models.py`.
3. Mettre à jour `PRICING_LAST_UPDATED` et ce document.
4. Lancer `pytest` (les tests vérifient la date, les sources et les prix
   clés : DeepSeek V4.1 Flash, Groq gpt-oss-120b, Cloudflare, gratuits).
