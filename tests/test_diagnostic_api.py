
import pytest

from fastapi.testclient import TestClient
from app.models.equipment import EquipmentModel, EquipmentAsset
from app.models.alarm import AlarmDefinition, AlarmSeverity
from app.models.fault import FaultOccurrence
from app.models.user import User, UserRole

from app.main import app
from app.db.session import get_db


@pytest.fixture
def client(db_session):

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()

@pytest.fixture
def diagnostic_data(db_session):
    """Create the records needed for diagnostic API testing."""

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
        alarm_definition_id=alarm.id
    )

    db_session.add(fault)
    db_session.commit()

    return {
        "fault_id": fault.id,
        "technician_id": technician.id
    }


def test_start_diagnostic_session(client, diagnostic_data):
    response = client.post(
        "/diagnostics",
        json={
            "fault_id": diagnostic_data["fault_id"],
            "technician_id": diagnostic_data["technician_id"],
            "notes": "Initial inspection."
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] is not None
    assert data["fault_occurrence_id"] == diagnostic_data["fault_id"]
    assert data["technician_id"] == diagnostic_data["technician_id"]
    assert data["status"] == "INPROGRESS"
    assert data["notes"] == "Initial inspection."
    assert data["started_at"] is not None
    assert data["ended_at"] is None


def test_diagnostic_session_lifecycle(client, diagnostic_data):
    # Start a diagnostic session.
    response = client.post(
        "/diagnostics",
        json={
            "fault_id": diagnostic_data["fault_id"],
            "technician_id": diagnostic_data["technician_id"],
            "notes": "Initial inspection."
        }
    )

    assert response.status_code == 201

    session_id = response.json()["id"]
    started_at = response.json()["started_at"]

    # Suspend the session.
    response = client.post(
        f"/diagnostics/{session_id}/suspend",
        json={"notes": "Waiting for replacement parts."}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "SUSPENDED"
    assert "Initial inspection." in response.json()["notes"]
    assert "Waiting for replacement parts." in response.json()["notes"]

    # Resume the session.
    response = client.post(
        f"/diagnostics/{session_id}/resume"
    )

    assert response.status_code == 200
    assert response.json()["status"] == "INPROGRESS"
    assert response.json()["started_at"] == started_at

    # Complete the session.
    response = client.post(
        f"/diagnostics/{session_id}/complete",
        json={"notes": "Motor inspection completed."}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "COMPLETED"
    assert data["ended_at"] is not None

    assert "Initial inspection." in data["notes"]
    assert "Waiting for replacement parts." in data["notes"]
    assert "Motor inspection completed." in data["notes"]

    # Verify the final state is persisted.
    response = client.get(f"/diagnostics/{session_id}")

    assert response.status_code == 200
    assert response.json()["status"] == "COMPLETED"
    assert response.json()["notes"] == data["notes"]


def test_get_diagnostic_session(client, diagnostic_data):
    create_response = client.post(
        "/diagnostics",
        json={
            "fault_id": diagnostic_data["fault_id"],
            "technician_id": diagnostic_data["technician_id"],
            "notes": "Inspecting motor."
        }
    )

    assert create_response.status_code == 201

    session_id = create_response.json()["id"]

    response = client.get(f"/diagnostics/{session_id}")

    assert response.status_code == 200
    assert response.json()["id"] == session_id
    assert response.json()["notes"] == "Inspecting motor."


def test_get_diagnostic_session_not_found(client):
    response = client.get("/diagnostics/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Diagnostic session not found."


def test_get_sessions_by_fault(client, diagnostic_data):
    session_ids = set()

    for note in ["First inspection.", "Second inspection."]:
        response = client.post(
            "/diagnostics",
            json={
                "fault_id": diagnostic_data["fault_id"],
                "technician_id": diagnostic_data["technician_id"],
                "notes": note
            }
        )

        assert response.status_code == 201
        session_ids.add(response.json()["id"])

    response = client.get(
        f"/diagnostics/fault/{diagnostic_data['fault_id']}"
    )

    assert response.status_code == 200

    returned_ids = {
        session["id"]
        for session in response.json()
    }

    assert returned_ids == session_ids


def test_resume_session_invalid_status(client, diagnostic_data):
    response = client.post(
        "/diagnostics",
        json={
            "fault_id": diagnostic_data["fault_id"],
            "technician_id": diagnostic_data["technician_id"],
            "notes": "Initial inspection."
        }
    )

    assert response.status_code == 201

    session_id = response.json()["id"]

    # Attempt to resume a session that is already INPROGRESS.
    response = client.post(
        f"/diagnostics/{session_id}/resume"
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Diagnostic session is not suspended."
    )
