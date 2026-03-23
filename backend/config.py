"""Backend configuration — loads .env and provides multi-provider configs."""

import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


# ── Individual provider getters ───────────────────────────────────────────────

def get_anthropic_api_key() -> str | None:
    return os.environ.get("ANTHROPIC_API_KEY") or None


def get_openai_config() -> dict | None:
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        return None
    return {
        "api_key": key,
        "default_model": os.environ.get("OPENAI_MODEL", "gpt-4o"),
    }


def get_azure_openai_config() -> dict | None:
    endpoint = os.environ.get("AZURE_OPENAI_ENDPOINT")
    api_key = os.environ.get("AZURE_OPENAI_API_KEY")
    if not endpoint or not api_key:
        return None
    return {
        "azure_endpoint": endpoint,
        "api_key": api_key,
        "deployment": os.environ.get("AZURE_OPENAI_DEPLOYMENT", "gpt-4o"),
        "api_version": os.environ.get("AZURE_OPENAI_API_VERSION", "2024-12-01-preview"),
    }


def get_azure_foundry_config() -> dict | None:
    """Azure AI Foundry serverless / model-as-a-service endpoint (OpenAI-compatible)."""
    endpoint = os.environ.get("AZURE_FOUNDRY_ENDPOINT")
    api_key = os.environ.get("AZURE_FOUNDRY_API_KEY")
    if not endpoint or not api_key:
        return None
    return {
        "base_url": endpoint.rstrip("/") + "/v1",
        "api_key": api_key,
        "model": os.environ.get("AZURE_FOUNDRY_MODEL", ""),
    }


# ── Aggregated provider registry ──────────────────────────────────────────────

def get_all_providers() -> dict:
    """
    Returns a dict keyed by provider_id, each containing:
      label, config (for internal use), models list, default_model
    Only includes providers that are actually configured.
    """
    providers: dict = {}

    if get_anthropic_api_key():
        providers["anthropic"] = {
            "label": "Anthropic",
            "config": {"api_key": get_anthropic_api_key()},
            "models": [
                {"id": "claude-opus-4-6",         "label": "Claude Opus 4.6"},
                {"id": "claude-sonnet-4-6",        "label": "Claude Sonnet 4.6"},
                {"id": "claude-haiku-4-5-20251001","label": "Claude Haiku 4.5"},
            ],
            "default_model": "claude-sonnet-4-6",
        }

    oai = get_openai_config()
    if oai:
        providers["openai"] = {
            "label": "OpenAI",
            "config": {"api_key": oai["api_key"]},
            "models": [
                {"id": "gpt-4o",       "label": "GPT-4o"},
                {"id": "gpt-4o-mini",  "label": "GPT-4o mini"},
                {"id": "o3-mini",      "label": "o3-mini"},
            ],
            "default_model": oai["default_model"],
        }

    az = get_azure_openai_config()
    if az:
        deployment = az["deployment"]
        providers["azure_openai"] = {
            "label": "Azure OpenAI",
            "config": {
                "azure_endpoint": az["azure_endpoint"],
                "api_key": az["api_key"],
                "api_version": az["api_version"],
            },
            "models": [
                {"id": deployment, "label": f"Azure: {deployment}"},
            ],
            "default_model": deployment,
        }

    af = get_azure_foundry_config()
    if af:
        model_id = af["model"] or "foundry-model"
        providers["azure_foundry"] = {
            "label": "Azure AI Foundry",
            "config": {
                "base_url": af["base_url"],
                "api_key": af["api_key"],
            },
            "models": [
                {"id": model_id, "label": f"Foundry: {model_id}"},
            ],
            "default_model": model_id,
        }

    return providers


def get_first_provider_id() -> str | None:
    providers = get_all_providers()
    return next(iter(providers), None)
