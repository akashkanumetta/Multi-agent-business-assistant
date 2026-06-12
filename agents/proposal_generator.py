"""
ProposalFlow AI — Proposal Generator Agent Node

Generates professional Markdown business proposals using client context,
project details, and RAG-retrieved reference material.
"""

import logging
from typing import Any

from langchain_core.messages import AIMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from agents.prompts.proposal import SYSTEM_PROMPT
from agents.state import AgentState
from app.config import settings

logger = logging.getLogger(__name__)


def _build_proposal_context(state: AgentState) -> str:
    """Assemble all available context for proposal generation."""
    parts: list[str] = []

    if state.get("client_info"):
        parts.append(
            "## Client Details\n"
            + "\n".join(f"- **{k}**: {v}" for k, v in state["client_info"].items())
        )

    if state.get("project_info"):
        parts.append(
            "## Project Details\n"
            + "\n".join(f"- **{k}**: {v}" for k, v in state["project_info"].items())
        )

    if state.get("retrieved_context"):
        parts.append(
            "## Reference Material (from Knowledge Base)\n"
            + state["retrieved_context"]
        )

    # If a previous agent already generated output (e.g. client analysis),
    # include it as context so the proposal can build on top.
    if state.get("generated_output"):
        parts.append(
            "## Prior Agent Output\n" + state["generated_output"]
        )

    return "\n\n".join(parts) if parts else ""


def proposal_generator_node(state: AgentState) -> dict[str, Any]:
    """Proposal Generator agent — produces a professional Markdown proposal.

    Args:
        state: Current shared agent state.

    Returns:
        State update dict with the proposal in ``generated_output``,
        ``current_agent``, ``next_agent``, and an appended AI message.
    """
    logger.info("Proposal Generator node invoked.")

    llm = ChatGoogleGenerativeAI(
        model="gemini-2.0-flash",
        google_api_key=settings.GOOGLE_API_KEY,
    )

    messages: list = [SystemMessage(content=SYSTEM_PROMPT)]

    # Inject accumulated context
    context = _build_proposal_context(state)
    if context:
        messages.append(
            SystemMessage(
                content=(
                    "Use the following context to personalise and inform the "
                    "proposal:\n\n" + context
                )
            )
        )

    # Full conversation history
    messages.extend(state["messages"])

    try:
        response = llm.invoke(messages)
        proposal = response.content if hasattr(response, "content") else str(response)

        logger.info("Proposal generated (%d chars).", len(proposal))

        return {
            "messages": [
                AIMessage(
                    content=f"[Proposal Generator Agent]\n\n{proposal}"
                )
            ],
            "current_agent": "proposal_generator",
            "generated_output": proposal,
            "next_agent": None,
        }

    except Exception:
        logger.exception("Proposal Generator node encountered an error.")
        return {
            "messages": [
                AIMessage(
                    content=(
                        "[Proposal Generator Agent] I encountered an error while "
                        "generating the proposal. Please try again."
                    )
                )
            ],
            "current_agent": "proposal_generator",
            "generated_output": None,
            "next_agent": None,
        }
