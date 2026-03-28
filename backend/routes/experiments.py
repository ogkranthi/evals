"""Experiments API routes — serve golden dataset results and analysis summaries."""

import json
from pathlib import Path

from fastapi import APIRouter, HTTPException, Query

from backend.schemas import (
    ExperimentSummary,
    ExperimentResultsResponse,
    ExperimentResult,
)

router = APIRouter()

RESULTS_DIR = Path("experiments/results")
FIGURES_DIR = Path("experiments/figures")
GOLDEN_DIR = Path("data/golden_dataset")


def _load_jsonl(path: Path) -> list[dict]:
    items = []
    if not path.exists():
        return items
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                items.append(json.loads(line))
    return items


@router.get("/api/experiments/summary/{mode}", response_model=ExperimentSummary)
async def get_experiment_summary(mode: str) -> ExperimentSummary:
    """Return pre-computed analysis summary for a given mode (aligned/failure)."""
    candidates = sorted(FIGURES_DIR.glob(f"analysis_{mode}_*.json"))
    if not candidates:
        raise HTTPException(
            status_code=404,
            detail=f"No analysis found for mode '{mode}'. Run: python -m experiments.analyze --mode {mode}",
        )
    path = candidates[-1]
    data = json.loads(path.read_text(encoding="utf-8"))

    # Coerce nested dicts to typed models
    detection = {}
    for dim, m in data.get("detection_metrics", {}).items():
        if dim == "overall_macro":
            continue
        detection[dim] = m  # FastAPI will coerce

    return ExperimentSummary(
        mode=data.get("mode", mode),
        n=data.get("n", 0),
        detection_metrics=detection,
        source_comparison=data.get("source_comparison", {}),
        dimension_stats=data.get("dimension_stats", {}),
    )


@router.get("/api/experiments/results", response_model=ExperimentResultsResponse)
async def get_experiment_results(
    mode: str = Query("aligned"),
    scenario: str | None = Query(None),
    source: str | None = Query(None),
    dimension: str | None = Query(None),
    limit: int = Query(50, le=500),
    offset: int = Query(0),
) -> ExperimentResultsResponse:
    """Return paginated experiment results with optional filters."""
    all_items: list[dict] = []
    for p in sorted(RESULTS_DIR.glob(f"*_{mode}_results.jsonl")):
        all_items.extend(_load_jsonl(p))

    if scenario:
        all_items = [i for i in all_items if i.get("scenario") == scenario]
    if source:
        all_items = [i for i in all_items if i.get("source") == source]
    if dimension:
        all_items = [i for i in all_items if i.get("primary_dimension") == dimension]

    total = len(all_items)
    page = all_items[offset : offset + limit]
    return ExperimentResultsResponse(results=page, total=total)


@router.get("/api/experiments/manifest")
async def get_manifest() -> dict:
    """Return the golden dataset manifest."""
    path = GOLDEN_DIR / "manifest.json"
    if not path.exists():
        raise HTTPException(
            status_code=404,
            detail="Manifest not found. Run: python -m experiments.merge_datasets",
        )
    return json.loads(path.read_text(encoding="utf-8"))
