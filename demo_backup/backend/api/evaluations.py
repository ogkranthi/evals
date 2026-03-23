"""Evaluation run API routes."""

import asyncio
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db, async_session
from ..models import Dataset, Evaluation
from ..schemas import EvaluationCreate, EvaluationOut, EvaluationSummary
from ..services.evaluation_engine import run_evaluation

router = APIRouter(prefix="/api/evaluations", tags=["evaluations"])


async def _run_eval_background(evaluation_id: int):
    """Run evaluation in a background thread (since azure-ai-evaluation is sync)."""
    async with async_session() as db:
        await asyncio.to_thread(
            _run_eval_sync, evaluation_id, db
        )


def _run_eval_sync(evaluation_id: int, db: AsyncSession):
    """Synchronous wrapper to run evaluation in a thread."""
    import asyncio
    loop = asyncio.new_event_loop()
    loop.run_until_complete(run_evaluation(evaluation_id, db))
    loop.close()


@router.post("", response_model=EvaluationSummary)
async def create_evaluation(
    body: EvaluationCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """Start a new evaluation run."""
    # Verify dataset exists
    ds_result = await db.execute(select(Dataset).where(Dataset.id == body.dataset_id))
    dataset = ds_result.scalar_one_or_none()
    if not dataset:
        raise HTTPException(404, "Dataset not found")

    if not body.evaluators:
        raise HTTPException(400, "At least one evaluator is required")

    evaluation = Evaluation(
        name=body.name,
        dataset_id=body.dataset_id,
        dataset_name=dataset.name,
        industry=body.industry,
        evaluators=body.evaluators,
        config=body.config,
        status="pending",
    )
    db.add(evaluation)
    await db.commit()
    await db.refresh(evaluation)

    # Run evaluation in background
    background_tasks.add_task(_run_eval_background, evaluation.id)

    return evaluation


@router.get("", response_model=list[EvaluationSummary])
async def list_evaluations(db: AsyncSession = Depends(get_db)):
    """List all evaluation runs."""
    result = await db.execute(
        select(Evaluation).order_by(Evaluation.created_at.desc())
    )
    return result.scalars().all()


@router.get("/{evaluation_id}", response_model=EvaluationOut)
async def get_evaluation(evaluation_id: int, db: AsyncSession = Depends(get_db)):
    """Get evaluation details including results."""
    result = await db.execute(
        select(Evaluation).where(Evaluation.id == evaluation_id)
    )
    evaluation = result.scalar_one_or_none()
    if not evaluation:
        raise HTTPException(404, "Evaluation not found")
    return evaluation


@router.delete("/{evaluation_id}")
async def delete_evaluation(evaluation_id: int, db: AsyncSession = Depends(get_db)):
    """Delete an evaluation run."""
    result = await db.execute(
        select(Evaluation).where(Evaluation.id == evaluation_id)
    )
    evaluation = result.scalar_one_or_none()
    if not evaluation:
        raise HTTPException(404, "Evaluation not found")

    await db.delete(evaluation)
    await db.commit()
    return {"message": "Evaluation deleted"}
