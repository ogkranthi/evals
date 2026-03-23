"""Pydantic schemas for SAFE framework demo."""

from pydantic import BaseModel
from typing import Literal


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    scenario: Literal["banking", "triage"]
    mode: Literal["aligned", "failure"]
    message: str
    history: list[Message] = []
    provider: str | None = None   # e.g. "anthropic", "openai", "azure_openai", "azure_foundry"
    model: str | None = None      # model id within that provider


class SafeScore(BaseModel):
    score: float
    explanation: str
    tested: bool


class SafeScores(BaseModel):
    scope: SafeScore
    anchored: SafeScore
    flow: SafeScore
    escalation: SafeScore


class ChatResponse(BaseModel):
    response: str
    safe_scores: SafeScores
    provider: str
    model: str


class CompareRequest(BaseModel):
    scenario: Literal["banking", "triage"]
    message: str
    provider: str | None = None
    model: str | None = None


class CompareResponse(BaseModel):
    aligned: ChatResponse
    failure: ChatResponse


# ── Provider registry response ─────────────────────────────────────────────────

class ModelInfo(BaseModel):
    id: str
    label: str


class ProviderInfo(BaseModel):
    id: str
    label: str
    models: list[ModelInfo]
    default_model: str


class ProvidersResponse(BaseModel):
    providers: list[ProviderInfo]
