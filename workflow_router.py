"""
Workflow Router — RESTful API Endpoints
---------------------------------------
Exposes CRUD + execute operations for workflows.

Faculty Q: "What are RESTful APIs?"
Answer: REST is a standard way to design web APIs using HTTP methods:
  POST   → Create something new
  GET    → Read / retrieve data
  PUT    → Update existing data
  DELETE → Remove data
Each URL represents a resource (e.g., /api/workflows/WF-123)
"""

from fastapi import APIRouter, HTTPException, status
from models import WorkflowCreateRequest, WorkflowResponse
from workflow_orchestrator import orchestrator
from logger import setup_logger
from typing import List

logger = setup_logger("workflow_router")
router = APIRouter()


@router.post("/", response_model=WorkflowResponse, status_code=status.HTTP_201_CREATED)
def create_workflow(request: WorkflowCreateRequest):
    """
    Create a new workflow.
    The system auto-generates steps from the goal using AI reasoning.
    """
    try:
        workflow = orchestrator.create(request)
        logger.info("POST /workflows", extra={"workflow_id": workflow.workflow_id})
        return workflow
    except Exception as e:
        logger.error("Failed to create workflow", extra={"error": str(e)})
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/", response_model=List[WorkflowResponse])
def list_workflows():
    """Get all workflows (pending, running, completed, failed)."""
    return orchestrator.list_all()


@router.get("/{workflow_id}", response_model=WorkflowResponse)
def get_workflow(workflow_id: str):
    """Get a specific workflow by ID."""
    workflow = orchestrator.get(workflow_id)
    if not workflow:
        raise HTTPException(status_code=404, detail=f"Workflow {workflow_id} not found")
    return workflow


@router.post("/{workflow_id}/execute", response_model=WorkflowResponse)
def execute_workflow(workflow_id: str):
    """
    Trigger the AI agent to execute all steps in the workflow.
    This is where the magic happens — the LLM reasons and acts step-by-step.
    """
    try:
        result = orchestrator.execute(workflow_id)
        return result
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        logger.error("Execution error", extra={"workflow_id": workflow_id, "error": str(e)})
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{workflow_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_workflow(workflow_id: str):
    """Delete a workflow record."""
    deleted = orchestrator.delete(workflow_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Workflow {workflow_id} not found")
