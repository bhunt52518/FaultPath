from sqlalchemy import inspect, select

from app.models.alarm import AlarmDefinition
from app.models.equipment import EquipmentModel, EquipmentAsset
from app.models.enums import AlarmSeverity
from app.models.fault import FaultOccurrence
from app.repositories.alarm_repository import AlarmDefinitionRepository
from app.repositories.equipment_repository import EquipmentModelRepository
from app.repositories.fault_repository import FaultOccurrenceRepository, FaultStatus




def test_create_fault(db_session):
    repository = FaultOccurrenceRepository(db_session)

    equipment = EquipmentModel(manufacturer="Delta", model_name="CNC Model A", description="Test Equipment")
    asset = EquipmentAsset(asset_tag="CNC01", equipment_model=equipment)
    alarm = AlarmDefinition(
        equipment_model=equipment,alarm_code="MOTOR-001", title="Motor Alarm", severity=AlarmSeverity.FAULT,
        description="Test Alarm")

    db_session.add_all([equipment, asset, alarm])
    db_session.commit()

    assert asset.id is not None
    assert alarm.id is not None

    fault_occurrence = FaultOccurrence(equipment_asset_id=asset.id, alarm_definition_id=alarm.id)

    created_fault = repository.create_fault(fault_occurrence)

    state = inspect(created_fault)

    assert state.pending is True

    db_session.commit()

    assert state.persistent is True
    assert fault_occurrence.id is not None
    assert fault_occurrence.equipment_asset_id == asset.id
    assert fault_occurrence.alarm_definition_id == alarm.id
    assert fault_occurrence.status == FaultStatus.OPEN

def test_get_fault_by_id(db_session):
    repository = FaultOccurrenceRepository(db_session)

    equipment = EquipmentModel(manufacturer="Delta", model_name="CNC Model A", description="Test Equipment")
    asset = EquipmentAsset(asset_tag="CNC01", equipment_model=equipment)
    alarm = AlarmDefinition(
        equipment_model=equipment,alarm_code="MOTOR-001", title="Motor Alarm", severity=AlarmSeverity.FAULT,
        description="Test Alarm")

    db_session.add_all([equipment, asset, alarm])
    db_session.commit()

    assert asset.id is not None
    assert alarm.id is not None

    fault_occurrence = FaultOccurrence(equipment_asset_id=asset.id, alarm_definition_id=alarm.id)

    created_fault = repository.create_fault(fault_occurrence)

    db_session.commit()

    retrieved_fault = repository.get_by_id(created_fault.id)

    assert retrieved_fault is not None
    assert retrieved_fault.id == created_fault.id
    assert retrieved_fault.equipment_asset_id == asset.id
    assert retrieved_fault.alarm_definition_id == alarm.id

def test_get_fault_by_id_returns_none(db_session):
    repository = FaultOccurrenceRepository(db_session)
    retrieved_fault = repository.get_by_id(999)

    assert retrieved_fault is None

def test_get_faults_by_equipment_asset(db_session):
    repository = FaultOccurrenceRepository(db_session)

    equipment = EquipmentModel(manufacturer="Delta", model_name="CNC Model A", description="Test Equipment")
    asset_a = EquipmentAsset(asset_tag="CNC01", equipment_model=equipment)
    asset_b = EquipmentAsset(asset_tag="CNC02", equipment_model=equipment)
    alarm = AlarmDefinition(
        equipment_model=equipment,alarm_code="MOTOR-001", title="Motor Alarm", severity=AlarmSeverity.FAULT,
        description="Test Alarm")

    db_session.add_all([equipment, asset_a, asset_b, alarm])
    db_session.commit()

    fault_1 = FaultOccurrence(equipment_asset_id=asset_a.id, alarm_definition_id=alarm.id, status=FaultStatus.RESOLVED)
    fault_2 = FaultOccurrence(equipment_asset_id=asset_a.id, alarm_definition_id=alarm.id)
    fault_3 = FaultOccurrence(equipment_asset_id=asset_b.id, alarm_definition_id=alarm.id)

    created_fault_1 = repository.create_fault(fault_1)
    created_fault_2 = repository.create_fault(fault_2)
    created_fault_3 = repository.create_fault(fault_3)

    db_session.commit()

    created_faults = [fault_1, fault_2]
    created_ids = {fault.id for fault in created_faults}

    retireved_faults = repository.get_by_equipment_id(asset_a.id)
    retrieved_ids = {fault.id for fault in retireved_faults}

    assert len(retireved_faults) == 2
    assert retrieved_ids == created_ids
    assert all(fault.equipment_asset_id == asset_a.id for fault in retireved_faults)

def test_get_by_equipment_id_returns_empty_list(db_session):
    repository = FaultOccurrenceRepository(db_session)

    equipment = EquipmentModel(manufacturer="Delta", model_name="CNC Model A", description="Test Equipment")
    asset = EquipmentAsset(asset_tag="CNC01", equipment_model=equipment)
    alarm = AlarmDefinition(
        equipment_model=equipment,alarm_code="MOTOR-001", title="Motor Alarm", severity=AlarmSeverity.FAULT,
        description="Test Alarm")

    db_session.add_all([equipment, asset, alarm])
    db_session.commit()

    assert asset.id is not None

    retrieved_faults = repository.get_by_equipment_id(asset.id)

    assert retrieved_faults == []

def test_get_open_faults(db_session):
    repository = FaultOccurrenceRepository(db_session)

    equipment = EquipmentModel(manufacturer="Delta", model_name="CNC Model A", description="Test Equipment")
    asset = EquipmentAsset(asset_tag="CNC01", equipment_model=equipment)
    alarm = AlarmDefinition(
        equipment_model=equipment,alarm_code="MOTOR-001", title="Motor Alarm", severity=AlarmSeverity.FAULT,
        description="Test Alarm")

    db_session.add_all([equipment, asset, alarm])
    db_session.commit()

    fault_1 = FaultOccurrence(equipment_asset_id=asset.id, alarm_definition_id=alarm.id, status=FaultStatus.RESOLVED)
    fault_2 = FaultOccurrence(equipment_asset_id=asset.id, alarm_definition_id=alarm.id)
    fault_3 = FaultOccurrence(equipment_asset_id=asset.id, alarm_definition_id=alarm.id, status=FaultStatus.CLOSED)

    repository.create_fault(fault_1)
    repository.create_fault(fault_2)
    repository.create_fault(fault_3)

    db_session.commit()

    created_faults = [fault_1, fault_2]
    created_ids = {fault.id for fault in created_faults}
    created_status = {fault.status for fault in created_faults}

    retireved_faults = repository.get_open_faults()
    retrieved_ids = {fault.id for fault in retireved_faults}
    retrieved_status = {fault.status for fault in retireved_faults}

    assert len(retireved_faults) == 2
    assert retrieved_status == created_status
    assert retrieved_ids == created_ids

def test_get_open_faults_returns_empty_list(db_session):
    repository = FaultOccurrenceRepository(db_session)

    equipment = EquipmentModel(manufacturer="Delta", model_name="CNC Model A", description="Test Equipment")
    asset = EquipmentAsset(asset_tag="CNC01", equipment_model=equipment)
    alarm = AlarmDefinition(
        equipment_model=equipment,alarm_code="MOTOR-001", title="Motor Alarm", severity=AlarmSeverity.FAULT,
        description="Test Alarm")

    db_session.add_all([equipment, asset, alarm])
    db_session.commit()

    closed_fault = FaultOccurrence(equipment_asset_id=asset.id, alarm_definition_id=alarm.id, status=FaultStatus.CLOSED)
    db_session.add(closed_fault)
    db_session.commit()

    assert closed_fault.id is not None

    retrieved_faults = repository.get_open_faults()

    assert retrieved_faults == []





