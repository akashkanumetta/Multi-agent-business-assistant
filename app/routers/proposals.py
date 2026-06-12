"""
ProposalFlow AI — Proposal Router
Endpoints for proposal generation and management.
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.proposal import (
    ProposalGenerateRequest,
    ProposalListResponse,
    ProposalResponse,
    ProposalUpdate,
)
from app.services import proposal_service

router = APIRouter(prefix="/proposals", tags=["Proposals"])


@router.post(
    "/generate",
    response_model=ProposalResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Generate a proposal using AI agents",
)
async def generate_proposal(
    request: ProposalGenerateRequest,
    db: AsyncSession = Depends(get_db),
) -> ProposalResponse:
    """Invoke the multi-agent pipeline to generate a full business proposal.

    The agent graph performs research, drafting, pricing, and review, then
    persists the final proposal to the database and filesystem.
    """
    try:
        proposal = await proposal_service.generate_proposal(
            db,
            project_id=request.project_id,
            template_type=request.template_type or "software_development",
            additional_context=request.additional_context,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc
    return ProposalResponse.model_validate(proposal)


@router.get(
    "/",
    response_model=ProposalListResponse,
    summary="List proposals",
)
async def list_proposals(
    project_id: int | None = Query(None, description="Filter by project"),
    db: AsyncSession = Depends(get_db),
) -> ProposalListResponse:
    """Return all proposals, optionally filtered by project_id."""
    proposals, total = await proposal_service.get_proposals(db, project_id=project_id)
    return ProposalListResponse(
        proposals=[ProposalResponse.model_validate(p) for p in proposals],
        total=total,
    )


@router.get(
    "/{proposal_id}",
    response_model=ProposalResponse,
    summary="Get a single proposal",
)
async def get_proposal(
    proposal_id: int,
    db: AsyncSession = Depends(get_db),
) -> ProposalResponse:
    """Fetch a proposal by its primary key."""
    proposal = await proposal_service.get_proposal(db, proposal_id)
    if proposal is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Proposal with id {proposal_id} not found",
        )
    return ProposalResponse.model_validate(proposal)


@router.put(
    "/{proposal_id}",
    response_model=ProposalResponse,
    summary="Update a proposal",
)
async def update_proposal(
    proposal_id: int,
    proposal_data: ProposalUpdate,
    db: AsyncSession = Depends(get_db),
) -> ProposalResponse:
    """Update a proposal's title, content, or status."""
    proposal = await proposal_service.update_proposal(db, proposal_id, proposal_data)
    if proposal is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Proposal with id {proposal_id} not found",
        )
    return ProposalResponse.model_validate(proposal)
