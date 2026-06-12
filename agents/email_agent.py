"""
ProposalFlow AI — Email Agent Node

Drafts professional business emails customised to the client context and
the specified communication type (outreach, follow-up, proposal delivery,
thank-you).
"""

import json
import logging
from typing import Any

from langchain_core.messages import AIMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from agents.prompts.email import SYSTEM_PROMPT
from agents.state import AgentState
from app.config import settings

logger = logging.getLogger(__name__)

# Recognised email types
EMAIL_TYPES = frozenset(
    {"initial_outreach", "follow_up", "proposal_delivery", "thank_you"}
)


def _build_email_context(state: AgentState) -> str:
    """Assemble context relevant to email drafting."""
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

    if state.get("generated_output"):
        parts.append(
            "## Prior Agent Output\n" + state["generated_output"]
        )

    return "\n\n".join(parts) if parts else ""


def _parse_email_response(raw: str) -> dict[str, Any]:
    """Parse the LLM response into structured email fields.

    Falls back to wrapping the entire response as the body if JSON
    parsing fails.
    """
    text = raw.strip()

    # Strip accidental markdown fences
    if text.startswith("```"):
        text = text.split("\n", 1)[-1]
    if text.endswith("```"):
        text = text.rsplit("```", 1)[0]
    text = text.strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # Try extracting embedded JSON
        start = text.find("{")
        end = text.rfind("}") + 1
        if start != -1 and end > start:
            try:
                return json.loads(text[start:end])
            except json.JSONDecodeError:
                pass

    # Fallback — return the raw text as the email body
    return {
        "subject": "ProposalFlow AI — Email Draft",
        "body": raw,
        "to_email": None,
    }


def email_node(state: AgentState) -> dict[str, Any]:
    """Email agent — drafts a professional business email.

    Args:
        state: Current shared agent state.

    Returns:
        State update dict with the email JSON in ``generated_output``,
        ``current_agent``, ``next_agent``, and an appended AI message.
    """
    logger.info("Email node invoked.")

    llm = ChatGoogleGenerativeAI(
        model="gemini-2.0-flash",
        google_api_key=settings.GOOGLE_API_KEY,
    )

    messages: list = [SystemMessage(content=SYSTEM_PROMPT)]

    context = _build_email_context(state)
    if context:
        messages.append(
            SystemMessage(
                content=(
                    "Use the following context to personalise the email:\n\n"
                    + context
                )
            )
        )

    messages.extend(state["messages"])

    try:
        response = llm.invoke(messages)
        raw = response.content if hasattr(response, "content") else str(response)
        email_data = _parse_email_response(raw)

        # Build a human-readable summary for the conversation
        subject = email_data.get("subject", "N/A")
        body = email_data.get("body", "")
        to_email = email_data.get("to_email")
        to_line = f"**To:** {to_email}\n" if to_email else ""

        display = (
            f"[Email Agent]\n\n"
            f"**Subject:** {subject}\n"
            f"{to_line}\n"
            f"{body}"
        )

        logger.info("Email draft generated (subject: %s).", subject)

        return {
            "messages": [AIMessage(content=display)],
            "current_agent": "email",
            "generated_output": json.dumps(email_data, indent=2),
            "next_agent": None,
        }

    except Exception:
        logger.exception("Email node encountered an error.")
        return {
            "messages": [
                AIMessage(
                    content=(
                        "[Email Agent] I encountered an error while drafting "
                        "the email. Please try again."
                    )
                )
            ],
            "current_agent": "email",
            "generated_output": None,
            "next_agent": None,
        }
