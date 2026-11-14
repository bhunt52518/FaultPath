from datetime import datetime, timezone
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from app.models.diagnostic import DiagnosticSession

from sqlalchemy import DateTime, Integer, Text, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import FaultStatus




class FaultOccurrence(Base):
    __tablename__ = "fault_occurrences"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    equipment_asset_id: Mapped[int] = mapped_column(Integer, ForeignKey("equipment_assets.id"), nullable=False)
    alarm_definition_id: Mapped[int] = mapped_column(Integer, ForeignKey("alarm_definitions.id"), nullable=False)
    status: Mapped[FaultStatus] = mapped_column(
        SQLEnum(FaultStatus, native_enum=False, create_constraint=True), nullable=False, default=FaultStatus.OPEN
    )
    opened_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    previous_occurrence_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("fault_occurrences.id"), nullable=True)
    resolution_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    sessions: Mapped[list["DiagnosticSession"]] = relationship(back_populates="fault_occurrence")
    previous_occurrence: Mapped["FaultOccurrence | None"] = relationship("FaultOccurrence", remote_side="FaultOccurrence.id", back_populates="recurrences")
    recurrences: Mapped[list["FaultOccurrence"]] = relationship("FaultOccurrence", back_populates="previous_occurrence")
