# Implementation Plan: Bronze Tier Refinement

**Branch**: `001-bronze-tier-refinement` | **Date**: 2026-01-15 | **Spec**: [specs/bronze-tier-refinement/spec.md]

## Summary
Unify the current fragmented script structure into a professional Python package with a single CLI entry point (`ai-employee`). This includes automated vault initialization and environment validation.

## Technical Context
- **Language/Version**: Python 3.13
- **Primary Dependencies**: `argparse` (Standard Library) or `typer` (Recommended), `watchdog`, `python-dotenv`.
- **Testing**: `pytest` (configured in `pyproject.toml`).
- **Project Structure**: Refactoring from root-scripts to `src/ai_employee/` core logic.

## Constitution Check
- **SDD**: Spec exists in `specs/bronze-tier-refinement/spec.md`. ✅
- **TDD**: Plan includes writing tests for the CLI and VaultManager BEFORE implementation. ✅
- **Iterative**: Focusing ONLY on Bronze Tier (Core/Vault/CLI). ✅
- **Enterprise**: Using type hints and structured logging. ✅

## Project Structure

### Documentation (this feature)
```text
specs/bronze-tier-refinement/
├── plan.md              # This file
├── research.md          # CLI framework comparison
├── data-model.md        # Vault directory schema
└── tasks.md             # Generated tasks
```

### Source Code Refactoring
```text
src/ai_employee/
├── core/
│   ├── cli.py           # NEW: Typer/Argparse entry point
│   └── orchestrator.py  # Existing: Main logic
├── utils/
│   ├── vault.py         # NEW: VaultManager (Init/Health)
│   └── logging.py       # NEW: Enterprise logging config
└── watchers/            # Existing watchers
```

## Phase 0: Research (CLI Framework)
We have two options for the CLI:
1.  **argparse**: Built-in, zero dependencies. Pros: Lightweight. Cons: Verbose, harder to maintain subcommands.
2.  **typer**: Modern, built on Click, uses type hints. Pros: Extremely clean, auto-help, professional feel. Cons: Adds one dependency.

**Decision**: I recommend **typer**. It aligns with the "Enterprise" principle in our Constitution.

## Phase 1: Design

### 1. VaultManager (`src/ai_employee/utils/vault.py`)
```python
class VaultManager:
    REQUIRED_FOLDERS = ["Inbox", "Needs_Action", "Plans", "Pending_Approval", "Approved", "Done", "Logs"]
    def __init__(self, vault_path: Path): ...
    def initialize_vault(self): ... # Creates folders
    def check_health(self) -> bool: ... # Verifies write permissions
```

### 2. CLI Entry Point (`src/ai_employee/core/cli.py`)
```python
app = typer.Typer()

@app.command()
def init(vault_path: Path = ...):
    """Initialize the Obsidian Vault structure."""

@app.command()
def run(service: str):
    """Run a specific service (orchestrator, gmail-watcher, etc.)"""
```

## Phase 2: Tasks
(These will be generated in `tasks.md`)
1.  Add `typer` to `pyproject.toml`.
2.  Create `tests/unit/test_vault_manager.py`.
3.  Implement `VaultManager`.
4.  Create `tests/unit/test_cli.py`.
5.  Implement `cli.py`.
6.  Update `pyproject.toml` `[project.scripts]`.

## Complexity Tracking
| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| New Dependency (`typer`) | Enterprise standards and scalability. | `argparse` is brittle for complex nested subcommands. |
