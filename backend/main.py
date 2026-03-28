"""FastAPI application — SAFE Framework Demo."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routes.agent import router as agent_router
from .routes.compare import router as compare_router
from .routes.providers import router as providers_router
from .routes.experiments import router as experiments_router

app = FastAPI(
    title="SAFE Framework Demo",
    description="Interactive showcase of the SAFE framework for responsible agentic systems.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(agent_router)
app.include_router(compare_router)
app.include_router(providers_router)
app.include_router(experiments_router)


@app.get("/api/health")
async def health():
    return {"status": "ok"}
