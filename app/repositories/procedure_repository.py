from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.procedure import TroubleshootingProcedure, ProcedureVersion, DiagnosticStep, DiagnosticTransition




class TroubleshootingProcedureRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_procedure(self, procedure_id: int) -> TroubleshootingProcedure | None:
        return self.db.get(TroubleshootingProcedure, procedure_id)

    def get_versions(self, procedure_id: int) -> list[ProcedureVersion]:
        versions_by_procedure_id = (
            select(ProcedureVersion).where(ProcedureVersion.procedure_id == procedure_id)
            .order_by(ProcedureVersion.version_number.desc()))
        return self.db.scalars(versions_by_procedure_id).all()

    def get_version(self, version_id: int) -> ProcedureVersion | None:
        return self.db.get(ProcedureVersion, version_id)

    def get_steps(self, version_id: int) -> list[DiagnosticStep]:
        version_steps = (
            select(DiagnosticStep).where(DiagnosticStep.procedure_version_id == version_id)
            .order_by(DiagnosticStep.step_number))
        return self.db.scalars(version_steps).all()

    def get_step(self, step_id: int) -> DiagnosticStep | None:
        return self.db.get(DiagnosticStep, step_id)

    def get_transition(self, from_step_id: int, outcome: str) -> DiagnosticTransition | None:
        step_transition = select(DiagnosticTransition).where(
            DiagnosticTransition.from_step_id == from_step_id,
            DiagnosticTransition.outcome == outcome
        )
        return self.db.scalars(step_transition).first()