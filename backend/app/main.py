from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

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

settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Ensure schema & idempotent seed exist in local/test runs."""
    Base.metadata.create_all(bind=engine, checkfirst=True)
    ensure_runtime_auth_schema()
    with SessionLocal() as db:
        seed_all(db)
    logger.info("JAN NIDHI API started in %s environment", settings.ENVIRONMENT)
    yield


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
    return {
        "status": "ok" if db_status.get("healthy") else "degraded",
        "service": "jan-nidhi-backend",
        "environment": settings.ENVIRONMENT,
        "database": db_status,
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
