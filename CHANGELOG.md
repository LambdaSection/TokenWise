# Changelog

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
