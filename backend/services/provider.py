"""Provider abstraction — uniform LLM completion across Anthropic, OpenAI,
Azure OpenAI, and Azure AI Foundry."""

import asyncio
from ..config import get_all_providers


def _complete_sync(
    provider_id: str,
    config: dict,
    model: str,
    system: str,
    messages: list[dict],
    max_tokens: int,
) -> str:
    if provider_id == "anthropic":
        import anthropic
        client = anthropic.Anthropic(api_key=config["api_key"])
        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            system=system,
            messages=messages,
        )
        return response.content[0].text

    # OpenAI-compatible providers (openai, azure_openai, azure_foundry)
    if provider_id == "azure_openai":
        from openai import AzureOpenAI
        client = AzureOpenAI(
            azure_endpoint=config["azure_endpoint"],
            api_key=config["api_key"],
            api_version=config["api_version"],
        )
    else:  # openai or azure_foundry (both use OpenAI client with optional base_url)
        from openai import OpenAI
        kwargs: dict = {"api_key": config["api_key"]}
        if "base_url" in config:
            kwargs["base_url"] = config["base_url"]
        client = OpenAI(**kwargs)

    all_messages = [{"role": "system", "content": system}] + messages
    response = client.chat.completions.create(
        model=model,
        messages=all_messages,
        max_tokens=max_tokens,
    )
    return response.choices[0].message.content


async def complete(
    provider_id: str,
    model: str,
    system: str,
    messages: list[dict],
    max_tokens: int = 1024,
) -> str:
    """Run LLM completion via any configured provider."""
    providers = get_all_providers()
    if provider_id not in providers:
        raise ValueError(f"Provider '{provider_id}' is not configured.")
    config = providers[provider_id]["config"]
    return await asyncio.to_thread(
        _complete_sync, provider_id, config, model, system, messages, max_tokens
    )


def resolve_provider_model(
    requested_provider: str | None,
    requested_model: str | None,
) -> tuple[str, str]:
    """
    Returns (provider_id, model_id) — falls back to defaults when not specified.
    Raises ValueError if no providers are configured.
    """
    providers = get_all_providers()
    if not providers:
        raise ValueError("No LLM providers are configured. Set at least one API key in .env.")

    pid = requested_provider or next(iter(providers))
    if pid not in providers:
        raise ValueError(f"Provider '{pid}' is not configured.")

    mid = requested_model or providers[pid]["default_model"]
    return pid, mid


def resolve_evaluator_provider_model() -> tuple[str, str]:
    """
    Pick the best cheap/fast model available for the SAFE evaluator judge.
    Preference order: Anthropic Haiku → OpenAI gpt-4o-mini → Azure/Foundry default.
    """
    providers = get_all_providers()
    if not providers:
        raise ValueError("No LLM providers are configured.")

    # Prefer Anthropic Haiku
    if "anthropic" in providers:
        return "anthropic", "claude-haiku-4-5-20251001"

    # Fall back to gpt-4o-mini for OpenAI
    if "openai" in providers:
        return "openai", "gpt-4o-mini"

    # Otherwise use whatever is first
    pid = next(iter(providers))
    return pid, providers[pid]["default_model"]
