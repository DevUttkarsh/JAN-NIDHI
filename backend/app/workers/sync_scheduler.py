"""Standalone scheduler entrypoint for Render Cron Jobs (`python -m app.workers.sync_scheduler`)."""

from app.core.logging import logger
from app.workers.sync_tasks import sync_all_enabled_connectors


def main() -> None:
    logger.info("Running JAN NIDHI scheduled synchronization cron...")
    results = sync_all_enabled_connectors()
    logger.info("Scheduled sync finished: %s", results)


if __name__ == "__main__":
    main()
