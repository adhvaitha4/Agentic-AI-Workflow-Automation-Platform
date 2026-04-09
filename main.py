"""
Agentic AI Workflow Automation Platform
Main FastAPI Application Entry Point
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uvicorn

from routers import workflow_router, agent_router, logs_router
from logger import setup_logger

logger = setup_logger("main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    logger.info("🚀 Agentic AI Workflow Platform starting up...")
    yield
    logger.info("🛑 Platform shutting down...")


app = FastAPI(
    title="Agentic AI Workflow Automation Platform",
    description="Enterprise workflow automation using LLM-based multi-step reasoning",
    version="1.0.0",
    lifespan=lifespan,
)

# Allow frontend to communicate with backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register route groups
app.include_router(workflow_router.router, prefix="/api/workflows", tags=["Workflows"])
app.include_router(agent_router.router,    prefix="/api/agent",     tags=["Agent"])
app.include_router(logs_router.router,     prefix="/api/logs",      tags=["Logs"])


@app.get("/")
def root():
    return {
        "message": "Agentic AI Workflow Platform is running",
        "docs": "/docs",
        "version": "1.0.0"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "agentic-ai-platform"}


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
