"""
Pytest configuration and shared fixtures for AI Employee tests.

This module provides:
- Shared fixtures for all test modules
- Mock infrastructure setup
- Temporary directory management
- Time mocking utilities
"""

import pytest
import tempfile
import shutil
from pathlib import Path
from datetime import datetime, timezone
from typing import Generator, Dict, Any
from freezegun import freeze_time

# Import mocks
from tests.mocks.mock_playwright import MockPlaywright, create_mock_whatsapp_session
from tests.mocks.mock_gmail_api import MockGmailAPI, build_mock_gmail_service
from tests.mocks.mock_linkedin_api import MockLinkedInAPI, build_mock_linkedin_client
from tests.mocks.mock_mcp_server import MockMCPServer, build_mock_mcp_server


# ============================================================================
# Vault & Filesystem Fixtures
# ============================================================================

@pytest.fixture
def temp_vault() -> Generator[Path, None, None]:
    """Create temporary vault directory structure."""
    with tempfile.TemporaryDirectory() as tmpdir:
        vault_path = Path(tmpdir) / "vault"

        # Create vault structure
        (vault_path / "Needs_Action").mkdir(parents=True)
        (vault_path / "Pending_Approval").mkdir(parents=True)
        (vault_path / "Done").mkdir(parents=True)
        (vault_path / "Inbox").mkdir(parents=True)
        (vault_path / "Logs").mkdir(parents=True)
        (vault_path / "Plans").mkdir(parents=True)
        (vault_path / "Briefings").mkdir(parents=True)

        # Create dashboard
        (vault_path / "dashboard.md").write_text("# Dashboard\n\n## Status\nEmpty")

        yield vault_path

        # Cleanup handled by tempfile.TemporaryDirectory


@pytest.fixture
def temp_session_dir() -> Generator[Path, None, None]:
    """Create temporary session directory for WhatsApp."""
    with tempfile.TemporaryDirectory() as tmpdir:
        session_path = Path(tmpdir) / "whatsapp_session"
        session_path.mkdir(parents=True)
        yield session_path


@pytest.fixture
def fixtures_path() -> Path:
    """Get path to test fixtures."""
    return Path(__file__).parent.parent / "fixtures"


# ============================================================================
# Time & Mock Time Fixtures
# ============================================================================

@pytest.fixture
def mock_time():
    """
    Freeze time at 2026-01-19 12:00:00 UTC.

    Usage:
        def test_something(mock_time):
            # Time is frozen at 2026-01-19 12:00:00 UTC
            assert datetime.now() == datetime(2026, 1, 19, 12, 0, 0)
    """
    with freeze_time("2026-01-19 12:00:00"):
        yield datetime(2026, 1, 19, 12, 0, 0, tzinfo=timezone.utc)


@pytest.fixture
def mock_time_gen():
    """
    Generator that allows advancing frozen time.

    Usage:
        def test_something(mock_time_gen):
            frozen = mock_time_gen("2026-01-19 12:00:00")
            frozen.tick(delta=timedelta(hours=24))  # Advance 24 hours
    """
    def _freeze(time_str: str):
        return freeze_time(time_str)
    return _freeze


# ============================================================================
# Mock API Fixtures
# ============================================================================

@pytest.fixture
def mock_playwright() -> MockPlaywright:
    """Mock Playwright instance with valid session."""
    return MockPlaywright(session_valid=True)


@pytest.fixture
def mock_playwright_expired() -> MockPlaywright:
    """Mock Playwright instance with expired session."""
    return MockPlaywright(session_valid=False)


@pytest.fixture
def mock_whatsapp_page():
    """Mock WhatsApp page with valid session."""
    context = create_mock_whatsapp_session(valid=True)
    return context.new_page()


@pytest.fixture
def mock_whatsapp_page_expired():
    """Mock WhatsApp page with expired session (QR code shown)."""
    context = create_mock_whatsapp_session(valid=False)
    return context.new_page()


@pytest.fixture
def mock_gmail() -> MockGmailAPI:
    """Mock Gmail API client."""
    return build_mock_gmail_service()


@pytest.fixture
def mock_linkedin() -> MockLinkedInAPI:
    """Mock LinkedIn API client."""
    return build_mock_linkedin_client()


@pytest.fixture
def mock_mcp() -> MockMCPServer:
    """Mock MCP server for Google Workspace."""
    return build_mock_mcp_server()


# ============================================================================
# Fixture Data Fixtures
# ============================================================================

@pytest.fixture
def sample_email_urgent(fixtures_path: Path) -> str:
    """Load urgent email fixture."""
    return (fixtures_path / "sample_emails" / "URGENT_invoice_due.md").read_text()


@pytest.fixture
def sample_whatsapp_urgent(fixtures_path: Path) -> Dict[str, Any]:
    """Load urgent WhatsApp message fixture."""
    import json
    return json.loads(
        (fixtures_path / "sample_whatsapp" / "urgent_invoice_message.json").read_text()
    )


@pytest.fixture
def sample_task_3step(fixtures_path: Path) -> str:
    """Load 3-step task fixture."""
    return (fixtures_path / "sample_tasks" / "3_step_invoice_task.md").read_text()


@pytest.fixture
def sample_business_goals(fixtures_path: Path) -> str:
    """Load Business_Goals test fixture."""
    return (fixtures_path / "business_goals_test.md").read_text()


@pytest.fixture
def sample_company_handbook(fixtures_path: Path) -> str:
    """Load Company Handbook test fixture."""
    return (fixtures_path / "company_handbook_test.md").read_text()


# ============================================================================
# Auto-use Fixtures (Applied to all tests)
# ============================================================================

@pytest.fixture(autouse=True)
def reset_mocks(
    mock_gmail: MockGmailAPI,
    mock_linkedin: MockLinkedInAPI,
    mock_mcp: MockMCPServer
):
    """Reset all mocks before each test."""
    yield
    # Teardown: reset after test
    mock_gmail.reset()
    mock_linkedin.reset()
    mock_mcp.reset()


# ============================================================================
# Pytest Hooks
# ============================================================================

def pytest_configure(config):
    """Pytest configuration hook."""
    config.addinivalue_line(
        "markers", "unit: Unit tests with mocks only"
    )
    config.addinivalue_line(
        "markers", "integration: Integration tests with multiple components"
    )
    config.addinivalue_line(
        "markers", "e2e: End-to-end tests with full workflows"
    )
    config.addinivalue_line(
        "markers", "real: Real credential tests (not in CI/CD)"
    )
    config.addinivalue_line(
        "markers", "slow: Tests that take >5 seconds"
    )


def pytest_collection_modifyitems(config, items):
    """Modify test collection to skip 'real' tests by default."""
    skip_real = pytest.mark.skip(reason="Real credential tests require --run-real flag")

    for item in items:
        if "real" in item.keywords and not config.getoption("--run-real", default=False):
            item.add_marker(skip_real)


def pytest_addoption(parser):
    """Add custom command line options."""
    parser.addoption(
        "--run-real",
        action="store_true",
        default=False,
        help="Run tests marked with @pytest.mark.real (requires real credentials)"
    )


# ============================================================================
# Test Utilities
# ============================================================================

@pytest.fixture
def create_test_file():
    """Factory for creating test files in vault."""
    def _create(vault_path: Path, folder: str, filename: str, content: str) -> Path:
        file_path = vault_path / folder / filename
        file_path.write_text(content)
        return file_path
    return _create


@pytest.fixture
def count_files_in_folder():
    """Count files in vault folder."""
    def _count(vault_path: Path, folder: str) -> int:
        folder_path = vault_path / folder
        if not folder_path.exists():
            return 0
        return len(list(folder_path.glob("*.md")))
    return _count
