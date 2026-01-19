# Tasks: Bronze Tier Refinement

**Input**: Design documents from `/specs/bronze-tier-refinement/`
**Prerequisites**: plan.md, spec.md

## Phase 1: Setup & Dependencies

- [ ] T001 Add `typer` to `pyproject.toml` dependencies
- [ ] T002 Run `uv sync` to update the virtual environment
- [ ] T003 [P] Create directory `tests/unit/utils` if missing
- [ ] T004 [P] Create directory `tests/unit/core` if missing

## Phase 2: User Story 2 - Automated Vault Initialization (Priority: P1)

**Goal**: Implement `VaultManager` to handle folder creation and health checks.

### Tests for User Story 2

- [ ] T005 [P] Create `tests/unit/utils/test_vault.py` with failing tests for:
    - `VaultManager.initialize_vault()` creates all folders.
    - `VaultManager.check_health()` returns True for valid path, False for invalid.
    - Handle existing files where folders should be.

### Implementation for User Story 2

- [ ] T006 [P] Create `src/ai_employee/utils/vault.py` with `VaultManager` class
- [ ] T007 Implement initialization logic in `VaultManager`
- [ ] T008 Implement health check logic in `VaultManager`
- [ ] T009 Verify tests in `tests/unit/utils/test_vault.py` pass

## Phase 3: User Story 1 - Unified CLI Entry Point (Priority: P1)

**Goal**: Implement the main `ai-employee` command using `typer`.

### Tests for User Story 1

- [ ] T010 [P] Create `tests/unit/core/test_cli.py` with failing tests for:
    - `ai-employee init` calls `VaultManager.initialize_vault()`.
    - `ai-employee run orchestrator` starts the orchestrator.
    - `--help` command output.

### Implementation for User Story 1

- [ ] T011 [P] Create `src/ai_employee/core/cli.py` using `typer`
- [ ] T012 Register `init` command in `cli.py`
- [ ] T013 Register `run` command group (orchestrator, watchers)
- [ ] T014 Update `pyproject.toml` `[project.scripts]` to include `ai-employee = "ai_employee.core.cli:app"`
- [ ] T015 Verify tests in `tests/unit/core/test_cli.py` pass

## Phase 4: User Story 3 - Robust Config Validation (Priority: P2)

**Goal**: Ensure `.env` and critical variables are validated at CLI startup.

- [ ] T016 Implement `.env` existence check in `cli.py`
- [ ] T017 Add validation for `VAULT_PATH` and mandatory keys in `cli.py`
- [ ] T018 [P] Add tests for validation failure scenarios in `tests/unit/core/test_cli.py`

## Phase 5: Cleanup & Polish

- [ ] T019 Update `README.md` to document the new `ai-employee` command
- [ ] T020 [P] Ensure all code follows Constitution (Type hints, no print statements)
- [ ] T021 Run final integration test: `ai-employee init` followed by `ai-employee run orchestrator`
