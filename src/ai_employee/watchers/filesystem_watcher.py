import logging
import shutil
import time
from pathlib import Path
from datetime import datetime
from ai_employee.core.base_watcher import BaseWatcher

# Logging setup
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

class FileSystemWatcher(BaseWatcher):
    def __init__(self, vault_path: str):
        # Polling every 5 seconds (Fast response)
        super().__init__(vault_path, check_interval=5)
        self.inbox = self.vault_path / 'Inbox'
        self.inbox.mkdir(exist_ok=True)
        self.needs_action.mkdir(exist_ok=True)
        self.processed_files = set()

    def check_for_updates(self) -> list:
        new_files = []
        # Sirf .md files nahi, sab files uthao (Docs Logic)
        for file_path in self.inbox.glob('*'):
            if file_path.is_file() and file_path.name not in self.processed_files:
                # Ignore temp files
                if not file_path.name.startswith('.'): 
                    new_files.append(file_path)
        return new_files

    def create_action_file(self, source: Path) -> Path:
        """
        Docs Style: Move file AND create metadata for Claude
        Ref: Hackathon Doc Page 8 
        """
        try:
            # 1. File ko Needs_Action mein move karein
            dest_file = self.needs_action / f"FILE_{source.name}"
            shutil.move(str(source), str(dest_file))
            
            # 2. Metadata File banayen (Yeh Claude ke liye zaroori hai!)
            meta_path = dest_file.with_suffix('.md')
            
            # Agar original file already .md thi, to naam change karlein taake overwrite na ho
            if meta_path == dest_file:
                meta_path = self.needs_action / f"META_{source.stem}.md"

            meta_content = f'''---
type: file_drop
original_name: {source.name}
received: {datetime.now().isoformat()}
status: pending
---

# New File Dropped: {source.name}
The user dropped a file named `{source.name}` in the Inbox.
Please analyze it.
'''
            with open(meta_path, 'w', encoding='utf-8') as f:
                f.write(meta_content)

            self.processed_files.add(source.name)
            self.logger.info(f'✅ Processed & Moved: {source.name}')
            return meta_path

        except Exception as e:
            self.logger.error(f'❌ Failed to move {source.name}: {e}')
            raise

if __name__ == "__main__":
    # Path update karein
    VAULT_PATH = "/mnt/d/piaic/AI_Employee_Vault"
    watcher = FileSystemWatcher(VAULT_PATH)
    watcher.run()