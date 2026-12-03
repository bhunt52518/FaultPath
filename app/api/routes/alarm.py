from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.db.session import get_db
from app.services.alarm_service import AlarmDefinitionService
from app.schemas.alarm import AlarmDefinitionCreate, AlarmDefinitionResponse




router = APIRouter(prefix="/alarms", tags=["Alarms"])
equipment_alarm_router = APIRouter(prefix="/equipment/models", tags=["Alarms"])

@router.post("", response_model=AlarmDefinitionResponse, status_code=status.HTTP_201_CREATED)
def create_alarm(create_alarm_definition: AlarmDefinitionCreate, session: Session=Depends(get_db)):
    alarm_service = AlarmDefinitionService(session)
    try:
        return alarm_service.create_alarm(
           equipment_model_id=create_alarm_definition.equipment_model_id,
           alarm_code=create_alarm_definition.alarm_code, title=create_alarm_definition.title,
           severity=create_alarm_definition.severity, description=create_alarm_definition.description
        )
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="An alarm with this code already exists for this equipment model.")

@router.get("/{alarm_id}", response_model=AlarmDefinitionResponse)
def get_alarm(alarm_id: int, session: Session=Depends(get_db)):
    alarm_service = AlarmDefinitionService(session)
    alarm = alarm_service.get_alarm(alarm_id)

    if alarm is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alarm not found.")

    return alarm

@equipment_alarm_router.get("/{model_id}/alarms", response_model=list[AlarmDefinitionResponse])
def get_alarms_by_equipment_model(model_id: int, session: Session=Depends(get_db)):
    alarm_service = AlarmDefinitionService(session)
    alarms_by_equipment_model = alarm_service.get_alarms_by_equipment_model(model_id)

    return alarms_by_equipment_model
