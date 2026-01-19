import pytest
from typer.testing import CliRunner
from ai_employee.core.cli import app
from pathlib import Path

runner = CliRunner()

def test_cli_help():
    """
    T010: --help should work and show commands.
    """
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "init" in result.stdout
    assert "run" in result.stdout

def test_cli_init_command(tmp_path):
    """
    T010: ai-employee init should create the vault structure.
    """
    vault_path = tmp_path / "new_vault"
    # We pass vault_path as an argument to the command
    result = runner.invoke(app, ["init", "--path", str(vault_path)])
    
    assert result.exit_code == 0
    assert (vault_path / "Inbox").is_dir()
    assert (vault_path / "Done").is_dir()

def test_cli_run_orchestrator_mock(mocker):
    """
    T010: ai-employee run orchestrator should attempt to start the orchestrator.
    """
    mock_orchestrator = mocker.patch("ai_employee.core.cli.Orchestrator")
    
    # We mock the environment so it doesn't fail on missing .env
    mocker.patch("ai_employee.core.cli.validate_config", return_value=True)
    
    result = runner.invoke(app, ["run", "orchestrator"])
    
    assert result.exit_code == 0
    mock_orchestrator.assert_called_once()

def test_cli_run_validation_fails(mocker):
    """
    T018: ai-employee run should fail if config validation fails.
    """
    mocker.patch("ai_employee.core.cli.validate_config", return_value=False)
    
    result = runner.invoke(app, ["run", "orchestrator"])
    
    assert result.exit_code == 1
    assert "orchestrator" not in result.stdout # Should not have started
