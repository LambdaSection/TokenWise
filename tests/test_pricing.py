"""Tests for pricing database."""

import pytest

from tokenwise.pricing.models import (
    PRICING_LAST_UPDATED,
    ModelPricing,
    get_pricing,
    list_models,
    update_pricing,
)


class TestPricing:
    def test_get_pricing_known(self):
        p = get_pricing("gpt-4o")
        assert p.input_per_m == 2.5
        assert p.output_per_m == 10.0

    def test_get_pricing_unknown(self):
        with pytest.raises(ValueError):
            get_pricing("nonexistent-model-xyz")

    def test_provider_detection(self):
        assert get_pricing("gpt-4o").provider == "OpenAI"
        assert get_pricing("claude-sonnet-4-20250514").provider == "Anthropic"
        assert get_pricing("gemini-2.5-pro").provider == "Google"
        assert get_pricing("mistral-large-2").provider == "Mistral"
        assert get_pricing("llama-3.3-70b").provider == "Groq"
        assert get_pricing("deepseek-chat").provider == "DeepSeek"

    def test_list_models(self):
        models = list_models()
        assert len(models) > 10
        assert "gpt-4o" in models

    def test_list_models_by_provider(self):
        openai_models = list_models(provider="OpenAI")
        assert len(openai_models) > 0
        assert all(m.startswith(("gpt-", "o3", "o4")) for m in openai_models)

    def test_update_pricing(self):
        update_pricing("test-model", {"input": 1.0, "output": 2.0})
        p = get_pricing("test-model")
        assert p.input_per_m == 1.0
        assert p.output_per_m == 2.0

    def test_cost_calculation(self):
        p = ModelPricing(model="test", input_per_m=2.0, output_per_m=8.0)
        cost = p.cost(input_tokens=1_000_000, output_tokens=500_000)
        assert cost == 6.0

    def test_pricing_db_is_dated(self):
        assert PRICING_LAST_UPDATED == "2026-12-30"
        for model in (
            "deepseek-flash",
            "deepseek-v4-pro",
            "openai/gpt-oss-120b",
            "@cf/openai/gpt-oss-120b",
            "command-a-03-2025",
            "ollama-local",
        ):
            p = get_pricing(model)
            assert p.as_of == "2026-12-30"
            assert p.source

    def test_deepseek_v41_flash_pricing(self):
        p = get_pricing("deepseek-flash")
        assert p.provider == "DeepSeek"
        assert p.input_per_m == 0.30
        assert p.output_per_m == 1.20
        assert p.cache_read_per_m == 0.006
        assert "api-docs.deepseek.com" in p.source
        # Alias shares the same rates.
        alias = get_pricing("deepseek-v4.1-flash")
        assert alias.input_per_m == p.input_per_m
        assert alias.output_per_m == p.output_per_m

    def test_groq_gpt_oss_120b_pricing(self):
        p = get_pricing("openai/gpt-oss-120b")
        assert p.provider == "Groq"
        assert p.input_per_m == 0.33
        assert p.output_per_m == 0.71
        assert p.cache_read_per_m == 0.17

    def test_cloudflare_gpt_oss_120b_pricing(self):
        p = get_pricing("@cf/openai/gpt-oss-120b")
        assert p.provider == "Cloudflare"
        assert p.input_per_m == 0.35
        assert p.output_per_m == 0.75

    def test_free_and_local_models_cost_zero(self):
        for model in (
            "nvidia/nemotron-3-ultra-550b:free",
            "openrouter/nemotron-3-ultra:free",
            "deepseek-v4.1-flash-free",
            "ollama-local",
            "qwen3:8b",
        ):
            p = get_pricing(model)
            assert p.cost(input_tokens=1_000_000, output_tokens=1_000_000) == 0.0

    def test_new_providers_filtering(self):
        assert "openai/gpt-oss-120b" in list_models(provider="Groq")
        assert "@cf/openai/gpt-oss-120b" in list_models(provider="Cloudflare")
        assert "command-a-03-2025" in list_models(provider="Cohere")
        assert "ollama-local" in list_models(provider="Ollama")
