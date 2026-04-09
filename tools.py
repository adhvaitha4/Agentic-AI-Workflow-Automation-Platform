"""
Agent Tools
-----------
Tools are CAPABILITIES given to the LLM agent. The agent doesn't do everything itself —
it decides WHICH tool to use based on the task. This is the "agentic" part.

LangChain's @tool decorator wraps each function so the LLM can discover and invoke them.

Faculty Q: "What is a tool in an agentic system?"
Answer: A tool is a function the AI can call — like a web search, email sender, or database
query. The agent chooses the right tool at each step based on reasoning.
"""

from langchain.tools import tool
from logger import setup_logger
from datetime import datetime
import random

logger = setup_logger("tools")


# ── Tool 1: Send Email ─────────────────────────────────────────────────────────

@tool
def send_email(recipient: str, subject: str, body: str) -> str:
    """
    Sends an email to the specified recipient.
    Use when the workflow requires notifying someone or sending a report.
    """
    logger.info(f"📧 Sending email to {recipient} | Subject: {subject}")
    # In production: integrate with SendGrid / AWS SES
    return f"✅ Email sent to {recipient} with subject '{subject}' at {datetime.utcnow().isoformat()}"


# ── Tool 2: CRM Update ─────────────────────────────────────────────────────────

@tool
def update_crm(customer_id: str, field: str, value: str) -> str:
    """
    Updates a customer record in the CRM system (e.g., Salesforce).
    Use when customer data needs to be recorded or modified.
    """
    logger.info(f"🗂️  CRM update | customer={customer_id} | {field}={value}")
    # In production: call Salesforce REST API
    return f"✅ CRM record {customer_id}: field '{field}' updated to '{value}'"


# ── Tool 3: Data Summarizer ────────────────────────────────────────────────────

@tool
def summarize_data(data_source: str, time_period: str) -> str:
    """
    Fetches and summarizes business data from the given source for the given period.
    Use when a report or analysis is needed before taking other actions.
    """
    logger.info(f"📊 Summarizing {data_source} data for {time_period}")
    # In production: query a database or data warehouse
    metrics = {
        "total_revenue":   f"${random.randint(100_000, 500_000):,}",
        "new_customers":   random.randint(50, 300),
        "churn_rate":      f"{random.uniform(1.5, 5.5):.1f}%",
        "support_tickets": random.randint(20, 150),
    }
    return f"📊 {data_source} summary for {time_period}: {metrics}"


# ── Tool 4: Task Scheduler ─────────────────────────────────────────────────────

@tool
def schedule_task(task_name: str, run_at: str, assignee: str) -> str:
    """
    Schedules a task or meeting for a future time and assigns it to a person.
    Use when workflow requires follow-up actions or human assignment.
    """
    logger.info(f"📅 Scheduling '{task_name}' at {run_at} for {assignee}")
    # In production: integrate with Google Calendar or internal scheduler
    return f"✅ Task '{task_name}' scheduled at {run_at} and assigned to {assignee}"


# ── Tool 5: Document Generator ─────────────────────────────────────────────────

@tool
def generate_document(doc_type: str, content_summary: str) -> str:
    """
    Generates a formal business document (report, invoice, contract summary).
    Use when the workflow output is a structured document.
    """
    logger.info(f"📄 Generating {doc_type} document")
    # In production: use a template engine or call a document API
    doc_id = f"DOC-{random.randint(1000, 9999)}"
    return f"✅ {doc_type} document generated (ID: {doc_id}) based on: {content_summary[:80]}..."


# ── Tool 6: Slack Notification ─────────────────────────────────────────────────

@tool
def send_slack_notification(channel: str, message: str) -> str:
    """
    Posts a notification message to a Slack channel.
    Use for real-time team alerts about workflow status.
    """
    logger.info(f"💬 Slack → #{channel}: {message[:60]}...")
    # In production: POST to Slack Incoming Webhook
    return f"✅ Slack message posted to #{channel}"


# ── All available tools ─────────────────────────────────────────────────────────

ALL_TOOLS = [
    send_email,
    update_crm,
    summarize_data,
    schedule_task,
    generate_document,
    send_slack_notification,
]

TOOL_NAMES = [t.name for t in ALL_TOOLS]
