import asyncio
from contextlib import asynccontextmanager, suppress
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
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

    if settings.ENVIRONMENT == "production" and "dev_only_secret_key" in settings.SECRET_KEY:
        logger.critical("SECURITY WARNING: Default SECRET_KEY detected in production! Override SECRET_KEY immediately.")
    logger.info("JAN NIDHI API started in %s environment", settings.ENVIRONMENT)
    try:
        yield
    finally:
        stop_event.set()
        if bg_task is not None:
            bg_task.cancel()
            with suppress(BaseException):
                await bg_task


_is_prod = settings.ENVIRONMENT == "production"

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="National Government Fund Tracking & Accountability Platform for India",
    openapi_url=None if _is_prod else f"{settings.API_V1_PREFIX}/openapi.json",
    docs_url=None if _is_prod else f"{settings.API_V1_PREFIX}/docs",
    redoc_url=None,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

_CSP_HEADER = (
    "default-src 'self'; "
    "script-src 'self' 'unsafe-inline' https://unpkg.com https://cdn.jsdelivr.net; "
    "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://unpkg.com; "
    "font-src 'self' https://fonts.gstatic.com data:; "
    "img-src 'self' data: blob: https://*.tile.openstreetmap.org https://unpkg.com; "
    "connect-src 'self' https://api.worldbank.org https://www.data.gov.in; "
    "frame-ancestors 'none'; base-uri 'self'; object-src 'none'"
)


@app.middleware("http")
async def security_headers_and_size_guard(request: Request, call_next):
    content_len = request.headers.get("content-length")
    if content_len:
        try:
            if int(content_len) > settings.MAX_REQUEST_BODY_BYTES:
                return JSONResponse(status_code=413, content={"detail": "Request payload too large."})
        except ValueError:
            return JSONResponse(status_code=400, content={"detail": "Invalid Content-Length header."})

    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(self), geolocation=()")
    response.headers.setdefault("Content-Security-Policy", _CSP_HEADER)
    if _is_prod:
        response.headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
    return response


@app.exception_handler(Exception)
async def safe_global_exception_handler(_request: Request, exc: Exception):
    logger.error("Unhandled server error (%s)", type(exc).__name__)
    return JSONResponse(status_code=500, content={"detail": "An internal error occurred."})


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
