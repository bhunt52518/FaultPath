from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.diagnostic_service import DiagnosticSessionService
from app.schemas.diagnostic import DiagnosticSessionCreate, DiagnosticSessionNotes, DiagnosticSessionResponse
from app.schemas.workflow import (
    WorkflowStartRequest, WorkflowAdvanceRequest, WorkflowCurrentResponse, CurrentStepResponse,
    WorkflowHistoryResponse
)
from app.services.workflow_service import WorkflowService



router = APIRouter(prefix="/diagnostics", tags=["Diagnostics"])

@router.post("", response_model=DiagnosticSessionResponse, status_code=status.HTTP_201_CREATED)
def start_diagnostic_session(session_data: DiagnosticSessionCreate, db: Session = Depends(get_db)):
    session_service = DiagnosticSessionService(db)

    try:
        return session_service.start_session(
            fault_id=session_data.fault_id, technician_id=session_data.technician_id, notes=session_data.notes)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error

@router.post("/{session_id}/suspend", response_model=DiagnosticSessionResponse)
def suspend_diagnostic_session(session_id: int, session_data: DiagnosticSessionNotes, db: Session = Depends(get_db)):
    session_service = DiagnosticSessionService(db)

    try:
        return session_service.suspend_session(session_id=session_id, notes=session_data.notes)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error

@router.post("/{session_id}/resume", response_model=DiagnosticSessionResponse)
def resume_diagnostic_session(session_id: int, db: Session = Depends(get_db)):
    session_service = DiagnosticSessionService(db)

    try:
        return session_service.resume_session(session_id=session_id)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error

@router.post("/{session_id}/complete", response_model=DiagnosticSessionResponse)
def complete_diagnostic_session(session_id: int, session_data: DiagnosticSessionNotes, db: Session = Depends(get_db)):
    session_service = DiagnosticSessionService(db)

    try:
        return session_service.complete_session(session_id=session_id, notes=session_data.notes)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error

@router.get("/{session_id}", response_model=DiagnosticSessionResponse)
def get_diagnostic_session(session_id: int, db: Session = Depends(get_db)):
    service = DiagnosticSessionService(db)
    session = service.get_session(session_id)

    if session is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Diagnostic session not found.")

    return session

@router.get("/fault/{fault_id}", response_model=list[DiagnosticSessionResponse])
def get_sessions_by_fault(fault_id: int, db: Session = Depends(get_db)):
    service = DiagnosticSessionService(db)
    return service.get_sessions_by_fault(fault_id)

@router.post("/{session_id}/workflow/start")
def start_workflow(session_id: int, request: WorkflowStartRequest, db: Session = Depends(get_db),):
    service = WorkflowService(db)

    try:
        session = service.start_workflow(session_id=session_id, version_id=request.version_id,)
        return session
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

@router.post("/{session_id}/workflow/advance")
def advance_workflow(session_id: int, request: WorkflowAdvanceRequest, db: Session = Depends(get_db)):
    service = WorkflowService(db)

    try:
        session = service.advance_step(
            session_id=session_id, outcome=request.outcome, observations=request.observations,
            safety_confirmed=request.safety_confirmed
        )
        return session
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error

@router.get("/{session_id}/workflow/current", response_model=WorkflowCurrentResponse)
def get_current_workflow(session_id: int, db: Session = Depends(get_db)):
    service = WorkflowService(db)

    try:
        return service.get_current_workflow(session_id)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error

@router.get("/{session_id}/workflow/history", response_model=WorkflowHistoryResponse)
def get_workflow_history(session_id: int, db: Session = Depends(get_db)):
    service = WorkflowService(db)

    try:
        return service.get_workflow_history(session_id)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error