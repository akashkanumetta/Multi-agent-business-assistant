"""
ProposalFlow AI — Models Package
Imports all ORM models so Alembic autogenerate can discover them.
"""

from app.models.base import Base, TimestampMixin
from app.models.chat_history import ChatHistory
from app.models.client import Client
from app.models.document import Document
from app.models.followup import FollowUp
from app.models.project import Project
from app.models.proposal import Proposal
from app.models.user import User

__all__ = [
    "Base",
    "TimestampMixin",
    "Client",
    "Project",
    "Proposal",
    "FollowUp",
    "Document",
    "ChatHistory",
    "User",
]
