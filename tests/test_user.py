import pytest
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.models.equipment import EquipmentModel, EquipmentAsset
from app.models.alarm import AlarmDefinition
from app.models.fault import FaultOccurrence
from app.models.diagnostic import DiagnosticSession
from app.models.user import User
from app.models.enums import FaultStatus, AlarmSeverity, EquipmentStatus, DiagnosticSessionStatus, UserRole




def test_create_user(db_session):
    user = User(username="Bhunt525", display_name="Brent Hunt")

    db_session.add(user)
    db_session.commit()

    assert user.id is not None
    assert user.role == UserRole.TECHNICIAN
    assert user.is_active == True
    assert isinstance(user.created_at, datetime)