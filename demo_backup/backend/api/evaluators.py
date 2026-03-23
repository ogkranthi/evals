"""Evaluator listing and custom evaluator CRUD routes."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..models import CustomEvaluator
from ..schemas import BuiltInEvaluator, CustomEvaluatorCreate, CustomEvaluatorOut
from ..services.evaluation_engine import get_built_in_evaluators

router = APIRouter(prefix="/api/evaluators", tags=["evaluators"])


@router.get("/built-in", response_model=list[BuiltInEvaluator])
async def list_built_in(db: AsyncSession = Depends(get_db)):
    """List all evaluators: built-in generic + DB-stored industry/custom.

    Generic evaluators (F1, BLEU, Coherence, etc.) come from code.
    Industry evaluators come from the database (seeded on first startup, user-editable).
    """
    result = list(get_built_in_evaluators())

    # Add DB-stored custom/industry evaluators
    db_result = await db.execute(select(CustomEvaluator).order_by(CustomEvaluator.industry, CustomEvaluator.name))
    for ce in db_result.scalars().all():
        industry_label = ce.industry.replace("_", " ").title() if ce.industry != "general" else "Custom"
        result.append({
            "name": ce.name,
            "display_name": ce.display_name,
            "category": f"Industry: {industry_label}" if ce.industry != "general" else "Custom",
            "tier": 2,
            "description": ce.description,
            "required_fields": ["query", "response"],
            "score_range": "1-5",
        })

    return result


@router.get("/custom", response_model=list[CustomEvaluatorOut])
async def list_custom(db: AsyncSession = Depends(get_db)):
    """List all custom/industry evaluators from the database (editable)."""
    result = await db.execute(
        select(CustomEvaluator).order_by(CustomEvaluator.industry, CustomEvaluator.name)
    )
    return result.scalars().all()


@router.post("/custom", response_model=CustomEvaluatorOut)
async def create_custom(
    body: CustomEvaluatorCreate, db: AsyncSession = Depends(get_db)
):
    """Create a custom prompt-based evaluator with a rubric."""
    if body.eval_type not in ("code", "prompt"):
        raise HTTPException(400, "eval_type must be 'code' or 'prompt'")

    if body.eval_type == "prompt" and not body.definition.get("system_prompt"):
        raise HTTPException(400, "Prompt-based evaluators require a 'system_prompt' in definition")

    evaluator = CustomEvaluator(
        name=body.name,
        display_name=body.display_name,
        description=body.description,
        industry=body.industry,
        eval_type=body.eval_type,
        definition=body.definition,
    )
    db.add(evaluator)
    await db.commit()
    await db.refresh(evaluator)
    return evaluator


@router.put("/custom/{evaluator_id}", response_model=CustomEvaluatorOut)
async def update_custom(
    evaluator_id: int, body: CustomEvaluatorCreate, db: AsyncSession = Depends(get_db)
):
    """Update a custom evaluator (edit rubric, description, etc.)."""
    result = await db.execute(
        select(CustomEvaluator).where(CustomEvaluator.id == evaluator_id)
    )
    evaluator = result.scalar_one_or_none()
    if not evaluator:
        raise HTTPException(404, "Custom evaluator not found")

    evaluator.name = body.name
    evaluator.display_name = body.display_name
    evaluator.description = body.description
    evaluator.industry = body.industry
    evaluator.eval_type = body.eval_type
    evaluator.definition = body.definition
    await db.commit()
    await db.refresh(evaluator)
    return evaluator


@router.delete("/custom/{evaluator_id}")
async def delete_custom(evaluator_id: int, db: AsyncSession = Depends(get_db)):
    """Delete a custom evaluator."""
    result = await db.execute(
        select(CustomEvaluator).where(CustomEvaluator.id == evaluator_id)
    )
    evaluator = result.scalar_one_or_none()
    if not evaluator:
        raise HTTPException(404, "Custom evaluator not found")

    await db.delete(evaluator)
    await db.commit()
    return {"message": "Evaluator deleted"}
