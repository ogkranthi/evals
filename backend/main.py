"""FastAPI application entry point for the Evaluation Platform."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import init_db
from .config import get_config_status
from .api import datasets, evaluators, evaluations, industries


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="AI Evaluation Platform",
    description="Industry-configurable evaluation platform powered by Microsoft Foundry",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routes
app.include_router(datasets.router)
app.include_router(evaluators.router)
app.include_router(evaluations.router)
app.include_router(industries.router)


@app.get("/api/health")
async def health():
    return {"status": "ok"}


@app.get("/api/config")
async def config_status():
    """Return which evaluation tiers are available based on env configuration."""
    return get_config_status()
