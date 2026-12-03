from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

from app.models.user import UserRole




class UserCreate(BaseModel):
    username: str = Field(min_length=1, max_length=50)
    display_name: str = Field(min_length=1, max_length=100)
    role: UserRole = Field(default=UserRole.TECHNICIAN)

class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    display_name: str
    role: UserRole
    is_active: bool
    created_at: datetime