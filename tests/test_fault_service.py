import pytest

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy import inspect, select
from unittest.mock import patch

from app.models.alarm import AlarmDefinition
from app.models.equipment import EquipmentModel, EquipmentAsset
from app.models.enums import AlarmSeverity, FaultStatus
from app.models.fault import FaultOccurrence
from app.services.fault_service import FaultOccurrenceService





def test_create_fault_success(db_session):
    equipment_model = EquipmentModel(manufacturer="Delta", model_name="CNC Model A", description="Test Equipment")
    created_asset = EquipmentAsset(equipment_model=equipment_model, asset_tag="Test Asset")
    created_alarm = AlarmDefinition(
        equipment_model=equipment_model, alarm_code="MOTOR-001", title="Motor Alarm",
        severity=AlarmSeverity.FAULT, description="Test Alarm")

    db_session.add_all([equipment_model, created_asset, created_alarm])
    db_session.commit()

    service = FaultOccurrenceService(db_session)

    created_fault = service.create_fault(equipment_asset_id=created_asset.id, alarm_definition_id=created_alarm.id)

    assert created_fault is not None
    assert created_fault.id is not None
    assert created_fault.equipment_asset_id == created_asset.id
    assert created_fault.alarm_definition_id == created_alarm.id
    assert created_fault.status == FaultStatus.OPEN

def test_create_fault_invalid_asset(db_session):
    equipment_model = EquipmentModel(manufacturer="Delta", model_name="CNC Model A", description="Test Equipment")
    created_alarm = AlarmDefinition(
        equipment_model=equipment_model, alarm_code="MOTOR-001", title="Motor Alarm",
        severity=AlarmSeverity.FAULT, description="Test Alarm")

    db_session.add_all([equipment_model, created_alarm])
    db_session.commit()

    service = FaultOccurrenceService(db_session)

    with pytest.raises(ValueError, match="Equipment asset not found."):
        service.create_fault(equipment_asset_id=999, alarm_definition_id=created_alarm.id)

def test_create_fault_invalid_alarm(db_session):
    equipment_model = EquipmentModel(manufacturer="Delta", model_name="CNC Model A", description="Test Equipment")
    created_asset = EquipmentAsset(equipment_model=equipment_model, asset_tag="Test Asset")


    db_session.add_all([equipment_model, created_asset])
    db_session.commit()

    service = FaultOccurrenceService(db_session)

    with pytest.raises(ValueError, match="Alarm definition not found."):
        service.create_fault(equipment_asset_id=created_asset.id, alarm_definition_id=999)

def test_create_fault_wrong_equipment_model(db_session):
    equipment_model_a = EquipmentModel(manufacturer="Delta", model_name="CNC Model A", description="Test Equipment")
    equipment_model_b = EquipmentModel(manufacturer="Crew", model_name="CNC Model B", description="Test")
    created_asset = EquipmentAsset(equipment_model=equipment_model_a, asset_tag="Test Asset")
    created_alarm = AlarmDefinition(
        equipment_model=equipment_model_b, alarm_code="MOTOR-001", title="Motor Alarm",
        severity=AlarmSeverity.FAULT, description="Test Alarm")

    db_session.add_all([equipment_model_a, equipment_model_b, created_asset, created_alarm])
    db_session.commit()

    service = FaultOccurrenceService(db_session)

    with pytest.raises(ValueError, match="Alarm does not belong to this equipment model."):
        service.create_fault(equipment_asset_id=created_asset.id, alarm_definition_id=created_alarm.id)

    saved_faults = db_session.scalars(select(FaultOccurrence)).all()

    assert saved_faults == []

def test_create_fault_rollback_on_failure(db_session):
    equipment_model = EquipmentModel(manufacturer="Delta", model_name="CNC Model A", description="Test Equipment")
    created_asset = EquipmentAsset(equipment_model=equipment_model, asset_tag="Test Asset")
    created_alarm = AlarmDefinition(
        equipment_model=equipment_model, alarm_code="MOTOR-001", title="Motor Alarm",
        severity=AlarmSeverity.FAULT, description="Test Alarm")

    db_session.add_all([equipment_model, created_asset, created_alarm])
    db_session.commit()

    service = FaultOccurrenceService(db_session)

    with patch.object(db_session, "commit", side_effect=IntegrityError("Simulated commit failure", None, None)):
        with patch.object(db_session, "rollback", wraps=db_session.rollback) as mock_rollback:
            with pytest.raises(IntegrityError): 
                service.create_fault(equipment_asset_id=created_asset.id, alarm_definition_id=created_alarm.id)
                mock_rollback.assert_called_once()

    saved_faults = db_session.scalars(select(FaultOccurrence)).all()

    assert saved_faults == []

def test_get_fault_success(db_session):
    equipment_model = EquipmentModel(manufacturer="Delta", model_name="CNC Model A", description="Test Equipment")
    created_asset = EquipmentAsset(equipment_model=equipment_model, asset_tag="Test Asset")
    created_alarm = AlarmDefinition(
        equipment_model=equipment_model, alarm_code="MOTOR-001", title="Motor Alarm",
        severity=AlarmSeverity.FAULT, description="Test Alarm")

    db_session.add_all([equipment_model, created_asset, created_alarm])
    db_session.commit()

    service = FaultOccurrenceService(db_session)

    created_fault = service.create_fault(equipment_asset_id=created_asset.id, alarm_definition_id=created_alarm.id)

    assert created_fault.id is not None

    retrieved_fault = service.get_fault(created_fault.id)

    assert retrieved_fault is not None
    assert retrieved_fault.id == created_fault.id
    assert retrieved_fault.equipment_asset_id == created_asset.id
    assert retrieved_fault.alarm_definition_id == created_alarm.id

def test_get_fault_not_found(db_session):
    service = FaultOccurrenceService(db_session)
    retrieved_fault = service.get_fault(999)

    assert retrieved_fault is None

def test_get_faults_by_equipment(db_session):
    equipment_model = EquipmentModel(manufacturer="Delta", model_name="CNC Model A", description="Test Equipment")
    created_asset_a = EquipmentAsset(equipment_model=equipment_model, asset_tag="Test Asset")
    created_asset_b = EquipmentAsset(equipment_model=equipment_model, asset_tag="Test Asset B")
    created_alarm = AlarmDefinition(
        equipment_model=equipment_model, alarm_code="MOTOR-001", title="Motor Alarm",
        severity=AlarmSeverity.FAULT, description="Test Alarm")

    db_session.add_all([equipment_model, created_alarm, created_asset_a, created_asset_b])
    db_session.commit()

    service = FaultOccurrenceService(db_session)

    fault_a = service.create_fault(equipment_asset_id=created_asset_a.id, alarm_definition_id=created_alarm.id)
    fault_b = service.create_fault(equipment_asset_id=created_asset_a.id, alarm_definition_id=created_alarm.id)
    service.create_fault(equipment_asset_id=created_asset_b.id, alarm_definition_id=created_alarm.id)

    created_faults = [fault_a, fault_b]
    created_ids = {fault.id for fault in created_faults}

    retrieved_faults = service.get_faults_by_equipment(created_asset_a.id)
    retrieved_ids = {fault.id for fault in retrieved_faults}

    assert len(retrieved_faults) == 2
    assert created_ids == retrieved_ids

def test_get_faults_by_equipment_returns_empty_list(db_session):
    equipment_model = EquipmentModel(manufacturer="Delta", model_name="CNC Model A", description="Test Equipment")
    created_asset_a = EquipmentAsset(equipment_model=equipment_model, asset_tag="Test Asset")

    db_session.add_all([equipment_model, created_asset_a])
    db_session.commit()

    service = FaultOccurrenceService(db_session)
    retrieved_faults = service.get_faults_by_equipment(created_asset_a.id)

    assert retrieved_faults == []

def test_get_open_faults(db_session):
    equipment_model = EquipmentModel(manufacturer="Delta", model_name="CNC Model A", description="Test Equipment")
    created_asset_a = EquipmentAsset(equipment_model=equipment_model, asset_tag="Test Asset")
    created_alarm = AlarmDefinition(
        equipment_model=equipment_model, alarm_code="MOTOR-001", title="Motor Alarm",
        severity=AlarmSeverity.FAULT, description="Test Alarm")

    db_session.add_all([equipment_model, created_asset_a, created_alarm])
    db_session.commit()

    service = FaultOccurrenceService(db_session)

    fault_a = service.create_fault(equipment_asset_id=created_asset_a.id, alarm_definition_id=created_alarm.id)
    fault_b = service.create_fault(equipment_asset_id=created_asset_a.id, alarm_definition_id=created_alarm.id)
    fault_c = service.create_fault(equipment_asset_id=created_asset_a.id, alarm_definition_id=created_alarm.id)

    fault_a.status = FaultStatus.RESOLVED
    fault_b.status = FaultStatus.CLOSED

    open_faults = [fault_a, fault_c]
    open_ids = {fault.id for fault in open_faults}

    retrieved_faults = service.get_open_faults()
    retrieved_ids = {fault.id for fault in retrieved_faults}

    assert len(retrieved_faults) == 2
    assert open_ids == retrieved_ids

def test_get_open_faults_returns_empty_list(db_session):
    equipment_model = EquipmentModel(manufacturer="Delta", model_name="CNC Model A", description="Test Equipment")
    created_asset_a = EquipmentAsset(equipment_model=equipment_model, asset_tag="Test Asset")
    created_alarm = AlarmDefinition(
        equipment_model=equipment_model, alarm_code="MOTOR-001", title="Motor Alarm",
        severity=AlarmSeverity.FAULT, description="Test Alarm")

    db_session.add_all([equipment_model, created_asset_a, created_alarm])
    db_session.commit()

    service = FaultOccurrenceService(db_session)

    closed_fault = service.create_fault(equipment_asset_id=created_asset_a.id, alarm_definition_id=created_alarm.id)
    closed_fault.status = FaultStatus.CLOSED
    db_session.commit()

    retrieved_faults = service.get_open_faults()

    assert retrieved_faults == []

