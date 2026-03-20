"""SQLAlchemy models for the evaluation platform."""

import datetime
from sqlalchemy import JSON, Column, DateTime, Integer, String, Text
from .database import Base


class Dataset(Base):
    __tablename__ = "datasets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, default="")
    industry = Column(String(100), default="general")
    file_path = Column(String(500), nullable=False)
    file_name = Column(String(255), nullable=False)
    row_count = Column(Integer, default=0)
    fields = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class Evaluation(Base):
    __tablename__ = "evaluations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    dataset_id = Column(Integer, nullable=False)
    dataset_name = Column(String(255), default="")
    industry = Column(String(100), default="general")
    status = Column(String(50), default="pending")  # pending, running, completed, failed
    evaluators = Column(JSON, default=list)
    config = Column(JSON, default=dict)
    metrics = Column(JSON, default=dict)
    row_results = Column(JSON, default=list)
    error_message = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)


class CustomEvaluator(Base):
    __tablename__ = "custom_evaluators"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    display_name = Column(String(255), nullable=False)
    description = Column(Text, default="")
    industry = Column(String(100), default="general")
    eval_type = Column(String(50), nullable=False)  # code, prompt
    definition = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
