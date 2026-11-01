from fastapi import FastAPI
from app.api.equipment import router as equipment_router
from app.api.alarm import router as alarm_router, equipment_alarm_router




app = FastAPI(title="FaultPath")

app.include_router(equipment_router)
app.include_router(alarm_router)
app.include_router(equipment_alarm_router)