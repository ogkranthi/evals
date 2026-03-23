"""Pydantic schemas for request/response validation."""

from datetime import datetime
from pydantic import BaseModel


# --- Datasets ---

class DatasetOut(BaseModel):
    id: int
    name: str
    description: str
    industry: str
    file_name: str
    row_count: int
    fields: list[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class DatasetPreview(DatasetOut):
    sample_rows: list[dict]


# --- Evaluators ---

class BuiltInEvaluator(BaseModel):
    name: str
    display_name: str
    category: str
    tier: int
    description: str
    required_fields: list[str]
    score_range: str


class CustomEvaluatorCreate(BaseModel):
    name: str
    display_name: str
    description: str = ""
    industry: str = "general"
    eval_type: str  # "code" or "prompt"
    definition: dict


class CustomEvaluatorOut(BaseModel):
    id: int
    name: str
    display_name: str
    description: str
    industry: str
    eval_type: str
    definition: dict
    created_at: datetime

    model_config = {"from_attributes": True}


# --- Evaluations ---

class EvaluationCreate(BaseModel):
    name: str
    dataset_id: int
    industry: str = "general"
    evaluators: list[str]
    config: dict = {}


class EvaluationOut(BaseModel):
    id: int
    name: str
    dataset_id: int
    dataset_name: str
    industry: str
    status: str
    evaluators: list[str]
    config: dict
    metrics: dict
    row_results: list[dict]
    error_message: str
    created_at: datetime
    completed_at: datetime | None

    model_config = {"from_attributes": True}


class EvaluationSummary(BaseModel):
    id: int
    name: str
    dataset_name: str
    industry: str
    status: str
    evaluators: list[str]
    metrics: dict
    created_at: datetime
    completed_at: datetime | None

    model_config = {"from_attributes": True}


# --- Industries ---

class IndustryTemplate(BaseModel):
    id: str
    name: str
    description: str
    icon: str
    recommended_evaluators: list[str]
    sample_fields: list[str]
    sample_criteria: list[str]


# --- Config ---

class ConfigStatus(BaseModel):
    tier1_local: bool
    tier2_ai_assisted: bool
    tier2_provider: str | None
    tier3_safety: bool
    tier4_cloud: bool
