"""
ProposalFlow AI — Project Service
Async CRUD operations for project management.
"""

import logging
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.client import Client
from app.models.project import Project
from app.schemas.project import ProjectCreate, ProjectUpdate

logger = logging.getLogger(__name__)


async def get_projects(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 20,
    client_id: Optional[int] = None,
    status: Optional[str] = None,
) -> tuple[list[Project], int]:
    """Return a paginated list of projects with total count.

    Args:
        db: Async database session.
        skip: Number of records to skip (offset).
        limit: Maximum number of records to return.
        client_id: Optional filter by client.
        status: Optional status filter (draft, in_progress, completed, cancelled).

    Returns:
        Tuple of (list of Project objects, total count).
    """
    query = select(Project)
    count_query = select(func.count(Project.id))

    if client_id is not None:
        query = query.where(Project.client_id == client_id)
        count_query = count_query.where(Project.client_id == client_id)

    if status:
        query = query.where(Project.status == status)
        count_query = count_query.where(Project.status == status)

    query = query.order_by(Project.created_at.desc()).offset(skip).limit(limit)

    result = await db.execute(query)
    projects = list(result.scalars().all())

    total_result = await db.execute(count_query)
    total = total_result.scalar_one()

    return projects, total


async def get_project(db: AsyncSession, project_id: int) -> Optional[Project]:
    """Fetch a single project by primary key.

    Args:
        db: Async database session.
        project_id: The project's primary key.

    Returns:
        Project instance or None if not found.
    """
    result = await db.execute(select(Project).where(Project.id == project_id))
    return result.scalar_one_or_none()


async def create_project(db: AsyncSession, project_data: ProjectCreate) -> Project:
    """Create a new project record.

    Validates that the referenced client exists before creating.

    Args:
        db: Async database session.
        project_data: Validated project creation payload.

    Returns:
        Newly created Project instance.

    Raises:
        ValueError: If the referenced client_id does not exist.
    """
    # Verify client exists
    client_result = await db.execute(
        select(Client).where(Client.id == project_data.client_id)
    )
    if client_result.scalar_one_or_none() is None:
        raise ValueError(f"Client with id {project_data.client_id} not found")

    project = Project(**project_data.model_dump())
    db.add(project)
    await db.commit()
    await db.refresh(project)
    logger.info("Created project id=%s name='%s'", project.id, project.project_name)
    return project


async def update_project(
    db: AsyncSession,
    project_id: int,
    project_data: ProjectUpdate,
) -> Optional[Project]:
    """Update an existing project with partial data.

    Args:
        db: Async database session.
        project_id: The project's primary key.
        project_data: Validated partial-update payload.

    Returns:
        Updated Project instance, or None if not found.
    """
    project = await get_project(db, project_id)
    if project is None:
        return None

    update_fields = project_data.model_dump(exclude_unset=True)
    for field, value in update_fields.items():
        setattr(project, field, value)

    await db.commit()
    await db.refresh(project)
    logger.info("Updated project id=%s", project.id)
    return project


async def delete_project(db: AsyncSession, project_id: int) -> bool:
    """Delete a project by primary key.

    Args:
        db: Async database session.
        project_id: The project's primary key.

    Returns:
        True if deleted, False if not found.
    """
    project = await get_project(db, project_id)
    if project is None:
        return False

    await db.delete(project)
    await db.commit()
    logger.info("Deleted project id=%s", project_id)
    return True
