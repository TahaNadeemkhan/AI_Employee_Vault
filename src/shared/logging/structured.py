"""Structured JSON logging for all services."""
import logging
import json
import sys
from datetime import datetime
from typing import Any


class JSONFormatter(logging.Formatter):
    """Format logs as JSON with trace ID support."""

    def format(self, record: logging.LogRecord) -> str:
        log_data = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        # Add trace_id if present
        if hasattr(record, 'trace_id'):
            log_data["trace_id"] = record.trace_id

        # Add any extra fields
        if hasattr(record, 'extra_fields'):
            log_data.update(record.extra_fields)

        return json.dumps(log_data)


def setup_structured_logging(service_name: str, log_level: str = "INFO") -> None:
    """
    Setup structured JSON logging for a service.

    Args:
        service_name: Name of the service (e.g., "api-gateway")
        log_level: Log level (DEBUG, INFO, WARNING, ERROR)
    """
    logger = logging.getLogger(service_name)
    logger.setLevel(getattr(logging, log_level))

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JSONFormatter())

    logger.addHandler(handler)


def get_logger(service_name: str) -> logging.Logger:
    """Get logger for service."""
    return logging.getLogger(service_name)
