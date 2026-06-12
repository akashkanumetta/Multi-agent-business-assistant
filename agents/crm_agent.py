"""
ProposalFlow AI — CRM Agent Node

Generates structured CRM operation instructions (JSON) that the application
backend can execute against the database.
"""

import json
import logging
from typing import Any

from langchain_core.messages import AIMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from agents.prompts.crm import SYSTEM_PROMPT
from agents.state import AgentState
from app.config import settings

logger = logging.getLogger(__name__)

# Valid CRM operations
VALID_OPERATIONS = frozenset(
    {
        "create_client",
        "update_client",
        "create_project",
        "update_project_status",
        "schedule_followup",
        "log_interaction",
        "clarification_needed",
    }
)


def _parse_crm_response(raw: str) -> dict[str, Any]:
    """Parse the LLM response into a CRM instruction dict.

    Falls back to a clarification-needed instruction if parsing fails.
    """
    text = raw.strip()

    # Strip accidental markdown fences
    if text.startswith("```"):
        text = text.split("\n", 1)[-1]
    if text.endswith("```"):
        text = text.rsplit("```", 1)[0]
    text = text.strip()

    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}") + 1
        if start != -1 and end > start:
            try:
                data = json.loads(text[start:end])
            except json.JSONDecodeError:
                data = None
        else:
            data = None

    if data and isinstance(data, dict) and "operation" in data:
        return data

    # Fallback
    return {
        "operation": "clarification_needed",
        "params": {},
        "confirmation_message": (
            "I wasn't able to parse a valid CRM operation from your request. "
            "Could you please clarify what you'd like me to do?"
        ),
    }


def crm_node(state: AgentState) -> dict[str, Any]:
    """CRM agent — generates structured CRM operation instructions.

    Args:
        state: Current shared agent state.

    Returns:
        State update dict with the CRM instruction JSON in
        ``generated_output``, ``current_agent``, ``next_agent``,
        and an appended AI message.
    """
    logger.info("CRM node invoked.")

    llm = ChatGoogleGenerativeAI(
        model="gemini-2.0-flash",
        google_api_key=settings.GOOGLE_API_KEY,
    )

    messages: list = [SystemMessage(content=SYSTEM_PROMPT)]

    # Inject client/project context if available
    context_parts: list[str] = []
    if state.get("client_info"):
        context_parts.append(
            "## Current Client Info\n"
            + "\n".join(f"- **{k}**: {v}" for k, v in state["client_info"].items())
        )
    if state.get("project_info"):
        context_parts.append(
            "## Current Project Info\n"
            + "\n".join(f"- **{k}**: {v}" for k, v in state["project_info"].items())
        )

    if context_parts:
        messages.append(
            SystemMessage(
                content=(
                    "The following CRM context is available:\n\n"
                    + "\n\n".join(context_parts)
                )
            )
        )

    messages.extend(state["messages"])

    try:
        response = llm.invoke(messages)
        raw = response.content if hasattr(response, "content") else str(response)
        crm_instruction = _parse_crm_response(raw)

        operation = crm_instruction.get("operation", "unknown")
        confirmation = crm_instruction.get("confirmation_message", "")

        # Validate operation
        if operation not in VALID_OPERATIONS:
            logger.warning("CRM agent returned unknown operation '%s'.", operation)

        display = (
            f"[CRM Agent]\n\n"
            f"**Operation:** `{operation}`\n\n"
            f"{confirmation}"
        )

        logger.info("CRM instruction generated (operation: %s).", operation)

        return {
            "messages": [AIMessage(content=display)],
            "current_agent": "crm",
            "generated_output": json.dumps(crm_instruction, indent=2),
            "next_agent": None,
        }

    except Exception:
        logger.exception("CRM node encountered an error.")
        return {
            "messages": [
                AIMessage(
                    content=(
                        "[CRM Agent] I encountered an error while processing "
                        "the CRM operation. Please try again."
                    )
                )
            ],
            "current_agent": "crm",
            "generated_output": None,
            "next_agent": None,
        }
