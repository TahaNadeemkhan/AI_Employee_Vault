# Feature Specification: Silver Tier Refinement

**Feature Branch**: `002-silver-tier-refinement`  
**Created**: 2026-01-15  
**Status**: Draft  
**Input**: User request to move to Silver Tier after completing Bronze.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Reliable Gmail Integration (Priority: P1)

As an AI Employee, I want to poll Gmail for urgent/client messages so that I can create actionable tasks in the vault.

**Why this priority**: Core "perception" layer. Without reliable input, the orchestrator has nothing to do.

**Independent Test**: Send an email with "URGENT" in subject -> Run `ai-employee run watcher gmail` -> A file appears in `vault/Needs_Action`.

**Acceptance Scenarios**:

1. **Given** new unread emails, **When** I run the Gmail watcher, **Then** only "Urgent" or "Task-related" emails are extracted.
2. **Given** an email is processed, **When** the watcher runs again, **Then** it is NOT processed twice (idempotency).

---

### User Story 2 - WhatsApp Presence (Priority: P1)

As an AI Employee, I want to monitor WhatsApp messages via Playwright so that I can capture chat-based requests.

**Why this priority**: Essential for high-frequency communication in a modern "Million Dollar Clone."

**Independent Test**: Message the bot on WhatsApp -> Run `ai-employee run watcher whatsapp` -> Message content appears in `vault/Needs_Action`.

**Acceptance Scenarios**:

1. **Given** a new chat message, **When** the watcher runs, **Then** it creates a Markdown file with sender, timestamp, and body.
2. **Given** no new messages, **When** the watcher runs, **Then** no new files are created.

---

### User Story 3 - LinkedIn Sales Agent (Priority: P1)

As a user, I want the AI to autonomously draft LinkedIn posts based on my `Business_Goals.md` to generate sales, and wait for my approval before posting.

**Why this priority**: Required for Silver Tier Item 3. It turns the AI into a proactive business partner.

**Independent Test**: Trigger a post draft -> Verify content aligns with `Business_Goals.md` -> Move to `Approved` -> Post publishes.

---

### User Story 4 - Monday Morning CEO Briefing (Priority: P1)

As a CEO, I want a proactive report every Sunday night that audits my bank transactions and tasks to report revenue and bottlenecks.

**Why this priority**: The "Standout Idea" of the hackathon. Essential for proactive partnership.

**Independent Test**: Run the briefing skill -> Check `vault/Briefings/` for the formatted report.

---

### User Story 5 - Persistent Reasoning (Ralph Wiggum) (Priority: P1)

As an FTE, I want a reasoning loop that creates `Plan.md` files and iterates until a task is moved to `/Done`.

**Why this priority**: Required for Silver Tier Item 4. Ensures autonomy and task completion.

---

### User Story 6 - Google Workspace MCP (Priority: P1)

As an agent, I want to use the Google Workspace MCP server for external actions like sending emails.

**Why this priority**: Required for Silver Tier Item 5. Standardizes the "Hands" architecture.

---

### Edge Cases

- **Auth Expiry**: Gmail/WhatsApp tokens expire -> System must log clear instructions to re-auth.
- **Large Attachments**: How does the Gmail watcher handle a 20MB PDF?
- **WhatsApp UI Changes**: Playwright selectors break -> How to alert the user?

## Requirements *(mandatory)*

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Gmail watcher (Python) MUST detect urgent emails and create files in `Needs_Action`.
- **FR-002**: WhatsApp watcher MUST use a persistent browser session (Playwright).
- **FR-003**: System MUST use the **Google Workspace MCP Server** for actions.
- **FR-004**: System MUST implement a "Ralph Wiggum" loop for task persistence.
- **FR-005**: **MANDATORY**: All AI reasoning, triage, drafting, and reporting MUST be implemented as **Agent Skills** in `.claude/skills/`. Python is strictly for perception and triggering.
- **FR-006**: System MUST update `Dashboard.md` and generate a `CEO Briefing` weekly via specialized skills.

### Key Entities

- **Business_Goals.md**: The source of truth for AI priorities.
- **Dashboard.md**: Real-time GUI.
- **Plan.md**: The intermediate reasoning artifact.
- **EmailMessage / ChatMessage**: Perceived communication objects.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of "Urgent" emails detected within 5 minutes of polling.
- **SC-002**: WhatsApp watcher persists session across 5+ restarts without re-QR code login.
- **SC-003**: LinkedIn posts are never published without appearing in `Approved` first (HITL integrity).
- **SC-004**: Watchers have 70%+ unit test coverage for the parsing/mapping logic.
