# Feature Specification: Bronze Tier - Cloud-Native Agentic Foundation

**Feature Branch**: `004-bronze-tier`
**Created**: 2026-01-18
**Status**: Active
**Input**: Pivot to "CLI-First" Agentic Architecture.

## Core Architecture Shift
We are building an **Agentic Runtime**, not a Microservices API.
- **The Brain**: Official CLI Tools (`claude`, `gemini`, `qwen`) running in a "Ralph Wiggum" loop.
- **The Senses**: Lightweight Python scripts (Watchers) that create files.
- **The Interface**: File System (`/Needs_Action`, `/Done`).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Containerized Agent Runtime (Priority: P1)
As a developer, I want a single Docker container that has Node.js, Python, and the `claude`/`gemini` CLIs pre-installed, so I can run my AI employee anywhere with `docker-compose up`.
**Why**: Cloud-Native requirement.
**Independent Test**: `docker-compose up` -> Container starts -> `claude --version` works inside container.

### User Story 2 - The Ralph Wiggum Loop (Priority: P1)
As an autonomous agent, I want a shell script that keeps re-prompting me until I verify a task is done (e.g., file moved to `/Done`), so that I don't stop prematurely.
**Why**: Solves "Lazy Agent" problem.
**Independent Test**: Run `scripts/ralph-loop.sh "Draft email"` -> Loop runs until file appears in `/Done`.

### User Story 3 - LLM Agnostic "One Command" Switch (Priority: P1)
As a user, I want to switch between Claude and Gemini by changing `LLM_PROVIDER=gemini` in `.env`, so I am never vendor-locked.
**Why**: Enterprise Requirement.
**Independent Test**: Set `LLM_PROVIDER=gemini` -> Run loop -> Verify `gemini` CLI is called instead of `claude`.

### User Story 4 - Agent Skills Integration (Priority: P1)
As a user, I want specific business logic (Email Triage, LinkedIn Posting) to be defined in `.claude/skills/`, so that the CLI agent auto-discovers them.
**Why**: Hackathon Mandate (Page 4).
**Independent Test**: `claude --list-skills` shows `email-triage`.

## Requirements *(mandatory)*

### Functional Requirements
- **FR-001**: System MUST run in a single "Mega-Container" (Node+Python image).
- **FR-002**: The "Brain" MUST be the official CLI tool invoked via `scripts/ralph-loop.sh`.
- **FR-003**: `ralph-loop.sh` MUST support switching CLIs based on `.env`.
- **FR-004**: Python scripts MUST ONLY be used for "Perception" (Watchers) managed by PM2.
- **FR-005**: All reasoning logic MUST be in `SKILL.md` files in `.claude/skills/`.
- **FR-006**: Configuration (Auth) MUST be passed via mounting `~/.config/` or setting ENV vars.

### Key Entities
- **Ralph Loop**: A bash script wrapper around the CLI.
- **Skill**: A directory with `SKILL.md` that teaches the CLI a capability.
- **Task File**: A markdown file in `/Needs_Action`.

## Success Criteria
- **SC-001**: `docker-compose up` starts PM2, which starts Watchers and the Ralph Loop.
- **SC-002**: Dropping a file in `/Needs_Action` triggers the correct CLI tool.
- **SC-003**: The agent successfully uses an MCP tool (e.g., File edit) to complete a task.