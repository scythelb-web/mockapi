from pathlib import Path
from fastapi import APIRouter
from fastapi.responses import HTMLResponse, JSONResponse
from app.database import get_logs, clear_logs, count_logs
from app.mock_engine import toggle_error, get_route_status

router = APIRouter(tags=["dashboard"])

_DASHBOARD_HTML = (Path(__file__).parent.parent / "templates" / "dashboard.html").read_text()


@router.get("/", response_class=HTMLResponse)
async def dashboard():
    return HTMLResponse(_DASHBOARD_HTML)


@router.get("/api/routes")
async def api_routes():
    return {"routes": get_route_status()}


@router.post("/api/routes/{path:path}/toggle-error")
async def api_toggle_error(path: str):
    result = toggle_error("/" + path)
    return result


@router.get("/api/logs")
async def api_logs(limit: int = 50):
    logs = get_logs(limit=limit)
    total = count_logs()
    return {"logs": logs, "total": total}


@router.delete("/api/logs")
async def api_clear_logs():
    clear_logs()
    return {"status": "ok"}
