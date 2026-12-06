from datetime import datetime, timezone
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from app.models.fault import FaultOccurrence
    from app.models.user import User
    from app.models.procedure import ProcedureVersion, DiagnosticStep
    from app.models.step_result import DiagnosticStepResult

from sqlalchemy import DateTime, Integer, Text, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import DiagnosticSessionStatus





class DiagnosticSession(Base):
    __tablename__ = "diagnostic_sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    fault_occurrence_id: Mapped[int] = mapped_column(Integer, ForeignKey("fault_occurrences.id"), nullable=False)
    technician_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"),nullable=False)
    status: Mapped[DiagnosticSessionStatus] = mapped_column(
        SQLEnum(DiagnosticSessionStatus, native_enum=False, create_constraint=True), nullable=False,
        default=DiagnosticSessionStatus.NOT_STARTED)
    started_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    ended_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    fault_occurrence: Mapped["FaultOccurrence"] = relationship(back_populates="sessions")
    technician: Mapped["User"] = relationship(back_populates="diagnostic_sessions")
    procedure_version_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("procedure_versions.id"), nullable=True)
    current_step_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("diagnostic_steps.id"), nullable=True)
    procedure_version: Mapped["ProcedureVersion | None"] = relationship(foreign_keys=[procedure_version_id])
    current_step: Mapped["DiagnosticStep | None"] = relationship(foreign_keys=[current_step_id])
    step_results: Mapped[list["DiagnosticStepResult"]] = relationship(back_populates="diagnostic_session")



