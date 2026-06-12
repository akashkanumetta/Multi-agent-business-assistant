"""
ProposalFlow AI — Analytics Router
Dashboard metrics endpoint.
"""

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.client import Client
from app.models.followup import FollowUp
from app.models.project import Project
from app.models.proposal import Proposal
from app.schemas.common import AnalyticsOverview

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get(
    "/overview",
    response_model=AnalyticsOverview,
    summary="Get dashboard analytics overview",
)
async def get_overview(
    db: AsyncSession = Depends(get_db),
) -> AnalyticsOverview:
    """Return high-level metrics for the dashboard.

    Aggregates counts of clients, active projects, proposal statuses,
    pending follow-ups, and estimated total revenue.
    """
    # Total clients
    total_clients_result = await db.execute(select(func.count(Client.id)))
    total_clients = total_clients_result.scalar_one()

    # Active projects (in_progress)
    active_projects_result = await db.execute(
        select(func.count(Project.id)).where(Project.status == "in_progress")
    )
    active_projects = active_projects_result.scalar_one()

    # Proposals sent
    proposals_sent_result = await db.execute(
        select(func.count(Proposal.id)).where(Proposal.status == "sent")
    )
    proposals_sent = proposals_sent_result.scalar_one()

    # Proposals accepted
    proposals_accepted_result = await db.execute(
        select(func.count(Proposal.id)).where(Proposal.status == "accepted")
    )
    proposals_accepted = proposals_accepted_result.scalar_one()

    # Pending follow-ups
    pending_followups_result = await db.execute(
        select(func.count(FollowUp.id)).where(FollowUp.status == "pending")
    )
    pending_follow_ups = pending_followups_result.scalar_one()

    # Total revenue: sum of budgets for completed projects
    revenue_result = await db.execute(
        select(func.coalesce(func.sum(Project.budget), 0.0)).where(
            Project.status == "completed"
        )
    )
    total_revenue = float(revenue_result.scalar_one())

    return AnalyticsOverview(
        total_clients=total_clients,
        active_projects=active_projects,
        proposals_sent=proposals_sent,
        proposals_accepted=proposals_accepted,
        pending_follow_ups=pending_follow_ups,
        total_revenue=total_revenue if total_revenue > 0 else None,
    )
