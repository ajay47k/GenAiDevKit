import json
import logging
import sys
from typing import Any, Dict, Optional

from pythonjsonlogger import jsonlogger


class RedactingFormatter(jsonlogger.JsonFormatter):
    """JSON formatter that redacts sensitive fields."""

    REDACT_KEYS = {"key", "token", "secret", "password", "api_key", "key_id"}

    def add_fields(
        self,
        log_record: Dict[str, Any],
        record: logging.LogRecord,
        message_dict: Dict[str, Any],
    ) -> None:
        """Add fields to log record with redaction."""
        super().add_fields(log_record, record, message_dict)
        self._redact_sensitive_fields(log_record)

    @classmethod
    def _redact_sensitive_fields(cls, record: Dict[str, Any]) -> None:
        """Recursively redact sensitive fields in log record."""
        for key in list(record.keys()):
            if any(sensitive in key.lower() for sensitive in cls.REDACT_KEYS):
                record[key] = "***REDACTED***"
            elif isinstance(record[key], dict):
                cls._redact_sensitive_fields(record[key])


def setup_logging(
    service_name: str = "genai-api",
    log_level: str = "INFO",
    env: str = "local",
) -> logging.Logger:
    """Configure structured JSON logging to stdout."""
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format="%(asctime)s %(name)s %(levelname)s %(message)s",
        stream=sys.stdout,
    )

    logger = logging.getLogger(service_name)

    # Remove existing handlers
    logger.handlers.clear()

    # Create JSON handler
    json_handler = logging.StreamHandler(sys.stdout)
    formatter = RedactingFormatter(
        "%(timestamp)s %(level)s %(name)s %(message)s",
        timestamp=True,
    )
    json_handler.setFormatter(formatter)
    logger.addHandler(json_handler)
    logger.setLevel(getattr(logging, log_level.upper()))

    # Add context fields to all log records
    return logging.LoggerAdapter(
        logger,
        extra={
            "service": service_name,
            "env": env,
        },
    )


def get_logger(
    name: str,
    service_name: str = "genai-api",
    log_level: str = "INFO",
    env: str = "local",
) -> logging.LoggerAdapter:
    """Get a module-specific logger."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        json_handler = logging.StreamHandler(sys.stdout)
        formatter = RedactingFormatter(
            "%(timestamp)s %(level)s %(name)s %(message)s",
            timestamp=True,
        )
        json_handler.setFormatter(formatter)
        logger.addHandler(json_handler)
        logger.setLevel(getattr(logging, log_level.upper()))

    return logging.LoggerAdapter(
        logger,
        extra={
            "service": service_name,
            "env": env,
        },
    )
