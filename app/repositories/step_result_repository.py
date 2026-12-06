from sqlalchemy.orm import Session
from sqlalchemy import select

from app.models.step_result import DiagnosticStepResult




class DiagnosticStepResultRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_result(self, result: DiagnosticStepResult) -> DiagnosticStepResult:
        self.db.add(result)
        return result

    def get_results_by_session(self, session_id: int) -> list[DiagnosticStepResult]:
        diagnostic_results = (
            select(DiagnosticStepResult).where(DiagnosticStepResult.diagnostic_session_id == session_id)
            .order_by(DiagnosticStepResult.recorded_at, DiagnosticStepResult.id)
        )

        return list(self.db.scalars(diagnostic_results).all())