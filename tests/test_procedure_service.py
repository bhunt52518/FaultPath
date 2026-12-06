import pytest

from app.models.procedure import TroubleshootingProcedure, ProcedureVersion, DiagnosticStep, DiagnosticTransition
from app.services.procedure_service import TroubleshootingProcedureService




@pytest.fixture
def procedure_data(db_session):
    procedure = TroubleshootingProcedure(
        title="Test Procedure", description="This is a test."
    )
    procedure_b = TroubleshootingProcedure(
        title="Test Procedure 2", description="Still a test."
    )
    version = ProcedureVersion(version_number=1, troubleshooting_procedure=procedure)
    version_b = ProcedureVersion(version_number=2, troubleshooting_procedure=procedure_b)
    step_1 = DiagnosticStep(
        step_number=1, instruction="If passes go to step 2, else go to step 3", procedure_version=version
    )
    step_2 = DiagnosticStep(
        step_number=2, instruction="It passed.", procedure_version=version)
    step_3 = DiagnosticStep(
        step_number=3, instruction="It failed", procedure_version=version
    )
    step_1_b = DiagnosticStep(
        step_number=1, instruction="Wrong version.", procedure_version=version_b
    )

    db_session.add_all([procedure, procedure_b, version, version_b, step_1, step_2, step_3, step_1_b])
    db_session.commit()

    transition_a = DiagnosticTransition(
        from_step_id=step_1.id, to_step_id=step_2.id, outcome="PASS"
    )
    transition_b = DiagnosticTransition(
        from_step_id=step_1.id, to_step_id=step_3.id, outcome="FAIL"
    )
    transition_c = DiagnosticTransition(
        from_step_id=step_1.id, to_step_id=step_1_b.id, outcome="CROSS_VERSION"
    )

    db_session.add_all([transition_a, transition_b, transition_c])
    db_session.commit()

    return {
        "procedure_id": procedure.id, "version_id": version.id, "version_b_id": version_b.id,"step_1_id": step_1.id,
        "step_2_id": step_2.id, "step_3_id": step_3.id, "step_1_b_id": step_1_b.id
    }

def test_get_next_step_pass(db_session, procedure_data):
    service = TroubleshootingProcedureService(db_session)

    next_step = service.get_next_step(
        current_step_id=procedure_data["step_1_id"], outcome="PASS"
    )

    assert next_step.id == procedure_data["step_2_id"]

def test_get_next_step_fail(db_session, procedure_data):
    service = TroubleshootingProcedureService(db_session)

    next_step = service.get_next_step(
        current_step_id=procedure_data["step_1_id"], outcome="FAIL"
    )

    assert next_step.id == procedure_data["step_3_id"]

def test_get_next_step_invailid_outcome(db_session, procedure_data):
    service = TroubleshootingProcedureService(db_session)

    with pytest.raises(ValueError, match="No transition found for this outcome."):
        next_step = service.get_next_step(
            current_step_id=procedure_data["step_1_id"], outcome="UNKNOWN"
        )

def test_get_next_step_invailid_step(db_session, procedure_data):
    service = TroubleshootingProcedureService(db_session)

    with pytest.raises(ValueError, match = "Current step not found."):
        next_step = service.get_next_step(
            current_step_id=999, outcome="PASS"
        )

def test_get_next_step_version_mismatch(db_session, procedure_data):
    service = TroubleshootingProcedureService(db_session)

    with pytest.raises(ValueError, match="Transition crosses procedure versions."):
        next_step = service.get_next_step(
            current_step_id=procedure_data["step_1_id"], outcome="CROSS_VERSION"
        )