from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.diagnostic import DiagnosticSession, DiagnosticSessionStatus




class DiagnosticSessionRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_session(self, session: DiagnosticSession) -> DiagnosticSession:
        self.db.add(session)

        return session

    def get_by_id(self, session_id: int) -> DiagnosticSession | None:
        return self.db.get(DiagnosticSession, session_id)

    def get_by_fault_id(self, fault_id: int) -> list[DiagnosticSession]:
        sessions_by_fault = select(DiagnosticSession).where(DiagnosticSession.fault_occurrence_id == fault_id)

        return self.db.scalars(sessions_by_fault).all()

    def get_by_technician_id(self, technician_id: int) -> list[DiagnosticSession]:
        sessions_by_technician = select(DiagnosticSession).where(DiagnosticSession.technician_id == technician_id)

        return self.db.scalars(sessions_by_technician).all()