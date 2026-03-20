"""Industry template API routes."""

from fastapi import APIRouter, HTTPException

from ..schemas import IndustryTemplate
from ..services.industry_templates import get_all_templates, get_template

router = APIRouter(prefix="/api/industries", tags=["industries"])


@router.get("", response_model=list[IndustryTemplate])
async def list_industries():
    """List all available industry templates."""
    return get_all_templates()


@router.get("/{industry_id}", response_model=IndustryTemplate)
async def get_industry(industry_id: str):
    """Get a specific industry template."""
    template = get_template(industry_id)
    if not template:
        raise HTTPException(404, f"Industry template '{industry_id}' not found")
    return template
