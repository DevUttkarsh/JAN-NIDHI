from collections.abc import Generator

from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import get_settings
from app.core.logging import logger


class Base(DeclarativeBase):
    """Base declarative class for all JAN NIDHI SQLAlchemy models."""


def _build_engine():
    settings = get_settings()
    url = settings.DATABASE_URL
    connect_args = {}
    if url.startswith("sqlite"):
        connect_args = {"check_same_thread": False}
    engine = create_engine(
        url,
        pool_pre_ping=True,
        connect_args=connect_args,
    )

    if url.startswith("sqlite"):
        @event.listens_for(engine, "connect")
        def set_sqlite_pragma(dbapi_connection, _connection_record):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

    return engine


engine = _build_engine()
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


def get_db() -> Generator[Session, None, None]:
    """Yield a transactional SQLAlchemy session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def check_database_health() -> dict[str, str | bool]:
    """Check database connectivity and available PostgreSQL extensions."""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
            dialect = engine.dialect.name
            extensions: list[str] = []
            if dialect == "postgresql":
                rows = conn.execute(
                    text("SELECT extname FROM pg_extension WHERE extname IN ('vector', 'postgis')")
                ).fetchall()
                extensions = [r[0] for r in rows]
        return {"healthy": True, "dialect": dialect, "extensions": ",".join(extensions) or "standard"}
    except Exception as exc:  # noqa: BLE001
        logger.error("Database health check failed: %s", exc)
        return {"healthy": False, "dialect": engine.dialect.name, "error": str(exc)}
