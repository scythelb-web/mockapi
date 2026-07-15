import logging
from pathlib import Path
from fastapi import FastAPI
from app.config import WEB_PORT, HOST
from app.database import init_db
from app.mock_engine import load_routes, _router as mock_router
from app.routers import dashboard

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

app = FastAPI(title="MockAPI", version="0.1.0")

app.include_router(dashboard.router)
app.mount("/", mock_router)  # mock routes at root — must be last


@app.on_event("startup")
async def startup():
    init_db()
    load_routes()
    logger.info(f"MockAPI → http://{HOST}:{WEB_PORT}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=HOST, port=WEB_PORT, reload=False)
