# Changelog

## [0.2.0](https://github.com/LambdaSection/TokenWise/compare/v0.1.0...v0.2.0) (2026-12-31)


### Features

* publish TokenWise v1 docs, dated pricing DB and audit evidence ([f732f47](https://github.com/LambdaSection/TokenWise/commit/f732f47cb6118a3cfb82c94e2452c41a6d9bfcab))
* Sync 53 Strict AI Rules including PR Analysis Feedback and Docs Automation ([c3910c3](https://github.com/LambdaSection/TokenWise/commit/c3910c3129e6887b1acbb37fdd6b4cb4adb79529))
* TokenWise v0.1.0 — LLM Cost Optimizer ([fb449d2](https://github.com/LambdaSection/TokenWise/commit/fb449d29b2fd2ca1b444e7c3687f308dd22521b8))


### Bug Fixes

* **ci:** repair release-please config JSON and version annotation ([50789e0](https://github.com/LambdaSection/TokenWise/commit/50789e06c31eaf279667f6abc774927618886882))
* **compliance:** untrack protected files (R76) [kuro-guard] ([9a524c2](https://github.com/LambdaSection/TokenWise/commit/9a524c28d0fdcd44ea573789bda986e37e6887cc))
* Replace Unicode arrow with ASCII for Windows console compatibility ([0869408](https://github.com/LambdaSection/TokenWise/commit/086940872f4260afee7bbf18b7741ebc5acccf6a))


### Documentation

* auto-sync README and docs ([5c874fa](https://github.com/LambdaSection/TokenWise/commit/5c874faae7db0bb792cf81375f565be436478d6f))
* auto-sync README and docs ([c7f0fc0](https://github.com/LambdaSection/TokenWise/commit/c7f0fc0fddd09defc03f634e3622ba3075b71086))
* auto-sync README and docs ([a2797e7](https://github.com/LambdaSection/TokenWise/commit/a2797e70fa2b953a76d70e66b6bffed7a5471ae4))

## [Unreleased]

### Added
- Documentation produit TokenWise v1 (`docs/PRODUCT_V1.md`), glossaire et
  preuve d'audit local zéro appel API (`scripts/audit_local.py`).
- Pricing DB datée du 2026-12-30 avec sources par modèle, modèles gratuits
  (Cloudflare, OpenRouter free, OpenCode, Ollama) et tests associés.

### Fixed
- `release-please-config.json` réparé (JSON valide, annotation de version
  dans `tokenwise/__init__.py`).

## [0.1.0] - 2026-05-17

### Added
- Initial release: estimation de coût, comparaison de modèles, suggestions
  d'optimisation, comptage de tokens, `UsageTracker`, CLI.
