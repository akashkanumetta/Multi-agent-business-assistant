"""
ProposalFlow AI — Alembic Async Migration Environment

Imports all ORM models so autogenerate can detect schema changes.
Reads DATABASE_URL from app.config.settings (not from alembic.ini).
"""

import asyncio
from logging.config import fileConfig

from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config, create_async_engine

from alembic import context

# ── Import settings and models ───────────────────────────────────────────────
from app.config import settings

# Importing the models package ensures every table is registered on Base.metadata
from app.models import (  # noqa: F401
    Base,
    ChatHistory,
    Client,
    Document,
    FollowUp,
    Project,
    Proposal,
    User,
)

# ── Alembic Config ──────────────────────────────────────────────────────────
config = context.config

# Inject the real DATABASE_URL into alembic's config so it doesn't need to
# be duplicated in alembic.ini
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)

# Set up Python logging from the alembic.ini [loggers] section
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Target metadata for autogenerate support
target_metadata = Base.metadata


# ── Offline Migrations (generate SQL without connecting) ─────────────────────
def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    Generates SQL scripts without requiring a live database connection.
    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


# ── Online Migrations (async engine) ────────────────────────────────────────
def do_run_migrations(connection: Connection) -> None:
    """Execute migrations within a synchronous connection callback."""
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
    )
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    """Create an async engine and run migrations."""
    connectable = create_async_engine(
        settings.DATABASE_URL,
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode using an async engine."""
    asyncio.run(run_async_migrations())


# ── Entrypoint ──────────────────────────────────────────────────────────────
if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
