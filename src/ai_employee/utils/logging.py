import json
import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

class JsonFormatter(logging.Formatter):
    """
    Formatter that outputs JSON strings after parsing the LogRecord.
    """
    def format(self, record: logging.LogRecord) -> str:
        """
        Format the log record as a JSON string.
        """
        log_record = {
            "timestamp": datetime.fromtimestamp(record.created).strftime('%Y-%m-%dT%H:%M:%S%z') + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        
        # Merge extra fields if they exist in the record
        if hasattr(record, 'extra_data') and isinstance(record.extra_data, dict):
            log_record.update(record.extra_data)

        return json.dumps(log_record)

class JsonLogger:
    """
    Structured JSON Logger for AI Employee Audit Logging.
    Follows the schema defined in Section 6.3 of the Hackathon guide.
    """
    
    def __init__(self, service_name: str, vault_path: Path):
        self.service_name = service_name
        self.vault_path = Path(vault_path)
        self.logs_dir = self.vault_path / "Logs"
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        
        self.logger = logging.getLogger(f"JSON_{service_name}")
        self.logger.setLevel(logging.INFO)
        self.logger.propagate = False  # Prevent propagation to root logger to avoid duplication if root has handlers

        # Clear existing handlers to avoid duplicates
        if self.logger.hasHandlers():
            self.logger.handlers.clear()

        # Create daily log file handler
        date_str = datetime.now().strftime('%Y-%m-%d')
        log_file = self.logs_dir / f"{date_str}.json"
        
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(JsonFormatter())
        self.logger.addHandler(file_handler)

    def log_action(self, 
                   action_type: str, 
                   parameters: Dict[str, Any], 
                   result: str = "success", 
                   actor: str = "claude_code", 
                   target: Optional[str] = None,
                   approval_status: Optional[str] = None,
                   approved_by: Optional[str] = None):
        """
        Log a structured action event.
        
        Schema:
        {
            "timestamp": "2026-01-07T10:30:00Z",
            "action_type": "email_send",
            "actor": "claude_code",
            "target": "client@example.com",
            "parameters": {"subject": "Invoice #123"},
            "approval_status": "approved",
            "approved_by": "human",
            "result": "success"
        }
        """
        extra_data = {
            "action_type": action_type,
            "actor": actor,
            "parameters": parameters,
            "result": result
        }
        
        if target:
            extra_data["target"] = target
        if approval_status:
            extra_data["approval_status"] = approval_status
        if approved_by:
            extra_data["approved_by"] = approved_by
            
        # We pass extra_data to be picked up by JsonFormatter
        self.logger.info(f"Action: {action_type}", extra={'extra_data': extra_data})

    def info(self, message: str, **kwargs):
        """Standard info log wrapped in JSON"""
        self.logger.info(message, extra={'extra_data': kwargs})
        
    def error(self, message: str, **kwargs):
        """Standard error log wrapped in JSON"""
        self.logger.error(message, extra={'extra_data': kwargs})
