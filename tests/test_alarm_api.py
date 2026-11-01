import pytest

from fastapi.testclient import TestClient

from app.main import app
from app.db.session import get_db
from app.services.alarm_service import AlarmSeverity




@pytest.fixture
def client(db_session):

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()

def test_create_alarm_success(client):
    response = client.post(
        "/equipment/models",
        json={
            "manufacturer": "Delta",
            "model_name": "CNC Model A",
            "description": "Test Equipment"
        }
    )
    assert response.status_code == 201

    equipment_model_id = response.json()["id"]

    alarm_response = client.post(
        "/alarms",
        json={
            "equipment_model_id": equipment_model_id,
            "alarm_code": "TEMP-001",
            "title": "Temp Fault",
            "severity": AlarmSeverity.FAULT,
            "description": "Test Alarm"
        }
    )

    assert alarm_response.status_code == 201
    assert alarm_response.json()["id"] is not None
    assert alarm_response.json()["alarm_code"] == "TEMP-001"
    assert alarm_response.json()["equipment_model_id"] == equipment_model_id
    assert alarm_response.json()["severity"] == AlarmSeverity.FAULT
    assert alarm_response.json()["description"] == "Test Alarm"

def test_create_alarm_invalid_equipment_model(client):
    alarm_response = client.post(
        "/alarms",
        json={
            "equipment_model_id": 999,
            "alarm_code": "TEMP-001",
            "title": "Temp Fault",
            "severity": AlarmSeverity.FAULT,
            "description": "Test Alarm"
        }
    )

    assert alarm_response.status_code == 404
    assert alarm_response.json()["detail"] == "Equipment model not found."

def test_create_duplicate_alarm_code(client):
    response = client.post(
        "/equipment/models",
        json={
            "manufacturer": "Delta",
            "model_name": "CNC Model A",
            "description": "Test Equipment"
        }
    )
    assert response.status_code == 201

    equipment_model_id = response.json()["id"]
    alarm_data = {
            "equipment_model_id": equipment_model_id,
            "alarm_code": "TEMP-001",
            "title": "Temp Fault",
            "severity": AlarmSeverity.FAULT,
            "description": "Test Alarm"
        }

    first_response = client.post("/alarms", json=alarm_data)
    assert first_response.status_code == 201

    duplicate_response = client.post("/alarms", json=alarm_data)
    assert duplicate_response.status_code == 409
    assert duplicate_response.json()["detail"] == "An alarm with this code already exists for this equipment model."

def test_get_alarm_success(client):
    response = client.post(
        "/equipment/models",
        json={
            "manufacturer": "Delta",
            "model_name": "CNC Model A",
            "description": "Test Equipment"
        }
    )
    assert response.status_code == 201
    equipment_model_id = response.json()["id"]

    alarm_response = client.post(
        "/alarms",
        json={
            "equipment_model_id": equipment_model_id,
            "alarm_code": "TEMP-001",
            "title": "Temp Fault",
            "severity": AlarmSeverity.FAULT,
            "description": "Test Alarm"
        }
    )
    assert alarm_response.status_code == 201
    alarm_id = alarm_response.json()["id"]

    alarm_get_response = client.get(f"/alarms/{alarm_id}")
    assert alarm_get_response.status_code == 200
    assert alarm_get_response.json()["id"] == alarm_id
    assert alarm_get_response.json()["alarm_code"] == "TEMP-001"
    assert alarm_get_response.json()["equipment_model_id"] == equipment_model_id

def test_get_alarm_not_found(client):
    response = client.get("/alarms/9999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Alarm not found."

def test_get_alarm_invalid_id(client):
    response = client.get("/alarms/abc")
    assert response.status_code == 422

def test_get_alarms_by_equipment_model(client):
    equipment_response_1 = client.post(
        "/equipment/models",
        json={
            "manufacturer": "Delta",
            "model_name": "CNC Model A",
            "description": "Test Equipment"
        }
    )
    assert equipment_response_1.status_code == 201
    model_a_id = equipment_response_1.json()["id"]

    equipment_response_2 = client.post(
        "/equipment/models",
        json={
            "manufacturer": "Diamond",
            "model_name": "Saw",
            "description": "Test Equipment"
        }
    )
    assert equipment_response_2.status_code == 201
    model_b_id = equipment_response_2.json()["id"]

    alarm_response_1 = client.post(
        "/alarms",
        json={
            "equipment_model_id": model_a_id,
            "alarm_code": "TEMP-001",
            "title": "Temp Fault",
            "severity": AlarmSeverity.FAULT,
            "description": "Test Alarm"
        }
    )
    assert alarm_response_1.status_code == 201

    alarm_response_2 = client.post(
        "/alarms",
        json={
            "equipment_model_id": model_a_id,
            "alarm_code": "PRESS-001",
            "title": "Pressure Fault",
            "severity": AlarmSeverity.FAULT,
            "description": "Test Alarm"
        }
    )
    assert alarm_response_2.status_code == 201

    alarm_response_3 = client.post(
        "/alarms",
        json={
            "equipment_model_id": model_b_id,
            "alarm_code": "MOTOR-001",
            "title": "Motor Fault",
            "severity": AlarmSeverity.FAULT,
            "description": "Test Alarm"
        }
    )
    assert alarm_response_3.status_code == 201

    retrieved_alarms = client.get(f"/equipment/models/{model_a_id}/alarms")
    alarm_codes = {alarm["alarm_code"] for alarm in retrieved_alarms.json()}

    assert retrieved_alarms.status_code == 200
    assert len(alarm_codes) == 2
    assert alarm_codes == {"PRESS-001", "TEMP-001"}
    assert all(
        alarm["equipment_model_id"] == model_a_id
        for alarm in retrieved_alarms.json()
    )

def test_get_alarms_by_equipment_model_empty(client):
    response = client.post(
        "/equipment/models",
        json={
            "manufacturer": "Delta",
            "model_name": "CNC Model A",
            "description": "Test Equipment"
        }
    )
    assert response.status_code == 201
    model_a_id = response.json()["id"]

    retrieved_alarms = client.get(f"/equipment/models/{model_a_id}/alarms")

    assert retrieved_alarms.status_code == 200
    assert retrieved_alarms.json() == []