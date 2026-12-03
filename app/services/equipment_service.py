from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.equipment import EquipmentModel, EquipmentAsset
from app.repositories.equipment_repository import EquipmentModelRepository, EquipmentAssetRepository




class EquipmentModelService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = EquipmentModelRepository(db)

    def create_equipment_model(self, manufacturer: str, model_name: str, description: str | None) -> EquipmentModel:
        equipment_model = EquipmentModel(manufacturer=manufacturer, model_name=model_name, description=description)

        try:
            created_equipment_model = self.repository.create_equipment_model(equipment_model)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise
        
        return created_equipment_model

    def get_equipment_model(self, model_id: int) -> EquipmentModel | None:
        return self.repository.get_by_id(model_id)

    def get_all_equipment_models(self) -> list[EquipmentModel]:
        return self.repository.get_all()

class EquipmentAssetService:
    def __init__(self, db: Session):
        self.db = db
        self.asset_repository = EquipmentAssetRepository(db)
        self.model_repository = EquipmentModelRepository(db)

    def create_asset(self, equipment_model_id: int, asset_tag: str, serial_number: str | None = None, location: str | None = None) -> EquipmentAsset:
        equipment_model = self.model_repository.get_by_id(equipment_model_id)

        if equipment_model is None:
            raise ValueError("Equipment model not found.")

        equipment_asset = EquipmentAsset(equipment_model_id=equipment_model_id, asset_tag=asset_tag, serial_number=serial_number, location=location)

        try:
            created_equipment_asset = self.asset_repository.create_asset(equipment_asset)
            self.db.commit()
        except IntegrityError as error:
            self.db.rollback()
            raise ValueError("Asset tag already exists.") from error
        except Exception:
            self.db.rollback()
            raise

        return created_equipment_asset