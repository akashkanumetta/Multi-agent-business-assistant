"""
ProposalFlow AI — Project ORM Model
Stores project information linked to clients.
"""

from typing import TYPE_CHECKING, Optional

from sqlalchemy import Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.client import Client
    from app.models.proposal import Proposal


class Project(Base, TimestampMixin):
    __tablename__ = "projects"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    client_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("clients.id", ondelete="CASCADE"), nullable=False, index=True
    )
    project_name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    project_type: Mapped[Optional[str]] = mapped_column(
        String(50), nullable=True
    )  # software_development, ai_ml, web_application, consulting
    budget: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    timeline: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)  # e.g., "3 months"
    status: Mapped[str] = mapped_column(
        String(20), nullable=False, default="draft", server_default="draft"
    )  # draft, in_progress, completed, cancelled
    scope: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    deliverables: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON array as text
    tech_stack: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON array as text
    complexity: Mapped[Optional[str]] = mapped_column(
        String(20), nullable=True
    )  # low, medium, high, enterprise

    # Relationships
    client: Mapped["Client"] = relationship("Client", back_populates="projects")
    proposals: Mapped[list["Proposal"]] = relationship(
        "Proposal", back_populates="project", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Project(id={self.id}, name='{self.project_name}', status='{self.status}')>"
