import pytest
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.models.equipment import EquipmentModel, EquipmentAsset
from app.models.alarm import AlarmDefinition
from app.models.fault import FaultOccurrence
from app.models.user import User
from app.models.diagnostic import DiagnosticSession
from app.models.enums import FaultStatus, AlarmSeverity, EquipmentStatus, DiagnosticSessionStatus



def test_fault_occurrence_can_reference_equipment_and_alarm(db_session):
    equipment = EquipmentModel(manufacturer="Delta", model_name="CNC Model A", description=None)
    alarm = AlarmDefinition(alarm_code="MOTOR-001", title="Motor Drive Fault", severity=AlarmSeverity.FAULT, equipment_model=equipment)
    asset = EquipmentAsset(asset_tag="CNC01", serial_number=None, location=None, status=EquipmentStatus.ACTIVE, installed_at=None, equipment_model=equipment)

    db_session.add(equipment)
    db_session.commit()

    asset_id = asset.id
    alarm_id = alarm.id

    fault_occurrence = FaultOccurrence(equipment_asset_id=asset_id, alarm_definition_id=alarm_id)

    db_session.add(fault_occurrence)
    db_session.commit()

    assert fault_occurrence.id is not None
    assert fault_occurrence.equipment_asset_id == asset_id
    assert fault_occurrence.alarm_definition_id == alarm_id
    assert isinstance(fault_occurrence.opened_at, datetime)
    assert fault_occurrence.status == FaultStatus.OPEN

def test_fault_occurrence_can_have_multiple_diagnostic_sessions(db_session):
    equipment = EquipmentModel(manufacturer="Delta", model_name="CNC Model A", description=None)
    alarm = AlarmDefinition(alarm_code="MOTOR-001", title="Motor Drive Fault", severity=AlarmSeverity.FAULT, equipment_model=equipment)
    asset = EquipmentAsset(asset_tag="CNC01", serial_number=None, location=None, status=EquipmentStatus.ACTIVE, installed_at=None, equipment_model=equipment)
    user = User(username="bhunt52518", display_name="Brent Hunt")

    db_session.add(equipment)
    db_session.add(user)
    db_session.commit()

    asset_id = asset.id
    alarm_id = alarm.id

    fault_occurrence = FaultOccurrence(equipment_asset_id=asset_id, alarm_definition_id=alarm_id)
    db_session.add(fault_occurrence)
    db_session.commit()

    diagnostic_session_1 = DiagnosticSession(fault_occurrence=fault_occurrence, technician=user)
    diagnostic_session_2 = DiagnosticSession(fault_occurrence=fault_occurrence, technician=user)

    db_session.add(diagnostic_session_2)
    db_session.add(diagnostic_session_1)
    db_session.commit()

    created_fault = db_session.get(FaultOccurrence, fault_occurrence.id)

    assert fault_occurrence.id is not None
    assert diagnostic_session_1.id is not None
    assert diagnostic_session_2.id is not None
    assert len(created_fault.sessions) == 2
    assert diagnostic_session_1.fault_occurrence_id == fault_occurrence.id
    assert diagnostic_session_2.fault_occurrence_id == fault_occurrence.id
    assert isinstance(diagnostic_session_1.started_at, datetime)
    assert isinstance(diagnostic_session_2.started_at, datetime)

def test_fault_occurence_rejects_no_asset(db_session):
    equipment = EquipmentModel(manufacturer="Delta", model_name="CNC Model A", description=None)
    alarm = AlarmDefinition(alarm_code="MOTOR-001", title="Motor Drive Fault", severity=AlarmSeverity.FAULT, equipment_model=equipment)

    db_session.add(equipment)
    db_session.commit()

    alarm_id = alarm.id

    fault_occurence = FaultOccurrence(equipment_asset_id=999, alarm_definition_id=alarm_id)

    db_session.add(fault_occurence)
    with pytest.raises(IntegrityError):
        db_session.commit()

    db_session.rollback()
    faults = db_session.scalars(select(FaultOccurrence)).all()

    assert faults == []

def test_second_fault_occurence_can_link_to_closed_fault(db_session):
    equipment = EquipmentModel(manufacturer="Delta", model_name="CNC Model A", description=None)
    alarm = AlarmDefinition(alarm_code="MOTOR-001", title="Motor Drive Fault", severity=AlarmSeverity.FAULT, equipment_model=equipment)
    asset = EquipmentAsset(asset_tag="CNC01", serial_number=None, location=None, status=EquipmentStatus.ACTIVE, installed_at=None, equipment_model=equipment)

    db_session.add(equipment)
    db_session.commit()

    asset_id = asset.id
    alarm_id = alarm.id

    closed_fault_occurrence = FaultOccurrence(equipment_asset_id=asset_id, alarm_definition_id=alarm_id, status=FaultStatus.CLOSED)

    db_session.add(closed_fault_occurrence)
    db_session.commit()

    closed_fault_id = closed_fault_occurrence.id

    new_fault_occurrence = FaultOccurrence(equipment_asset_id=asset_id, alarm_definition_id=alarm_id, previous_occurrence_id=closed_fault_id)

    db_session.add(new_fault_occurrence)
    db_session.commit()

    assert new_fault_occurrence.id is not None
    assert new_fault_occurrence.previous_occurrence_id == closed_fault_id

    assert closed_fault_occurrence.status == FaultStatus.CLOSED
    assert new_fault_occurrence.status == FaultStatus.OPEN

    assert new_fault_occurrence.equipment_asset_id == closed_fault_occurrence.equipment_asset_id
    assert new_fault_occurrence.alarm_definition_id == closed_fault_occurrence.alarm_definition_id

    assert new_fault_occurrence.previous_occurrence is closed_fault_occurrence

    assert new_fault_occurrence in closed_fault_occurrence.recurrences

def test_multiple_technicians_same_fault(db_session):
    equipment = EquipmentModel(manufacturer="Delta", model_name="CNC Model A", description=None)
    alarm = AlarmDefinition(alarm_code="MOTOR-001", title="Motor Drive Fault", severity=AlarmSeverity.FAULT, equipment_model=equipment)
    asset = EquipmentAsset(asset_tag="CNC01", serial_number=None, location=None, status=EquipmentStatus.ACTIVE, installed_at=None, equipment_model=equipment)
    user = User(username="bhunt52518", display_name="Brent Hunt")
    user_a = User(username="mclark44", display_name="Mike Clark")

    db_session.add(equipment)
    db_session.add(user)
    db_session.add(user_a)
    db_session.commit()

    asset_id = asset.id
    alarm_id = alarm.id

    new_fault_occurrence = FaultOccurrence(equipment_asset_id=asset_id, alarm_definition_id=alarm_id)
    diagnostic_session_a = DiagnosticSession(fault_occurrence=new_fault_occurrence, technician=user, notes="Initial troubleshooting completed")
    diagnostic_session_b = DiagnosticSession(fault_occurrence=new_fault_occurrence, technician=user_a, notes="Continued troubleshooting on next shift")

    db_session.add(new_fault_occurrence)
    db_session.commit()

    diagnostic_sessions = db_session.scalars(select(DiagnosticSession)).all()

    tech_ids = {session.technician_id for session in diagnostic_sessions}

    assert len(tech_ids) == 2
    assert {user.id, user_a.id} == tech_ids
    assert diagnostic_session_a.fault_occurrence_id == diagnostic_session_b.fault_occurrence_id
    assert diagnostic_session_a.notes == "Initial troubleshooting completed"
    assert diagnostic_session_b.notes == "Continued troubleshooting on next shift"
