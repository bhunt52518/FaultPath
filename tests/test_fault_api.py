import pytest

from fastapi.testclient import TestClient
from sqlalchemy import select

from fastapi.testclient import TestClient

from app.main import app
from app.db.session import get_db
from app.models.equipment import EquipmentModel, EquipmentAsset
from app.models.alarm import AlarmDefinition, AlarmSeverity
from app.models.fault import FaultOccurrence
from app.models.enums import FaultStatus




@pytest.fixture
def client(db_session):

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()

def test_create_fault_success(client, db_session):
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

    response = client.post(
        "/faults",
        json={
            "equipment_asset_id": equipment_asset.id,
            "alarm_definition_id": alarm.id
        }
    )

    assert response.status_code == 201

    response_data = response.json()

    assert response_data["equipment_asset_id"] == equipment_asset.id
    assert response_data["alarm_definition_id"] == alarm.id
    assert response_data["status"] == "OPEN"
    assert response_data["id"] is not None

def test_create_fault_invalid_asset(client):
    response = client.post(
        "/faults",
        json={
            "equipment_asset_id": 999,
            "alarm_definition_id": 999
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Equipment asset not found."

def test_create_fault_wrong_equipment_model(client, db_session):
    equipment_model_a = EquipmentModel(
        manufacturer="Applied Materials",
        model_name="PVD Test Model"
    )

    equipment_model_b = EquipmentModel(
        manufacturer="New Materials",
        model_name="PVD B Test Model"
    )

    equipment_asset = EquipmentAsset(
        equipment_model=equipment_model_a,
        asset_tag="PVD-001"
    )

    alarm = AlarmDefinition(
        equipment_model=equipment_model_b,
        alarm_code="MOTOR-001",
        title="Motor Fault",
        severity=AlarmSeverity.FAULT
    )

    db_session.add_all([equipment_model_a, equipment_model_b, equipment_asset, alarm])
    db_session.commit()

    response = client.post(
        "/faults",
        json={
            "equipment_asset_id": equipment_asset.id,
            "alarm_definition_id": alarm.id
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Alarm does not belong to this equipment model."

def test_get_fault_success(client, db_session):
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
        alarm_definition_id=alarm.id,
    )

    db_session.add(fault)
    db_session.commit()

    response = client.get(f"/faults/{fault.id}")

    assert response.status_code == 200

    response_data = response.json()

    assert response_data["id"] == fault.id
    assert response_data["equipment_asset_id"] == equipment_asset.id
    assert response_data["alarm_definition_id"] == alarm.id
    assert response_data["status"] == "OPEN"

def test_get_fault_not_found(client):
    response = client.get("/faults/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Fault not found."

def test_get_open_faults(client, db_session):
    equipment_model = EquipmentModel(
        manufacturer="Delta",
        model_name="CNC Model A"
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

    fault_a = FaultOccurrence(
        equipment_asset_id=equipment_asset.id,
        alarm_definition_id=alarm.id,
        status=FaultStatus.OPEN
    )
    fault_b = FaultOccurrence(
        equipment_asset_id=equipment_asset.id,
        alarm_definition_id=alarm.id,
        status=FaultStatus.RESOLVED
    )
    fault_c = FaultOccurrence(
        equipment_asset_id=equipment_asset.id,
        alarm_definition_id=alarm.id,
        status=FaultStatus.CLOSED
    )

    db_session.add_all([fault_a, fault_b, fault_c])
    db_session.commit()

    response = client.get("/faults")

    assert response.status_code == 200

    returned_ids = {fault["id"] for fault in response.json()}
    expected_ids = {fault_a.id, fault_b.id}

    assert returned_ids == expected_ids

def test_get_faults_by_equipment(client, db_session):
    equipment_model = EquipmentModel(
        manufacturer="Delta",
        model_name="CNC Model A"
    )
    equipment_asset_a = EquipmentAsset(
        equipment_model=equipment_model,
        asset_tag="PVD-001"
    )
    equipment_asset_b = EquipmentAsset(
        equipment_model=equipment_model,
        asset_tag="PVD-002"
    )
    alarm = AlarmDefinition(
        equipment_model=equipment_model,
        alarm_code="MOTOR-001",
        title="Motor Fault",
        severity=AlarmSeverity.FAULT
    )

    db_session.add_all([
        equipment_model,
        equipment_asset_a,
        equipment_asset_b,
        alarm
    ])
    db_session.commit()

    fault_a = FaultOccurrence(
        equipment_asset_id=equipment_asset_a.id,
        alarm_definition_id=alarm.id
    )
    fault_b = FaultOccurrence(
        equipment_asset_id=equipment_asset_a.id,
        alarm_definition_id=alarm.id
    )
    fault_c = FaultOccurrence(
        equipment_asset_id=equipment_asset_b.id,
        alarm_definition_id=alarm.id
    )

    db_session.add_all([fault_a, fault_b, fault_c])
    db_session.commit()

    response = client.get(f"/faults/equipment/{equipment_asset_a.id}")

    assert response.status_code == 200

    returned_ids = {fault["id"] for fault in response.json()}
    expected_ids = {fault_a.id, fault_b.id}

    assert returned_ids == expected_ids
    assert fault_c.id not in returned_ids