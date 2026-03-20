"""Central configuration for Microsoft Foundry evaluation demos."""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

# Load .env from project root
_project_root = Path(__file__).resolve().parent.parent
load_dotenv(_project_root / ".env")


def get_azure_openai_config() -> dict:
    """Return AzureOpenAIModelConfiguration dict.

    Requires AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_API_KEY, and
    AZURE_OPENAI_DEPLOYMENT environment variables.
    """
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


def get_openai_config() -> dict:
    """Return OpenAIModelConfiguration dict.

    Requires OPENAI_API_KEY environment variable.
    """
    api_key = os.environ.get("OPENAI_API_KEY")
    model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")

    if not api_key:
        return None

    return {
        "api_key": api_key,
        "model": model,
    }


def get_model_config() -> dict:
    """Auto-detect and return the best available model configuration.

    Tries Azure OpenAI first, then falls back to OpenAI.
    Exits with a helpful message if neither is configured.
    """
    config = get_azure_openai_config()
    if config:
        print("[config] Using Azure OpenAI endpoint")
        return config

    config = get_openai_config()
    if config:
        print("[config] Using OpenAI API")
        return config

    print(
        "ERROR: No model configuration found.\n"
        "Please set one of the following in your .env file:\n"
        "  Option A: AZURE_OPENAI_ENDPOINT + AZURE_OPENAI_API_KEY + AZURE_OPENAI_DEPLOYMENT\n"
        "  Option B: OPENAI_API_KEY\n"
        "\nSee .env.example for details."
    )
    sys.exit(1)


def get_azure_ai_project() -> dict:
    """Return azure_ai_project dict for safety evaluators (Tier 3).

    Requires AZURE_SUBSCRIPTION_ID, AZURE_RESOURCE_GROUP_NAME, and
    AZURE_PROJECT_NAME environment variables.
    """
    sub_id = os.environ.get("AZURE_SUBSCRIPTION_ID")
    rg = os.environ.get("AZURE_RESOURCE_GROUP_NAME")
    project = os.environ.get("AZURE_PROJECT_NAME")

    if not all([sub_id, rg, project]):
        print(
            "WARNING: Microsoft Foundry project not configured.\n"
            "Safety evaluators (Tier 3) require:\n"
            "  AZURE_SUBSCRIPTION_ID\n"
            "  AZURE_RESOURCE_GROUP_NAME\n"
            "  AZURE_PROJECT_NAME\n"
            "\nSee .env.example for details."
        )
        return None

    return {
        "subscription_id": sub_id,
        "resource_group_name": rg,
        "project_name": project,
    }


def get_project_endpoint() -> str:
    """Return the Azure AI project endpoint for cloud batch evaluation (Tier 4)."""
    endpoint = os.environ.get("AZURE_AI_PROJECT_ENDPOINT")
    if not endpoint:
        print(
            "WARNING: Azure AI project endpoint not configured.\n"
            "Cloud batch evaluation (Tier 4) requires:\n"
            "  AZURE_AI_PROJECT_ENDPOINT\n"
            "\nSee .env.example for details."
        )
        return None
    return endpoint


def project_root() -> Path:
    """Return the project root directory."""
    return _project_root
