#!/usr/bin/env python3
"""
Backward compatibility wrapper for WhatsApp watcher
"""

from ai_employee.watchers import WhatsAppWatcher
from pathlib import Path
import os

def main():
    vault_path = os.getenv('VAULT_PATH', str(Path.cwd() / 'vault'))
    session_path = os.getenv('WHATSAPP_SESSION_PATH', 'whatsapp_session_data')

    watcher = WhatsAppWatcher(vault_path, session_path)
    watcher.run()

if __name__ == "__main__":
    main()
