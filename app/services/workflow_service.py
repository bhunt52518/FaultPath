from sqlalchemy.orm import Session
from datetime import datetime, timezone

from app.models.diagnostic import DiagnosticSession, DiagnosticSessionStatus
from app.models.fault import FaultStatus
from app.models.step_result import DiagnosticStepResult

from app.repositories.diagnostic_repository import DiagnosticSessionRepository
from app.repositories.step_result_repository import DiagnosticStepResultRepository
from app.services.procedure_service import TroubleshootingProcedureService
from app.repositories.procedure_repository import TroubleshootingProcedureRepository
from app.services.fault_service import FaultOccurrenceService



class WorkflowService:
    def __init__(self, db: Session):
        self.db = db
        self.session_repositry = DiagnosticSessionRepository(db)
        self.procedure_service = TroubleshootingProcedureService(db)
        self.procedure_repository = TroubleshootingProcedureRepository(db)
        self.result_repository = DiagnosticStepResultRepository(db)
        self.fault_service = FaultOccurrenceService(db)


    def start_workflow(self, session_id: int, version_id: int) -> DiagnosticSession:
        session = self.session_repositry.get_by_id(session_id)
        if session is None:
            raise ValueError("Session was not found.")
        if session.status != DiagnosticSessionStatus.INPROGRESS:
            raise ValueError("Session is not inprogress.")
        if session.procedure_version_id is not None:
            raise ValueError("A troubleshooting workflow has already been started.")

        session_fault =  self.fault_service.get_fault(session.fault_occurrence_id)
        if session_fault is None:
            raise ValueError("Session fault was not found.")
        if session_fault.status == FaultStatus.CLOSED:
            raise ValueError("Session fault is closed.")

        procedure_steps = self.procedure_service.get_procedure_steps(version_id)
        if not procedure_steps:
            raise ValueError("Procedure has not steps.")

        session.procedure_version_id = version_id
        session.current_step_id = procedure_steps[0].id

        try:
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

        return session

    def advance_step(
            self, session_id: int, outcome: str, observations: str | None = None,
            safety_confirmed: bool = False
        ) -> DiagnosticSession:
        session = self.session_repositry.get_by_id(session_id)
        if session is None:
            raise ValueError("Session was not found.")
        if session.status != DiagnosticSessionStatus.INPROGRESS:
            raise ValueError("Session is not inprogress.")
        if session.procedure_version_id is None:
            raise ValueError("No troubleshooting workflow has been started.")
        if session.current_step_id is None:                
            raise ValueError("Session does not have a current step.")

        session_fault =  self.fault_service.get_fault(session.fault_occurrence_id)
        if session_fault is None:
            raise ValueError("Session fault was not found.")
        if session_fault.status == FaultStatus.CLOSED:
            raise ValueError("Session fault is closed.")


        current_step = self.procedure_repository.get_step(session.current_step_id)
        if current_step is None:
            raise ValueError("Current diagnostic step was not found.")
        if current_step.procedure_version_id != session.procedure_version_id:
            raise ValueError("Current step does not belong to the assinged procedure version.")
        if current_step.is_safety_critical and not safety_confirmed:
            raise ValueError("Safety-critical step requires explicit confirmation.")

        normalized_outcome = outcome.strip().upper()
        if normalized_outcome not in ("PASS", "FAIL"):
            raise ValueError("Outcome must be PASS or FAIL.")

        next_step = self.procedure_service.get_next_step(
            current_step_id=session.current_step_id, outcome=normalized_outcome
        )

        step_result = DiagnosticStepResult(
            diagnostic_session_id=session_id, diagnostic_step_id=session.current_step_id,
            outcome=normalized_outcome, observations=observations
        )

        try:
            self.result_repository.create_result(step_result)

            if next_step is None:
                session.current_step_id = None
                session.status = DiagnosticSessionStatus.COMPLETED
                session.ended_at = datetime.now(timezone.utc)
            else:
                session.current_step_id = next_step.id
            self.db.commit()

        except Exception:
            self.db.rollback()
            raise

        return session

    def get_current_workflow(self, session_id: int):
        session = self.session_repositry.get_by_id(session_id)

        if session is None:
            raise ValueError("Session does not exist.")
        if session.procedure_version_id is None:
            raise ValueError("Workflow has not been started.")
        
        if session.current_step_id is None:
            current_step = None
        else:
            current_step = self.procedure_repository.get_step(
            session.current_step_id
            )
            if current_step is None:
                raise ValueError("Current step not found.")

        if current_step is not None:
            if current_step.procedure_version_id != session.procedure_version_id:
                raise ValueError("Current step does not match session procedure version.")


        return {
            "session_id": session.id,
            "procedure_version_id": session.procedure_version_id,
            "status": session.status,
            "current_step": current_step
        }

    def get_workflow_history(self, session_id: int):
        session = self.session_repositry.get_by_id(session_id)
        if session is None:
            raise ValueError("Session doesn't exist.")

        results = self.result_repository.get_results_by_session(session_id)

        return {"session_id": session.id, "results": results}

