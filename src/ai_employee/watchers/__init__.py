"""
Watchers - Monitor Gmail, WhatsApp, and Filesystem
"""

from ai_employee.watchers.gmail_watcher import GmailWatcher
from ai_employee.watchers.whatsapp_watcher import WhatsAppWatcher
from ai_employee.watchers.filesystem_watcher import FileSystemWatcher

__all__ = ["GmailWatcher", "WhatsAppWatcher", "FileSystemWatcher"]
