from datetime import datetime, timezone
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from app.models.diagnostic import DiagnosticSession
    from app.models.procedure import DiagnosticStep

from sqlalchemy import Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base




class DiagnosticStepResult(Base):
    __tablename__ = "diagnostic_step_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    diagnostic_session_id: Mapped[int] = mapped_column(Integer, ForeignKey("diagnostic_sessions.id"), nullable=False)
    diagnostic_step_id: Mapped[int] = mapped_column(Integer, ForeignKey("diagnostic_steps.id"), nullable=False)
    outcome: Mapped[str] = mapped_column(String, nullable=False)
    observations: Mapped[str | None] = mapped_column(Text, nullable=True)
    recorded_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    diagnostic_session: Mapped["DiagnosticSession"] = relationship(back_populates="step_results")
    diagnostic_step: Mapped["DiagnosticStep"] = relationship(back_populates="step_results")