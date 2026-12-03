from sqlalchemy.orm import Session
from datetime import datetime, timezone

from app.models.diagnostic import DiagnosticSession, DiagnosticSessionStatus
from app.models.fault import FaultStatus
from app.models.user import User

from app.repositories.diagnostic_repository import DiagnosticSessionRepository
from app.repositories.fault_repository import FaultOccurrenceRepository



class DiagnosticSessionService:
    def __init__(self, db: Session):
        self.db = db
        self.session_repository = DiagnosticSessionRepository(db)
        self.fault_repository = FaultOccurrenceRepository(db)

    def start_session(self, fault_id: int, technician_id: int, notes: str | None = None) -> DiagnosticSession:
        fault = self.fault_repository.get_by_id(fault_id)
        technician = self.db.get(User, technician_id)

        if fault is None:
            raise ValueError("Fault not found.")
        if technician is None:
            raise ValueError("Technician not found.")
        if technician.is_active is False:
            raise ValueError("Technician is inactive.")
        if fault.status == FaultStatus.CLOSED:
            raise ValueError("Fault is closed.")

        new_session = DiagnosticSession(
            fault_occurrence_id=fault.id, technician_id=technician.id, notes=notes, status=DiagnosticSessionStatus.INPROGRESS)

        try:
            created_session = self.session_repository.create_session(new_session)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

        return created_session 

    def suspend_session(self, session_id: int, notes: str | None = None) -> DiagnosticSession:
        retrieved_session = self.session_repository.get_by_id(session_id)

        if retrieved_session is None:
            raise ValueError("Diagnostic session not found.")
        if retrieved_session.status != DiagnosticSessionStatus.INPROGRESS:
            raise ValueError("Diagnostic session not in progess.")

        retrieved_session.status = DiagnosticSessionStatus.SUSPENDED

        if notes:
            retrieved_session.notes = (
                f"{retrieved_session.notes}\n{notes}"
                if retrieved_session.notes
                else notes
            )

        try:
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

        return retrieved_session

    def resume_session(self, session_id: int) -> DiagnosticSession:
        retrieved_session = self.session_repository.get_by_id(session_id)

        if retrieved_session is None:
            raise ValueError("Diagnostic session not found.")
        if retrieved_session.status != DiagnosticSessionStatus.SUSPENDED:
            raise ValueError("Diagnostic session is not suspended.")

        retrieved_fault = self.fault_repository.get_by_id(retrieved_session.fault_occurrence_id)

        if retrieved_fault is None:
            raise ValueError("Fault is not found.")
        if retrieved_fault.status == FaultStatus.CLOSED:
            raise ValueError("Fault has already been closed.")

        retrieved_session.status = DiagnosticSessionStatus.INPROGRESS

        try:
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

        return retrieved_session

    def complete_session(self, session_id: int, notes: str | None = None) -> DiagnosticSession:
        retrieved_session = self.session_repository.get_by_id(session_id)

        if retrieved_session is None:
            raise ValueError("Diagnostic session not found.")
        if retrieved_session.status != DiagnosticSessionStatus.INPROGRESS:
            raise ValueError("Diagnostic session is not inprogress.")

        retrieved_fault = self.fault_repository.get_by_id(retrieved_session.fault_occurrence_id)

        if retrieved_fault is None:
            raise ValueError("Fault is not found.")
        if retrieved_fault.status == FaultStatus.CLOSED:
            raise ValueError("Fault has already been closed.")

        if notes:
            retrieved_session.notes = (
                f"{retrieved_session.notes}\n{notes}"
                if retrieved_session.notes
                else notes
            )

        retrieved_session.ended_at = datetime.now(timezone.utc)

        retrieved_session.status = DiagnosticSessionStatus.COMPLETED

        try:
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

        return retrieved_session

    def get_session(self, session_id: int) -> DiagnosticSession | None:
        return self.session_repository.get_by_id(session_id)

    def get_sessions_by_fault(self, fault_id: int) -> list[DiagnosticSession]:
        return self.session_repository.get_by_fault_id(fault_id)


        