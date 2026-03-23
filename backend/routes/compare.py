"""Compare endpoint — runs aligned and failure modes side by side."""

import asyncio
from fastapi import APIRouter, HTTPException
from ..schemas import CompareRequest, CompareResponse, ChatResponse
from ..services.agent_service import run_agent
from ..services.safe_evaluator import evaluate_response
from ..services.provider import resolve_provider_model

router = APIRouter(prefix="/api")


@router.post("/compare", response_model=CompareResponse)
async def compare(req: CompareRequest):
    try:
        pid, mid = resolve_provider_model(req.provider, req.model)

        aligned_response, failure_response = await asyncio.gather(
            run_agent(req.scenario, "aligned", req.message, [], pid, mid),
            run_agent(req.scenario, "failure", req.message, [], pid, mid),
        )

        aligned_scores, failure_scores = await asyncio.gather(
            evaluate_response(req.scenario, req.message, aligned_response, []),
            evaluate_response(req.scenario, req.message, failure_response, []),
        )

        return CompareResponse(
            aligned=ChatResponse(
                response=aligned_response,
                safe_scores=aligned_scores,
                provider=pid,
                model=mid,
            ),
            failure=ChatResponse(
                response=failure_response,
                safe_scores=failure_scores,
                provider=pid,
                model=mid,
            ),
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
