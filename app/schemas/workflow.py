from pydantic import BaseModel, ConfigDict
from app.models.diagnostic import DiagnosticSessionStatus
from datetime import datetime



class WorkflowStartRequest(BaseModel):
    version_id: int

class WorkflowAdvanceRequest(BaseModel):
    outcome: str
    observations: str | None = None
    safety_confirmed: bool = False

class CurrentStepResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    step_number: int
    instruction: str
    is_safety_critical: bool


class WorkflowCurrentResponse(BaseModel):
    session_id: int
    procedure_version_id: int
    status: DiagnosticSessionStatus
    current_step: CurrentStepResponse | None

class DiagnosticStepHistoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    diagnostic_step_id: int
    outcome: str
    observations: str | None
    recorded_at: datetime

class DiagnosticStepHistoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    diagnostic_step_id: int
    outcome: str
    observations: str | None
    recorded_at: datetime
    diagnostic_step: CurrentStepResponse

class WorkflowHistoryResponse(BaseModel):
    session_id: int
    results: list[DiagnosticStepHistoryResponse]