from app.db.session import SessionLocal

from app.models.equipment import EquipmentModel, EquipmentAsset
from app.models.alarm import AlarmDefinition
from app.models.user import User
from app.models.fault import FaultOccurrence
from app.models.diagnostic import DiagnosticSession
from app.models.procedure import (
    TroubleshootingProcedure, ProcedureVersion, DiagnosticStep, DiagnosticTransition,
)
from app.models.step_result import DiagnosticStepResult




def seed_pvd_procedure():
    db = SessionLocal()

    try:
        existing = db.query(TroubleshootingProcedure).filter_by(
            title="PVD Chamber Pressure Fault"
        ).first()

        if existing:
            print(f"Procedure already exists (ID: {existing.id})")
            for version in existing.versions:
                print(f"Procedure version ID: {version.id}")
            return
        procedure = TroubleshootingProcedure(
            title="PVD Chamber Pressure Fault",
            description="Demonstration workflow for recording a chamber pressure fault."
        )

        version = ProcedureVersion(
            version_number=1,
            troubleshooting_procedure=procedure
        )

        step_1 = DiagnosticStep(
            step_number=1,
            instruction="Review the chamber pressure indication and compare it with the approved operating range.",
            procedure_version=version
        )

        step_2 = DiagnosticStep(
            step_number=2,
            instruction="Record the equipment operating state and verify whether the fault indication has cleared.",
            procedure_version=version
        )

        step_3 = DiagnosticStep(
            step_number=3,
            instruction="Document the pressure discrepancy and notify the appropriate maintenance authority.",
            procedure_version=version
        )

        db.add_all([procedure, version, step_1, step_2, step_3])
        db.flush()

        transitions = [
            DiagnosticTransition(
                from_step_id=step_1.id,
                to_step_id=step_2.id,
                outcome="PASS"
            ),
            DiagnosticTransition(
                from_step_id=step_1.id,
                to_step_id=step_3.id,
                outcome="FAIL"
            ),
            DiagnosticTransition(
                from_step_id=step_2.id,
                to_step_id=None,
                outcome="PASS"
            ),
            DiagnosticTransition(
                from_step_id=step_3.id,
                to_step_id=None,
                outcome="FAIL"
            ),
        ]

        db.add_all(transitions)
        db.commit()

        print("PVD demonstration procedure created successfully.")
        print(f"Procedure ID: {procedure.id}")
        print(f"Procedure version ID: {version.id}")

    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    seed_pvd_procedure()