from collections.abc import Generator

from sqlalchemy import create_engine, event, inspect, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import get_settings
from app.core.logging import logger


class Base(DeclarativeBase):
    """Base declarative class for all JAN NIDHI SQLAlchemy models."""


def _build_engine():
    settings = get_settings()
    url = settings.DATABASE_URL
    connect_args: dict[str, object] = {}
    if url.startswith("sqlite"):
        connect_args = {"check_same_thread": False}
    elif "pooler.supabase.com" in url or ":6543/" in url or "pgbouncer=true" in url:
        connect_args = {"prepare_threshold": None}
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


def ensure_runtime_auth_schema() -> None:
    """Safely add phone/OTP columns when running against an older local DB without Alembic."""
    inspector = inspect(engine)
    dialect = engine.dialect.name
    with engine.begin() as conn:
        if inspector.has_table("users"):
            user_cols = {c["name"] for c in inspector.get_columns("users")}
            if "phone_number" not in user_cols:
                conn.execute(text("ALTER TABLE users ADD COLUMN phone_number VARCHAR(32)"))
                conn.execute(
                    text("CREATE UNIQUE INDEX IF NOT EXISTS ix_users_phone_number ON users (phone_number)")
                )
            if "dob" not in user_cols:
                conn.execute(text("ALTER TABLE users ADD COLUMN dob VARCHAR(20)"))
            if "aadhaar_number" not in user_cols:
                conn.execute(text("ALTER TABLE users ADD COLUMN aadhaar_number VARCHAR(20)"))
            if "photo_data" not in user_cols:
                conn.execute(text("ALTER TABLE users ADD COLUMN photo_data TEXT"))
            if "state_name" not in user_cols:
                conn.execute(text("ALTER TABLE users ADD COLUMN state_name VARCHAR(120)"))
            if "district_name" not in user_cols:
                conn.execute(text("ALTER TABLE users ADD COLUMN district_name VARCHAR(120)"))
            if "block_name" not in user_cols:
                conn.execute(text("ALTER TABLE users ADD COLUMN block_name VARCHAR(120)"))
            if "city_municipality" not in user_cols:
                conn.execute(text("ALTER TABLE users ADD COLUMN city_municipality VARCHAR(160)"))
            if "village_panchayat" not in user_cols:
                conn.execute(text("ALTER TABLE users ADD COLUMN village_panchayat VARCHAR(160)"))
            if "ward_number" not in user_cols:
                conn.execute(text("ALTER TABLE users ADD COLUMN ward_number VARCHAR(40)"))
            if "preferred_language" not in user_cols:
                conn.execute(text("ALTER TABLE users ADD COLUMN preferred_language VARCHAR(32) NOT NULL DEFAULT 'English'"))
            if "must_change_password" not in user_cols:
                conn.execute(text("ALTER TABLE users ADD COLUMN must_change_password BOOLEAN NOT NULL DEFAULT FALSE"))
            if "token_version" not in user_cols:
                conn.execute(text("ALTER TABLE users ADD COLUMN token_version INTEGER NOT NULL DEFAULT 0"))
            if "last_login_ip" not in user_cols:
                conn.execute(text("ALTER TABLE users ADD COLUMN last_login_ip VARCHAR(64)"))
            if dialect == "postgresql":
                conn.execute(text("ALTER TABLE users ALTER COLUMN email DROP NOT NULL"))

        if inspector.has_table("otp_codes"):
            otp_cols = {c["name"] for c in inspector.get_columns("otp_codes")}
            if "phone_number" not in otp_cols:
                conn.execute(text("ALTER TABLE otp_codes ADD COLUMN phone_number VARCHAR(32)"))
                conn.execute(
                    text("CREATE INDEX IF NOT EXISTS ix_otp_codes_phone_number ON otp_codes (phone_number)")
                )
            if "channel" not in otp_cols:
                conn.execute(
                    text("ALTER TABLE otp_codes ADD COLUMN channel VARCHAR(16) NOT NULL DEFAULT 'email'")
                )
            if "target" not in otp_cols:
                conn.execute(
                    text("ALTER TABLE otp_codes ADD COLUMN target VARCHAR(255) NOT NULL DEFAULT ''")
                )
                conn.execute(
                    text("UPDATE otp_codes SET target = LOWER(COALESCE(email, '')) WHERE target = ''")
                )
                conn.execute(text("CREATE INDEX IF NOT EXISTS ix_otp_codes_target ON otp_codes (target)"))
            if dialect == "postgresql":
                conn.execute(text("ALTER TABLE otp_codes ALTER COLUMN email DROP NOT NULL"))

        if inspector.has_table("feedback"):
            fb_cols = {c["name"] for c in inspector.get_columns("feedback")}
            if "user_id" not in fb_cols:
                conn.execute(text("ALTER TABLE feedback ADD COLUMN user_id VARCHAR(36)"))

        if inspector.has_table("chatbot_conversations"):
            cc_cols = {c["name"] for c in inspector.get_columns("chatbot_conversations")}
            if "user_id" not in cc_cols:
                conn.execute(text("ALTER TABLE chatbot_conversations ADD COLUMN user_id VARCHAR(36)"))
