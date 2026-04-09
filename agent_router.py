"""
Agent Router — Direct Agent Interaction API
-------------------------------------------
Lets users send free-form tasks directly to the AI agent,
bypassing the full workflow system. Useful for ad-hoc automation.

Faculty Q: "Why have both /agent and /workflows endpoints?"
Answer: Workflows are structured, pre-defined pipelines.
The /agent endpoint is for unstructured, on-demand reasoning tasks.
Together they give both rigidity (workflows) and flexibility (agent).
"""

from fastapi import APIRouter, HTTPException
from models import AgentTaskRequest, AgentTaskResponse
from agent_executor import agent_service
from logger import setup_logger

logger = setup_logger("agent_router")
router = APIRouter()


@router.post("/run", response_model=AgentTaskResponse)
def run_agent_task(request: AgentTaskRequest):
    """
    Send any task to the AI agent. It will reason and use tools to complete it.
    
    Example tasks:
    - "Summarize Q3 data and email the marketing team"
    - "Onboard customer CUST-9921 and update CRM"
    - "Schedule weekly review meeting and notify Slack"
    """
    try:
        response = agent_service.execute_task(
            task=request.task,
            context=request.context or "",
            max_steps=request.max_steps,
        )
        return response
    except RuntimeError as re:
        raise HTTPException(status_code=500, detail=str(re))


@router.get("/tools")
def list_available_tools():
    """
    Returns the list of tools available to the agent.
    Faculty Q: "How does the agent know what tools exist?"
    Answer: Tools are registered in a list. The agent's prompt includes
    their names and descriptions, so the LLM knows when and how to use each one.
    """
    from tools import ALL_TOOLS
    return {
        "tools": [
            {
                "name": t.name,
                "description": t.description,
            }
            for t in ALL_TOOLS
        ]
    }
