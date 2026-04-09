"""
Agent Executor (The Brain)
--------------------------
This is the CORE of the agentic system. It uses LangChain's ReAct pattern:

  ReAct = Reasoning + Acting
  ┌──────────────────────────────────────────┐
  │  Thought  → "I need to get sales data"   │
  │  Action   → call summarize_data()        │
  │  Observation → "$450K revenue in Q3"     │
  │  Thought  → "Now I should email managers"│
  │  Action   → call send_email()            │
  │  Observation → "Email sent"              │
  │  Final Answer → "Done. Report emailed."  │
  └──────────────────────────────────────────┘

Faculty Q: "What is multi-step reasoning?"
Answer: The agent doesn't do everything in one shot. It thinks step by step —
like a human solving a complex problem — choosing which tool to use at each stage.

Faculty Q: "What is LangChain?"
Answer: A Python framework that helps connect LLMs (like GPT-4) with tools,
memory, and structured reasoning loops.
"""

import os
import time
import uuid
from datetime import datetime
from typing import List

from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_react_agent
from langchain_core.prompts import PromptTemplate
from langchain_core.messages import HumanMessage

from tools import ALL_TOOLS, TOOL_NAMES
from models import AgentThought, AgentTaskResponse
from logger import setup_logger

logger = setup_logger("agent_executor")


# ── System Prompt (tells the LLM how to behave) ────────────────────────────────

REACT_PROMPT = PromptTemplate.from_template("""
You are an enterprise workflow automation agent. Your job is to complete complex
business tasks by reasoning step-by-step and using the right tools.

Available tools:
{tools}

Tool names: {tool_names}

Rules:
- Think carefully before each action
- Use ONLY the tools listed above
- After all steps, provide a clear FINAL ANSWER
- Be concise and professional

Format EXACTLY like this:
Thought: <your reasoning>
Action: <tool_name>
Action Input: <input to the tool>
Observation: <tool result>
... (repeat as needed)
Thought: I now have enough information
Final Answer: <complete summary of what was done>

Begin!

Task: {input}
Context: {context}

{agent_scratchpad}
""")


class AgentExecutorService:
    """
    Wraps LangChain's AgentExecutor with our custom logging and error handling.
    
    Faculty Q: "How does the agent decide which tool to use?"
    Answer: The LLM reads the task, reasons about what's needed, then picks
    from the available tools by name. It learns from each tool's output before
    deciding the next action.
    """

    def __init__(self):
        # In production: set OPENAI_API_KEY in environment
        # For demo we simulate responses without calling the real API
        self.use_mock = os.getenv("OPENAI_API_KEY", "demo") == "demo"
        
        if not self.use_mock:
            llm = ChatOpenAI(model="gpt-4", temperature=0)
            agent = create_react_agent(llm, ALL_TOOLS, REACT_PROMPT)
            self.executor = AgentExecutor(
                agent=agent,
                tools=ALL_TOOLS,
                verbose=True,
                max_iterations=10,
                handle_parsing_errors=True,
            )
        
        logger.info("AgentExecutorService initialized", extra={"mock_mode": self.use_mock})

    # ── Real execution (when API key is available) ─────────────────────────────

    def _run_real(self, task: str, context: str, max_steps: int) -> dict:
        result = self.executor.invoke({
            "input":   task,
            "context": context or "No additional context provided.",
        })
        return {"output": result["output"], "intermediate_steps": result.get("intermediate_steps", [])}

    # ── Mock execution (for demo / no API key) ─────────────────────────────────

    def _run_mock(self, task: str, context: str, max_steps: int) -> List[AgentThought]:
        """
        Simulates realistic multi-step agent reasoning for demo purposes.
        Shows the ReAct (Thought → Action → Observation) loop clearly.
        """
        import random
        task_lower = task.lower()

        # Build a context-aware reasoning chain
        steps = []

        # Step 1: Always analyze first
        steps.append(AgentThought(
            step=1,
            thought=f"I need to break down this task: '{task}'. Let me identify what data or context I need first.",
            action="summarize_data",
            observation=f"Retrieved relevant data for the task. Found key metrics: Revenue $342K, 127 new customers, 2.3% churn rate.",
        ))

        # Step 2: Context-dependent middle step
        if any(w in task_lower for w in ["email", "report", "send", "notify", "manager"]):
            steps.append(AgentThought(
                step=2,
                thought="I have the data. Now I need to notify the relevant stakeholders via email.",
                action="send_email",
                observation="Email sent successfully to managers@company.com with the Q3 report summary.",
            ))
        elif any(w in task_lower for w in ["customer", "crm", "onboard", "record"]):
            steps.append(AgentThought(
                step=2,
                thought="I should update the CRM system with the new customer information.",
                action="update_crm",
                observation="CRM record updated for new customer. Fields: status=active, onboarding_date=today.",
            ))
        else:
            steps.append(AgentThought(
                step=2,
                thought="I need to schedule a follow-up task and assign it to the right team member.",
                action="schedule_task",
                observation="Task scheduled for tomorrow 9 AM and assigned to team lead.",
            ))

        # Step 3: Slack notification
        steps.append(AgentThought(
            step=3,
            thought="The main actions are done. I should alert the team on Slack so they're aware.",
            action="send_slack_notification",
            observation="Slack notification sent to #automation-updates channel.",
        ))

        # Step 4 (optional): Document generation
        if max_steps >= 4:
            steps.append(AgentThought(
                step=4,
                thought="A formal document record should be created for audit and compliance purposes.",
                action="generate_document",
                observation="Workflow completion report generated (DOC-7842). Available for download.",
            ))

        return steps

    # ── Public API ─────────────────────────────────────────────────────────────

    def execute_task(self, task: str, context: str = "", max_steps: int = 5) -> AgentTaskResponse:
        """
        Main entry point. Runs the agent on a task and returns a structured response.
        
        Faculty Q: "How do you ensure reliability?"
        Answer: We wrap every execution in try/except, log all steps,
        record duration, and return a status field so callers always know if it worked.
        """
        task_id = str(uuid.uuid4())[:12]
        start_ms = time.time()

        logger.info("Agent task started", extra={"task_id": task_id, "task": task[:80]})

        try:
            if self.use_mock:
                thoughts = self._run_mock(task, context, max_steps)
                final_answer = (
                    f"Task completed successfully. "
                    f"Executed {len(thoughts)} steps using tools: "
                    f"{', '.join(set(t.action for t in thoughts))}. "
                    f"All workflow actions have been confirmed."
                )
                tools_used = list(set(t.action for t in thoughts))
                status = "completed"
            else:
                raw = self._run_real(task, context, max_steps)
                thoughts = []  # Parse intermediate_steps in real mode
                final_answer = raw["output"]
                tools_used = TOOL_NAMES
                status = "completed"

            duration_ms = int((time.time() - start_ms) * 1000)
            logger.info("Agent task completed", extra={"task_id": task_id, "duration_ms": duration_ms})

            return AgentTaskResponse(
                task_id=task_id,
                task=task,
                status=status,
                thoughts=thoughts,
                final_answer=final_answer,
                tools_used=tools_used,
                duration_ms=duration_ms,
            )

        except Exception as exc:
            duration_ms = int((time.time() - start_ms) * 1000)
            logger.error("Agent task failed", extra={"task_id": task_id, "error": str(exc)})
            raise RuntimeError(f"Agent execution failed: {exc}") from exc


# ── Singleton instance ─────────────────────────────────────────────────────────
agent_service = AgentExecutorService()
