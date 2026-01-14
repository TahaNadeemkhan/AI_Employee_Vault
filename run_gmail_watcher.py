#!/usr/bin/env python3
"""
Backward compatibility wrapper for Gmail watcher
"""

from ai_employee.watchers import GmailWatcher
from pathlib import Path
import os

def main():
    vault_path = os.getenv('VAULT_PATH', str(Path.cwd() / 'vault'))
    credentials_path = os.getenv('GMAIL_CREDENTIALS_PATH', 'credentials.json')

    watcher = GmailWatcher(vault_path, credentials_path)
    watcher.run()

if __name__ == "__main__":
    main()
