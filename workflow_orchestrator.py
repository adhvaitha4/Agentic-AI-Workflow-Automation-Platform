"""
Workflow Orchestrator
---------------------
Manages the LIFECYCLE of a workflow:
  created → running → (step by step) → completed / failed

Faculty Q: "What is workflow orchestration?"
Answer: Orchestration means coordinating multiple tasks in the right order,
tracking their state, handling failures, and making sure everything runs correctly.
Think of it like a conductor leading an orchestra — each instrument (tool/step)
plays at the right time.

Faculty Q: "How is this different from just calling functions?"
Answer: Orchestration adds: state management, error recovery, step-level logging,
progress tracking, and the ability to retry or skip failed steps.
"""

import uuid
from datetime import datetime
from typing import Dict, Optional

from models import (
    WorkflowCreateRequest,
    WorkflowResponse,
    WorkflowStep,
)
from agent_executor import agent_service
from logger import setup_logger

logger = setup_logger("workflow_orchestrator")

# In-memory store (production would use PostgreSQL / Redis)
_workflows: Dict[str, WorkflowResponse] = {}


def _generate_steps_from_goal(goal: str) -> list[WorkflowStep]:
    """
    Parses the workflow goal and generates logical steps.
    In production: the LLM itself generates these steps via task decomposition.
    
    Faculty Q: "How does the agent decompose a task?"
    Answer: The LLM reads the goal, breaks it into atomic steps, assigns a tool
    to each step, then executes them in order — just like a human planning a project.
    """
    goal_lower = goal.lower()
    steps = []

    # Step 1 is always data collection
    steps.append(WorkflowStep(
        name="Data Collection & Analysis",
        description="Fetch and analyze relevant data for this workflow",
        tool="summarize_data",
    ))

    # Step 2 depends on what the goal requires
    if any(w in goal_lower for w in ["email", "send", "notify", "report"]):
        steps.append(WorkflowStep(
            name="Stakeholder Notification",
            description="Send email notification to relevant stakeholders",
            tool="send_email",
        ))
    elif any(w in goal_lower for w in ["customer", "crm", "onboard"]):
        steps.append(WorkflowStep(
            name="CRM Update",
            description="Update customer record in CRM system",
            tool="update_crm",
        ))
    elif any(w in goal_lower for w in ["schedule", "assign", "meeting", "task"]):
        steps.append(WorkflowStep(
            name="Task Scheduling",
            description="Schedule follow-up task and assign to team member",
            tool="schedule_task",
        ))

    # Step 3: Always generate documentation
    steps.append(WorkflowStep(
        name="Document Generation",
        description="Generate formal record of workflow execution",
        tool="generate_document",
    ))

    # Step 4: Always send internal alert
    steps.append(WorkflowStep(
        name="Team Notification",
        description="Post workflow completion alert to Slack",
        tool="send_slack_notification",
    ))

    return steps


class WorkflowOrchestrator:
    """Controls the full lifecycle of a workflow from creation to completion."""

    def create(self, request: WorkflowCreateRequest) -> WorkflowResponse:
        """
        Creates a new workflow with auto-generated steps.
        Status starts as 'pending' — it hasn't run yet.
        """
        workflow_id = "WF-" + str(uuid.uuid4())[:8].upper()
        steps = _generate_steps_from_goal(request.goal)

        workflow = WorkflowResponse(
            workflow_id=workflow_id,
            name=request.name,
            description=request.description,
            goal=request.goal,
            priority=request.priority,
            status="pending",
            steps=steps,
            created_at=datetime.utcnow(),
        )

        _workflows[workflow_id] = workflow
        logger.info("Workflow created", extra={"workflow_id": workflow_id, "steps": len(steps)})
        return workflow

    def get(self, workflow_id: str) -> Optional[WorkflowResponse]:
        return _workflows.get(workflow_id)

    def list_all(self) -> list[WorkflowResponse]:
        return list(_workflows.values())

    def execute(self, workflow_id: str) -> WorkflowResponse:
        """
        Runs each step of the workflow using the agent.
        
        This is the ORCHESTRATION loop:
          for each step → mark running → call agent → mark done/failed → next step
        
        Faculty Q: "What happens if a step fails?"
        Answer: We catch the exception, mark that step as 'failed', log the error,
        and mark the whole workflow as 'failed' — giving full traceability.
        """
        workflow = _workflows.get(workflow_id)
        if not workflow:
            raise ValueError(f"Workflow {workflow_id} not found")
        if workflow.status == "running":
            raise ValueError(f"Workflow {workflow_id} is already running")

        workflow.status = "running"
        logger.info("Workflow execution started", extra={"workflow_id": workflow_id})
        all_passed = True

        for step in workflow.steps:
            step.status = "running"
            step.started_at = datetime.utcnow()
            logger.info("Step started", extra={"workflow_id": workflow_id, "step": step.name, "tool": step.tool})

            try:
                # Delegate actual work to the AI agent
                agent_response = agent_service.execute_task(
                    task=f"Execute step: {step.name}. {step.description}",
                    context=f"Workflow goal: {workflow.goal}",
                    max_steps=3,
                )
                step.status = "completed"
                step.result = agent_response.final_answer
                logger.info("Step completed", extra={"workflow_id": workflow_id, "step": step.name})

            except Exception as exc:
                step.status = "failed"
                step.error = str(exc)
                all_passed = False
                logger.error("Step failed", extra={"workflow_id": workflow_id, "step": step.name, "error": str(exc)})

            finally:
                step.finished_at = datetime.utcnow()

        workflow.status = "completed" if all_passed else "failed"
        workflow.completed_at = datetime.utcnow()
        workflow.agent_summary = (
            f"Workflow completed in {len(workflow.steps)} steps. "
            f"All automated actions executed by AI agent."
            if all_passed
            else "Workflow completed with some failures. Check step-level errors."
        )

        logger.info("Workflow finished", extra={"workflow_id": workflow_id, "status": workflow.status})
        return workflow

    def delete(self, workflow_id: str) -> bool:
        if workflow_id in _workflows:
            del _workflows[workflow_id]
            logger.info("Workflow deleted", extra={"workflow_id": workflow_id})
            return True
        return False


# Singleton
orchestrator = WorkflowOrchestrator()
