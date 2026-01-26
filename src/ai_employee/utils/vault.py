import logging
from pathlib import Path
from typing import List

logger = logging.getLogger(__name__)

class VaultManager:
    """
    Manages the Obsidian Vault directory structure and health.
    """
    
    REQUIRED_FOLDERS: List[str] = [
        "Inbox",
        "Needs_Action",
        "Plans",
        "Pending_Approval",
        "Approved",
        "Done",
        "Logs"
    ]

    def __init__(self, vault_path: Path):
        """
        Initialize with the path to the Obsidian Vault.
        """
        self.vault_path = Path(vault_path)

    def initialize_vault(self) -> None:
        """
        Creates the standardized folder structure if missing.
        """
        if not self.vault_path.exists():
            logger.info(f"Creating vault directory: {self.vault_path}")
            self.vault_path.mkdir(parents=True, exist_ok=True)

        for folder in self.REQUIRED_FOLDERS:
            folder_path = self.vault_path / folder
            if not folder_path.exists():
                logger.info(f"Creating folder: {folder_path}")
                folder_path.mkdir(parents=True, exist_ok=True)
            elif not folder_path.is_dir():
                logger.error(f"Path exists but is not a directory: {folder_path}")
                # We don't delete files, but this will cause check_health to fail

    def check_health(self) -> bool:
        """
        Verifies the vault exists, is a directory, and all required folders are present.
        """
        if not self.vault_path.exists() or not self.vault_path.is_dir():
            return False
            
        # Check if we can write to the vault
        try:
            test_file = self.vault_path / ".health_check"
            test_file.touch()
            test_file.unlink()
        except (OSError, IOError):
            logger.error(f"Vault directory is not writable: {self.vault_path}")
            return False

        for folder in self.REQUIRED_FOLDERS:
            folder_path = self.vault_path / folder
            if not folder_path.exists() or not folder_path.is_dir():
                return False
                
        return True
