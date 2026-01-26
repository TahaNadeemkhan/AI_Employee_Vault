"""Unit tests for BaseWatcher class.

Tests cover:
- Initialization and configuration
- log_detection method
- Abstract method requirements
- run method behavior
- Error handling
"""

import pytest
import time
import logging
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
from ai_employee.core.base_watcher import BaseWatcher


# Concrete implementation for testing
class TestableWatcher(BaseWatcher):
    """Concrete implementation of BaseWatcher for testing."""

    def __init__(self, vault_path: str, check_interval: int = 60):
        super().__init__(vault_path, check_interval)
        self.check_calls = 0
        self.create_calls = 0
        self.items_to_return = []

    def check_for_updates(self) -> list:
        """Mock implementation that returns predefined items."""
        self.check_calls += 1
        return self.items_to_return

    def create_action_file(self, item) -> Path:
        """Mock implementation that tracks calls."""
        self.create_calls += 1
        return self.needs_action / f"{item}.md"


class TestBaseWatcherInitialization:
    """Tests for BaseWatcher initialization."""

    def test_init_with_valid_vault_path(self, tmp_path):
        """Test initialization with valid vault path."""
        watcher = TestableWatcher(str(tmp_path))

        assert watcher.vault_path == tmp_path
        assert watcher.needs_action == tmp_path / 'Needs_Action'
        assert watcher.check_interval == 60
        assert watcher.logger is not None

    def test_init_with_custom_check_interval(self, tmp_path):
        """Test initialization with custom check interval."""
        watcher = TestableWatcher(str(tmp_path), check_interval=30)

        assert watcher.check_interval == 30

    def test_init_creates_logger(self, tmp_path):
        """Test that initialization creates logger with class name."""
        watcher = TestableWatcher(str(tmp_path))

        assert watcher.logger.name == "TestableWatcher"

    @patch('ai_employee.core.base_watcher.JsonLogger')
    def test_init_creates_audit_logger(self, mock_json_logger, tmp_path):
        """Test that initialization creates audit logger."""
        watcher = TestableWatcher(str(tmp_path))

        # JsonLogger should be called with class name and vault path
        mock_json_logger.assert_called_once_with("TestableWatcher", tmp_path)
        assert watcher.audit_logger is not None

    @patch('ai_employee.core.base_watcher.JsonLogger')
    def test_init_handles_audit_logger_failure(self, mock_json_logger, tmp_path):
        """Test that initialization handles audit logger failure gracefully."""
        mock_json_logger.side_effect = Exception("Failed to init logger")

        watcher = TestableWatcher(str(tmp_path))

        # Should not raise exception, audit_logger should be None
        assert watcher.audit_logger is None


class TestBaseWatcherLogDetection:
    """Tests for log_detection method."""

    @patch('ai_employee.core.base_watcher.JsonLogger')
    def test_log_detection_success(self, mock_json_logger, tmp_path):
        """Test successful log detection."""
        mock_audit = MagicMock()
        mock_json_logger.return_value = mock_audit

        watcher = TestableWatcher(str(tmp_path))
        watcher.log_detection(
            item_type="email",
            item_id="12345",
            details={"from": "test@example.com", "subject": "Test"}
        )

        # Verify log_action was called with correct parameters
        mock_audit.log_action.assert_called_once_with(
            action_type="detection",
            actor="TestableWatcher",
            target="12345",
            parameters={
                "type": "email",
                "from": "test@example.com",
                "subject": "Test"
            }
        )

    def test_log_detection_without_audit_logger(self, tmp_path):
        """Test log_detection when audit logger is None."""
        with patch('src.ai_employee.core.base_watcher.JsonLogger', side_effect=Exception):
            watcher = TestableWatcher(str(tmp_path))
            # Should not raise exception
            watcher.log_detection("email", "12345", {"test": "data"})


class TestBaseWatcherAbstractMethods:
    """Tests for abstract method requirements."""

    def test_cannot_instantiate_base_watcher_directly(self, tmp_path):
        """Test that BaseWatcher cannot be instantiated directly."""
        with pytest.raises(TypeError):
            BaseWatcher(str(tmp_path))

    def test_concrete_class_must_implement_check_for_updates(self, tmp_path):
        """Test that concrete class must implement check_for_updates."""
        # TestableWatcher implements it, so it should work
        watcher = TestableWatcher(str(tmp_path))
        result = watcher.check_for_updates()
        assert isinstance(result, list)

    def test_concrete_class_must_implement_create_action_file(self, tmp_path):
        """Test that concrete class must implement create_action_file."""
        # TestableWatcher implements it, so it should work
        watcher = TestableWatcher(str(tmp_path))
        result = watcher.create_action_file("test_item")
        assert isinstance(result, Path)


class TestBaseWatcherRun:
    """Tests for run method."""

    @patch('ai_employee.core.base_watcher.time.sleep')
    def test_run_calls_check_for_updates(self, mock_sleep, tmp_path):
        """Test that run method calls check_for_updates."""
        watcher = TestableWatcher(str(tmp_path))

        # Set up to run once then exit
        def stop_after_one(*args):
            if watcher.check_calls >= 1:
                raise KeyboardInterrupt

        mock_sleep.side_effect = stop_after_one

        try:
            watcher.run()
        except KeyboardInterrupt:
            pass

        assert watcher.check_calls >= 1

    @patch('ai_employee.core.base_watcher.time.sleep')
    def test_run_creates_action_files_for_items(self, mock_sleep, tmp_path):
        """Test that run creates action files for detected items."""
        watcher = TestableWatcher(str(tmp_path))
        watcher.items_to_return = ["item1", "item2", "item3"]

        # Set up to run once then exit
        def stop_after_one(*args):
            if watcher.check_calls >= 1:
                raise KeyboardInterrupt

        mock_sleep.side_effect = stop_after_one

        try:
            watcher.run()
        except KeyboardInterrupt:
            pass

        assert watcher.create_calls == 3

    @patch('ai_employee.core.base_watcher.time.sleep')
    def test_run_handles_errors_gracefully(self, mock_sleep, tmp_path):
        """Test that run handles errors without crashing."""
        watcher = TestableWatcher(str(tmp_path))

        # Make check_for_updates raise an error on first call
        call_count = [0]

        def error_first_call():
            call_count[0] += 1
            if call_count[0] == 1:
                raise Exception("Test error")
            elif call_count[0] >= 2:
                raise KeyboardInterrupt
            return []

        watcher.check_for_updates = error_first_call

        # Run should continue after error
        try:
            watcher.run()
        except KeyboardInterrupt:
            pass

        # Should have attempted at least 2 calls (one error, one success)
        assert call_count[0] >= 2

    @patch('ai_employee.core.base_watcher.time.sleep')
    def test_run_respects_check_interval(self, mock_sleep, tmp_path):
        """Test that run sleeps for check_interval duration."""
        watcher = TestableWatcher(str(tmp_path), check_interval=30)

        # Set up to run once then exit
        def stop_after_one(*args):
            raise KeyboardInterrupt

        mock_sleep.side_effect = stop_after_one

        try:
            watcher.run()
        except KeyboardInterrupt:
            pass

        # Verify sleep was called with check_interval
        mock_sleep.assert_called_with(30)

    @patch('ai_employee.core.base_watcher.time.sleep')
    def test_run_logs_start_message(self, mock_sleep, tmp_path, caplog):
        """Test that run logs startup message."""
        watcher = TestableWatcher(str(tmp_path))

        # Set up to run once then exit
        def stop_immediately(*args):
            raise KeyboardInterrupt

        mock_sleep.side_effect = stop_immediately

        with caplog.at_level(logging.INFO):
            try:
                watcher.run()
            except KeyboardInterrupt:
                pass

        # Check that startup message was logged
        assert any("Starting TestableWatcher" in record.message for record in caplog.records)


class TestBaseWatcherIntegration:
    """Integration tests for BaseWatcher."""

    @patch('ai_employee.core.base_watcher.time.sleep')
    @patch('ai_employee.core.base_watcher.JsonLogger')
    def test_full_run_cycle(self, mock_json_logger, mock_sleep, tmp_path):
        """Test full run cycle with detection and logging."""
        mock_audit = MagicMock()
        mock_json_logger.return_value = mock_audit

        watcher = TestableWatcher(str(tmp_path))
        watcher.items_to_return = ["email1", "email2"]

        # Override log_detection to track calls
        detection_calls = []

        original_log_detection = watcher.log_detection

        def tracked_log_detection(*args, **kwargs):
            detection_calls.append((args, kwargs))
            original_log_detection(*args, **kwargs)

        watcher.log_detection = tracked_log_detection

        # Set up to run once then exit
        def stop_after_one(*args):
            if watcher.check_calls >= 1:
                raise KeyboardInterrupt

        mock_sleep.side_effect = stop_after_one

        try:
            watcher.run()
        except KeyboardInterrupt:
            pass

        # Verify full cycle
        assert watcher.check_calls == 1
        assert watcher.create_calls == 2
