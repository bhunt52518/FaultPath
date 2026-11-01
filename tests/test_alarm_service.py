import pytest

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.models.equipment import EquipmentModel
from app.repositories.equipment_repository import EquipmentModelRepository
from app.services.alarm_service import AlarmDefinitionService
from app.models.alarm import AlarmDefinition
from app.models.enums import AlarmSeverity




def test_create_alarm_success(db_session):
    equipment_repository = EquipmentModelRepository(db_session)

    equipment_model = EquipmentModel(manufacturer="Delta", model_name="CNC Model A", description="Test Equipment")
    equipment_repository.create_equipment_model(equipment_model)
    db_session.commit()

    service = AlarmDefinitionService(db_session)

    created_alarm = service.create_alarm(
        equipment_model_id=equipment_model.id, alarm_code="MOTOR-001", title="Motor Alarm",
        severity=AlarmSeverity.FAULT, description="Test Alarm")

    assert created_alarm.id is not None
    assert created_alarm.equipment_model_id == equipment_model.id
    assert created_alarm.alarm_code == "MOTOR-001"
    assert created_alarm.severity == AlarmSeverity.FAULT

def test_create_alarm_invalid_equipment_model(db_session):
    service = AlarmDefinitionService(db_session)

    with pytest.raises(ValueError, match="Equipment model not found."):
        created_alarm = service.create_alarm(
            equipment_model_id=999, alarm_code="MOTOR-001", title="Motor Alarm",
            severity=AlarmSeverity.FAULT, description="Test Alarm")

    assert db_session.scalars(select(AlarmDefinition)).all() == []

def test_create_alarm_duplicate_code(db_session):
    equipment_repository = EquipmentModelRepository(db_session)
    equipment_model = EquipmentModel(manufacturer="Delta", model_name="CNC Model A", description="Test Equipment")
    equipment_repository.create_equipment_model(equipment_model)
    db_session.commit()

    service = AlarmDefinitionService(db_session)
    service.create_alarm(equipment_model_id=equipment_model.id, alarm_code="MOTOR-001", title="Motor Alarm",
        severity=AlarmSeverity.FAULT, description="Test Alarm")


    with pytest.raises(IntegrityError):
        service.create_alarm(equipment_model_id=equipment_model.id, alarm_code="MOTOR-001", title="Motor Alarm",
            severity=AlarmSeverity.FAULT, description="Test Alarm")

    assert len(db_session.scalars(select(AlarmDefinition)).all()) == 1

def test_get_alarm_success(db_session):
    equipment_repository = EquipmentModelRepository(db_session)
    equipment_model = EquipmentModel(manufacturer="Delta", model_name="CNC Model A", description="Test Equipment")
    equipment_repository.create_equipment_model(equipment_model)
    db_session.commit()

    service = AlarmDefinitionService(db_session)
    created_alarm = service.create_alarm(equipment_model_id=equipment_model.id, alarm_code="MOTOR-001", title="Motor Alarm",
        severity=AlarmSeverity.FAULT, description="Test Alarm")

    retrieved_alarm = service.get_alarm(created_alarm.id)

    assert retrieved_alarm is not None
    assert retrieved_alarm.id == created_alarm.id
    assert retrieved_alarm.alarm_code == created_alarm.alarm_code
    assert retrieved_alarm.equipment_model_id == equipment_model.id

def test_get_alarm_not_found(db_session):
    service = AlarmDefinitionService(db_session)
    retrieved_alarm = service.get_alarm(999)

    assert retrieved_alarm is None

def test_get_alarms_by_equipment_model(db_session):
    equipment_repository = EquipmentModelRepository(db_session)

    equipment_model_a = EquipmentModel(manufacturer="Delta", model_name="CNC Model A", description="Test Equipment")
    equipment_repository.create_equipment_model(equipment_model_a)

    equipment_model_b = EquipmentModel(manufacturer="Zero", model_name="CNC Model B", description="Test Equipment")
    equipment_repository.create_equipment_model(equipment_model_b)
    db_session.commit()

    service = AlarmDefinitionService(db_session)
    created_alarm_1 = service.create_alarm(equipment_model_id=equipment_model_a.id, alarm_code="MOTOR-001", 
        title="Motor Alarm", severity=AlarmSeverity.FAULT, description="Test Alarm")
    created_alarm_2 = service.create_alarm(equipment_model_id=equipment_model_a.id, alarm_code="TEMP-001", 
        title="Temp Alarm", severity=AlarmSeverity.FAULT, description="Test Alarm")
    created_alarm_3 = service.create_alarm(equipment_model_id=equipment_model_b.id, alarm_code="PRESS-001",
        title="Pressure Alarm", severity=AlarmSeverity.FAULT, description="Test Alarm")

    model_a_alarms = [created_alarm_1, created_alarm_2]
    model_a_alarms_id = {alarm.id for alarm in model_a_alarms}

    retrieved_alarms = service.get_alarms_by_equipment_model(equipment_model_a.id)
    retrieved_alarms_id = {alarm.id for alarm in retrieved_alarms}
    retrieved_alarm_codes = {code.alarm_code for code in retrieved_alarms}

    assert len(retrieved_alarms) == 2
    assert retrieved_alarms_id == model_a_alarms_id
    assert retrieved_alarm_codes == {"MOTOR-001", "TEMP-001"}
    assert all(alarm.equipment_model_id == equipment_model_a.id for alarm in retrieved_alarms)

def test_get_alarms_by_equipment_model_empty(db_session):
    equipment_repository = EquipmentModelRepository(db_session)
    service = AlarmDefinitionService(db_session)

    equipment_model_a = EquipmentModel(manufacturer="Delta", model_name="CNC Model A", description="Test Equipment")
    equipment_repository.create_equipment_model(equipment_model_a)
    db_session.commit()

    retrieved_alarms = service.get_alarms_by_equipment_model(equipment_model_a.id)

    assert equipment_model_a.id is not None
    assert retrieved_alarms == []