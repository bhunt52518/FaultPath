from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.diagnostic_service import DiagnosticSessionService
from app.schemas.diagnostic import DiagnosticSessionCreate, DiagnosticSessionNotes, DiagnosticSessionResponse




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
