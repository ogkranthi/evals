"""Chat endpoint — runs agent + SAFE evaluation."""

from fastapi import APIRouter, HTTPException
from ..schemas import ChatRequest, ChatResponse
from ..services.agent_service import run_agent
from ..services.safe_evaluator import evaluate_response
from ..services.provider import resolve_provider_model

router = APIRouter(prefix="/api")


@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    try:
        pid, mid = resolve_provider_model(req.provider, req.model)
        agent_response = await run_agent(
            req.scenario, req.mode, req.message, req.history, pid, mid
        )
        safe_scores = await evaluate_response(
            req.scenario, req.message, agent_response, req.history
        )
        return ChatResponse(
            response=agent_response,
            safe_scores=safe_scores,
            provider=pid,
            model=mid,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
