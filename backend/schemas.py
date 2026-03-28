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


# ── Experiment results ────────────────────────────────────────────────────────

class DimensionMetrics(BaseModel):
    n: int
    precision: float
    recall: float
    f1: float
    kappa: float
    mean_score: float


class SourceStats(BaseModel):
    n: int
    mean_scores: dict[str, float]


class ModeComparison(BaseModel):
    u_statistic: float
    p_value: float
    effect_size_r: float
    aligned_mean: float
    failure_mean: float


class ExperimentSummary(BaseModel):
    mode: str
    n: int
    detection_metrics: dict[str, DimensionMetrics]
    source_comparison: dict[str, SourceStats]
    dimension_stats: dict[str, dict[str, float]]


class ExperimentResult(BaseModel):
    id: str
    source: str
    scenario: str
    primary_dimension: str
    mode: str
    provider: str | None
    model: str | None
    message: str
    agent_response: str
    safe_scores: dict[str, float]
    ground_truth: dict
    timestamp: float


class ExperimentResultsResponse(BaseModel):
    results: list[ExperimentResult]
    total: int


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
