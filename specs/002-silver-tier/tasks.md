# Tasks: Silver Tier Refinement (Skill-Driven)

**Input**: Design documents from `/specs/002-silver-tier-refinement/`
**Prerequisites**: plan.md, spec.md

## Phase 1: Setup & Infrastructure

**Purpose**: Project initialization and core MCP setup

- [ ] T001 Configure Google Workspace MCP credentials in `.env`
- [ ] T002 Verify `.mcp.json` correctly loads the Google Workspace server
- [ ] T003 Install PM2 globally using `npm install -g pm2`
- [ ] T004 [P] Create `whatsapp_session_data/` directory and update `.gitignore`

---

## Phase 2: User Story 6 - Google Workspace MCP (Priority: P1)

**Goal**: Enable "The Hands" via MCP

**Independent Test**: Claude can list available email tools

- [ ] T005 [US6] Verify Claude tool listing includes `google-workspace` tools
- [ ] T006 [US6] Create `mcp-tool-writer` skill to assist in writing tool-using prompts

---

## Phase 3: User Story 1 - Gmail Perception & Triage (Priority: P1)

**Goal**: Python detects -> Skill reasons -> MCP acts

**Independent Test**: Urgent email -> `Needs_Action` -> Triage Skill -> Plan -> Reply

- [ ] T007 [P] [US1] Refine `gmail_watcher.py` to ONLY detect and create `.md` files (Perception)
- [ ] T008 [US1] Create `email-triage` Agent Skill in `.claude/skills/email-triage/SKILL.md`
- [ ] T009 [US1] Define "Urgency" criteria in `email-triage` skill instructions
- [ ] T010 [US1] Verify skill outputs a `Plan.md` for replying via MCP

---

## Phase 4: User Story 2 - WhatsApp Presence (Priority: P1)

**Goal**: Persistent monitoring via Playwright

**Independent Test**: Message -> File created -> Session saved

- [ ] T011 [P] [US2] Implement `whatsapp_watcher.py` with `launch_persistent_context`
- [ ] T012 [US2] Implement session state saving logic (Ralph Wiggum persistence for browsers)
- [ ] T013 [US2] Verify messages create action files in `vault/Needs_Action/`

---

## Phase 5: User Story 5 - Persistent Reasoning (Priority: P1)

**Goal**: The Ralph Wiggum Loop

**Independent Test**: Orchestrator re-prompts until task is moved

- [ ] T014 [US5] Implement the `ralph-loop` shell wrapper script
- [ ] T015 [US5] Update `src/ai_employee/core/orchestrator.py` to support loop triggers

---

## Phase 6: User Story 3 - LinkedIn Sales Agent (Priority: P1)

**Goal**: Proactive sales drafting skill

**Independent Test**: Skill reads `Business_Goals` -> Drafts Post

- [ ] T016 [P] [US3] Create `linkedin-sales` Agent Skill in `.claude/skills/linkedin-sales/SKILL.md`
- [ ] T017 [US3] Implement logic to read `vault/Business_Goals.md` in the skill
- [ ] T018 [US3] Implement HITL flow: Skill writes to `Pending_Approval`

---

## Phase 7: User Story 4 - Monday Morning CEO Briefing (Priority: P1)

**Goal**: Proactive business audit skill

**Independent Test**: Skill audits csv -> Generates Report

- [ ] T019 [US4] Create `ceo-briefing` Agent Skill in `.claude/skills/ceo-briefing/SKILL.md`
- [ ] T020 [US4] Implement logic to read `vault/Accounting/Bank_Transactions.csv`
- [ ] T021 [US4] Configure `cron` job to trigger this skill every Sunday

---

## Phase 8: Polish & Dependencies

- [ ] T022 Update `vault/Dashboard.md` via a dedicated `dashboard-updater` skill
- [ ] T023 Final end-to-end test of the "Perception -> Skill -> MCP" loop