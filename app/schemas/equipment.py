from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import EquipmentStatus




class EquipmentModelCreate(BaseModel):

    manufacturer: str = Field(min_length=1, max_length=100)
    model_name: str = Field(min_length=1, max_length=100)
    description: str | None = None

class EquipmentModelResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    manufacturer: str = Field(min_length=1, max_length=100)
    model_name: str = Field(min_length=1, max_length=100)
    description: str | None = None
    created_at: datetime

class EquipmentAssetCreate(BaseModel):
    equipment_model_id: int = Field(gt=0)
    asset_tag: str = Field(min_length=1, max_length=100)
    serial_number: str | None = Field(default=None)
    location: str | None = Field(default=None)

class EquipmentAssetResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    equipment_model_id: int
    asset_tag: str
    serial_number: str | None = None
    location: str | None = None
    status: EquipmentStatus
    installed_at: datetime | None = None