"""
ProposalFlow AI — Proposal Service
Handles proposal generation via agent graph and CRUD operations.
"""

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from langchain_core.messages import HumanMessage
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.client import Client
from app.models.project import Project
from app.models.proposal import Proposal
from app.schemas.proposal import ProposalGenerateRequest, ProposalUpdate

logger = logging.getLogger(__name__)


async def generate_proposal(
    db: AsyncSession,
    project_id: int,
    template_type: str = "software_development",
    additional_context: Optional[str] = None,
) -> Proposal:
    """Generate a proposal by invoking the LangGraph agent pipeline.

    Loads project and client data, feeds them into the agent graph, then
    persists the generated proposal to the database and filesystem.

    Args:
        db: Async database session.
        project_id: The project to generate a proposal for.
        template_type: Type of proposal template.
        additional_context: Extra instructions for the AI agents.

    Returns:
        The persisted Proposal instance.

    Raises:
        ValueError: If the project or its client is not found.
        RuntimeError: If the agent graph fails to produce output.
    """
    # Load project with client info
    result = await db.execute(select(Project).where(Project.id == project_id))
    project = result.scalar_one_or_none()
    if project is None:
        raise ValueError(f"Project with id {project_id} not found")

    client_result = await db.execute(
        select(Client).where(Client.id == project.client_id)
    )
    client = client_result.scalar_one_or_none()
    if client is None:
        raise ValueError(f"Client with id {project.client_id} not found")

    # Build context for the agent
    project_info = {
        "id": project.id,
        "name": project.project_name,
        "description": project.description or "",
        "type": project.project_type or template_type,
        "budget": project.budget,
        "timeline": project.timeline or "",
        "scope": project.scope or "",
        "deliverables": project.deliverables or "",
        "tech_stack": project.tech_stack or "",
        "complexity": project.complexity or "medium",
    }
    client_info = {
        "id": client.id,
        "name": client.client_name,
        "company": client.company or "",
        "industry": client.industry or "",
        "email": client.email,
    }

    # Construct the user message with full context
    user_message = (
        f"Generate a professional {template_type.replace('_', ' ')} proposal.\n\n"
        f"**Client:** {client.client_name} ({client.company or 'N/A'})\n"
        f"**Industry:** {client.industry or 'N/A'}\n\n"
        f"**Project:** {project.project_name}\n"
        f"**Description:** {project.description or 'N/A'}\n"
        f"**Scope:** {project.scope or 'N/A'}\n"
        f"**Deliverables:** {project.deliverables or 'N/A'}\n"
        f"**Timeline:** {project.timeline or 'N/A'}\n"
        f"**Budget:** {f'${project.budget:,.2f}' if project.budget else 'N/A'}\n"
        f"**Complexity:** {project.complexity or 'medium'}\n"
        f"**Tech Stack:** {project.tech_stack or 'N/A'}\n"
    )
    if additional_context:
        user_message += f"\n**Additional Instructions:** {additional_context}\n"

    # Retrieve relevant context from RAG knowledge base
    retrieved_context = None
    try:
        from rag.retriever import retrieve_context
        rag_query = f"{project.project_name} {project.description or ''} {template_type}"
        retrieved_context = retrieve_context(rag_query, k=5)
    except Exception as exc:
        logger.warning("RAG retrieval failed (non-fatal): %s", exc)

    # Build the agent graph and invoke with proper AgentState
    from agents.graph import build_agent_graph

    graph = build_agent_graph()

    agent_state_input = {
        "messages": [HumanMessage(content=user_message)],
        "current_agent": "",
        "task_type": "proposal",
        "client_info": client_info,
        "project_info": project_info,
        "retrieved_context": retrieved_context,
        "generated_output": None,
        "next_agent": None,
    }

    try:
        agent_result = await graph.ainvoke(agent_state_input)
    except Exception as exc:
        logger.error("Agent graph failed for project %s: %s", project_id, exc)
        raise RuntimeError(f"Proposal generation failed: {exc}") from exc

    # Extract content from agent output
    proposal_content = agent_result.get("generated_output", "")
    if not proposal_content:
        # Fallback: extract from the last AI message
        messages = agent_result.get("messages", [])
        for msg in reversed(messages):
            if hasattr(msg, "content") and msg.content and "[Supervisor]" not in msg.content:
                proposal_content = msg.content
                break
    if not proposal_content:
        proposal_content = "Proposal generation completed but no content was produced."

    proposal_title = (
        f"Proposal — {project.project_name} for {client.company or client.client_name}"
    )

    # Determine version number
    version_result = await db.execute(
        select(func.coalesce(func.max(Proposal.version), 0)).where(
            Proposal.project_id == project_id
        )
    )
    next_version = version_result.scalar_one() + 1

    # Persist generated file
    generated_dir = Path(settings.GENERATED_DIR)
    generated_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    filename = f"proposal_{project_id}_v{next_version}_{timestamp}.md"
    file_path = generated_dir / filename
    file_path.write_text(proposal_content, encoding="utf-8")

    # Save to database
    proposal = Proposal(
        project_id=project_id,
        title=proposal_title,
        content=proposal_content,
        proposal_path=str(file_path),
        version=next_version,
        status="draft",
    )
    db.add(proposal)
    await db.commit()
    await db.refresh(proposal)
    logger.info("Generated proposal id=%s v%s for project %s", proposal.id, next_version, project_id)
    return proposal


async def get_proposals(
    db: AsyncSession,
    project_id: Optional[int] = None,
) -> tuple[list[Proposal], int]:
    """List proposals, optionally filtered by project.

    Args:
        db: Async database session.
        project_id: Optional project filter.

    Returns:
        Tuple of (list of Proposal objects, total count).
    """
    query = select(Proposal)
    count_query = select(func.count(Proposal.id))

    if project_id is not None:
        query = query.where(Proposal.project_id == project_id)
        count_query = count_query.where(Proposal.project_id == project_id)

    query = query.order_by(Proposal.created_at.desc())

    result = await db.execute(query)
    proposals = list(result.scalars().all())

    total_result = await db.execute(count_query)
    total = total_result.scalar_one()

    return proposals, total


async def get_proposal(db: AsyncSession, proposal_id: int) -> Optional[Proposal]:
    """Fetch a single proposal by primary key.

    Args:
        db: Async database session.
        proposal_id: The proposal's primary key.

    Returns:
        Proposal instance or None if not found.
    """
    result = await db.execute(select(Proposal).where(Proposal.id == proposal_id))
    return result.scalar_one_or_none()


async def update_proposal(
    db: AsyncSession,
    proposal_id: int,
    proposal_data: ProposalUpdate,
) -> Optional[Proposal]:
    """Update an existing proposal with partial data.

    Args:
        db: Async database session.
        proposal_id: The proposal's primary key.
        proposal_data: Validated partial-update payload.

    Returns:
        Updated Proposal instance, or None if not found.
    """
    proposal = await get_proposal(db, proposal_id)
    if proposal is None:
        return None

    update_fields = proposal_data.model_dump(exclude_unset=True)
    for field, value in update_fields.items():
        setattr(proposal, field, value)

    await db.commit()
    await db.refresh(proposal)
    logger.info("Updated proposal id=%s", proposal.id)
    return proposal
