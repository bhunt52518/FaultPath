from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.fault_service import FaultOccurrenceService
from app.schemas.fault import FaultOccurrenceCreate, FaultOccurrenceResponse




router = APIRouter(prefix="/faults", tags=["Faults"])

@router.post("", response_model=FaultOccurrenceResponse, status_code=status.HTTP_201_CREATED)
def  create_fault(fault_data: FaultOccurrenceCreate,db: Session = Depends(get_db)):
    fault_service = FaultOccurrenceService(db)

    try:
        return fault_service.create_fault(equipment_asset_id=fault_data.equipment_asset_id, alarm_definition_id=fault_data.alarm_definition_id)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error

@router.get("", response_model=list[FaultOccurrenceResponse])
def get_open_faults(db: Session = Depends(get_db)):
    fault_service = FaultOccurrenceService(db)
    return fault_service.get_open_faults()

@router.get("/equipment/{asset_id}", response_model=list[FaultOccurrenceResponse])
def get_faults_by_asset(asset_id: int, db: Session = Depends(get_db)):
    fault_service = FaultOccurrenceService(db)

    try:
        return fault_service.get_faults_by_equipment(asset_id)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error

@router.get("/{fault_id}", response_model=FaultOccurrenceResponse)
def get_fault(fault_id: int, db: Session = Depends(get_db)):
    fault_service = FaultOccurrenceService(db)
    fault = fault_service.get_fault(fault_id)

    if fault is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Fault not found.")

    return fault
