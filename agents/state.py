"""
ProposalFlow AI — Shared Agent State

Defines the typed state dictionary that flows through every node in the
LangGraph workflow.  LangGraph's `add_messages` reducer is used so each
node can simply *return* new messages and they are automatically appended
to the conversation history.
"""

from typing import Annotated, TypedDict

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    """Shared state passed between all agent nodes in the graph.

    Attributes:
        messages: Full conversation history (auto-appended via ``add_messages``).
        current_agent: Name of the agent currently processing.
        task_type: High-level task category — one of
            ``client_analysis``, ``proposal``, ``pricing``,
            ``email``, ``crm``, ``chat``.
        client_info: Extracted / provided client metadata.
        project_info: Extracted / provided project metadata.
        retrieved_context: RAG-retrieved text chunks, if any.
        generated_output: Final output produced by the last agent.
        next_agent: Routing decision set by the supervisor.
    """

    messages: Annotated[list[BaseMessage], add_messages]
    current_agent: str
    task_type: str  # client_analysis, proposal, pricing, email, crm, chat
    client_info: dict | None
    project_info: dict | None
    retrieved_context: str | None
    generated_output: str | None
    next_agent: str | None
