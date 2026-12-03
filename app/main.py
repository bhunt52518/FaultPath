from fastapi import FastAPI
from app.api.routes.equipment import router as equipment_router
from app.api.routes.alarm import router as alarm_router, equipment_alarm_router
from app.api.routes.fault import router as fault_router
from app.api.routes.diagnostic import router as diagnostic_router
from app.api.routes.user import router as user_router

import app.models.equipment
import app.models.alarm
import app.models.user
import app.models.fault
import app.models.diagnostic




app = FastAPI(title="FaultPath")

app.include_router(equipment_router)
app.include_router(alarm_router)
app.include_router(equipment_alarm_router)
app.include_router(fault_router)
app.include_router(diagnostic_router)
app.include_router(user_router)