"""Providers endpoint — returns which providers and models are available."""

from fastapi import APIRouter
from ..config import get_all_providers
from ..schemas import ProvidersResponse, ProviderInfo, ModelInfo

router = APIRouter(prefix="/api")


@router.get("/providers", response_model=ProvidersResponse)
async def list_providers():
    raw = get_all_providers()
    providers = [
        ProviderInfo(
            id=pid,
            label=info["label"],
            models=[ModelInfo(**m) for m in info["models"]],
            default_model=info["default_model"],
        )
        for pid, info in raw.items()
    ]
    return ProvidersResponse(providers=providers)
