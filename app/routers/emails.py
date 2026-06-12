"""
ProposalFlow AI — Email Router
Endpoint for AI-powered email draft generation.
"""

import logging
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.client import Client
from app.models.project import Project
from app.schemas.common import EmailGenerateRequest, EmailResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/emails", tags=["Emails"])


@router.post(
    "/generate",
    response_model=EmailResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Generate an email draft using AI",
)
async def generate_email(
    request: EmailGenerateRequest,
    db: AsyncSession = Depends(get_db),
) -> EmailResponse:
    """Invoke the email agent to draft a professional email.

    Supports multiple email types: initial outreach, follow-up,
    proposal delivery, and thank-you.
    """
    # Load client
    result = await db.execute(select(Client).where(Client.id == request.client_id))
    client = result.scalar_one_or_none()
    if client is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Client with id {request.client_id} not found",
        )

    # Optionally load project
    project_data: dict = {}
    if request.project_id:
        proj_result = await db.execute(
            select(Project).where(Project.id == request.project_id)
        )
        project = proj_result.scalar_one_or_none()
        if project is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Project with id {request.project_id} not found",
            )
        project_data = {
            "id": project.id,
            "name": project.project_name,
            "description": project.description or "",
            "type": project.project_type or "",
        }

    # Build and invoke agent graph for email
    try:
        from agents.graph import build_agent_graph
        from langchain_core.messages import HumanMessage

        graph = build_agent_graph()

        project_context = ""
        if project_data:
            project_context = (
                f"\n**Project:** {project_data.get('name', 'N/A')}\n"
                f"**Description:** {project_data.get('description', 'N/A')}\n"
            )

        user_message = (
            f"Draft a professional {request.email_type.replace('_', ' ')} email.\n\n"
            f"**Client:** {client.client_name} ({client.company or 'N/A'})\n"
            f"**Email:** {client.email}\n"
            f"**Industry:** {client.industry or 'N/A'}\n"
            f"{project_context}"
        )
        if request.additional_context:
            user_message += f"\n**Additional Context:** {request.additional_context}\n"

        agent_state_input = {
            "messages": [HumanMessage(content=user_message)],
            "current_agent": "",
            "task_type": "email",
            "client_info": {
                "name": client.client_name,
                "company": client.company or "",
                "email": client.email,
                "industry": client.industry or "",
            },
            "project_info": project_data or None,
            "retrieved_context": None,
            "generated_output": None,
            "next_agent": None,
        }

        agent_result = await graph.ainvoke(agent_state_input)
    except Exception as exc:
        logger.error("Email generation failed: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Email generation failed: {exc}",
        ) from exc

    # Extract email content from agent output
    generated = agent_result.get("generated_output", "")
    if not generated:
        msgs = agent_result.get("messages", [])
        for msg in reversed(msgs):
            if hasattr(msg, "content") and msg.content and "[Supervisor]" not in msg.content:
                generated = msg.content
                break

    # Parse subject and body from generated output
    subject = f"Re: {request.email_type.replace('_', ' ').title()}"
    body = generated or "Email draft could not be generated."

    # Try to extract subject from the generated text
    if "Subject:" in generated:
        lines = generated.split("\n")
        for line in lines:
            if line.strip().startswith("Subject:"):
                subject = line.strip().replace("Subject:", "").strip()
                body = "\n".join(l for l in lines if not l.strip().startswith("Subject:")).strip()
                break

    return EmailResponse(
        subject=subject,
        body=body,
        to_email=client.email,
        email_type=request.email_type,
        generated_at=datetime.now(timezone.utc),
    )
