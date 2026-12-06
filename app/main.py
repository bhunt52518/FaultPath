from fastapi import FastAPI
from fastapi import Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Depends

from sqlalchemy.orm import Session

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

from app.db.session import get_db

from app.services.workflow_service import WorkflowService




app = FastAPI(title="FaultPath")
app.mount("/static", StaticFiles(directory="app/static"), name="static")

templates = Jinja2Templates(directory="app/templates")

app.include_router(equipment_router)
app.include_router(alarm_router)
app.include_router(equipment_alarm_router)
app.include_router(fault_router)
app.include_router(diagnostic_router)
app.include_router(user_router)

@app.get("/technician", response_class=HTMLResponse)
def technician_page(request: Request, session_id: int | None = None, db: Session = Depends(get_db)):
    workflow = None
    error = None
    history = None
    workflow_not_started = False

    if session_id is not None:
        service = WorkflowService(db)

        try:
            workflow = service.get_current_workflow(session_id)
            history = service.get_workflow_history(session_id)
        except ValueError as exc:
            if str(exc) == "Workflow has not been started.":
                workflow_not_started = True
            else:
                error = str(exc)

    return templates.TemplateResponse(
        request=request,
        name="workflow.html",
        context={
            "page_title": "FaultPath Technician Dashboard",
            "session_id": session_id,
            "workflow": workflow,
            "error": error,
            "history": history,
            "workflow_not_started": workflow_not_started
        }
    )