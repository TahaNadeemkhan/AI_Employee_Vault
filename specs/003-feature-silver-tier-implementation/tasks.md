# Tasks: Silver Tier Implementation (Skill-First Refactor)

**Input**: `specs/003-feature-silver-tier-implementation/plan.md`
**Prerequisites**: Constitution 1.1.0

## Phase 1: Infrastructure & Setup

- [ ] T001 Configure Google Workspace MCP credentials in `.env`
- [ ] T002 Verify `.mcp.json` structure
- [ ] T003 Install PM2 globally
- [x] T004 Create `scripts/ralph-loop.sh` (Stop Hook Wrapper)

## Phase 2: Sensor Refactoring (Perception Skills)

**Goal**: Move watchers into skills

- [ ] T005 Create `.claude/skills/email-triage/` structure
- [ ] T006 Move `src/ai_employee/watchers/gmail_watcher.py` to `.claude/skills/email-triage/scripts/gmail_watcher.py`
- [ ] T007 Create `SKILL.md` for `email-triage` (Instructions for analyzing emails)
- [ ] T008 Create `.claude/skills/whatsapp-handler/` structure
- [ ] T009 Move `src/ai_employee/watchers/whatsapp_watcher.py` to `.claude/skills/whatsapp-handler/scripts/whatsapp_watcher.py`
- [ ] T010 Create `SKILL.md` for `whatsapp-handler` (Instructions for chat replies)

## Phase 3: Core Reasoning Skills

**Goal**: The Brain

- [ ] T011 Create `.claude/skills/process-tasks/` structure
- [ ] T012 Create `SKILL.md` for `process-tasks` (Instructions for `Plan.md` and Ralph Loop)
- [ ] T013 Create `.claude/skills/approval-handler/` structure
- [ ] T014 Create `SKILL.md` for `approval-handler` (Instructions for HITL)

## Phase 4: Business Skills (Action)

**Goal**: The FTE Value

- [ ] T015 Create `.claude/skills/linkedin-poster/` structure
- [ ] T016 Create `SKILL.md` for `linkedin-poster` (Sales drafting rules)
- [ ] T017 Create `.claude/skills/ceo-briefing/` structure
- [ ] T018 Create `SKILL.md` for `ceo-briefing` (Audit rules)
- [ ] T019 Implement `scripts/audit.py` for token-efficient CSV analysis

## Phase 5: System Skills (Maintenance)

**Goal**: Observability

- [ ] T020 Create `.claude/skills/dashboard-updater/`
- [ ] T021 Create `SKILL.md` for `dashboard-updater`
- [ ] T022 Create `.claude/skills/file-processor/`
- [ ] T023 Create `SKILL.md` for `file-processor` (Moving files)
- [ ] T024 Create `.claude/skills/watcher-coordinator/`
- [ ] T025 Create `SKILL.md` for `watcher-coordinator` (PM2 management)

## Phase 6: Verification

- [ ] T026 Verify all 9 skills are discoverable (`claude --list-skills`)
- [ ] T027 Run end-to-end flow with the Ralph Loop script
