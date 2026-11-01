from sqlalchemy.orm import Session

from app.models.alarm import AlarmDefinition
from app.models.enums import AlarmSeverity
from app.repositories.alarm_repository import AlarmDefinitionRepository
from app.repositories.equipment_repository import EquipmentModelRepository




class AlarmDefinitionService:
    def __init__(self, db: Session):
        self.db = db
        self.alarm_repository = AlarmDefinitionRepository(db)
        self.equipment_repository = EquipmentModelRepository(db)

    def create_alarm(
            self, equipment_model_id: int, alarm_code: str, title: str, severity: AlarmSeverity,
            description: str | None) -> AlarmDefinition:

        equipment_model = self.equipment_repository.get_by_id(equipment_model_id)

        if equipment_model is None:
            raise ValueError("Equipment model not found.")

        alarm = AlarmDefinition(
            equipment_model=equipment_model, alarm_code=alarm_code,
            title=title, severity=severity, description=description)

        try:
            created_alarm = self.alarm_repository.create_alarm(alarm)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

        return created_alarm

    def get_alarm(self, alarm_id: int) -> AlarmDefinition | None:
        return self.alarm_repository.get_by_id(alarm_id)

    def get_alarms_by_equipment_model(self, model_id: int) -> list[AlarmDefinition]:
        return self.alarm_repository.get_by_equipment_model(model_id)
        