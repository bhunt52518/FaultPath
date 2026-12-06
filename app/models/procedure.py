from datetime import datetime, timezone
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from app.models.step_result import DiagnosticStepResult

from sqlalchemy import Integer, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import UniqueConstraint

from app.db.base import Base




class TroubleshootingProcedure(Base):
    __tablename__ = "troubleshooting_procedures"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    versions: Mapped[list["ProcedureVersion"]] = relationship(back_populates="troubleshooting_procedure")

class ProcedureVersion(Base):
    __tablename__ = "procedure_versions"
    __table_args__ = (UniqueConstraint("procedure_id", "version_number", name="uq_procedure_version"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    procedure_id: Mapped[int] = mapped_column(Integer, ForeignKey("troubleshooting_procedures.id"), nullable=False)
    version_number: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    troubleshooting_procedure: Mapped[TroubleshootingProcedure] = relationship(back_populates="versions")
    diagnostic_steps: Mapped[list["DiagnosticStep"]] = relationship(back_populates="procedure_version")

class DiagnosticStep(Base):
    __tablename__ = "diagnostic_steps"
    __table_args__ = (UniqueConstraint("procedure_version_id", "step_number", name="uq_procedure_step_number"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    procedure_version_id: Mapped[int] = mapped_column(Integer, ForeignKey("procedure_versions.id"), nullable=False)
    step_number: Mapped[int] = mapped_column(Integer, nullable=False)
    instruction: Mapped[str] = mapped_column(Text, nullable=False)
    is_safety_critical: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    procedure_version: Mapped[ProcedureVersion] = relationship(back_populates="diagnostic_steps")
    outgoing_transitions: Mapped[list["DiagnosticTransition"]] = relationship(foreign_keys="DiagnosticTransition.from_step_id", back_populates="from_step")
    incoming_transitions: Mapped[list["DiagnosticTransition"]] = relationship(foreign_keys="DiagnosticTransition.to_step_id", back_populates="to_step")
    step_results: Mapped[list["DiagnosticStepResult"]] = relationship(back_populates="diagnostic_step")

class DiagnosticTransition(Base):
    __tablename__ = "diagnostic_transitions"
    __table_args__ = (UniqueConstraint("from_step_id", "outcome", name="uq_step_transition_outcome"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    from_step_id: Mapped[int] = mapped_column(Integer, ForeignKey("diagnostic_steps.id"), nullable=False)
    to_step_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("diagnostic_steps.id"), nullable=True)
    outcome: Mapped[str] = mapped_column(String, nullable=False)
    from_step: Mapped["DiagnosticStep"] = relationship(foreign_keys=[from_step_id], back_populates="outgoing_transitions")
    to_step: Mapped["DiagnosticStep"] = relationship(foreign_keys=[to_step_id], back_populates="incoming_transitions")