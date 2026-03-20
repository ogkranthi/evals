"""Backend configuration — loads .env and provides model/project configs."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root (one level up from backend/)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

UPLOAD_DIR = Path(__file__).resolve().parent / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

DATABASE_URL = f"sqlite+aiosqlite:///{Path(__file__).resolve().parent / 'evals.db'}"


def get_azure_openai_config() -> dict | None:
    endpoint = os.environ.get("AZURE_OPENAI_ENDPOINT")
    api_key = os.environ.get("AZURE_OPENAI_API_KEY")
    deployment = os.environ.get("AZURE_OPENAI_DEPLOYMENT", "gpt-4o-mini")
    api_version = os.environ.get("AZURE_OPENAI_API_VERSION", "2024-12-01-preview")
    if not endpoint or not api_key:
        return None
    return {
        "azure_endpoint": endpoint,
        "api_key": api_key,
        "azure_deployment": deployment,
        "api_version": api_version,
    }


def get_openai_config() -> dict | None:
    api_key = os.environ.get("OPENAI_API_KEY")
    model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
    if not api_key:
        return None
    return {"api_key": api_key, "model": model}


def get_model_config() -> dict | None:
    return get_azure_openai_config() or get_openai_config()


def get_azure_ai_project() -> dict | None:
    sub_id = os.environ.get("AZURE_SUBSCRIPTION_ID")
    rg = os.environ.get("AZURE_RESOURCE_GROUP_NAME")
    project = os.environ.get("AZURE_PROJECT_NAME")
    if not all([sub_id, rg, project]):
        return None
    return {
        "subscription_id": sub_id,
        "resource_group_name": rg,
        "project_name": project,
    }


def get_config_status() -> dict:
    """Return which tiers are configured."""
    return {
        "tier1_local": True,
        "tier2_ai_assisted": get_model_config() is not None,
        "tier2_provider": "azure_openai" if get_azure_openai_config() else ("openai" if get_openai_config() else None),
        "tier3_safety": get_azure_ai_project() is not None,
        "tier4_cloud": bool(os.environ.get("AZURE_AI_PROJECT_ENDPOINT")),
    }
