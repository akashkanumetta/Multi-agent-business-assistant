"""
ProposalFlow AI — Client Service
Async CRUD operations for client management.
"""

import logging
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.client import Client
from app.schemas.client import ClientCreate, ClientUpdate

logger = logging.getLogger(__name__)


async def get_clients(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 20,
    status: Optional[str] = None,
) -> tuple[list[Client], int]:
    """Return a paginated list of clients with total count.

    Args:
        db: Async database session.
        skip: Number of records to skip (offset).
        limit: Maximum number of records to return.
        status: Optional status filter (lead, active, inactive, closed).

    Returns:
        Tuple of (list of Client objects, total count).
    """
    query = select(Client)
    count_query = select(func.count(Client.id))

    if status:
        query = query.where(Client.status == status)
        count_query = count_query.where(Client.status == status)

    query = query.order_by(Client.created_at.desc()).offset(skip).limit(limit)

    result = await db.execute(query)
    clients = list(result.scalars().all())

    total_result = await db.execute(count_query)
    total = total_result.scalar_one()

    return clients, total


async def get_client(db: AsyncSession, client_id: int) -> Optional[Client]:
    """Fetch a single client by primary key.

    Args:
        db: Async database session.
        client_id: The client's primary key.

    Returns:
        Client instance or None if not found.
    """
    result = await db.execute(select(Client).where(Client.id == client_id))
    return result.scalar_one_or_none()


async def create_client(db: AsyncSession, client_data: ClientCreate) -> Client:
    """Create a new client record.

    Args:
        db: Async database session.
        client_data: Validated client creation payload.

    Returns:
        Newly created Client instance.
    """
    client = Client(**client_data.model_dump())
    db.add(client)
    await db.commit()
    await db.refresh(client)
    logger.info("Created client id=%s name='%s'", client.id, client.client_name)
    return client


async def update_client(
    db: AsyncSession,
    client_id: int,
    client_data: ClientUpdate,
) -> Optional[Client]:
    """Update an existing client with partial data.

    Args:
        db: Async database session.
        client_id: The client's primary key.
        client_data: Validated partial-update payload.

    Returns:
        Updated Client instance, or None if not found.
    """
    client = await get_client(db, client_id)
    if client is None:
        return None

    update_fields = client_data.model_dump(exclude_unset=True)
    for field, value in update_fields.items():
        setattr(client, field, value)

    await db.commit()
    await db.refresh(client)
    logger.info("Updated client id=%s", client.id)
    return client


async def delete_client(db: AsyncSession, client_id: int) -> bool:
    """Delete a client by primary key.

    Args:
        db: Async database session.
        client_id: The client's primary key.

    Returns:
        True if deleted, False if not found.
    """
    client = await get_client(db, client_id)
    if client is None:
        return False

    await db.delete(client)
    await db.commit()
    logger.info("Deleted client id=%s", client_id)
    return True
