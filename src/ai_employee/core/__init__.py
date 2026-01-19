"""
Core components - Orchestrator, watchers, and main logic
"""

from ai_employee.core.base_watcher import BaseWatcher
from ai_employee.core.orchestrator import (
    Orchestrator,
    OrchestratorConfig,
    FolderManager,
    ActionAnalyzer,
    PlanGenerator,
    ApprovalHandler,
    SkillInvoker,
    ClaudeExecutor
)

__all__ = [
    "BaseWatcher",
    "Orchestrator",
    "OrchestratorConfig",
    "FolderManager",
    "ActionAnalyzer",
    "PlanGenerator",
    "ApprovalHandler",
    "SkillInvoker",
    "ClaudeExecutor"
]
