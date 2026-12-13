import logging

from src.core.config import settings


def configure_logging() -> None:
    """Configure logging exclusively for the application's src package."""
    app_logger = logging.getLogger("src")
    app_logger.setLevel(settings.log_level or "INFO")
    app_logger.propagate = False
    if not app_logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(
            logging.Formatter("%(levelname)s %(asctime)s - %(name)s : %(message)s")
        )
        app_logger.addHandler(handler)
