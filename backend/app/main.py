import asyncio
from contextlib import asynccontextmanager, suppress
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import (
    admin,
    analytics,
    auth,
    chatbot,
    contractors,
    dashboard,
    departments,
    districts,
    documents,
    expenditure,
    feedback,
    funds,
    geography,
    progress,
    projects,
    releases,
    schemes,
    sources,
    states,
    users,
)
from app.core.config import get_settings
from app.core.logging import logger
from app.database.connection import (
    Base,
    SessionLocal,
    check_database_health,
    engine,
    ensure_runtime_auth_schema,
)
from app.database.seed import seed_all
from app.services.auto_sync import auto_sync_background_loop, get_auto_sync_status

settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Ensure schema, idempotent seed, and self-updating background sync run automatically."""
    Base.metadata.create_all(bind=engine, checkfirst=True)
    ensure_runtime_auth_schema()
    with SessionLocal() as db:
        seed_all(db)

    stop_event = asyncio.Event()
    bg_task: asyncio.Task[None] | None = None
    if settings.ENVIRONMENT != "test" and settings.AUTO_SYNC_ENABLED:
        bg_task = asyncio.create_task(auto_sync_background_loop(stop_event))

    logger.info("JAN NIDHI API started in %s environment", settings.ENVIRONMENT)
    try:
        yield
    finally:
        stop_event.set()
        if bg_task is not None:
            bg_task.cancel()
            with suppress(BaseException):
                await bg_task


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="National Government Fund Tracking & Accountability Platform for India",
    openapi_url=f"{settings.API_V1_PREFIX}/openapi.json",
    docs_url=f"{settings.API_V1_PREFIX}/docs",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get(f"{settings.API_V1_PREFIX}/health", tags=["Health"])
def health_check():
    db_status = check_database_health()
    with SessionLocal() as db:
        auto_sync = get_auto_sync_status(db)
    return {
        "status": "ok" if db_status.get("healthy") else "degraded",
        "service": "jan-nidhi-backend",
        "environment": settings.ENVIRONMENT,
        "database": db_status,
        "auto_sync": auto_sync,
    }


for route_module in (
    auth,
    users,
    dashboard,
    geography,
    states,
    districts,
    departments,
    schemes,
    projects,
    funds,
    releases,
    expenditure,
    contractors,
    progress,
    analytics,
    documents,
    feedback,
    sources,
    chatbot,
    admin,
):
    app.include_router(route_module.router, prefix=settings.API_V1_PREFIX)


FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"
if (FRONTEND_DIR / "index.html").is_file():
    for asset_dir in ("css", "js"):
        target_dir = FRONTEND_DIR / asset_dir
        if target_dir.is_dir():
            app.mount(f"/{asset_dir}", StaticFiles(directory=str(target_dir)), name=f"frontend-{asset_dir}")

    @app.get("/", include_in_schema=False)
    def serve_frontend_index():
        return FileResponse(str(FRONTEND_DIR / "index.html"))
