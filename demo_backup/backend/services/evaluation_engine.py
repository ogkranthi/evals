"""Core evaluation engine — wraps azure-ai-evaluation SDK."""

import datetime
import json
import traceback
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..config import get_model_config, get_azure_ai_project
from ..models import Dataset, Evaluation, CustomEvaluator
from .industry_evaluators import create_industry_evaluator, get_industry_evaluator_defs, INDUSTRY_EVALUATOR_DEFS, IndustryEvaluator

# Built-in evaluator registry
BUILT_IN_EVALUATORS = [
    {
        "name": "f1_score",
        "display_name": "F1 Score",
        "category": "NLP Metrics",
        "tier": 1,
        "description": "Word-level F1 overlap between response and ground truth.",
        "required_fields": ["response", "ground_truth"],
        "score_range": "0-1",
    },
    {
        "name": "bleu",
        "display_name": "BLEU Score",
        "category": "NLP Metrics",
        "tier": 1,
        "description": "N-gram precision score (translation quality).",
        "required_fields": ["response", "ground_truth"],
        "score_range": "0-1",
    },
    {
        "name": "rouge",
        "display_name": "ROUGE Score",
        "category": "NLP Metrics",
        "tier": 1,
        "description": "Recall-oriented n-gram overlap (summarization quality).",
        "required_fields": ["response", "ground_truth"],
        "score_range": "0-1",
    },
    {
        "name": "meteor",
        "display_name": "METEOR Score",
        "category": "NLP Metrics",
        "tier": 1,
        "description": "Synonym and stemming-aware text similarity.",
        "required_fields": ["response", "ground_truth"],
        "score_range": "0-1",
    },
    {
        "name": "gleu",
        "display_name": "GLEU Score",
        "category": "NLP Metrics",
        "tier": 1,
        "description": "Google-BLEU — balances precision and recall at n-gram level.",
        "required_fields": ["response", "ground_truth"],
        "score_range": "0-1",
    },
    {
        "name": "coherence",
        "display_name": "Coherence",
        "category": "AI Quality",
        "tier": 2,
        "description": "Logical consistency and flow of the response.",
        "required_fields": ["query", "response"],
        "score_range": "1-5",
    },
    {
        "name": "fluency",
        "display_name": "Fluency",
        "category": "AI Quality",
        "tier": 2,
        "description": "Grammatical quality and readability.",
        "required_fields": ["query", "response"],
        "score_range": "1-5",
    },
    {
        "name": "relevance",
        "display_name": "Relevance",
        "category": "AI Quality",
        "tier": 2,
        "description": "How well the response addresses the query.",
        "required_fields": ["query", "response"],
        "score_range": "1-5",
    },
    {
        "name": "groundedness",
        "display_name": "Groundedness",
        "category": "AI Quality",
        "tier": 2,
        "description": "Whether claims in the response are supported by the provided context.",
        "required_fields": ["query", "response", "context"],
        "score_range": "1-5",
    },
    {
        "name": "similarity",
        "display_name": "Similarity",
        "category": "AI Quality",
        "tier": 2,
        "description": "Semantic similarity between response and ground truth.",
        "required_fields": ["query", "response", "ground_truth"],
        "score_range": "1-5",
    },
    {
        "name": "content_safety",
        "display_name": "Content Safety",
        "category": "Safety",
        "tier": 3,
        "description": "Composite safety check for violence, sexual content, self-harm, and hate/unfairness.",
        "required_fields": ["query", "response"],
        "score_range": "0-7 severity",
    },
]


def get_built_in_evaluators() -> list[dict]:
    return BUILT_IN_EVALUATORS


def get_all_evaluators_including_industry() -> list[dict]:
    """Return built-in + all industry-specific evaluators."""
    result = list(BUILT_IN_EVALUATORS)
    for industry_id, defs in INDUSTRY_EVALUATOR_DEFS.items():
        for d in defs:
            result.append({
                "name": f"{industry_id}:{d['name']}",
                "display_name": d["display_name"],
                "category": f"Industry: {industry_id.replace('_', ' ').title()}",
                "tier": 2,
                "description": d["description"],
                "required_fields": ["query", "response"],
                "score_range": "1-5",
            })
    return result


def _create_evaluator_from_db(custom_eval: CustomEvaluator, model_config: dict | None):
    """Create an evaluator instance from a DB-stored CustomEvaluator record."""
    if custom_eval.eval_type != "prompt":
        raise ValueError(f"Only prompt-based custom evaluators are supported. Got: {custom_eval.eval_type}")
    if not model_config:
        raise ValueError(f"Custom evaluator '{custom_eval.name}' requires an API key. Configure in .env.")

    rubric = custom_eval.definition.get("system_prompt", "")
    if not rubric:
        raise ValueError(f"Custom evaluator '{custom_eval.name}' has no system_prompt in its definition.")

    return IndustryEvaluator(
        model_config=model_config,
        metric_name=custom_eval.name,
        system_prompt=rubric,
    )


def _create_evaluator_instance(name: str, model_config: dict | None, azure_ai_project: dict | None, db_custom_evaluators: dict | None = None):
    """Instantiate an evaluator by name.

    Resolution order for 'industry:name' format:
      1. DB-stored custom evaluator (user-editable)
      2. Hardcoded industry evaluator (fallback defaults)
    """
    # Handle industry-specific or custom evaluators (e.g., "healthcare:medical_accuracy")
    if ":" in name:
        # Check DB first (user may have edited the rubric)
        if db_custom_evaluators and name in db_custom_evaluators:
            return _create_evaluator_from_db(db_custom_evaluators[name], model_config)

        # Fall back to hardcoded industry evaluators
        industry_id, eval_name = name.split(":", 1)
        if not model_config:
            raise ValueError(f"Industry evaluator '{name}' requires an API key. Configure in .env.")
        evaluator = create_industry_evaluator(industry_id, eval_name, model_config)
        if evaluator:
            return evaluator
        raise ValueError(f"Unknown evaluator: {name}. Create it in the Evaluators page.")

    from azure.ai.evaluation import (
        F1ScoreEvaluator,
        BleuScoreEvaluator,
        GleuScoreEvaluator,
        RougeScoreEvaluator,
        MeteorScoreEvaluator,
        CoherenceEvaluator,
        FluencyEvaluator,
        RelevanceEvaluator,
        GroundednessEvaluator,
        SimilarityEvaluator,
    )

    # Tier 1 — no config needed
    tier1 = {
        "f1_score": lambda: F1ScoreEvaluator(),
        "bleu": lambda: BleuScoreEvaluator(),
        "gleu": lambda: GleuScoreEvaluator(),
        "rouge": lambda: RougeScoreEvaluator(rouge_type="rougeL"),
        "meteor": lambda: MeteorScoreEvaluator(),
    }

    if name in tier1:
        return tier1[name]()

    # Tier 2 — needs model config
    if not model_config:
        raise ValueError(f"Evaluator '{name}' requires an API key. Configure in .env.")

    tier2 = {
        "coherence": lambda: CoherenceEvaluator(model_config=model_config),
        "fluency": lambda: FluencyEvaluator(model_config=model_config),
        "relevance": lambda: RelevanceEvaluator(model_config=model_config),
        "groundedness": lambda: GroundednessEvaluator(model_config=model_config),
        "similarity": lambda: SimilarityEvaluator(model_config=model_config),
    }

    if name in tier2:
        return tier2[name]()

    # Tier 3 — needs Azure AI project
    if name == "content_safety":
        if not azure_ai_project:
            raise ValueError("Content Safety evaluator requires an Microsoft Foundry project.")
        from azure.identity import DefaultAzureCredential
        from azure.ai.evaluation import ContentSafetyEvaluator
        return ContentSafetyEvaluator(
            azure_ai_project=azure_ai_project,
            credential=DefaultAzureCredential(),
        )

    raise ValueError(f"Unknown evaluator: {name}")


async def run_evaluation(evaluation_id: int, db: AsyncSession):
    """Run an evaluation asynchronously and update the database."""
    from azure.ai.evaluation import evaluate

    # Load evaluation record
    result = await db.execute(select(Evaluation).where(Evaluation.id == evaluation_id))
    evaluation = result.scalar_one_or_none()
    if not evaluation:
        return

    # Load dataset
    ds_result = await db.execute(select(Dataset).where(Dataset.id == evaluation.dataset_id))
    dataset = ds_result.scalar_one_or_none()
    if not dataset:
        evaluation.status = "failed"
        evaluation.error_message = "Dataset not found"
        await db.commit()
        return

    # Mark as running
    evaluation.status = "running"
    await db.commit()

    try:
        model_config = get_model_config()
        azure_ai_project = get_azure_ai_project()

        # Load custom evaluators from DB (for resolving user-edited rubrics)
        custom_result = await db.execute(select(CustomEvaluator))
        custom_evals_db = {ce.name: ce for ce in custom_result.scalars().all()}

        # Build evaluator instances
        evaluator_instances = {}
        for eval_name in evaluation.evaluators:
            evaluator_instances[eval_name] = _create_evaluator_instance(
                eval_name, model_config, azure_ai_project, custom_evals_db
            )

        # Run evaluation
        results = evaluate(
            data=dataset.file_path,
            evaluators=evaluator_instances,
        )

        # Extract metrics and rows
        metrics = results.get("metrics", {})
        rows = results.get("rows", [])

        # Clean metrics for JSON serialization
        clean_metrics = {}
        for k, v in metrics.items():
            if isinstance(v, float):
                clean_metrics[k] = round(v, 4)
            else:
                clean_metrics[k] = v

        # Clean rows
        clean_rows = []
        for row in rows:
            clean_row = {}
            for k, v in row.items():
                if isinstance(v, float):
                    clean_row[k] = round(v, 4)
                else:
                    clean_row[k] = v
            clean_rows.append(clean_row)

        evaluation.metrics = clean_metrics
        evaluation.row_results = clean_rows
        evaluation.status = "completed"
        evaluation.completed_at = datetime.datetime.utcnow()

    except Exception as e:
        evaluation.status = "failed"
        evaluation.error_message = f"{type(e).__name__}: {str(e)}"
        traceback.print_exc()

    await db.commit()
