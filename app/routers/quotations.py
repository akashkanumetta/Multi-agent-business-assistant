"""
ProposalFlow AI — Quotation Router
Endpoint for AI-powered quotation generation.
"""

import logging
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.client import Client
from app.models.project import Project
from app.schemas.common import QuotationGenerateRequest, QuotationResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/quotations", tags=["Quotations"])


@router.post(
    "/generate",
    response_model=QuotationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Generate a quotation using AI",
)
async def generate_quotation(
    request: QuotationGenerateRequest,
    db: AsyncSession = Depends(get_db),
) -> QuotationResponse:
    """Invoke the pricing agent to generate an itemised quotation.

    Loads the project and client context, then runs the agent graph
    with a pricing-specific task.
    """
    # Load project
    result = await db.execute(select(Project).where(Project.id == request.project_id))
    project = result.scalar_one_or_none()
    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project with id {request.project_id} not found",
        )

    # Load client
    client_result = await db.execute(
        select(Client).where(Client.id == project.client_id)
    )
    client = client_result.scalar_one_or_none()
    if client is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Client with id {project.client_id} not found",
        )

    # Build and invoke agent graph for pricing
    try:
        from agents.graph import build_agent_graph
        from langchain_core.messages import HumanMessage

        graph = build_agent_graph()

        discount_note = f" Apply a {request.discount_percent}% discount." if request.discount_percent else ""
        breakdown_note = " Include a detailed line-item breakdown." if request.include_breakdown else ""

        user_message = (
            f"Generate a professional quotation for the following project.{breakdown_note}{discount_note}\n\n"
            f"**Client:** {client.client_name} ({client.company or 'N/A'})\n"
            f"**Project:** {project.project_name}\n"
            f"**Description:** {project.description or 'N/A'}\n"
            f"**Scope:** {project.scope or 'N/A'}\n"
            f"**Deliverables:** {project.deliverables or 'N/A'}\n"
            f"**Timeline:** {project.timeline or 'N/A'}\n"
            f"**Complexity:** {project.complexity or 'medium'}\n"
            f"**Tech Stack:** {project.tech_stack or 'N/A'}\n"
        )

        agent_state_input = {
            "messages": [HumanMessage(content=user_message)],
            "current_agent": "",
            "task_type": "pricing",
            "client_info": {
                "name": client.client_name,
                "company": client.company or "",
                "industry": client.industry or "",
            },
            "project_info": {
                "id": project.id,
                "name": project.project_name,
                "description": project.description or "",
                "type": project.project_type or "",
                "budget": project.budget,
                "timeline": project.timeline or "",
                "scope": project.scope or "",
                "deliverables": project.deliverables or "",
                "tech_stack": project.tech_stack or "",
                "complexity": project.complexity or "medium",
            },
            "retrieved_context": None,
            "generated_output": None,
            "next_agent": None,
        }

        agent_result = await graph.ainvoke(agent_state_input)
    except Exception as exc:
        logger.error("Quotation generation failed: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Quotation generation failed: {exc}",
        ) from exc

    quotation_content = agent_result.get("generated_output", "")
    if not quotation_content:
        msgs = agent_result.get("messages", [])
        for msg in reversed(msgs):
            if hasattr(msg, "content") and msg.content and "[Supervisor]" not in msg.content:
                quotation_content = msg.content
                break
    if not quotation_content:
        quotation_content = "Quotation generation completed but no content was produced."

    total_cost = agent_result.get("total_estimated_cost")

    return QuotationResponse(
        project_id=project.id,
        project_name=project.project_name,
        client_name=client.client_name,
        quotation_content=quotation_content,
        total_estimated_cost=total_cost,
        generated_at=datetime.now(timezone.utc),
    )
