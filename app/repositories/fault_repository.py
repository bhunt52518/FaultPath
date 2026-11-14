from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.fault import FaultOccurrence
from app.models.enums import FaultStatus




class FaultOccurrenceRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_fault(self, fault: FaultOccurrence) -> FaultOccurrence:
        self.db.add(fault)
        return  fault

    def get_by_id(self, fault_id: int) -> FaultOccurrence | None:
        return self.db.get(FaultOccurrence, fault_id)

    def get_by_equipment_id(self, equipment_asset_id: int) -> list[FaultOccurrence]:
        faults_by_equipment = select(FaultOccurrence).where(FaultOccurrence.equipment_asset_id == equipment_asset_id)
        return self.db.scalars(faults_by_equipment).all()

    def get_open_faults(self) -> list[FaultOccurrence]:
        faults_by_status = select(FaultOccurrence).where(FaultOccurrence.status != FaultStatus.CLOSED)
        return self.db.scalars(faults_by_status).all()

    