"""
Data Models (Schemas)
---------------------
Pydantic models define the SHAPE of data that travels through our API.
Think of them as contracts: if data doesn't match the shape, FastAPI
rejects it before it even reaches our business logic.

Faculty Q: "Why use Pydantic?"
Answer: It gives automatic validation, type checking, and clear API documentation.
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Literal
from datetime import datetime
import uuid


# ── Workflow Models ────────────────────────────────────────────────────────────

class WorkflowStep(BaseModel):
    """A single step inside a workflow."""
    step_id:     str = Field(default_factory=lambda: str(uuid.uuid4())[:8])
    name:        str
    description: str
    tool:        str   # Which tool the agent should call for this step
    status:      Literal["pending", "running", "completed", "failed"] = "pending"
    result:      Optional[str] = None
    error:       Optional[str] = None
    started_at:  Optional[datetime] = None
    finished_at: Optional[datetime] = None


class WorkflowCreateRequest(BaseModel):
    """Payload to create a new workflow."""
    name:        str = Field(..., example="Customer Onboarding Automation")
    description: str = Field(..., example="Automate new customer onboarding emails and CRM updates")
    goal:        str = Field(..., example="Send welcome email, create CRM record, assign account manager")
    priority:    Literal["low", "medium", "high"] = "medium"


class WorkflowResponse(BaseModel):
    """Full workflow object returned by the API."""
    workflow_id:  str
    name:         str
    description:  str
    goal:         str
    priority:     str
    status:       Literal["pending", "running", "completed", "failed"]
    steps:        List[WorkflowStep] = []
    created_at:   datetime
    completed_at: Optional[datetime] = None
    agent_summary: Optional[str] = None


# ── Agent Models ───────────────────────────────────────────────────────────────

class AgentTaskRequest(BaseModel):
    """Ask the agent to reason about and execute a free-form task."""
    task:        str = Field(..., example="Summarize Q3 sales data and send report to managers")
    context:     Optional[str] = Field(None, example="Company uses Salesforce CRM")
    max_steps:   int = Field(default=5, ge=1, le=10)


class AgentThought(BaseModel):
    """One reasoning step the agent took (ReAct pattern: Thought → Action → Observation)."""
    step:        int
    thought:     str   # What the agent is thinking
    action:      str   # What tool/action it chose
    observation: str   # What happened after the action
    timestamp:   datetime = Field(default_factory=datetime.utcnow)


class AgentTaskResponse(BaseModel):
    """Full response after agent finishes a task."""
    task_id:     str
    task:        str
    status:      Literal["completed", "failed", "partial"]
    thoughts:    List[AgentThought]
    final_answer: str
    tools_used:  List[str]
    duration_ms: int


# ── Log Models ─────────────────────────────────────────────────────────────────

class LogEntry(BaseModel):
    timestamp: datetime
    level:     Literal["INFO", "WARNING", "ERROR", "DEBUG"]
    module:    str
    message:   str
    extra:     Optional[dict] = None
