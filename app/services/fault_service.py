from sqlalchemy.orm import Session


from app.models.fault import FaultOccurrence
from app.repositories.fault_repository import FaultOccurrenceRepository
from app.repositories.equipment_repository import EquipmentAssetRepository
from app.repositories.alarm_repository import AlarmDefinitionRepository
from app.models.enums import FaultStatus




class FaultOccurrenceService:
    def __init__(self, db: Session):
        self.db = db
        self.fault_repository = FaultOccurrenceRepository(db)
        self.asset_repository = EquipmentAssetRepository(db)
        self.alarm_repository = AlarmDefinitionRepository(db)

    def create_fault(self, equipment_asset_id: int, alarm_definition_id: int) -> FaultOccurrence:
        asset = self.asset_repository.get_by_id(equipment_asset_id)
        alarm = self.alarm_repository.get_by_id(alarm_definition_id)

        if asset is None:
            raise ValueError("Equipment asset not found.")
        if alarm is None:
            raise ValueError("Alarm definition not found.")
        if asset.equipment_model_id != alarm.equipment_model_id:
            raise ValueError("Alarm does not belong to this equipment model.")

        new_fault = FaultOccurrence(equipment_asset_id=asset.id, alarm_definition_id=alarm.id)

        try:
            created_fault = self.fault_repository.create_fault(new_fault)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

        return created_fault

    def get_fault(self, fault_id: int) -> FaultOccurrence | None:
        return self.fault_repository.get_by_id(fault_id)

    def get_faults_by_equipment(self, asset_id: int) -> list[FaultOccurrence]:
        return self.fault_repository.get_by_equipment_id(asset_id)

    def get_open_faults(self) -> list[FaultOccurrence]:
        return self.fault_repository.get_open_faults()



    