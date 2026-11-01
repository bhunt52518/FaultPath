from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict

from app.models.enums import AlarmSeverity




class AlarmDefinitionCreate(BaseModel):
    equipment_model_id: int = Field(gt=0)
    alarm_code: str = Field(min_length=1, max_length=100)
    title: str = Field(min_length=1, max_length=150)
    severity: AlarmSeverity
    description: str | None = None

class AlarmDefinitionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    equipment_model_id: int
    alarm_code: str
    title: str
    severity: AlarmSeverity
    description: str | None = None
    created_at: datetime