from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

from app.models.fault import FaultStatus




class FaultOccurrenceCreate(BaseModel):
    equipment_asset_id: int = Field(gt=0)
    alarm_definition_id: int = Field(gt=0)

class FaultOccurrenceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    equipment_asset_id: int
    alarm_definition_id: int
    status: FaultStatus
    opened_at: datetime
    closed_at: datetime | None = None
    previous_occurrence_id: int | None = None
    resolution_summary: str | None = None
