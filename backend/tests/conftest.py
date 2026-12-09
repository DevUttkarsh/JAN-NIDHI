import os

os.environ["ENVIRONMENT"] = "test"
os.environ["DATABASE_URL"] = "sqlite:///./test_jannidhi.db"
os.environ["AI_PROVIDER"] = "fallback"
os.environ["GROQ_API_KEY"] = ""
os.environ["NVIDIA_API_KEY"] = ""
os.environ["BREVO_API_KEY"] = ""
os.environ["RESEND_API_KEY"] = ""
os.environ["SMTP_HOST"] = ""
os.environ["SMTP_USER"] = ""
os.environ["SMTP_PASSWORD"] = ""

import pytest
from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.database.connection import Base, SessionLocal, engine
from app.database.seed import seed_all
from app.main import app


@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    get_settings.cache_clear()
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_all(db)
    yield
    Base.metadata.drop_all(bind=engine)
    engine.dispose()
    if os.path.exists("./test_jannidhi.db"):
        os.remove("./test_jannidhi.db")


@pytest.fixture()
def client():
    with TestClient(app) as c:
        yield c
