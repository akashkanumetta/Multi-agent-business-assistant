"""
ProposalFlow AI — Proposal ORM Model
Stores generated proposals linked to projects.
"""

from typing import TYPE_CHECKING, Optional

from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.project import Project


class Proposal(Base, TimestampMixin):
    __tablename__ = "proposals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    project_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)  # Full proposal markdown
    proposal_path: Mapped[Optional[str]] = mapped_column(
        String(500), nullable=True
    )  # Path to generated file
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1, server_default="1")
    status: Mapped[str] = mapped_column(
        String(20), nullable=False, default="draft", server_default="draft"
    )  # draft, sent, accepted, rejected

    # Relationships
    project: Mapped["Project"] = relationship("Project", back_populates="proposals")

    def __repr__(self) -> str:
        return f"<Proposal(id={self.id}, title='{self.title}', status='{self.status}')>"
