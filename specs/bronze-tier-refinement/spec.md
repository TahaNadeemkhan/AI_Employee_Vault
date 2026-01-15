# Feature Specification: Bronze Tier Refinement

**Feature Branch**: `001-bronze-tier-refinement`  
**Created**: 2026-01-15  
**Status**: Draft  
**Input**: User confirmation to go step-by-step with TDD/SDD to refine the Bronze Tier.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Unified CLI Entry Point (Priority: P1)

As a developer/user, I want a single command-line interface to interact with the AI Employee so that I don't have to manage multiple loose scripts.

**Why this priority**: Essential for enterprise structure. It centralizes control and simplifies deployment.

**Independent Test**: Running `ai-employee --help` should display all available subcommands (orchestrator, watchers, etc.).

**Acceptance Scenarios**:

1. **Given** the package is installed, **When** I run `ai-employee orchestrator start`, **Then** the orchestrator service begins.
2. **Given** no arguments, **When** I run `ai-employee`, **Then** it shows a helpful usage message.

---

### User Story 2 - Automated Vault Initialization (Priority: P1)

As a user, I want the system to automatically set up the required folder structure in my Obsidian Vault so that I don't have to manually create folders.

**Why this priority**: Prevents runtime errors when services try to write to non-existent directories. Core to "Self-Healing."

**Independent Test**: Running `ai-employee init` in an empty directory should create all folders defined in the Hackathon guide.

**Acceptance Scenarios**:

1. **Given** a new `VAULT_PATH`, **When** the system starts, **Then** it creates `Inbox`, `Needs_Action`, `Plans`, `Pending_Approval`, `Approved`, `Done`, and `Logs`.
2. **Given** folders already exist, **When** the system starts, **Then** it proceeds without error or duplication.

---

### User Story 3 - Robust Config Validation (Priority: P2)

As an operator, I want the system to validate my `.env` file and environment variables before starting so that I get clear error messages instead of cryptic crashes.

**Why this priority**: Reduces support time and improves "enterprise feel."

**Independent Test**: Running any command without a `.env` should fail with a "Missing .env" message.

**Acceptance Scenarios**:

1. **Given** an invalid `VAULT_PATH`, **When** I run the CLI, **Then** it reports "Invalid Vault Path" and exits with status 1.
2. **Given** missing mandatory API keys (if applicable for Bronze), **When** I run the CLI, **Then** it lists exactly which keys are missing.

---

### Edge Cases

- **Path Conflicts**: What happens if a file exists with the same name as a required folder?
- **Permission Denied**: How does the system handle lack of write permissions to the `VAULT_PATH`?
- **Malformed .env**: How does it handle non-UTF-8 characters in configuration?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide a unified CLI using a library like `typer` or `click`.
- **FR-002**: System MUST validate the existence and writeability of `VAULT_PATH`.
- **FR-003**: System MUST create the standardized folder structure (`/Inbox`, `/Needs_Action`, etc.) if missing.
- **FR-004**: System MUST use structured logging (via `logging` module) instead of `print`.
- **FR-005**: All CLI commands MUST support a `--debug` flag for verbose output.

### Key Entities

- **CLI Manager**: The entry point coordinating all commands.
- **Vault Context**: An object holding the validated state of the local storage.
- **Service Registry**: (Future-proof) To keep track of running watchers/orchestrators.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of required Vault folders are present after `init`.
- **SC-002**: CLI entry point `ai-employee` is available in the environment.
- **SC-003**: Zero usage of `print()` for runtime logic in the core package.
- **SC-004**: Initial unit test suite covers 80%+ of the CLI and Initialization logic.
