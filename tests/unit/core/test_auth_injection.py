import os
import json
import pytest
from unittest.mock import patch, mock_open, MagicMock
from pathlib import Path
from src.ai_employee.core.orchestrator import Orchestrator, OrchestratorConfig

@pytest.fixture
def mock_credentials_file():
    """Mock content of credentials.json"""
    return json.dumps({
        "installed": {
            "client_id": "test-client-id",
            "client_secret": "test-client-secret",
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token"
        }
    })

@pytest.fixture
def mock_web_credentials_file():
    """Mock content of credentials.json (web application type)"""
    return json.dumps({
        "web": {
            "client_id": "web-client-id",
            "client_secret": "web-client-secret"
        }
    })

def test_orchestrator_loads_credentials(mock_credentials_file):
    """Test that orchestrator loads credentials and sets env vars."""
    
    with patch("builtins.open", mock_open(read_data=mock_credentials_file)):
        with patch.dict(os.environ, {}, clear=True):
            # Init Orchestrator (it should load creds in init or start)
            # We'll need to modify Orchestrator to do this.
            # Assuming we add a method _load_google_creds() called in __init__
            
            config = OrchestratorConfig(vault_path=Path("/tmp"))
            
            # We need to mock FolderManager validation to avoid disk access
            with patch("src.ai_employee.core.orchestrator.FolderManager"):
                # We need to manually invoke the method we are ABOUT to write
                # OR we verify side effects if we put it in __init__
                
                # Let's assume we modify __init__ to call self._setup_auth()
                # But since we haven't modified it yet, this test is expected to fail or we mock the class to test the method in isolation?
                # Best practice: Test the method we will add.
                
                orchestrator = Orchestrator(config)
                
                # Verify environment variables ARE set (Green phase)
                assert os.environ.get("GOOGLE_OAUTH_CLIENT_ID") == "test-client-id"
                assert os.environ.get("GOOGLE_OAUTH_CLIENT_SECRET") == "test-client-secret"

def test_orchestrator_handles_missing_creds():
    """Test graceful failure when credentials.json is missing."""
    with patch("builtins.open", side_effect=FileNotFoundError):
        config = OrchestratorConfig(vault_path=Path("/tmp"))
        with patch("src.ai_employee.core.orchestrator.FolderManager"):
            orchestrator = Orchestrator(config)
            # Should log warning but not crash
            try:
                orchestrator._setup_google_auth()
            except AttributeError:
                pytest.fail("Method missing")
            except Exception as e:
                pytest.fail(f"Should handle missing file gracefully, but raised {e}")
