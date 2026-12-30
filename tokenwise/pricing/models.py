"""LLM pricing database.

Prices are per 1M tokens (USD). Active cloud models were verified against
official provider pricing pages on 2026-12-30; legacy entries keep their
May 2026 list prices so historical logs can still be costed.

Pricing is a local, dated estimate — not a live billing feed.
"""

from __future__ import annotations

from dataclasses import dataclass

PRICING_LAST_UPDATED = "2026-12-30"

PRICING_DB: dict[str, dict[str, float]] = {
    # --- OpenAI (legacy list prices, 2026-05) ---
    "gpt-4.1": {"input": 2.0, "output": 8.0, "cache_read": 0.5, "cache_write": 2.5},
    "gpt-4.1-mini": {"input": 0.4, "output": 1.6, "cache_read": 0.1, "cache_write": 0.5},
    "gpt-4.1-nano": {"input": 0.1, "output": 0.4, "cache_read": 0.025, "cache_write": 0.1},
    "gpt-4o": {"input": 2.5, "output": 10.0, "cache_read": 1.25, "cache_write": 2.5},
    "gpt-4o-mini": {"input": 0.15, "output": 0.6, "cache_read": 0.075, "cache_write": 0.15},
    "o3": {"input": 10.0, "output": 40.0, "cache_read": 2.5, "cache_write": 10.0},
    "o3-mini": {"input": 1.1, "output": 4.4, "cache_read": 0.55, "cache_write": 1.1},
    "o4-mini": {"input": 1.1, "output": 4.4, "cache_read": 0.55, "cache_write": 1.1},
    # --- Anthropic (legacy list prices, 2026-05) ---
    "claude-sonnet-4-20250514": {
        "input": 3.0,
        "output": 15.0,
        "cache_read": 0.3,
        "cache_write": 3.75,
    },
    "claude-opus-4-20250514": {
        "input": 15.0,
        "output": 75.0,
        "cache_read": 1.5,
        "cache_write": 18.75,
    },
    "claude-3-5-sonnet-20241022": {
        "input": 3.0,
        "output": 15.0,
        "cache_read": 0.3,
        "cache_write": 3.75,
    },
    "claude-3-5-haiku-20241022": {
        "input": 0.8,
        "output": 4.0,
        "cache_read": 0.08,
        "cache_write": 1.0,
    },
    # --- Google (legacy list prices, 2026-05) ---
    "gemini-2.5-pro": {"input": 1.25, "output": 10.0, "cache_read": 0.31, "cache_write": 2.5},
    "gemini-2.5-flash": {"input": 0.15, "output": 0.6, "cache_read": 0.0375, "cache_write": 0.15},
    "gemini-2.0-flash": {"input": 0.1, "output": 0.4, "cache_read": 0.025, "cache_write": 0.1},
    # --- Mistral (legacy list prices, 2026-05) ---
    "mistral-large-2": {"input": 2.0, "output": 6.0, "cache_read": 0.5, "cache_write": 2.0},
    "mistral-small-3": {"input": 0.1, "output": 0.3, "cache_read": 0.025, "cache_write": 0.1},
    "codestral": {"input": 0.3, "output": 0.9, "cache_read": 0.075, "cache_write": 0.3},
    # --- Groq (legacy list prices, 2026-05 + Dec 2026 active model) ---
    "llama-3.3-70b": {"input": 0.59, "output": 0.79, "cache_read": 0.0, "cache_write": 0.0},
    "mixtral-8x7b": {"input": 0.24, "output": 0.24, "cache_read": 0.0, "cache_write": 0.0},
    "openai/gpt-oss-120b": {
        "input": 0.33,
        "output": 0.71,
        "cache_read": 0.17,
        "cache_write": 0.33,
    },
    "gpt-oss-120b": {"input": 0.33, "output": 0.71, "cache_read": 0.17, "cache_write": 0.33},
    # --- DeepSeek (official pricing page, accessed 2026-12-30) ---
    # Peak rates. Off-peak rates are half (see docs/PRICING.md).
    "deepseek-flash": {"input": 0.30, "output": 1.20, "cache_read": 0.006, "cache_write": 0.30},
    "deepseek-v4.1-flash": {
        "input": 0.30,
        "output": 1.20,
        "cache_read": 0.006,
        "cache_write": 0.30,
    },
    "deepseek-v4-flash": {"input": 0.30, "output": 1.20, "cache_read": 0.006, "cache_write": 0.30},
    "deepseek-v4-pro": {"input": 1.32, "output": 3.96, "cache_read": 0.044, "cache_write": 1.32},
    # Legacy DeepSeek names (API retired 2026-07-24) kept for historical logs.
    "deepseek-chat": {"input": 0.27, "output": 1.1, "cache_read": 0.07, "cache_write": 0.27},
    "deepseek-reasoner": {"input": 0.55, "output": 2.19, "cache_read": 0.14, "cache_write": 0.55},
    # --- Cloudflare Workers AI (official pricing page, 2026-12-30) ---
    "@cf/openai/gpt-oss-120b": {
        "input": 0.35,
        "output": 0.75,
        "cache_read": 0.0,
        "cache_write": 0.35,
    },
    # --- Cohere (legacy model list price, 2026-12) ---
    "command-a-03-2025": {
        "input": 2.50,
        "output": 10.0,
        "cache_read": 0.0,
        "cache_write": 2.50,
    },
    # --- Free tiers / local models ($0 per token) ---
    "nvidia/nemotron-3-ultra-550b:free": {
        "input": 0.0,
        "output": 0.0,
        "cache_read": 0.0,
        "cache_write": 0.0,
    },
    "nvidia/nemotron-3-ultra-550b-a55b:free": {
        "input": 0.0,
        "output": 0.0,
        "cache_read": 0.0,
        "cache_write": 0.0,
    },
    "openrouter/nemotron-3-ultra:free": {
        "input": 0.0,
        "output": 0.0,
        "cache_read": 0.0,
        "cache_write": 0.0,
    },
    "deepseek-v4.1-flash-free": {
        "input": 0.0,
        "output": 0.0,
        "cache_read": 0.0,
        "cache_write": 0.0,
    },
    "ollama-local": {"input": 0.0, "output": 0.0, "cache_read": 0.0, "cache_write": 0.0},
    "qwen3:8b": {"input": 0.0, "output": 0.0, "cache_read": 0.0, "cache_write": 0.0},
}

_DEEPSEEK_PRICING_URL = "https://api-docs.deepseek.com/quick_start/pricing/"
_GROQ_MODEL_URL = "https://console.groq.com/docs/model/openai/gpt-oss-120b"
_CLOUDFLARE_PRICING_URL = "https://developers.cloudflare.com/workers-ai/platform/pricing/"

# Provider-level fallback sources for legacy entries (dates are "as of" dates).
_PROVIDER_SOURCES: dict[str, tuple[str, str]] = {
    "OpenAI": ("https://openai.com/api/pricing/", "2026-05"),
    "Anthropic": ("https://www.anthropic.com/pricing", "2026-05"),
    "Google": ("https://ai.google.dev/gemini-api/docs/pricing", "2026-05"),
    "Mistral": ("https://mistral.ai/pricing", "2026-05"),
    "Groq": ("https://groq.com/pricing", "2026-05"),
    "DeepSeek": (_DEEPSEEK_PRICING_URL, "2026-05"),
    "Cloudflare": (_CLOUDFLARE_PRICING_URL, "2026-12-30"),
    "Cohere": ("https://cohere.com/pricing", "2026-12-20"),
    "OpenRouter": ("https://openrouter.ai/models", "2026-12-30"),
    "OpenCode": ("https://opencode.ai/", "2026-12-30"),
    "Ollama": ("local — no API cost", "2026-12-30"),
}

# Per-model metadata overrides: provider, source URL, date, and optional note.
PRICING_META: dict[str, dict[str, str]] = {
    "openai/gpt-oss-120b": {
        "provider": "Groq",
        "source": _GROQ_MODEL_URL,
        "as_of": "2026-12-30",
        "note": "Groq rate effective 2026-12-01",
    },
    "gpt-oss-120b": {
        "provider": "Groq",
        "source": _GROQ_MODEL_URL,
        "as_of": "2026-12-30",
        "note": "alias of openai/gpt-oss-120b",
    },
    "deepseek-flash": {
        "provider": "DeepSeek",
        "source": _DEEPSEEK_PRICING_URL,
        "as_of": "2026-12-30",
        "note": "DeepSeek-V4.1-Flash-1214, peak rate (off-peak is half)",
    },
    "deepseek-v4.1-flash": {
        "provider": "DeepSeek",
        "source": _DEEPSEEK_PRICING_URL,
        "as_of": "2026-12-30",
        "note": "alias of deepseek-flash, peak rate",
    },
    "deepseek-v4-flash": {
        "provider": "DeepSeek",
        "source": _DEEPSEEK_PRICING_URL,
        "as_of": "2026-12-30",
        "note": "legacy name still served by DeepSeek-V4.1-Flash, peak rate",
    },
    "deepseek-v4-pro": {
        "provider": "DeepSeek",
        "source": _DEEPSEEK_PRICING_URL,
        "as_of": "2026-12-30",
        "note": "DeepSeek-V4-Pro-0813, peak rate (off-peak is half)",
    },
    "deepseek-chat": {
        "provider": "DeepSeek",
        "source": "https://api-docs.deepseek.com/updates/",
        "as_of": "2026-05",
        "note": "legacy name retired 2026-07-24; kept for historical logs",
    },
    "deepseek-reasoner": {
        "provider": "DeepSeek",
        "source": "https://api-docs.deepseek.com/updates/",
        "as_of": "2026-05",
        "note": "legacy name retired 2026-07-24; kept for historical logs",
    },
    "@cf/openai/gpt-oss-120b": {
        "provider": "Cloudflare",
        "source": _CLOUDFLARE_PRICING_URL,
        "as_of": "2026-12-30",
    },
    "command-a-03-2025": {
        "provider": "Cohere",
        "source": "https://cohere.com/pricing",
        "as_of": "2026-12-30",
    },
    "nvidia/nemotron-3-ultra-550b:free": {
        "provider": "OpenRouter",
        "source": "https://openrouter.ai/models",
        "as_of": "2026-12-30",
        "note": "free tier",
    },
    "nvidia/nemotron-3-ultra-550b-a55b:free": {
        "provider": "OpenRouter",
        "source": "https://openrouter.ai/models",
        "as_of": "2026-12-30",
        "note": "free tier",
    },
    "openrouter/nemotron-3-ultra:free": {
        "provider": "OpenRouter",
        "source": "https://openrouter.ai/models",
        "as_of": "2026-12-30",
        "note": "free tier",
    },
    "deepseek-v4.1-flash-free": {
        "provider": "OpenCode",
        "source": "https://opencode.ai/",
        "as_of": "2026-12-30",
        "note": "free tier",
    },
    "ollama-local": {
        "provider": "Ollama",
        "source": "local — no API cost",
        "as_of": "2026-12-30",
    },
    "qwen3:8b": {
        "provider": "Ollama",
        "source": "local — no API cost",
        "as_of": "2026-12-30",
    },
}


def _detect_provider(model: str) -> str:
    """Infer a provider from a model name (fallback when metadata is absent)."""
    if model.startswith("@cf/"):
        return "Cloudflare"
    if model.startswith("openai/"):
        return "Groq"
    if model.startswith("command-"):
        return "Cohere"
    if model.startswith(("ollama", "qwen")):
        return "Ollama"
    if model.startswith(("nvidia/", "openrouter/")):
        return "OpenRouter"
    if model.startswith("gpt-"):
        return "OpenAI"
    if model.startswith(("o3", "o4")):
        return "OpenAI"
    if model.startswith("claude"):
        return "Anthropic"
    if model.startswith("gemini"):
        return "Google"
    if model.startswith(("mistral", "codestral")):
        return "Mistral"
    if model.startswith(("llama", "mixtral")):
        return "Groq"
    if model.startswith("deepseek"):
        return "DeepSeek"
    return "Unknown"


@dataclass
class ModelPricing:
    """Pricing info for a single model."""

    model: str
    input_per_m: float
    output_per_m: float
    cache_read_per_m: float = 0.0
    cache_write_per_m: float = 0.0
    provider_override: str = ""
    source: str = ""
    as_of: str = ""
    note: str = ""

    @property
    def provider(self) -> str:
        if self.provider_override:
            return self.provider_override
        return _detect_provider(self.model)

    def cost(self, input_tokens: int, output_tokens: int) -> float:
        """Estimate cost for given token counts."""
        return (input_tokens / 1_000_000) * self.input_per_m + (
            output_tokens / 1_000_000
        ) * self.output_per_m


def _build_pricing(
    model: str, entry: dict[str, float], meta_model: str | None = None
) -> ModelPricing:
    """Build a ModelPricing object from a PRICING_DB entry plus metadata."""
    key = meta_model or model
    meta = PRICING_META.get(key, {})
    provider = meta.get("provider", "")
    source = meta.get("source", "")
    as_of = meta.get("as_of", "")
    if not source or not as_of:
        detected = provider or _detect_provider(model)
        default_source, default_as_of = _PROVIDER_SOURCES.get(detected, ("", "2026-05"))
        source = source or default_source
        as_of = as_of or default_as_of
    return ModelPricing(
        model=model,
        input_per_m=entry["input"],
        output_per_m=entry["output"],
        cache_read_per_m=entry.get("cache_read", 0.0),
        cache_write_per_m=entry.get("cache_write", 0.0),
        provider_override=provider,
        source=source,
        as_of=as_of,
        note=meta.get("note", ""),
    )


def get_pricing(model: str) -> ModelPricing:
    """Get pricing for a model. Falls back to closest match if exact name not found."""
    if model in PRICING_DB:
        return _build_pricing(model, PRICING_DB[model])

    # Fuzzy fallback: try substring match
    for known_model in PRICING_DB:
        if known_model in model or model in known_model:
            return _build_pricing(model, PRICING_DB[known_model], meta_model=known_model)

    raise ValueError(f"Unknown model: {model}. Use list_models() to see available models.")


def list_models(provider: str | None = None) -> list[str]:
    """List available models, optionally filtered by provider."""
    if provider is None:
        return sorted(PRICING_DB.keys())
    return sorted(
        m
        for m in PRICING_DB
        if _build_pricing(m, PRICING_DB[m]).provider.lower() == provider.lower()
    )


def update_pricing(model: str, pricing: dict[str, float]) -> None:
    """Update or add pricing for a model."""
    PRICING_DB[model] = pricing
