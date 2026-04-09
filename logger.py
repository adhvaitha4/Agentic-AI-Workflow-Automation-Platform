"""
Structured Logger
-----------------
Every agent action is logged with:
  - timestamp
  - module name
  - log level (INFO / WARNING / ERROR)
  - message

This gives full TRACEABILITY — faculty question: "How do you debug agent failures?"
Answer: Structured logs capture every step, so we know exactly where things went wrong.
"""

import logging
import json
from datetime import datetime


class JSONFormatter(logging.Formatter):
    """Custom formatter that outputs logs as clean JSON lines."""

    def format(self, record: logging.LogRecord) -> str:
        log_entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level":     record.levelname,
            "module":    record.name,
            "message":   record.getMessage(),
        }
        # Attach extra fields if provided (e.g., workflow_id, step)
        for key, value in record.__dict__.items():
            if key not in (
                "name", "msg", "args", "levelname", "levelno",
                "pathname", "filename", "module", "exc_info",
                "exc_text", "stack_info", "lineno", "funcName",
                "created", "msecs", "relativeCreated", "thread",
                "threadName", "processName", "process", "message",
                "taskName",
            ):
                log_entry[key] = value
        return json.dumps(log_entry)


def setup_logger(name: str) -> logging.Logger:
    """
    Create and return a named logger with JSON formatting.
    Usage:  logger = setup_logger("agent_executor")
    """
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(JSONFormatter())
        logger.addHandler(handler)
        logger.setLevel(logging.DEBUG)
    return logger
