# 🤖 Agentic AI Workflow Automation Platform

## What This Project Does (Simple Explanation)

Imagine you're a manager at a company. Every time you onboard a new customer, you have to:
1. Pull their data from the database
2. Send them a welcome email
3. Update the CRM (Customer Relationship Management) system
4. Notify your team on Slack
5. Generate a report

This is repetitive and time-consuming. **Our platform automates all of this using AI.**

Instead of writing separate scripts for each task, we use an **AI Agent** that:
- Reads the goal in plain English
- Figures out what steps are needed
- Picks the right tool for each step
- Executes everything automatically

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    Frontend Dashboard (React)                    │
└────────────────────────────┬────────────────────────────────────┘
                             │  HTTP REST API calls
┌────────────────────────────▼────────────────────────────────────┐
│               FastAPI Backend (main.py)                         │
│  ┌──────────────┐  ┌──────────────┐  ┌─────────────────────┐   │
│  │  /workflows  │  │   /agent     │  │       /logs         │   │
│  └──────┬───────┘  └──────┬───────┘  └─────────────────────┘   │
│         │                 │                                      │
│  ┌──────▼─────────────────▼──────────────────────────────────┐  │
│  │          Workflow Orchestrator + Agent Executor            │  │
│  │          (workflow_orchestrator.py + agent_executor.py)    │  │
│  └──────────────────────────┬──────────────────────────────── ┘  │
│                             │ LangChain ReAct Loop               │
│  ┌──────────────────────────▼──────────────────────────────── ┐  │
│  │                    Tools (tools.py)                         │  │
│  │  send_email │ update_crm │ summarize_data │ schedule_task  │  │
│  └─────────────────────────────────────────────────────────── ┘  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Key Concepts (For Faculty Questions)

### 1. What is an "Agentic System"?
An agent is an AI that doesn't just answer questions — it **takes actions**.
It observes its environment, decides what to do, executes an action, sees the result,
and decides the next action. This loop continues until the task is done.

### 2. What is the ReAct Pattern?
ReAct = Reasoning + Acting. At each step, the agent:
- **Thinks** (Thought): "I need to get sales data first"
- **Acts** (Action): Calls `summarize_data` tool
- **Observes** (Observation): Gets back "$342K revenue"
- Repeats until done

### 3. What is LangChain?
LangChain is a Python library that makes it easy to:
- Connect LLMs (like GPT-4) to external tools
- Implement reasoning patterns like ReAct
- Manage conversation history and context

### 4. What is FastAPI?
FastAPI is a Python web framework for building REST APIs. It's fast,
automatically generates API documentation, and validates all input/output data.

### 5. What are REST APIs?
A standard way to expose functionality over the internet using HTTP:
- `POST /api/workflows/` → Create a new workflow
- `GET /api/workflows/WF-123` → Get workflow details
- `POST /api/workflows/WF-123/execute` → Run the workflow
- `DELETE /api/workflows/WF-123` → Delete it

### 6. What is Structured Logging?
Every action in our system is logged as JSON with timestamp, module, level, and message.
This means when something fails, we know EXACTLY which step failed, when, and why.

### 7. What is Task Orchestration?
Orchestration = coordinating multiple tasks. Our orchestrator:
- Creates steps from the workflow goal
- Runs each step in order
- Tracks which step is running/done/failed
- Reports the final status

---

## File Structure

```
agentic_platform/
├── main.py                  # FastAPI app entry point
├── models.py                # Data schemas (Pydantic)
├── logger.py                # Structured JSON logging
├── tools.py                 # Agent tools (email, CRM, etc.)
├── agent_executor.py        # LangChain ReAct agent
├── workflow_orchestrator.py # Workflow lifecycle manager
├── requirements.txt         # Python dependencies
└── routers/
    ├── workflow_router.py   # /api/workflows endpoints
    ├── agent_router.py      # /api/agent endpoints
    └── logs_router.py       # /api/logs endpoints
```

---

## How to Run

```bash
# Install dependencies
pip install -r requirements.txt

# Set OpenAI API key (optional — demo mode works without it)
export OPENAI_API_KEY=your_key_here

# Run the server
python main.py

# Open API docs in browser
http://localhost:8000/docs
```

---

## Sample API Usage

### Create a Workflow
```bash
POST /api/workflows/
{
  "name": "Customer Onboarding",
  "description": "Automate new customer setup",
  "goal": "Send welcome email, update CRM, notify team",
  "priority": "high"
}
```

### Execute the Workflow
```bash
POST /api/workflows/WF-AB12CD/execute
```

### Run Ad-hoc Agent Task
```bash
POST /api/agent/run
{
  "task": "Summarize Q3 sales and email the marketing team",
  "max_steps": 5
}
```
