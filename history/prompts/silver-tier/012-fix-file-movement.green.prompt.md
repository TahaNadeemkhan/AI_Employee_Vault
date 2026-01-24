---
id: "012"
title: "Fix File Movement Race Condition"
stage: "green"
date: "2026-01-23"
surface: "agent"
model: "gemini-2.0-flash-exp"
feature: "silver-tier"
branch: "005-silver-tier"
user: "user"
command: "fix_race_condition"
labels: ["bugfix", "orchestrator"]
links:
  - "src/ai_employee/core/orchestrator.py"
files_yaml:
  - "src/ai_employee/core/orchestrator.py"
tests_yaml:
prompt_text: |
  ok (Fix the error where source file is missing during cleanup)
response_text: |
  Updated `src/ai_employee/core/orchestrator.py` to check for source file existence before moving it to `/Done`.
  
  **Logic:**
  - If `source_file_path.exists()`: Move to Done.
  - Else: Log warning "Source file not found (agent might have moved it)" and continue.
  
  This prevents the `FileNotFoundError` when the agent skill (Claude) moves the file itself.
---
