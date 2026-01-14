**CONTEXT & TASK: Fix Infinite Loop in AI Employee Orchestrator (Python)**

I am building an **Autonomous AI Employee** using Python, functioning on a "Watcher-Orchestrator" architecture within an Obsidian Vault.

**Current Status:**
- **Tier:** Gold (Advanced integrations completed).
- **Core Logic:** An `orchestrator.py` script monitors folders (`Inbox` -> `Needs_Action` -> `Done`).
- **AI Backend:** Using `bonsai start claude` (Free Tier wrapper for Claude Code).

**THE CRITICAL BUG (The "Death Loop"):**
I have a logic error in `orchestrator.py` causing an infinite loop when Human-in-the-Loop (HITL) approval is triggered.

**The Flow of Failure:**
1. A file (`Task.md`) lands in `Needs_Action`.
2. Orchestrator detects it requires approval (e.g., it's a payment or social post).
3. It creates an `APPROVAL_Request.md` in `Pending_Approval`.
4. **BUG:** It *fails* to remove or move the original `Task.md` from `Needs_Action`.
5. **Result:** In the next cycle (60s later), the Orchestrator sees `Task.md` again, treats it as new, and generates *another* approval request. This repeats infinitely.

**SECONDARY ISSUE (Skill Invocation):**
The `SkillInvoker` class is trying to run `bonsai start claude` via `subprocess`, but it's returning `Exit Code 1`. It might be an issue with how the command arguments are passed (list format vs string).

**YOUR TASK:**
Refactor the provided `orchestrator.py` code to fix these two specific issues:

1.  **Fix the Loop:** In `_process_single_file`, if `requires_approval` is True:
    *   Create the approval request (already done).
    *   **CRITICAL ADDITION:** Move the *original source file* from `Needs_Action` to `Pending_Approval` (renamed as `SOURCE_filename.md`) so it doesn't get processed again.
    *   Update `process_approved` logic to handle this change if necessary.

2.  **Fix Command Execution:** Ensure `SkillInvoker` and `ClaudeExecutor` call the `bonsai` command correctly. It should effectively run: `bonsai start claude --permission-mode acceptEdits "/skill_name prompt"`

**CURRENT CODE (`src/ai_employee/core/orchestrator.py`):**

```python
#!/usr/bin/env python3
import sys
import os
import time
import signal
import logging
import subprocess
import json
import re
from pathlib import Path
from datetime import datetime
from typing import List, Optional, Dict, Tuple
from dataclasses import dataclass
from dotenv import load_dotenv
from ai_employee.utils.logging import JsonLogger

load_dotenv()

# ... [Assume standard imports and config class exist] ...

class Orchestrator:
    # ... [Init methods] ...

    def _process_single_file(self, file_path: Path):
        content = self.folders.read_file(file_path)
        if not content: return

        requires_approval, reason = self.analyzer.requires_approval(file_path, content)

        if self.config.enable_plans:
            # ... plan generation code ...
            pass

        # --- THE BUG IS HERE ---
        if requires_approval and self.config.enable_hitl:
            self.logger.warning(f"⚠️ Approval required: {reason}")
            approval_path = self.approval_handler.create_approval_request(file_path, content, reason)
            
            # TODO: FIX NEEDED HERE
            # Currently it just returns, leaving file_path in Needs_Action
            # It MUST move file_path to Pending_Approval or a holding state.
            
            self.logger.info(f"⏸️ Waiting for approval in /Pending_Approval")
            return 

        # ... execution logic ...
```

**Please provide the corrected `orchestrator.py` (full or corrected functions) that solves the loop and command execution issues.**
