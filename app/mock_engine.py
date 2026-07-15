import json
import re
import time
import logging
from pathlib import Path
from fastapi import APIRouter, Request, Response
from app.config import CONFIG_FILE
from app.database import log_request

logger = logging.getLogger(__name__)

# State
_routes = []          # list of route dicts
_router = APIRouter() # dynamic router for mock endpoints
_error_modes = {}     # path -> bool, force error responses


def load_routes():
    global _routes, _error_modes
    path = Path(CONFIG_FILE)
    if not path.exists():
        logger.warning(f"Config file not found: {CONFIG_FILE}. Creating default.")
        path.write_text(json.dumps({
            "routes": [
                {"method": "GET", "path": "/api/health", "response": {"status": "ok"}},
                {"method": "GET", "path": "/api/users", "response": [
                    {"id": 1, "name": "Alice", "email": "alice@example.com"},
                    {"id": 2, "name": "Bob", "email": "bob@example.com"}
                ]},
                {"method": "GET", "path": "/api/users/:id", "response": {"id": 1, "name": "Alice", "email": "alice@example.com"}},
                {"method": "POST", "path": "/api/users", "status": 201, "response": {"id": 3, "created": True}},
                {"method": "DELETE", "path": "/api/users/:id", "status": 204, "response": None}
            ],
            "latency_ms": 0
        }, indent=2))

    with open(path) as f:
        config = json.load(f)

    _routes = config.get("routes", [])
    _error_modes = {}

    # Register each route dynamically
    for i, route in enumerate(_routes):
        _register_route(route, i)


def _register_route(route: dict, idx: int):
    method = route["method"].upper()
    path = route["path"]
    status = route.get("status", 200)
    response = route.get("response", {})

    # Convert :param to {param} for FastAPI
    fastapi_path = re.sub(r":(\w+)", r"{\1}", path)

    # Build a closure that captures the route config
    async def handler(request: Request, _method=method, _path=path,
                      _status=status, _response=response, _route=route):
        latency = route.get("latency_ms", 0) or 0
        if latency > 0:
            time.sleep(latency / 1000)

        # Check error mode
        if _error_modes.get(_path, False):
            err_status = route.get("error_status", 500)
            err_body = route.get("error_response", {"error": "mock error"})
            body = json.dumps(err_body) if err_body else ""
            await _log(request, _method, _path, err_status, body)
            return Response(content=body, status_code=err_status,
                          media_type="application/json")

        body = json.dumps(_response) if _response is not None else ""
        await _log(request, _method, _path, _status, body)
        return Response(content=body, status_code=_status,
                      media_type="application/json")

    # Register on the dynamic router
    _router.add_api_route(fastapi_path, handler, methods=[method],
                          name=f"mock_{idx}")


async def _log(request: Request, method: str, path: str, status: int, body: str):
    try:
        req_body = ""
        try:
            req_body = (await request.body()).decode("utf-8", errors="replace")
        except Exception:
            pass
        log_request(method, path, dict(request.headers), req_body, status, body)
    except Exception as e:
        logger.warning(f"Failed to log request: {e}")


def toggle_error(path: str) -> dict:
    _error_modes[path] = not _error_modes.get(path, False)
    return {"path": path, "error_mode": _error_modes[path]}


def get_route_status() -> list[dict]:
    result = []
    for r in _routes:
        p = r["path"]
        result.append({
            "method": r["method"].upper(),
            "path": p,
            "status": r.get("status", 200),
            "error_mode": _error_modes.get(p, False),
            "error_status": r.get("error_status", 500),
        })
    return result
