# Feature Specification: Silver Tier Implementation (Skill-First)

**Feature Branch**: `003-feature-silver-tier-implementation`  
**Created**: 2026-01-16  
**Status**: Active  
**Input**: Mandatory Skill-First Architecture refactoring.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Reliable Gmail Integration (Priority: P1)
As an AI Employee, I want to poll Gmail for urgent/client messages so that I can create actionable tasks in the vault.
**Why**: Perception layer.
**Independent Test**: Send "URGENT" email -> Check `Needs_Action` -> Check `email-triage` skill activation.

### User Story 2 - WhatsApp Presence (Priority: P1)
As an AI Employee, I want to monitor WhatsApp messages via Playwright so that I can capture chat-based requests.
**Why**: High-frequency communication.
**Independent Test**: Message bot -> Check `Needs_Action` -> Check `whatsapp-handler` skill activation.

### User Story 3 - LinkedIn Sales Agent (Priority: P1)
As a user, I want the AI to autonomously draft LinkedIn posts based on my `Business_Goals.md` to generate sales.
**Why**: Proactive business partner.
**Independent Test**: Run `linkedin-poster` skill -> Check `Pending_Approval`.

### User Story 4 - Monday Morning CEO Briefing (Priority: P1)
As a CEO, I want a proactive report every Sunday night that audits my bank transactions and tasks.
**Why**: Standout Idea.
**Independent Test**: Run `ceo-briefing` skill -> Check `vault/Briefings/`.

### User Story 5 - Persistent Reasoning (Ralph Wiggum) (Priority: P1)
As an FTE, I want a reasoning loop that creates `Plan.md` files and iterates until a task is moved to `/Done`.
**Why**: Autonomy.
**Independent Test**: Run `process-tasks` skill (Plan Creator) on a complex task.

### User Story 6 - Google Workspace MCP (Priority: P1)
As an agent, I want to use the Google Workspace MCP server for external actions.
**Why**: Standardized "Hands".
**Independent Test**: Claude lists `google-workspace` tools.

### User Story 7 - Dashboard & File Management (Priority: P2)
As a user, I want my `Dashboard.md` updated and files moved cleanly between folders.
**Why**: System observability and hygiene.
**Independent Test**: Run `dashboard-updater` -> Check file timestamp. Run `file-processor` -> Check file movement.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Gmail/WhatsApp watchers (Python) MUST only be "Sensors" (creating `.md` files).
- **FR-002**: All reasoning MUST be in **Agent Skills** (`.claude/skills/`).
- **FR-003**: Mandatory Skills List:
    1.  `email-triage` (Gmail processing)
    2.  `whatsapp-handler` (WhatsApp processing)
    3.  `linkedin-poster` (Sales drafting)
    4.  `ceo-briefing` (Weekly audit)
    5.  `process-tasks` (Plan creator & Ralph loop logic)
    6.  `dashboard-updater` (GUI updates)
    7.  `file-processor` (Inbox -> Done workflow)
    8.  `watcher-coordinator` (Process management)
    9.  `approval-handler` (HITL)
- **FR-004**: System MUST use **Google Workspace MCP** for email actions.
- **FR-005**: System MUST implement a **Ralph Wiggum Stop Hook** script.

## Success Criteria *(mandatory)*

- **SC-001**: All 9 mandatory skills exist in `.claude/skills/` with `SKILL.md`.
- **SC-002**: `orchestrator.py` contains NO reasoning logic, only dispatch logic.
- **SC-003**: `tasks.md` tracks the implementation of each skill.