"""Unit tests for VaultManager class.

Tests cover:
- Initialization
- initialize_vault method
- check_health method
- Folder structure management
- Error handling
"""

import pytest
import logging
from pathlib import Path
from ai_employee.utils.vault import VaultManager


class TestVaultManagerInitialization:
    """Tests for VaultManager initialization."""

    def test_init_with_path_string(self, tmp_path):
        """Test initialization with string path."""
        vault = VaultManager(str(tmp_path))
        assert vault.vault_path == tmp_path

    def test_init_with_path_object(self, tmp_path):
        """Test initialization with Path object."""
        vault = VaultManager(tmp_path)
        assert vault.vault_path == tmp_path

    def test_required_folders_constant(self):
        """Test that REQUIRED_FOLDERS constant is properly defined."""
        expected_folders = [
            "Inbox",
            "Needs_Action",
            "Plans",
            "Pending_Approval",
            "Approved",
            "Done",
            "Logs"
        ]
        assert VaultManager.REQUIRED_FOLDERS == expected_folders


class TestVaultManagerInitializeVault:
    """Tests for initialize_vault method."""

    def test_initialize_vault_creates_vault_directory(self, tmp_path):
        """Test that initialize_vault creates vault directory if missing."""
        vault_path = tmp_path / "new_vault"
        vault = VaultManager(vault_path)

        # Vault doesn't exist yet
        assert not vault_path.exists()

        vault.initialize_vault()

        # Vault should be created
        assert vault_path.exists()
        assert vault_path.is_dir()

    def test_initialize_vault_creates_required_folders(self, tmp_path):
        """Test that initialize_vault creates all required folders."""
        vault = VaultManager(tmp_path)
        vault.initialize_vault()

        # Check all required folders exist
        for folder in VaultManager.REQUIRED_FOLDERS:
            folder_path = tmp_path / folder
            assert folder_path.exists()
            assert folder_path.is_dir()

    def test_initialize_vault_with_existing_vault(self, tmp_path):
        """Test initialize_vault with existing vault doesn't break."""
        vault = VaultManager(tmp_path)

        # Create vault first time
        vault.initialize_vault()

        # Initialize again - should be idempotent
        vault.initialize_vault()

        # All folders should still exist
        for folder in VaultManager.REQUIRED_FOLDERS:
            folder_path = tmp_path / folder
            assert folder_path.exists()
            assert folder_path.is_dir()

    def test_initialize_vault_with_partial_folders(self, tmp_path):
        """Test initialize_vault creates missing folders only."""
        vault = VaultManager(tmp_path)

        # Create only some folders manually
        (tmp_path / "Inbox").mkdir()
        (tmp_path / "Done").mkdir()

        vault.initialize_vault()

        # All folders should exist
        for folder in VaultManager.REQUIRED_FOLDERS:
            folder_path = tmp_path / folder
            assert folder_path.exists()
            assert folder_path.is_dir()

    def test_initialize_vault_handles_file_conflict(self, tmp_path, caplog):
        """Test initialize_vault logs error when folder name is a file."""
        vault = VaultManager(tmp_path)

        # Create a file with same name as required folder
        conflicting_file = tmp_path / "Inbox"
        conflicting_file.write_text("this is a file, not a directory")

        with caplog.at_level(logging.ERROR):
            vault.initialize_vault()

        # Check error was logged
        assert any("not a directory" in record.message for record in caplog.records)

    def test_initialize_vault_creates_nested_structure(self, tmp_path):
        """Test initialize_vault creates full nested structure."""
        vault_path = tmp_path / "deep" / "nested" / "vault"
        vault = VaultManager(vault_path)

        vault.initialize_vault()

        assert vault_path.exists()
        assert vault_path.is_dir()


class TestVaultManagerCheckHealth:
    """Tests for check_health method."""

    def test_check_health_on_healthy_vault(self, tmp_path):
        """Test check_health returns True for properly initialized vault."""
        vault = VaultManager(tmp_path)
        vault.initialize_vault()

        assert vault.check_health() is True

    def test_check_health_on_nonexistent_vault(self, tmp_path):
        """Test check_health returns False for non-existent vault."""
        vault_path = tmp_path / "nonexistent"
        vault = VaultManager(vault_path)

        assert vault.check_health() is False

    def test_check_health_on_file_not_directory(self, tmp_path):
        """Test check_health returns False when vault path is a file."""
        vault_file = tmp_path / "vault_file"
        vault_file.write_text("not a directory")

        vault = VaultManager(vault_file)

        assert vault.check_health() is False

    def test_check_health_with_missing_folder(self, tmp_path):
        """Test check_health returns False when required folder is missing."""
        vault = VaultManager(tmp_path)
        vault.initialize_vault()

        # Remove one required folder
        (tmp_path / "Inbox").rmdir()

        assert vault.check_health() is False

    def test_check_health_with_file_instead_of_folder(self, tmp_path):
        """Test check_health returns False when folder is actually a file."""
        vault = VaultManager(tmp_path)
        vault.initialize_vault()

        # Replace folder with file
        (tmp_path / "Done").rmdir()
        (tmp_path / "Done").write_text("file instead of folder")

        assert vault.check_health() is False

    def test_check_health_verifies_write_permission(self, tmp_path):
        """Test check_health verifies vault is writable."""
        vault = VaultManager(tmp_path)
        vault.initialize_vault()

        # Check health should pass with write permissions
        assert vault.check_health() is True

    def test_check_health_all_folders_present(self, tmp_path):
        """Test check_health verifies all required folders exist."""
        vault = VaultManager(tmp_path)

        # Create vault directory but not all folders
        tmp_path.mkdir(exist_ok=True)
        (tmp_path / "Inbox").mkdir()
        (tmp_path / "Done").mkdir()

        # Should fail because not all folders present
        assert vault.check_health() is False

        # Now initialize properly
        vault.initialize_vault()

        # Should pass
        assert vault.check_health() is True


class TestVaultManagerIntegration:
    """Integration tests for VaultManager."""

    def test_full_vault_lifecycle(self, tmp_path):
        """Test complete vault lifecycle: init, health check, re-init."""
        vault_path = tmp_path / "test_vault"
        vault = VaultManager(vault_path)

        # Initially vault doesn't exist
        assert not vault_path.exists()
        assert vault.check_health() is False

        # Initialize vault
        vault.initialize_vault()

        # Now vault exists and is healthy
        assert vault_path.exists()
        assert vault.check_health() is True

        # Verify all folders created
        for folder in VaultManager.REQUIRED_FOLDERS:
            assert (vault_path / folder).exists()

        # Re-initialize should be safe
        vault.initialize_vault()
        assert vault.check_health() is True

    def test_vault_recovery_from_partial_state(self, tmp_path):
        """Test vault can recover from partially created state."""
        vault = VaultManager(tmp_path)

        # Create vault with only some folders
        tmp_path.mkdir(exist_ok=True)
        (tmp_path / "Inbox").mkdir()
        (tmp_path / "Logs").mkdir()

        # Health check should fail
        assert vault.check_health() is False

        # Initialize vault should fix it
        vault.initialize_vault()

        # Now should be healthy
        assert vault.check_health() is True

    def test_multiple_vault_instances(self, tmp_path):
        """Test multiple VaultManager instances for same path work correctly."""
        vault1 = VaultManager(tmp_path)
        vault2 = VaultManager(tmp_path)

        vault1.initialize_vault()

        # Both should see healthy vault
        assert vault1.check_health() is True
        assert vault2.check_health() is True

    def test_vault_with_additional_files(self, tmp_path):
        """Test vault health not affected by additional files."""
        vault = VaultManager(tmp_path)
        vault.initialize_vault()

        # Add extra files/folders
        (tmp_path / "custom_folder").mkdir()
        (tmp_path / "readme.md").write_text("# Vault README")
        (tmp_path / "Inbox" / "email.md").write_text("test email")

        # Should still be healthy
        assert vault.check_health() is True
