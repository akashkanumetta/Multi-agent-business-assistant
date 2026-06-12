"""
ProposalFlow AI — Client Analysis Agent Node

Extracts structured business intelligence from client documents, messages,
and conversation context.
"""

import logging
from typing import Any

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from agents.prompts.client_analysis import SYSTEM_PROMPT
from agents.state import AgentState
from app.config import settings

logger = logging.getLogger(__name__)


def _build_context_supplement(state: AgentState) -> str:
    """Assemble supplementary context from state fields."""
    parts: list[str] = []

    if state.get("client_info"):
        parts.append(
            "### Existing Client Information\n"
            + "\n".join(f"- **{k}**: {v}" for k, v in state["client_info"].items())
        )

    if state.get("project_info"):
        parts.append(
            "### Existing Project Information\n"
            + "\n".join(f"- **{k}**: {v}" for k, v in state["project_info"].items())
        )

    if state.get("retrieved_context"):
        parts.append(
            "### Retrieved Knowledge-Base Context\n" + state["retrieved_context"]
        )

    return "\n\n".join(parts) if parts else ""


def client_analysis_node(state: AgentState) -> dict[str, Any]:
    """Client Analysis agent — extracts structured requirements from context.

    Args:
        state: Current shared agent state.

    Returns:
        State update dict with ``generated_output``, ``current_agent``,
        ``next_agent`` (set to ``None`` to return to supervisor), and an
        appended AI message.
    """
    logger.info("Client Analysis node invoked.")

    llm = ChatGoogleGenerativeAI(
        model="gemini-2.0-flash",
        google_api_key=settings.GOOGLE_API_KEY,
    )

    # Build the prompt
    messages: list = [SystemMessage(content=SYSTEM_PROMPT)]

    # Inject supplementary context as a separate system message
    context_supplement = _build_context_supplement(state)
    if context_supplement:
        messages.append(
            SystemMessage(
                content=(
                    "The following additional context is available.  Use it to "
                    "enrich your analysis:\n\n" + context_supplement
                )
            )
        )

    # Append full conversation history
    messages.extend(state["messages"])

    try:
        response = llm.invoke(messages)
        analysis = response.content if hasattr(response, "content") else str(response)

        logger.info("Client Analysis completed (%d chars).", len(analysis))

        return {
            "messages": [
                AIMessage(
                    content=f"[Client Analysis Agent]\n\n{analysis}"
                )
            ],
            "current_agent": "client_analysis",
            "generated_output": analysis,
            "next_agent": None,  # return to supervisor
        }

    except Exception:
        logger.exception("Client Analysis node encountered an error.")
        return {
            "messages": [
                AIMessage(
                    content=(
                        "[Client Analysis Agent] I encountered an error while "
                        "analysing the client information. Please try again."
                    )
                )
            ],
            "current_agent": "client_analysis",
            "generated_output": None,
            "next_agent": None,
        }
