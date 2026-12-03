import pytest

from app.models.equipment import EquipmentModel, EquipmentAsset
from app.models.alarm import AlarmDefinition, AlarmSeverity
from app.models.fault import FaultOccurrence, FaultStatus
from app.models.user import User, UserRole
from app.models.diagnostic import DiagnosticSession, DiagnosticSessionStatus

from app.services.diagnostic_service import DiagnosticSessionService
from app.repositories.diagnostic_repository import DiagnosticSessionRepository




def test_start_session_success(db_session):
    equipment_model = EquipmentModel(manufacturer="Delta", model_name="CNC Model A", description="Test Equipment")
    created_asset = EquipmentAsset(equipment_model=equipment_model, asset_tag="Test Asset")
    created_alarm = AlarmDefinition(
        equipment_model=equipment_model, alarm_code="MOTOR-001", title="Motor Alarm",
        severity=AlarmSeverity.FAULT, description="Test Alarm")

    db_session.add_all([equipment_model, created_asset, created_alarm])
    db_session.commit()

    fault = FaultOccurrence(equipment_asset_id=created_asset.id, alarm_definition_id=created_alarm.id)
    technician = User(username="TestUser", display_name="Test User", role=UserRole.TECHNICIAN)

    db_session.add_all([fault, technician])
    db_session.commit()

    service = DiagnosticSessionService(db_session)

    created_session = service.start_session(
        fault_id=fault.id,
        technician_id=technician.id,
        notes="Initial inspection started."
    )

    assert created_session.id is not None
    assert created_session.fault_occurrence_id == fault.id
    assert created_session.technician_id == technician.id
    assert created_session.status == DiagnosticSessionStatus.INPROGRESS
    assert created_session.notes == "Initial inspection started."

def test_start_session_invalid_fault(db_session):
    service = DiagnosticSessionService(db_session)

    with pytest.raises(ValueError, match="Fault not found"):
        service.start_session(
            fault_id=999,
            technician_id=999
        )

def test_start_session_invalid_technician(db_session):
    equipment_model = EquipmentModel(
        manufacturer="Applied Materials",
        model_name="PVD Test Model"
    )
    equipment_asset = EquipmentAsset(
        equipment_model=equipment_model,
        asset_tag="PVD-001"
    )
    alarm = AlarmDefinition(
        equipment_model=equipment_model,
        alarm_code="MOTOR-001",
        title="Motor Fault",
        severity=AlarmSeverity.FAULT
    )

    db_session.add_all([equipment_model, equipment_asset, alarm])
    db_session.commit()

    fault = FaultOccurrence(
        equipment_asset_id=equipment_asset.id,
        alarm_definition_id=alarm.id
    )

    db_session.add(fault)
    db_session.commit()

    service = DiagnosticSessionService(db_session)

    with pytest.raises(ValueError, match="Technician not found."):
        service.start_session(
            fault_id=fault.id,
            technician_id=999
        )

def test_start_session_closed_fault(db_session):
    equipment_model = EquipmentModel(
        manufacturer="Applied Materials",
        model_name="PVD Test Model"
    )
    equipment_asset = EquipmentAsset(
        equipment_model=equipment_model,
        asset_tag="PVD-001"
    )
    alarm = AlarmDefinition(
        equipment_model=equipment_model,
        alarm_code="MOTOR-001",
        title="Motor Fault",
        severity=AlarmSeverity.FAULT
    )

    technician = User(
        username="tech001",
        display_name="Test Technician",
        role=UserRole.TECHNICIAN,
        is_active=True
    )

    db_session.add_all([
        equipment_model,
        equipment_asset,
        alarm,
        technician
    ])
    db_session.commit()

    fault = FaultOccurrence(
        equipment_asset_id=equipment_asset.id,
        alarm_definition_id=alarm.id,
        status=FaultStatus.CLOSED
    )

    db_session.add(fault)
    db_session.commit()


    service = DiagnosticSessionService(db_session)

    with pytest.raises(ValueError, match="Fault is closed."):
        service.start_session(
            fault_id=fault.id,
            technician_id=technician.id
        )

def test_suspend_session_success(db_session):
    equipment_model = EquipmentModel(manufacturer="Applied Materials", model_name="PVD Test Model")
    equipment_asset = EquipmentAsset(equipment_model=equipment_model, asset_tag="PVD-001")
    alarm = AlarmDefinition(equipment_model=equipment_model, alarm_code="MOTOR-001", title="Motor Fault", severity=AlarmSeverity.FAULT)
    technician = User(username="tech001", display_name="Test Technician", role=UserRole.TECHNICIAN, is_active=True)

    db_session.add_all([equipment_model, equipment_asset, alarm, technician])
    db_session.commit()

    fault = FaultOccurrence(
        equipment_asset_id=equipment_asset.id, alarm_definition_id=alarm.id, status=FaultStatus.OPEN)

    db_session.add(fault)
    db_session.commit()

    service = DiagnosticSessionService(db_session)

    created_session = service.start_session(fault_id=fault.id, technician_id=technician.id, notes="Initial inspection completed.")

    updated_session = service.suspend_session(session_id=created_session.id, notes="Awaiting replacement component.")

    assert updated_session.status == DiagnosticSessionStatus.SUSPENDED
    assert "Initial inspection completed." in updated_session.notes
    assert "Awaiting replacement component." in updated_session.notes

def test_resume_session_success(db_session):
    equipment_model = EquipmentModel(manufacturer="Applied Materials", model_name="PVD Test Model")
    equipment_asset = EquipmentAsset(equipment_model=equipment_model, asset_tag="PVD-001")
    alarm = AlarmDefinition(equipment_model=equipment_model, alarm_code="MOTOR-001", title="Motor Fault", severity=AlarmSeverity.FAULT)
    technician = User(username="tech001", display_name="Test Technician", role=UserRole.TECHNICIAN, is_active=True)

    db_session.add_all([equipment_model, equipment_asset, alarm, technician])
    db_session.commit()

    fault = FaultOccurrence(
        equipment_asset_id=equipment_asset.id, alarm_definition_id=alarm.id, status=FaultStatus.OPEN)

    db_session.add(fault)
    db_session.commit()

    service = DiagnosticSessionService(db_session)

    created_session = service.start_session(fault_id=fault.id, technician_id=technician.id, notes="Initial inspection completed.")
    service.suspend_session(session_id=created_session.id, notes="Waiting for replacement parts.")

    resumed_session = service.resume_session(created_session.id)

    assert resumed_session.status == DiagnosticSessionStatus.INPROGRESS
    assert "Initial inspection completed." in resumed_session.notes
    assert "Waiting for replacement parts." in resumed_session.notes

def test_complete_session_success(db_session):
    equipment_model = EquipmentModel(manufacturer="Applied Materials", model_name="PVD Test Model")
    equipment_asset = EquipmentAsset(equipment_model=equipment_model, asset_tag="PVD-001")
    alarm = AlarmDefinition(equipment_model=equipment_model, alarm_code="MOTOR-001", title="Motor Fault", severity=AlarmSeverity.FAULT)
    technician = User(username="tech001", display_name="Test Technician", role=UserRole.TECHNICIAN, is_active=True)

    db_session.add_all([equipment_model, equipment_asset, alarm, technician])
    db_session.commit()

    fault = FaultOccurrence(
        equipment_asset_id=equipment_asset.id, alarm_definition_id=alarm.id, status=FaultStatus.OPEN)

    db_session.add(fault)
    db_session.commit()

    service = DiagnosticSessionService(db_session)

    created_session = service.start_session(fault_id=fault.id, technician_id=technician.id, notes="Initial inspection.")
    completed_session = service.complete_session(session_id=created_session.id, notes="Repair verified.")

    assert completed_session.status == DiagnosticSessionStatus.COMPLETED
    assert completed_session.ended_at is not None
    assert "Initial inspection" in completed_session.notes
    assert "Repair verified." in completed_session.notes
    assert fault.status == FaultStatus.OPEN

