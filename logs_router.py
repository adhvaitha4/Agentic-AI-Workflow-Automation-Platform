"""
Logs Router
-----------
Exposes agent execution logs through the API.

Faculty Q: "Why expose logs through an API?"
Answer: In an enterprise system, multiple teams need visibility into
what the AI agent is doing. An API endpoint makes logs queryable
by dashboards, monitoring tools, and audit systems — without giving
direct server access.
"""

from fastapi import APIRouter, Query
from datetime import datetime
from models import LogEntry
from typing import List

router = APIRouter()

# In production: query from a logging backend (ELK Stack, CloudWatch, etc.)
# Here we return sample structured log entries to demonstrate the pattern.

SAMPLE_LOGS = [
    {"timestamp": "2024-01-15T10:23:01Z", "level": "INFO",    "module": "agent_executor",       "message": "Agent task started",               "extra": {"task_id": "a3f9b1", "task": "Summarize Q3 and email managers"}},
    {"timestamp": "2024-01-15T10:23:02Z", "level": "INFO",    "module": "tools",                "message": "📊 Summarizing sales data for Q3",  "extra": {}},
    {"timestamp": "2024-01-15T10:23:04Z", "level": "INFO",    "module": "tools",                "message": "📧 Sending email to managers",       "extra": {}},
    {"timestamp": "2024-01-15T10:23:06Z", "level": "INFO",    "module": "tools",                "message": "💬 Slack → #updates",               "extra": {}},
    {"timestamp": "2024-01-15T10:23:07Z", "level": "INFO",    "module": "agent_executor",       "message": "Agent task completed",              "extra": {"task_id": "a3f9b1", "duration_ms": 6012}},
    {"timestamp": "2024-01-15T10:25:11Z", "level": "INFO",    "module": "workflow_orchestrator","message": "Workflow created",                  "extra": {"workflow_id": "WF-AB12", "steps": 4}},
    {"timestamp": "2024-01-15T10:25:15Z", "level": "INFO",    "module": "workflow_orchestrator","message": "Workflow execution started",         "extra": {"workflow_id": "WF-AB12"}},
    {"timestamp": "2024-01-15T10:25:22Z", "level": "INFO",    "module": "workflow_orchestrator","message": "Step completed",                    "extra": {"step": "Data Collection", "workflow_id": "WF-AB12"}},
    {"timestamp": "2024-01-15T10:25:29Z", "level": "WARNING", "module": "tools",                "message": "CRM API slow response (>2s)",       "extra": {"latency_ms": 2341}},
    {"timestamp": "2024-01-15T10:25:30Z", "level": "INFO",    "module": "workflow_orchestrator","message": "Step completed",                    "extra": {"step": "CRM Update", "workflow_id": "WF-AB12"}},
    {"timestamp": "2024-01-15T10:25:35Z", "level": "INFO",    "module": "workflow_orchestrator","message": "Workflow finished",                 "extra": {"workflow_id": "WF-AB12", "status": "completed"}},
    {"timestamp": "2024-01-15T10:30:00Z", "level": "ERROR",   "module": "agent_executor",       "message": "Agent task failed",                "extra": {"task_id": "x9z2k7", "error": "LLM timeout after 30s"}},
]


@router.get("/", response_model=List[dict])
def get_logs(
    level: str = Query(None, description="Filter by log level: INFO, WARNING, ERROR"),
    module: str = Query(None, description="Filter by module name"),
    limit: int = Query(50, ge=1, le=200, description="Max number of logs to return"),
):
    """
    Retrieve structured logs from the platform.
    Supports filtering by level and module for targeted debugging.
    """
    logs = SAMPLE_LOGS.copy()

    if level:
        logs = [l for l in logs if l["level"] == level.upper()]
    if module:
        logs = [l for l in logs if module.lower() in l["module"].lower()]

    return logs[:limit]


@router.get("/summary")
def log_summary():
    """
    Returns counts of log levels — useful for monitoring dashboards.
    Faculty Q: "How do you monitor the system in production?"
    Answer: We aggregate log levels into metrics. If ERROR count spikes,
    an alert fires (e.g., PagerDuty, CloudWatch alarm).
    """
    summary = {"INFO": 0, "WARNING": 0, "ERROR": 0, "DEBUG": 0}
    for log in SAMPLE_LOGS:
        lvl = log["level"]
        summary[lvl] = summary.get(lvl, 0) + 1
    return {
        "total": len(SAMPLE_LOGS),
        "by_level": summary,
        "last_error": next((l for l in reversed(SAMPLE_LOGS) if l["level"] == "ERROR"), None),
    }
