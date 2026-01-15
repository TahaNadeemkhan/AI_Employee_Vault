import pytest
from pathlib import Path
from ai_employee.utils.vault import VaultManager

def test_vault_initialization_creates_folders(tmp_path):
    """
    T005: VaultManager should create all required folders in a new directory.
    """
    vault_path = tmp_path / "my_vault"
    manager = VaultManager(vault_path)
    
    manager.initialize_vault()
    
    for folder in VaultManager.REQUIRED_FOLDERS:
        assert (vault_path / folder).is_dir(), f"Folder {folder} was not created"

def test_check_health_valid_path(tmp_path):
    """
    T005: check_health should return True for a writable directory.
    """
    vault_path = tmp_path / "healthy_vault"
    vault_path.mkdir()
    manager = VaultManager(vault_path)
    manager.initialize_vault()
    
    assert manager.check_health() is True

def test_check_health_invalid_path():
    """
    T005: check_health should return False for a non-existent path.
    """
    vault_path = Path("/non/existent/path/at/all")
    manager = VaultManager(vault_path)
    
    assert manager.check_health() is False

def test_vault_init_handles_existing_folders(tmp_path):
    """
    T005: initialize_vault should not fail if folders already exist.
    """
    vault_path = tmp_path / "existing_vault"
    (vault_path / "Inbox").mkdir(parents=True)
    manager = VaultManager(vault_path)
    
    # Should not raise exception
    manager.initialize_vault()
    
    assert (vault_path / "Inbox").is_dir()
    assert (vault_path / "Done").is_dir()
