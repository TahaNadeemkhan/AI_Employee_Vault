#!/usr/bin/env python3
"""
Backward compatibility wrapper for orchestrator
Run the orchestrator using the new package structure
"""

import sys
from ai_employee.core import Orchestrator, OrchestratorConfig
from pathlib import Path
import os

def main():
    """Run the orchestrator."""
    vault_path = Path(os.getenv('VAULT_PATH', Path.cwd() / 'vault'))

    config = OrchestratorConfig(
        vault_path=vault_path,
        check_interval=int(os.getenv('CHECK_INTERVAL', '60')),
        log_level=os.getenv('LOG_LEVEL', 'INFO'),
        processing_mode=os.getenv('PROCESSING_MODE', 'anthropic'),
        enable_hitl=os.getenv('ENABLE_HITL', 'true').lower() == 'true',
        enable_plans=os.getenv('ENABLE_PLANS', 'true').lower() == 'true',
        enable_skills=os.getenv('ENABLE_SKILLS', 'true').lower() == 'true',
        claude_timeout=int(os.getenv('CLAUDE_TIMEOUT', '600'))
    )

    orchestrator = Orchestrator(config)
    orchestrator.run()

if __name__ == "__main__":
    main()
