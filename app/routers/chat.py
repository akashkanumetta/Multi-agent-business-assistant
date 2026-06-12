"""
ProposalFlow AI — Chat Router
Endpoints for conversational AI assistant and chat history.
"""

import logging
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.chat_history import ChatHistory
from app.schemas.common import ChatHistoryResponse, ChatRequest, ChatResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post(
    "/",
    response_model=ChatResponse,
    summary="Send a message to the AI assistant",
)
async def send_message(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db),
) -> ChatResponse:
    """Process a user message through the full agent graph.

    If no session_id is provided, a new one is generated. Both the
    user message and the assistant's response are stored in chat history.
    """
    session_id = request.session_id or uuid.uuid4().hex

    # Persist user message
    user_entry = ChatHistory(
        session_id=session_id,
        role="user",
        content=request.message,
    )
    db.add(user_entry)
    await db.flush()

    # Load conversation history for context
    history_result = await db.execute(
        select(ChatHistory)
        .where(ChatHistory.session_id == session_id)
        .order_by(ChatHistory.created_at.asc())
    )
    history = history_result.scalars().all()
    messages = [{"role": msg.role, "content": msg.content} for msg in history]

    # Invoke agent graph
    try:
        from agents.graph import build_agent_graph
        from langchain_core.messages import HumanMessage

        graph = build_agent_graph()

        # Build message history as LangChain messages
        lc_messages = []
        for msg in messages[:-1]:  # Exclude latest (we'll add it explicitly)
            if msg["role"] == "user":
                lc_messages.append(HumanMessage(content=msg["content"]))
            else:
                from langchain_core.messages import AIMessage
                lc_messages.append(AIMessage(content=msg["content"]))
        lc_messages.append(HumanMessage(content=request.message))

        agent_state_input = {
            "messages": lc_messages,
            "current_agent": "",
            "task_type": "chat",
            "client_info": None,
            "project_info": None,
            "retrieved_context": None,
            "generated_output": None,
            "next_agent": None,
        }

        agent_result = await graph.ainvoke(agent_state_input)
    except Exception as exc:
        logger.error("Chat agent failed: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Chat processing failed: {exc}",
        ) from exc

    # Extract response from agent state
    response_text = agent_result.get("generated_output", "")
    if not response_text:
        # Fallback: get the last non-supervisor AI message
        result_messages = agent_result.get("messages", [])
        for msg in reversed(result_messages):
            if hasattr(msg, "content") and msg.content and "[Supervisor]" not in msg.content:
                response_text = msg.content
                break
    if not response_text:
        response_text = "I processed your request but couldn't generate a response. Please try again."

    agent_used = agent_result.get("current_agent")

    # Persist assistant response
    assistant_entry = ChatHistory(
        session_id=session_id,
        role="assistant",
        content=response_text,
        agent_name=agent_used,
    )
    db.add(assistant_entry)
    await db.commit()

    return ChatResponse(
        session_id=session_id,
        response=response_text,
        agent_used=agent_used,
    )


@router.get(
    "/history/{session_id}",
    response_model=ChatHistoryResponse,
    summary="Get chat history for a session",
)
async def get_chat_history(
    session_id: str,
    db: AsyncSession = Depends(get_db),
) -> ChatHistoryResponse:
    """Retrieve the full message history for a given session ID."""
    result = await db.execute(
        select(ChatHistory)
        .where(ChatHistory.session_id == session_id)
        .order_by(ChatHistory.created_at.asc())
    )
    messages = result.scalars().all()

    if not messages:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No chat history found for session '{session_id}'",
        )

    return ChatHistoryResponse(
        session_id=session_id,
        messages=[
            {
                "role": msg.role,
                "content": msg.content,
                "agent_name": msg.agent_name,
                "created_at": msg.created_at.isoformat(),
            }
            for msg in messages
        ],
    )
