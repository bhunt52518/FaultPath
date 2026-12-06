from sqlalchemy.orm import Session

from app.models.procedure import TroubleshootingProcedure, ProcedureVersion, DiagnosticStep
from app.repositories.procedure_repository import TroubleshootingProcedureRepository




class TroubleshootingProcedureService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = TroubleshootingProcedureRepository(db)

    def get_procedure_steps(self, version_id: int) -> list[DiagnosticStep]:
        version = self.repository.get_version(version_id)
        if version is None:
            raise ValueError("Procedure version not found.")

        version_steps = self.repository.get_steps(version_id)
        return version_steps

    def get_next_step(self, current_step_id: int, outcome: str) -> DiagnosticStep | None:
        current_step = self.repository.get_step(current_step_id)
        if current_step is None:
            raise ValueError("Current step not found.")
        
        transition = self.repository.get_transition(from_step_id=current_step_id, outcome=outcome)
        if transition is None:
            raise ValueError("No transition found for this outcome.")
        if transition.to_step_id is None:
            return None

        next_step = self.repository.get_step(transition.to_step_id)
        if next_step is None:
            raise ValueError("Next step not found.")

        if current_step.procedure_version_id != next_step.procedure_version_id:
            raise ValueError("Transition crosses procedure versions.")

        return next_step