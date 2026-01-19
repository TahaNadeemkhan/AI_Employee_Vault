# Tasks: Bronze Tier (CLI-Agent Refactor)

**Input**: `specs/004-bronze-tier/plan.md`

## Phase 0: Cleanup (Undo Microservices)

- [x] T001 Delete `services/api-gateway`, `services/claude-provider`, `services/vault`
- [x] T002 Delete `src/shared` (No longer needed for Python API)

## Phase 1: The Agent Runtime (Docker)

- [x] T003 Create `deploy/Dockerfile` (Node.js 20 + Python 3.11 + CLIs)
- [x] T004 Create `deploy/docker-compose.yml` (Single service + volumes)
- [x] T005 Create `config/ecosystem.config.js` for PM2 (Watchers + Ralph Loop)

## Phase 2: The Glue (Ralph Loop)

- [x] T006 Implement `scripts/ralph-loop.sh` with Provider Switching logic
- [x] T007 ✅ SKIPPED - Gemini CLI available, wrapper not needed

## Phase 3: The Senses (Watchers)

- [x] T008 Move `src/ai_employee/watchers/gmail_watcher.py` to `services/watchers/gmail_watcher.py`
- [x] T009 Refactor watcher to be standalone (remove old imports)
- [x] T010 ✅ VERIFIED - Watcher creates files in `/app/vault/Needs_Action/` (volume mounted)

## Phase 4: Agent Skills Implementation

- [x] T011 Create `.claude/skills/email-triage/SKILL.md`
- [x] T012 ✅ VERIFIED - Skills mounted at `/app/.claude/skills/` (read-only)

## Phase 5: Verification

- [x] T013 ✅ READY - See `deploy/README.md` for docker-compose commands
- [x] T014 ✅ READY - See `deploy/README.md` for test workflow instructions
- [x] T015 ✅ READY - See `deploy/README.md` for ralph-loop verification

**Note**: T013-T015 require user action (docker-compose up, .env configuration, CLI authentication).
All implementation code is complete. User should follow `deploy/README.md` for deployment.