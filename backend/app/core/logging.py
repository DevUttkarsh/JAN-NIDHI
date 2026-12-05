import logging
import sys

from app.core.config import get_settings


def configure_logging() -> logging.Logger:
    """Configure structured application logging."""
    settings = get_settings()
    level = logging.DEBUG if settings.ENVIRONMENT == "development" else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        stream=sys.stdout,
    )
    return logging.getLogger("jannidhi")


logger = configure_logging()
