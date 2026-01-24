import pytest
from unittest.mock import MagicMock, patch
from src.ai_employee.core.ralph_loop import RalphLoopManager, LoopResult

@pytest.fixture
def mock_agent():
    return MagicMock(return_value="Agent executed action.")

@pytest.fixture
def ralph_manager(mock_agent):
    return RalphLoopManager(agent_runner=mock_agent)

def test_ralph_loop_success_first_try(ralph_manager):
    # Setup verification to pass immediately (return code 0)
    with patch("subprocess.run") as mock_run:
        mock_run.return_value = MagicMock(returncode=0, stderr="", stdout="")
        
        result = ralph_manager.start_loop(
            task_prompt="Do something",
            verification_command="check_status.sh"
        )
        
        assert result.success is True
        assert result.iterations == 1
        assert len(result.history) == 0

def test_ralph_loop_retry_then_success(ralph_manager):
    # Fail once, then pass
    with patch("subprocess.run") as mock_run:
        # First call returns 1 (fail), Second returns 0 (success)
        mock_run.side_effect = [
            MagicMock(returncode=1, stderr="Error: File not found"),
            MagicMock(returncode=0, stderr="")
        ]
        
        result = ralph_manager.start_loop(
            task_prompt="Fix the file",
            verification_command="check_file.sh",
            max_iterations=5
        )
        
        assert result.success is True
        assert result.iterations == 2
        assert len(result.history) == 1
        assert "Error: File not found" in result.history[0]

def test_ralph_loop_max_iterations(ralph_manager):
    # Always fail
    with patch("subprocess.run") as mock_run:
        mock_run.return_value = MagicMock(returncode=1, stderr="Still failing")
        
        result = ralph_manager.start_loop(
            task_prompt="Impossible task",
            verification_command="check.sh",
            max_iterations=3
        )
        
        assert result.success is False
        assert result.iterations == 3
        assert result.error == "Max iterations reached"
