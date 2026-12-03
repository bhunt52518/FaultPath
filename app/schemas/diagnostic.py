from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

from app.models.diagnostic import DiagnosticSessionStatus




class DiagnosticSessionCreate(BaseModel):
    fault_id: int = Field(gt=0)
    technician_id: int = Field(gt=0)
    notes: str | None = None

class DiagnosticSessionNotes(BaseModel):
    notes: str | None = None

class DiagnosticSessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    fault_occurrence_id: int
    technician_id: int
    status: DiagnosticSessionStatus
    notes: str | None = None
    started_at: datetime
    ended_at: datetime | None = None