import pytest
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.models.equipment import EquipmentModel, EquipmentAsset
from app.services.equipment_service import EquipmentModelService, EquipmentAssetService
from app.models.enums import EquipmentStatus
from app.repositories.equipment_repository import EquipmentAssetRepository




def test_create_equipment_model_success(db_session):
    service=EquipmentModelService(db_session)
    created_equipment_model = service.create_equipment_model(manufacturer="Delta", model_name="CNC Model A", description=None)

    assert created_equipment_model.id is not None
    assert isinstance(created_equipment_model.created_at, datetime)

    new_equipment_model = db_session.get(EquipmentModel, created_equipment_model.id)

    assert new_equipment_model is not None
    assert new_equipment_model is created_equipment_model
    assert new_equipment_model.manufacturer == "Delta"
    assert new_equipment_model.model_name == "CNC Model A"

def test_create_equipment_model_rollback_on_failure(db_session):
    service = EquipmentModelService(db_session)

    with pytest.raises(IntegrityError):
        service.create_equipment_model(manufacturer=None, model_name="CNC Model A", description=None)

    equipment_models = db_session.scalars(select(EquipmentModel)).all()

    assert equipment_models == []

def test_create_equipment_asset_success(db_session):
    equipment_service = EquipmentModelService(db_session)
    created_equipment_model = equipment_service.create_equipment_model(manufacturer="Delta", model_name="CNC Model A", description=None)

    asset_service = EquipmentAssetService(db_session)
    created_asset = asset_service.create_asset(
        equipment_model_id=created_equipment_model.id, asset_tag="Main", serial_number="A123")

    assert created_asset.id is not None
    assert created_asset.equipment_model_id == created_equipment_model.id
    assert created_asset.asset_tag == "Main"
    assert created_asset.serial_number == "A123"
    assert created_asset.status == EquipmentStatus.ACTIVE

    asset_repository = EquipmentAssetRepository(db_session)
    retrieved_asset = asset_repository.get_by_id(created_asset.id)

    assert retrieved_asset is not None
    assert retrieved_asset.asset_tag == "Main"

def test_create_equipment_asset_invalid_model(db_session):
    asset_service = EquipmentAssetService(db_session)

    with pytest.raises(ValueError, match="Equipment model not found."):
        created_asset = asset_service.create_asset(
            equipment_model_id=999, asset_tag="Main", serial_number="A123")

    equipment_assets = db_session.scalars(select(EquipmentAsset)).all()

    assert equipment_assets == []

def test_create_equipment_asset_duplicate_tag(db_session):
    equipment_service = EquipmentModelService(db_session)
    created_equipment_model = equipment_service.create_equipment_model(manufacturer="Delta", model_name="CNC Model A", description=None)

    asset_service = EquipmentAssetService(db_session)
    created_asset = asset_service.create_asset(
        equipment_model_id=created_equipment_model.id, asset_tag="PVD-001", serial_number="A123")

    assert created_asset.id is not None

    with pytest.raises(ValueError):
        duplicate_asset = asset_service.create_asset(
            equipment_model_id=created_equipment_model.id, asset_tag="PVD-001", serial_number="A23")

    retrieved_asset = db_session.get(EquipmentAsset, created_asset.id)

    assert retrieved_asset is not None
    assert retrieved_asset.asset_tag == "PVD-001"

    

