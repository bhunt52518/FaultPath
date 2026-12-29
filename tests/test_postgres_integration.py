import os
import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.models.equipment import EquipmentModel
from app.repositories.equipment_repository import EquipmentModelRepository

from app.models import alarm, diagnostic, fault, procedure, step_result, user
from app.db.session import engine as app_engine
from app.services.equipment_service import EquipmentModelService




@pytest.fixture
def postgres_session():
    if os.getenv("RUN_POSTGRES_TESTS") != "1":
        pytest.skip("PostgreSQL integration tests are disabled.")

    test_url = app_engine.url.set(database="faultpath_test")

    if test_url.get_backend_name() != "postgresql":
        raise RuntimeError("Integration tests require PostgreSQL.")

    if test_url.database != "faultpath_test":
        raise RuntimeError("Refusing to use a non-test database.")

    engine = create_engine(test_url)

    if engine.dialect.name != "postgresql":
        engine.dispose()
        raise RuntimeError("Integration tests require PostgreSQL.")

    with engine.connect() as connection:
        transaction = connection.begin()

        try:
            with Session(bind=connection, join_transaction_mode="create_savepoint") as session:
                yield session
        finally:
            transaction.rollback()

    engine.dispose()

def test_equipment_model_repository_postgres(postgres_session):
    repository = EquipmentModelRepository(postgres_session)
    equipment_model = EquipmentModel(manufacturer="FaultPath Test", model_name="Repository")
    created_equipment_model = repository.create_equipment_model(equipment_model)

    postgres_session.flush()
    model_id = created_equipment_model.id

    postgres_session.expunge_all()
    retieved_equipment_model = repository.get_by_id(model_id)

    assert retieved_equipment_model.id is not None
    assert retieved_equipment_model.manufacturer == created_equipment_model.manufacturer
    assert retieved_equipment_model.model_name == created_equipment_model.model_name

def test_equipment_model_service_postgres(postgres_session):
    service = EquipmentModelService(postgres_session)

    created_equipment_model = service.create_equipment_model(
        manufacturer="FaulthPath Test", model_name="Service Integration Test",
        description="Testing PostgreSQL service transactions"
    )

    model_id = created_equipment_model.id
    retrieved_model = service.get_equipment_model(model_id)

    assert retrieved_model.id is not None
    assert retrieved_model.manufacturer == created_equipment_model.manufacturer
    assert retrieved_model.model_name == created_equipment_model.model_name
    assert retrieved_model.description == created_equipment_model.description