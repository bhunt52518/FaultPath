import pytest
from sqlalchemy import select

from app.models.equipment import EquipmentModel, EquipmentAsset
from app.models.alarm import AlarmDefinition, AlarmSeverity
from app.models.fault import FaultOccurrence
from app.models.user import User, UserRole
from app.models.diagnostic import DiagnosticSession, DiagnosticSessionStatus
from app.models.procedure import TroubleshootingProcedure, ProcedureVersion, DiagnosticStep, DiagnosticTransition
from app.models.step_result import DiagnosticStepResult

from app.services.workflow_service import WorkflowService
from app.services.diagnostic_service import DiagnosticSessionService




@pytest.fixture
def workflow_data(db_session):
    equipment_model = EquipmentModel(manufacturer="Delta", model_name="CNC Model A", description="Test Equipment")
    created_asset = EquipmentAsset(equipment_model=equipment_model, asset_tag="Test Asset")
    created_alarm = AlarmDefinition(
        equipment_model=equipment_model, alarm_code="MOTOR-001", title="Motor Alarm",
        severity=AlarmSeverity.FAULT, description="Test Alarm")

    db_session.add_all([equipment_model, created_asset, created_alarm])
    db_session.commit()

    fault = FaultOccurrence(equipment_asset_id=created_asset.id, alarm_definition_id=created_alarm.id)
    technician = User(username="Bhunt525", display_name="Brent Hunt")

    db_session.add_all([fault, technician])
    db_session.commit()

    procedure = TroubleshootingProcedure(
        title="Test Procedure", description="This is a test."
    )
    version = ProcedureVersion(version_number=1, troubleshooting_procedure=procedure)
    step_1 = DiagnosticStep(
        step_number=1, instruction="If passes go to step 2, else go to step 3", procedure_version=version,
        is_safety_critical=True
    )
    step_2 = DiagnosticStep(
        step_number=2, instruction="It passed.", procedure_version=version)
    step_3 = DiagnosticStep(
        step_number=3, instruction="It failed", procedure_version=version
    )

    db_session.add_all([procedure, version, step_1, step_2, step_3])
    db_session.commit()

    transition_a = DiagnosticTransition(
        from_step_id=step_1.id, to_step_id=step_2.id, outcome="PASS"
    )
    transition_b = DiagnosticTransition(
        from_step_id=step_1.id, to_step_id=step_3.id, outcome="FAIL"
    )
    terminal_pass = DiagnosticTransition(
        from_step_id=step_2.id, to_step_id=None, outcome="PASS"
    )

    terminal_fail = DiagnosticTransition(
        from_step_id=step_3.id, to_step_id=None, outcome="FAIL"
    )

    db_session.add_all([transition_a, transition_b, terminal_pass, terminal_fail])
    db_session.commit()

    diagnostic_session = DiagnosticSession(
        fault_occurrence_id=fault.id, technician_id=technician.id, status=DiagnosticSessionStatus.INPROGRESS, notes="Initial inspection started.")

    db_session.add(diagnostic_session)
    db_session.commit()

    return {
    "session_id": diagnostic_session.id,
    "version_id": version.id,
    "step_1_id": step_1.id,
    "step_2_id": step_2.id,
    "step_3_id": step_3.id
}

def test_start_workflow_invalid_session(db_session):
    service = WorkflowService(db_session)

    with pytest.raises(ValueError, match="Session was not found"):
        service.start_workflow(
            session_id=999,
            version_id=1
        )

def test_start_workflow_success(db_session, workflow_data):
    service = WorkflowService(db_session)

    updated_session = service.start_workflow(
        session_id=workflow_data["session_id"],
        version_id=workflow_data["version_id"]
    )

    assert updated_session.procedure_version_id == workflow_data["version_id"]
    assert updated_session.current_step_id == workflow_data["step_1_id"]
    assert updated_session.status == DiagnosticSessionStatus.INPROGRESS

def test_start_workflow_already_started(db_session, workflow_data):
    service = WorkflowService(db_session)

    service.start_workflow(
        session_id=workflow_data["session_id"],
        version_id=workflow_data["version_id"]
    )

    with pytest.raises(
        ValueError, match="A troubleshooting workflow has already been started"
    ):
        service.start_workflow(
            session_id=workflow_data["session_id"], version_id=workflow_data["version_id"]
        )

def test_advance_step_pass(db_session, workflow_data):
    service = WorkflowService(db_session)

    session = service.start_workflow(
        session_id=workflow_data["session_id"], version_id=workflow_data["version_id"]
    )

    updated_session = service.advance_step(
        session_id=session.id, outcome="pass", observations="Voltage within specifications.",
        safety_confirmed=True
    )

    assert updated_session.current_step_id == workflow_data["step_2_id"]
    assert updated_session.status == DiagnosticSessionStatus.INPROGRESS

    result = db_session.scalar(
        select(DiagnosticStepResult).where(DiagnosticStepResult.diagnostic_session_id == session.id)
    )

    assert result.diagnostic_step_id == workflow_data["step_1_id"]
    assert result.outcome == "PASS"
    assert result.observations == "Voltage within specifications."

    results = db_session.scalars(
        select(DiagnosticStepResult).where(DiagnosticStepResult.diagnostic_session_id == session.id )
    ).all()

    assert len(results) == 1
    result = results[0]

def test_advance_step_fail(db_session, workflow_data):
    service = WorkflowService(db_session)
    session = service.start_workflow(
        session_id=workflow_data["session_id"], version_id=workflow_data["version_id"]
    )

    updated_session = service.advance_step(
        session_id=session.id, outcome="Fail", observations="Voltage below specifications.",
        safety_confirmed=True
    )

    assert updated_session.current_step_id == workflow_data["step_3_id"]
    assert updated_session.status == DiagnosticSessionStatus.INPROGRESS

    result = db_session.scalar(
        select(DiagnosticStepResult).where(DiagnosticStepResult.diagnostic_session_id == session.id)
    )

    assert result.diagnostic_step_id == workflow_data["step_1_id"]
    assert result.outcome == "FAIL"
    assert result.observations == "Voltage below specifications."

def test_advance_step_invalid_outcome(db_session, workflow_data):
    service = WorkflowService(db_session)
    session = service.start_workflow(
        session_id=workflow_data["session_id"], version_id=workflow_data["version_id"]
    )

    with pytest.raises(ValueError, match="Outcome must be PASS or FAIL."):
        updated_session = service.advance_step(
            session_id=session.id, outcome="UNKNOWN", safety_confirmed=True
        )

        assert session.current_step_id == workflow_data["step_1_id"]

        results = db_session.scalars(
            select(DiagnosticStepResult).where(DiagnosticStepResult.diagnostic_session_id == session.id)
        ).all()

        assert len(results) == 0


def test_advance_step_suspended_session(db_session, workflow_data):
    workflow_service = WorkflowService(db_session)
    session_service = DiagnosticSessionService(db_session)

    # Start the troubleshooting workflow
    session = workflow_service.start_workflow(
        session_id=workflow_data["session_id"],
        version_id=workflow_data["version_id"]
    )

    # Suspend the diagnostic session
    session_service.suspend_session(session.id)

    # Attempt to advance while suspended
    with pytest.raises(ValueError, match="Session is not inprogress."):
        workflow_service.advance_step(
            session_id=session.id, outcome="PASS", observations="Attempted while suspended."
        )

    # Verify the session remains suspended at Step 1
    db_session.refresh(session)

    assert session.status == DiagnosticSessionStatus.SUSPENDED
    assert session.current_step_id == workflow_data["step_1_id"]

    # Verify no diagnostic results were saved
    results = db_session.scalars(
        select(DiagnosticStepResult).where(DiagnosticStepResult.diagnostic_session_id == session.id)
    ).all()

    assert len(results) == 0


def test_complete_workflow(db_session, workflow_data):
    service = WorkflowService(db_session)

    session = service.start_workflow(
        session_id=workflow_data["session_id"], version_id=workflow_data["version_id"]
    )

    # Step 1: PASS -> Step 2
    session = service.advance_step(
        session_id=session.id, outcome="PASS", observations="Voltage within specifications.",
        safety_confirmed=True
    )

    assert session.current_step_id == workflow_data["step_2_id"]
    assert session.status == DiagnosticSessionStatus.INPROGRESS

    # Step 2: PASS -> Complete
    session = service.advance_step(
        session_id=session.id,
        outcome="PASS",
        observations="Equipment operation verified."
    )

    assert session.current_step_id is None
    assert session.status == DiagnosticSessionStatus.COMPLETED
    assert session.ended_at is not None

    # Verify both diagnostic results were saved
    results = db_session.scalars(
        select(DiagnosticStepResult).where(
            DiagnosticStepResult.diagnostic_session_id == session.id
        ).order_by(DiagnosticStepResult.id)
    ).all()

    assert len(results) == 2

    assert results[0].diagnostic_step_id == workflow_data["step_1_id"]
    assert results[0].outcome == "PASS"
    assert results[0].observations == "Voltage within specifications."

    assert results[1].diagnostic_step_id == workflow_data["step_2_id"]
    assert results[1].outcome == "PASS"
    assert results[1].observations == "Equipment operation verified."

def test_get_current_workflow_active(db_session, workflow_data):
    service = WorkflowService(db_session)
    session = service.start_workflow(
        session_id=workflow_data["session_id"], version_id=workflow_data["version_id"]
    )
    result = service.get_current_workflow(session.id)

    assert result["session_id"] == session.id
    assert result["procedure_version_id"] == workflow_data["version_id"]
    assert result["status"] == DiagnosticSessionStatus.INPROGRESS
    assert result["current_step"].id == workflow_data["step_1_id"]

def test_get_current_workflow_completed(db_session, workflow_data):
    service = WorkflowService(db_session)
    session = service.start_workflow(
        session_id=workflow_data["session_id"], version_id=workflow_data["version_id"]
    )
    service.advance_step(session_id=session.id, outcome="PASS", safety_confirmed=True)

    assert session.current_step_id == workflow_data["step_2_id"]

    service.advance_step(session_id=session.id, outcome="PASS")

    assert session.current_step_id == None
    assert session.status == DiagnosticSessionStatus.COMPLETED

    result = service.get_current_workflow(session.id)

    assert result["session_id"] == session.id
    assert result["procedure_version_id"] == workflow_data["version_id"]
    assert result["status"] == DiagnosticSessionStatus.COMPLETED
    assert result["current_step"] is None


def test_get_workflow_history(db_session, workflow_data):
    service = WorkflowService(db_session)

    session = service.start_workflow(
        session_id=workflow_data["session_id"], version_id=workflow_data["version_id"]
    )

    service.advance_step(
        session_id=session.id, outcome="PASS", observations="Voltage within specifications.",
        safety_confirmed=True
    )

    service.advance_step(
        session_id=session.id, outcome="PASS", observations="Equipment operation verified."
    )

    history = service.get_workflow_history(session.id)

    assert history["session_id"] == session.id
    assert len(history["results"]) == 2

    first_result = history["results"][0]
    second_result = history["results"][1]

    assert first_result.diagnostic_step_id == workflow_data["step_1_id"]
    assert first_result.outcome == "PASS"
    assert first_result.observations == "Voltage within specifications."

    assert second_result.diagnostic_step_id == workflow_data["step_2_id"]
    assert second_result.outcome == "PASS"
    assert second_result.observations == "Equipment operation verified."

    assert first_result.recorded_at is not None
    assert second_result.recorded_at is not None


def test_get_workflow_history_empty(db_session, workflow_data):
    service = WorkflowService(db_session)

    session = service.start_workflow(
        session_id=workflow_data["session_id"], version_id=workflow_data["version_id"]
    )

    history = service.get_workflow_history(session.id)

    assert history["session_id"] == session.id
    assert history["results"] == []


def test_safety_step_requires_confirmation(db_session, workflow_data):
    service = WorkflowService(db_session)

    session = service.start_workflow(
        session_id=workflow_data["session_id"], version_id=workflow_data["version_id"]
    )

    step = db_session.get(DiagnosticStep, workflow_data["step_1_id"])
    step.is_safety_critical = True
    db_session.commit()

    with pytest.raises(ValueError, match="Safety-critical step requires explicit confirmation."):
        service.advance_step(session_id=session.id, outcome="PASS")

    db_session.refresh(session)

    assert session.current_step_id == workflow_data["step_1_id"]
    assert session.status == DiagnosticSessionStatus.INPROGRESS

    history = service.get_workflow_history(session.id)
    assert history["results"] == []


def test_safety_step_with_confirmation(db_session, workflow_data):
    service = WorkflowService(db_session)

    session = service.start_workflow(
        session_id=workflow_data["session_id"], version_id=workflow_data["version_id"]
    )

    step = db_session.get(DiagnosticStep, workflow_data["step_1_id"])
    step.is_safety_critical = True
    db_session.commit()

    updated_session = service.advance_step(
        session_id=session.id, outcome="PASS", observations="Safety instructions acknowledged.",
        safety_confirmed=True
    )

    assert updated_session.current_step_id == workflow_data["step_2_id"]
    assert updated_session.status == DiagnosticSessionStatus.INPROGRESS

    history = service.get_workflow_history(session.id)

    assert len(history["results"]) == 1
    assert history["results"][0].outcome == "PASS"
    assert history["results"][0].diagnostic_step_id == workflow_data["step_1_id"]

