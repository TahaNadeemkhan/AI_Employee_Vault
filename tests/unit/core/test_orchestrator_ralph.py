import pytest
from unittest.mock import MagicMock, patch, mock_open
from pathlib import Path
from src.ai_employee.core.orchestrator import Orchestrator, OrchestratorConfig
from src.ai_employee.core.ralph_loop import LoopResult

@pytest.fixture
def mock_config():
    return OrchestratorConfig(
        vault_path=Path("/tmp/vault"),
        enable_plans=True
    )

@pytest.fixture
def orchestrator(mock_config):
    with patch("src.ai_employee.core.orchestrator.FolderManager"):
        orch = Orchestrator(mock_config)
        # Mock folders
        orch.folders.plans = Path("/tmp/vault/Plans")
        orch.folders.needs_action = Path("/tmp/vault/Needs_Action")
        orch.folders.get_markdown_files = MagicMock(return_value=[])
        orch.folders.read_file = MagicMock(return_value="")
        return orch

def test_monitor_plans_no_files(orchestrator):
    orchestrator.folders.get_markdown_files.return_value = []
    orchestrator._monitor_plans()
    # Should just return without error
    assert True

def test_monitor_plans_starts_ralph_loop(orchestrator):
    # Setup
    plan_file = MagicMock(spec=Path)
    plan_file.name = "PLAN_task1.md"
    orchestrator.folders.get_markdown_files.return_value = [plan_file]
    orchestrator.folders.read_file.return_value = "---\nsource_file: task1.md\nstatus: ready\n---\n# Plan"
    
    # Mock source file existence
    # We mock the folder so the / operator returns a mock with .exists() -> True
    orchestrator.folders.needs_action = MagicMock()
    orchestrator.folders.needs_action.__truediv__.return_value.exists.return_value = True
    
    # Mock Ralph Manager
    orchestrator.ralph_manager = MagicMock()
    orchestrator.ralph_manager.start_loop.return_value = LoopResult(success=True, iterations=1)
    
    # Run
    with patch.object(plan_file, 'write_text') as mock_write:
        orchestrator._monitor_plans()
        
        # Verify
        orchestrator.ralph_manager.start_loop.assert_called_once()
        # Should have updated status to in_progress then completed
        assert mock_write.call_count == 2
        assert "status: in_progress" in mock_write.call_args_list[0][0][0]
        assert "status: completed" in mock_write.call_args_list[1][0][0]

def test_monitor_plans_skips_non_ready(orchestrator):
    plan_file = MagicMock(spec=Path)
    orchestrator.folders.get_markdown_files.return_value = [plan_file]
    orchestrator.folders.read_file.return_value = "status: pending_approval"
    
    orchestrator.ralph_manager = MagicMock()
    
    orchestrator._monitor_plans()
    
    orchestrator.ralph_manager.start_loop.assert_not_called()
