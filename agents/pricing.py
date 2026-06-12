"""
ProposalFlow AI — Pricing Agent Node

Generates detailed, line-item cost quotations with predefined hourly rates
and complexity multipliers.
"""

import logging
from typing import Any

from langchain_core.messages import AIMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from agents.prompts.pricing import SYSTEM_PROMPT
from agents.state import AgentState
from app.config import settings

logger = logging.getLogger(__name__)

# ---- Reference data (also embedded in the prompt, but kept here for
#      programmatic access if needed) ----

HOURLY_RATES: dict[str, int] = {
    "Junior Developer": 50,
    "Senior Developer": 100,
    "Tech Lead": 150,
    "ML Engineer": 120,
    "Designer": 80,
    "Project Manager": 90,
    "QA Engineer": 60,
}

COMPLEXITY_MULTIPLIERS: dict[str, float] = {
    "low": 1.0,
    "medium": 1.3,
    "high": 1.6,
    "enterprise": 2.0,
}


def _build_pricing_context(state: AgentState) -> str:
    """Assemble available context relevant to pricing."""
    parts: list[str] = []

    if state.get("project_info"):
        parts.append(
            "## Project Details\n"
            + "\n".join(f"- **{k}**: {v}" for k, v in state["project_info"].items())
        )

    if state.get("client_info"):
        parts.append(
            "## Client Details\n"
            + "\n".join(f"- **{k}**: {v}" for k, v in state["client_info"].items())
        )

    if state.get("retrieved_context"):
        parts.append(
            "## Reference Material\n" + state["retrieved_context"]
        )

    if state.get("generated_output"):
        parts.append(
            "## Prior Agent Output (e.g. Client Analysis)\n"
            + state["generated_output"]
        )

    return "\n\n".join(parts) if parts else ""


def pricing_node(state: AgentState) -> dict[str, Any]:
    """Pricing agent — generates a detailed cost quotation.

    Args:
        state: Current shared agent state.

    Returns:
        State update dict with the quotation in ``generated_output``,
        ``current_agent``, ``next_agent``, and an appended AI message.
    """
    logger.info("Pricing node invoked.")

    llm = ChatGoogleGenerativeAI(
        model="gemini-2.0-flash",
        google_api_key=settings.GOOGLE_API_KEY,
    )

    messages: list = [SystemMessage(content=SYSTEM_PROMPT)]

    context = _build_pricing_context(state)
    if context:
        messages.append(
            SystemMessage(
                content=(
                    "Use the following project and client context to produce "
                    "an accurate quotation:\n\n" + context
                )
            )
        )

    messages.extend(state["messages"])

    try:
        response = llm.invoke(messages)
        quotation = response.content if hasattr(response, "content") else str(response)

        logger.info("Pricing quotation generated (%d chars).", len(quotation))

        return {
            "messages": [
                AIMessage(
                    content=f"[Pricing Agent]\n\n{quotation}"
                )
            ],
            "current_agent": "pricing",
            "generated_output": quotation,
            "next_agent": None,
        }

    except Exception:
        logger.exception("Pricing node encountered an error.")
        return {
            "messages": [
                AIMessage(
                    content=(
                        "[Pricing Agent] I encountered an error while generating "
                        "the quotation. Please try again."
                    )
                )
            ],
            "current_agent": "pricing",
            "generated_output": None,
            "next_agent": None,
        }
