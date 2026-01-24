---
id: "013"
title: "Fix Analyzer and Safe Move"
stage: "green"
date: "2026-01-23"
surface: "agent"
model: "gemini-2.0-flash-exp"
feature: "silver-tier"
branch: "005-silver-tier"
user: "user"
command: "fix_bugs"
labels: ["bugfix", "orchestrator"]
links:
  - "src/ai_employee/core/orchestrator.py"
files_yaml:
  - "src/ai_employee/core/orchestrator.py"
tests_yaml:
prompt_text: |
  yes (Apply fixes for Analyzer logic and safe file movement)
response_text: |
  Applied 2 fixes in `src/ai_employee/core/orchestrator.py`:
  1.  **ActionAnalyzer**: Now triggers approval if `email` word AND `@` are present (not just `send`).
  2.  **Safe Move**: `_process_single_file` now checks if file exists before moving to `/Done` or `/Errors`, preventing `FileNotFoundError`.
  
  System is now robust against agent side-effects and captures more email intents.
---
