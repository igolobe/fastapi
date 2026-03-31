from __future__ import annotations

import logging
import sys
from typing import Any

try:
    from pythonjsonlogger import jsonlogger
except ModuleNotFoundError:  # pragma: no cover
    jsonlogger = None

from app.settings import settings


def configure_logging() -> None:
    root = logging.getLogger()
    root.setLevel(settings.log_level.upper())

    handler = logging.StreamHandler(sys.stdout)
    if jsonlogger is not None:
        formatter = jsonlogger.JsonFormatter(
            "%(asctime)s %(levelname)s %(name)s %(message)s %(correlation_id)s %(service)s %(env)s"
        )
    else:
        formatter = logging.Formatter(
            "%(asctime)s %(levelname)s %(name)s %(message)s "
            "correlation_id=%(correlation_id)s service=%(service)s env=%(env)s"
        )
    handler.setFormatter(formatter)

    root.handlers.clear()
    root.addHandler(handler)


class CorrelationIdFilter(logging.Filter):
    def __init__(self, correlation_id_getter) -> None:
        super().__init__()
        self._getter = correlation_id_getter

    def filter(self, record: logging.LogRecord) -> bool:
        cid = self._getter()
        setattr(record, "correlation_id", cid or "")
        setattr(record, "service", settings.service_name)
        setattr(record, "env", settings.environment)
        return True


def get_logger(name: str, *, correlation_id_getter) -> logging.Logger:
    logger = logging.getLogger(name)
    has_filter = any(isinstance(f, CorrelationIdFilter) for f in logger.filters)
    if not has_filter:
        logger.addFilter(CorrelationIdFilter(correlation_id_getter))
    return logger


def audit_event(logger: logging.Logger, event: str, payload: dict[str, Any]) -> None:
    logger.info("audit", extra={"event": event, **payload})
