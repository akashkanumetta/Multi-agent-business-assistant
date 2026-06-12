"""
ProposalFlow AI — Supervisor Agent Node

Analyses user intent and routes to the appropriate specialist agent.
This node is the entry point and central router of the LangGraph workflow.
"""

import json
import logging
from typing import Any

from langchain_core.messages import AIMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from agents.prompts.supervisor import SYSTEM_PROMPT
from agents.state import AgentState
from app.config import settings

logger = logging.getLogger(__name__)

# Valid routing targets
VALID_AGENTS = frozenset(
    {"client_analysis", "proposal_generator", "pricing", "email", "crm"}
)


def _parse_routing_decision(raw_text: str) -> dict[str, str]:
    """Extract the routing JSON from the LLM response.

    Handles minor formatting issues (e.g. markdown fences accidentally
    wrapping the JSON).
    """
    text = raw_text.strip()

    # Strip accidental markdown fences
    if text.startswith("```"):
        text = text.split("\n", 1)[-1]  # remove first line
    if text.endswith("```"):
        text = text.rsplit("```", 1)[0]
    text = text.strip()

    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        # Last-resort: try to find a JSON-like substring
        start = text.find("{")
        end = text.rfind("}") + 1
        if start != -1 and end > start:
            data = json.loads(text[start:end])
        else:
            raise

    return data


def supervisor_node(state: AgentState) -> dict[str, Any]:
    """Supervisor agent — analyses user intent and returns routing decision.

    Args:
        state: Current shared agent state.

    Returns:
        State update dict with ``next_agent``, ``current_agent``,
        ``task_type``, and an appended AI message.
    """
    logger.info("Supervisor node invoked.")

    llm = ChatGoogleGenerativeAI(
        model="gemini-2.0-flash",
        google_api_key=settings.GOOGLE_API_KEY,
    )

    # Build message list: system prompt + full conversation history
    messages = [SystemMessage(content=SYSTEM_PROMPT)] + list(state["messages"])

    try:
        response = llm.invoke(messages)
        raw = response.content if hasattr(response, "content") else str(response)

        decision = _parse_routing_decision(raw)
        next_agent = decision.get("next_agent", "FINISH")
        reason = decision.get("reason", "")

        # Validate the routing target
        if next_agent not in VALID_AGENTS and next_agent != "FINISH":
            logger.warning(
                "Supervisor returned unknown agent '%s'; defaulting to FINISH.",
                next_agent,
            )
            next_agent = "FINISH"
            reason = f"Unknown agent requested ({decision.get('next_agent')}); ending."

        logger.info("Supervisor routing → %s (%s)", next_agent, reason)

        # Map agent names to task_type categories
        task_type_map = {
            "client_analysis": "client_analysis",
            "proposal_generator": "proposal",
            "pricing": "pricing",
            "email": "email",
            "crm": "crm",
            "FINISH": state.get("task_type", "chat"),
        }

        return {
            "messages": [
                AIMessage(
                    content=f"[Supervisor] Routing to **{next_agent}**. Reason: {reason}"
                )
            ],
            "current_agent": "supervisor",
            "next_agent": next_agent,
            "task_type": task_type_map.get(next_agent, "chat"),
        }

    except Exception:
        logger.exception("Supervisor node encountered an error.")
        return {
            "messages": [
                AIMessage(
                    content=(
                        "[Supervisor] I encountered an error while processing your "
                        "request. Please try rephrasing or try again later."
                    )
                )
            ],
            "current_agent": "supervisor",
            "next_agent": "FINISH",
            "task_type": "chat",
        }
