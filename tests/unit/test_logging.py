"""Unit tests for structured JSON logging."""
import json
import logging
import pytest
from io import StringIO
from src.shared.logging.structured import setup_structured_logging, get_logger


def test_structured_logging_json_format():
    """Verify logs are output in JSON format."""
    # Capture log output
    log_stream = StringIO()
    handler = logging.StreamHandler(log_stream)

    logger = get_logger("test_service")
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    
    # We need to manually set the formatter since setup_structured_logging sets it on the root logger usually
    # or creates a new handler. Let's test the Formatter directly or the setup function.
    
    from src.shared.logging.structured import JSONFormatter
    handler.setFormatter(JSONFormatter())

    logger.info("Test message", extra={"trace_id": "test-123"})

    log_output = log_stream.getvalue()
    try:
        log_json = json.loads(log_output)
    except json.JSONDecodeError:
        pytest.fail(f"Log output is not valid JSON: {log_output}")

    assert log_json["message"] == "Test message"
    assert log_json["trace_id"] == "test-123"
    assert "timestamp" in log_json
    assert log_json["level"] == "INFO"
