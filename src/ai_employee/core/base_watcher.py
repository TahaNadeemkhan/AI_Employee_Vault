# base_watcher.py - Template for all watchers
import time
import logging
from pathlib import Path
from abc import ABC, abstractmethod
from ai_employee.utils.logging import JsonLogger

class BaseWatcher(ABC):
    def __init__(self, vault_path: str, check_interval: int = 60):
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.check_interval = check_interval
        self.logger = logging.getLogger(self.__class__.__name__)
        
        # Initialize Audit Logger
        try:
            self.audit_logger = JsonLogger(self.__class__.__name__, self.vault_path)
        except Exception as e:
            self.logger.warning(f"Failed to initialize audit logger: {e}")
            self.audit_logger = None

    def log_detection(self, item_type: str, item_id: str, details: dict):
        """Log a detection event."""
        if self.audit_logger:
            self.audit_logger.log_action(
                action_type="detection",
                actor=self.__class__.__name__,
                target=item_id,
                parameters={
                    "type": item_type,
                    **details
                }
            )

    @abstractmethod
    def check_for_updates(self) -> list:
        '''Return list of new items to process'''
        pass

    @abstractmethod
    def create_action_file(self, item) -> Path:
        '''Create .md file in Needs_Action folder'''
        pass

    def run(self):
        self.logger.info(f'Starting {self.__class__.__name__}')
        while True:
            try:
                items = self.check_for_updates()
                for item in items:
                    self.create_action_file(item)
            except Exception as e:
                self.logger.error(f'Error: {e}')
            time.sleep(self.check_interval)
