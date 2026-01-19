# Implementation Plan: Bronze Tier (CLI-Agent Architecture)

**Branch**: `004-bronze-tier` | **Date**: 2026-01-18 | **Spec**: `specs/004-bronze-tier/spec.md`

## Summary
Build a containerized "Agentic Runtime". A single Docker container runs PM2, which manages Python Watchers and the Ralph Loop. The Ralph Loop invokes the configured CLI Agent (`claude` or `gemini`) to process tasks from the file system.

## Technical Context
- **Runtime**: Docker (Node.js 20 + Python 3.11)
- **Orchestration**: Docker Compose
- **Logic Engine**: `claude` CLI / `gemini` CLI
- **State**: Local Filesystem (mounted volume)
- **Process Manager**: PM2

## Constitution Check
- **Cloud-Native**: Yes, Docker-first. ✅
- **Agent Skills**: Yes, strictly enforced. ✅
- **Provider Agnostic**: Yes, via `ralph-loop.sh` dispatcher. ✅

## Project Structure

```text
deploy/
├── docker-compose.yml       # Orchestrates the Runtime
└── Dockerfile               # Node+Python image with CLIs installed

scripts/
├── ralph-loop.sh            # The "Stop Hook" wrapper (Dispatcher)
└── entrypoint.sh            # PM2 Startup

services/
└── watchers/                # Python Sensors
    ├── gmail_watcher.py
    └── whatsapp_watcher.py

.claude/
└── skills/                  # The "Brain" Logic
    ├── email-triage/
    └── dashboard-updater/
```

## Phase 1: The Agent Runtime (Docker)
- Build a Docker image with:
    - Node.js (for CLIs and PM2)
    - Python (for Watchers)
    - `@anthropic/claude-code` (Global Install)
    - `gemini-chat-cli` (or official equivalent)
- Implement `entrypoint.sh` to start PM2.

## Phase 2: The Glue (Ralph Loop)
- Implement `scripts/ralph-loop.sh`:
    - Check `LLM_PROVIDER` env var.
    - If `claude`, run `claude`.
    - If `gemini`, run `gemini`.
    - Loop until file moves from `/Needs_Action` to `/Done`.

## Phase 3: The Senses (Watchers)
- Move existing `gmail_watcher.py` logic to `services/watchers/`.
- Configure PM2 to keep them alive (`ecosystem.config.js`).

## Phase 4: Skills
- Define `email-triage` skill in `.claude/skills/`.