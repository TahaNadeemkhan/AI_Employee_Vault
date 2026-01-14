#!/usr/bin/env python3
"""
Backward compatibility wrapper for Filesystem watcher
"""

from ai_employee.watchers import FileSystemWatcher
from pathlib import Path
import os

def main():
    vault_path = os.getenv('VAULT_PATH', str(Path.cwd() / 'vault'))

    watcher = FileSystemWatcher(vault_path)
    watcher.run()

if __name__ == "__main__":
    main()
