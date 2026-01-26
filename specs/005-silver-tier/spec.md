# Feature Specification: Silver Tier - Functional Assistant

**Feature Branch**: `005-silver-tier`
**Created**: 2026-01-19
**Status**: Planning
**Input**: Hackathon Silver Tier requirements (pages 4-5 of PDF)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - WhatsApp Watcher Integration (Priority: P1)

As an AI Employee, I want to monitor WhatsApp messages via Playwright so that I can capture urgent chat-based requests for immediate processing.

**Why this priority**: Essential perception layer. WhatsApp is a high-frequency communication channel (per hackathon PDF, page 4). Required for Silver Tier Item 2 ("Two or more Watcher scripts").

**Independent Test**: Send WhatsApp message containing "urgent" or "invoice" → Run watcher → Check `/Needs_Action` for new `WHATSAPP_*.md` file → Verify content includes sender, timestamp, and message body.

**Acceptance Scenarios**:

1. **Given** a new unread WhatsApp chat with keyword match, **When** watcher runs every 30 seconds, **Then** a `.md` file appears in `/Needs_Action` within 60 seconds with proper YAML frontmatter (sender, timestamp, priority score).
2. **Given** duplicate messages in same conversation, **When** watcher checks previously processed IDs, **Then** no duplicate files are created (idempotency).
3. **Given** no new messages since last run, **When** watcher completes cycle, **Then** no new files created and no errors logged.
4. **Given** Playwright session expires, **When** watcher detects QR code prompt, **Then** logs clear error message with recovery instructions.

---

### User Story 2 - LinkedIn Sales Posting Skill (Priority: P1)

As a user, I want the AI to autonomously draft LinkedIn posts based on my `Business_Goals.md` to generate sales and engage prospects, with human approval before publishing.

**Why this priority**: Required for Silver Tier Item 3 ("Automatically Post on LinkedIn about business to generate sales"). Transforms AI from reactive to proactive business partner. Standout hackathon feature (per PDF, page 1).

**Independent Test**: Trigger `linkedin-poster` skill → Check `/Pending_Approval` for draft post → Review content alignment with Business_Goals.md → Move to `/Approved` → Verify post appears in `/Done` with publication metadata.

**Acceptance Scenarios**:

1. **Given** Business_Goals.md defines Q1 revenue target of $10,000, **When** skill executes on Monday morning, **Then** draft post mentions progress toward goal (e.g., "We've generated $4,500 this month...").
2. **Given** skill reads Company_Handbook.md tone guidelines, **When** draft is created, **Then** post uses professional but personable voice, no spam language.
3. **Given** approval file moved to `/Approved`, **When** orchestrator detects file, **Then** post is published to LinkedIn within 2 minutes.
4. **Given** approval file moved to `/Rejected`, **When** status updated, **Then** skill logs rejection reason and does NOT attempt to publish.

---

### User Story 3 - Plan.md Creation (Persistent Reasoning Loop) (Priority: P1)

As an FTE, I want the AI to create `Plan.md` files for complex tasks and persist until completion via the Ralph Wiggum loop, enabling autonomous multi-step task execution.

**Why this priority**: Required for Silver Tier Item 4 ("Claude reasoning loop that creates Plan.md files"). Enables the AI to break down tasks, recover from partial completion, and iterate toward success. Core autonomy feature.

**Independent Test**: Drop complex task in `/Needs_Action` → Orchestrator triggers Claude → Verify `Plan.md` created in `/Plans` with checkboxes and multi-step breakdown → Loop continues until task moved to `/Done`.

**Acceptance Scenarios**:

1. **Given** task requires 3+ steps (e.g., "Send invoice to Client A and confirm receipt"), **When** Claude processes task, **Then** `Plan.md` is created with explicit steps and [ ] checkboxes.
2. **Given** Plan.md exists, **When** first execution completes partially, **Then** Ralph Wiggum loop re-injects prompt showing previous attempt and allows Claude to continue.
3. **Given** loop detects task file in `/Done`, **When** stop hook runs, **Then** loop exits gracefully and logs completion timestamp.
4. **Given** max iterations reached without completion, **When** loop limit exceeded, **Then** task moves to `/Inbox` for human review with clear error log.

---

### User Story 4 - Google Workspace MCP Integration (Priority: P1)

As an agent, I want to use the Google Workspace MCP server for external actions like sending emails, so I have standardized "hands" for taking actions.

**Why this priority**: Required for Silver Tier Item 5 ("One working MCP server for external action"). MCP provides safe, isolated interface for Claude to interact with external systems. Essential for HITL safety architecture.

**Independent Test**: Claude calls `google_workspace.gmail.create_draft` → Verify draft appears in Gmail inbox → Claude calls `google_workspace.gmail.send` → Verify email received by recipient.

**Acceptance Scenarios**:

1. **Given** approval file contains email action, **When** MCP server receives request, **Then** email is composed with subject, body, and attachments as specified.
2. **Given** MCP encounters invalid recipient email, **When** action fails, **Then** error message is logged and approval file remains in `/Pending_Approval` (no silent failure).
3. **Given** Gmail API rate limit hit, **When** MCP detects 429 error, **Then** exponential backoff retry occurs up to 3 times with delays of 2s, 4s, 8s.
4. **Given** email sent successfully, **When** action completes, **Then** log entry created in `/Logs/YYYY-MM-DD.json` with timestamp, sender, recipient, and MCP call ID.

---

### User Story 5 - Human-in-the-Loop (HITL) Approval Workflow (Priority: P1)

As a user, I want all sensitive actions (payments, bulk emails, social media posts) to require explicit approval before execution, with timeout enforcement.

**Why this priority**: Required for Silver Tier Item 6 ("Human-in-the-loop approval workflow for sensitive actions"). Prevents AI accidents and maintains user control over high-impact decisions.

**Independent Test**: Trigger sensitive action (e.g., payment > $100) → Verify approval file created in `/Pending_Approval` → Move to `/Approved` → Verify action executes within 2 minutes → Verify action logged with approval timestamp.

**Acceptance Scenarios**:

1. **Given** payment amount > $100, **When** Claude attempts to send, **Then** approval file created with action details and 24-hour expiration timestamp.
2. **Given** approval expires, **When** user does not move file by deadline, **Then** task automatically moves to `/Inbox` with expiration notice.
3. **Given** approval file in `/Pending_Approval`, **When** user moves to `/Rejected`, **Then** action is not executed and rejection reason is logged.
4. **Given** multiple approvals waiting, **When** dashboard updated, **Then** all pending approvals listed with age (oldest first) for easy prioritization.

---

### User Story 6 - Scheduling Integration (Priority: P2)

As a user, I want the AI to execute scheduled tasks (e.g., Monday morning CEO Briefing every Sunday 8 PM) via cron/Task Scheduler integration.

**Why this priority**: Required for Silver Tier Item 7 ("Basic scheduling via cron or Task Scheduler"). Enables proactive reporting and autonomous business management. Medium complexity; can be post-MVP.

**Independent Test**: Configure cron job `0 20 * * 0` (Sunday 8 PM) → Verify orchestrator triggers `ceo-briefing` skill → Check `/Briefings` for generated report with current date timestamp.

**Acceptance Scenarios**:

1. **Given** scheduled task defined in config, **When** cron time arrives, **Then** orchestrator triggers task within 30 seconds.
2. **Given** Claude Code unavailable during scheduled time, **When** task fails to execute, **Then** alert written to `/Logs` and retry queued for next cycle.
3. **Given** multiple scheduled tasks at same time, **When** orchestrator receives triggers, **Then** tasks execute sequentially without blocking each other.

---

### User Story 7 - All AI Functionality as Agent Skills (Priority: P1)

As a developer, I want all reasoning logic (triage, posting, planning, approvals) implemented as Agent Skills in `.claude/skills/`, so logic is modular, discoverable, and maintainable.

**Why this priority**: Required for Silver Tier Item 8 ("All AI functionality should be implemented as Agent Skills"). Aligns with hackathon mandate (PDF page 4) and constitutional principle X (Agent Skills as First-Class Citizens).

**Independent Test**: Run `claude --list-skills` → Verify all 9 mandatory skills listed → Check each skill has valid SKILL.md with name, description, user-invocable frontmatter → Attempt to invoke skill and verify execution without errors.

**Acceptance Scenarios**:

1. **Given** new Agent Skill created, **When** SKILL.md frontmatter includes name and description, **Then** skill auto-discovered by Claude Code within 5 seconds.
2. **Given** skill logic references Company_Handbook.md rules, **When** skill executes, **Then** decisions align with handbook (80%+ match in manual review).
3. **Given** skill encounters error, **When** exception thrown, **Then** error logged with skill name and stack trace, workflow continues gracefully.

---

### Edge Cases

- **Auth Expiry**: Gmail/WhatsApp tokens expire mid-operation → System must log clear instructions to re-authenticate and pause auto-actions until re-auth complete.
- **Large Attachments**: Gmail watcher receives 20MB PDF attachment → Watcher logs size warning but still creates task file (action deferred to Claude).
- **WhatsApp UI Changes**: Playwright selectors break due to WhatsApp UI update → Watcher logs selector error and alert to user with recovery instructions.
- **Concurrent Plan.md Creation**: Two independent tasks both create Plan.md → Files have unique IDs; Ralph loop processes sequentially without collision.
- **LinkedIn API Rate Limit**: Posting skill hits rate limit during bulk operation → Skill logs rate limit and queues post for retry tomorrow at same time.
- **MCP Server Crash**: Email MCP server crashes mid-send → Orphaned approval file remains in `/Pending_Approval`; user must manually trigger retry or move to `/Rejected`.
- **Network Offline**: All watchers go offline → Local vault continues accepting files dropped manually; watchers resume on reconnection without data loss.

---

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: WhatsApp Watcher (Python) MUST poll WhatsApp Web every 30 seconds for unread messages matching keywords in Company_Handbook.md.
- **FR-002**: WhatsApp Watcher MUST use Playwright persistent session (`storage_state`) to maintain login across restarts without re-QR code.
- **FR-003**: LinkedIn Poster Skill MUST read Business_Goals.md and generate posts aligned with revenue targets, using Company_Handbook.md tone guidelines.
- **FR-004**: LinkedIn Poster Skill MUST create draft in `/Pending_Approval/LINKEDIN_*.md` and NEVER publish without human approval.
- **FR-005**: Plan.md Creator (Process-Tasks Skill) MUST detect multi-step tasks and create structured `/Plans/PLAN_*.md` with checkboxes and step breakdown.
- **FR-006**: Ralph Wiggum Loop MUST re-inject task prompt if file not in `/Done` after first execution, looping up to 10 iterations.
- **FR-007**: Google Workspace MCP Server MUST expose `gmail.create_draft`, `gmail.send`, `calendar.create_event` with proper error handling.
- **FR-008**: Approval Workflow MUST create time-expiring files in `/Pending_Approval` for actions with financial impact (>$50), new email recipients, social media posts.
- **FR-009**: Approval files MUST expire after 24 hours; expired files auto-move to `/Inbox` with expiration notice.
- **FR-010**: Scheduler Integration MUST support cron expressions and execute via orchestrator.py's job queue.
- **FR-011**: All reasoning logic MUST reside in Agent Skills (`.claude/skills/*/SKILL.md`); Python watchers are "sensors only" with no business logic.
- **FR-012**: System MUST log all AI actions to `/Logs/YYYY-MM-DD.json` in structured JSON format with approval status, actor, result.

### Key Entities

- **WhatsApp Message**: Captured message with sender, timestamp, text, chat ID, URL for direct reply link.
- **LinkedIn Draft**: Post content, business goal alignment score, scheduling timestamp, approval status.
- **Plan.md**: Task objective, multi-step breakdown with checkboxes, estimated duration, dependencies, status.
- **Approval Request**: Action type, recipient/amount, reason, created timestamp, expiration timestamp, moved-to status.
- **Scheduled Task**: Cron expression, trigger time, skill to invoke, last execution timestamp, next execution timestamp.
- **Agent Skill**: SKILL.md with frontmatter (name, description, user-invocable), workflow steps, tool dependencies, error handling.

---

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: WhatsApp Watcher detects unread messages with priority keywords within 60 seconds of message arrival and creates actionable `.md` file.
- **SC-002**: WhatsApp session persists across 10+ watcher restarts without re-QR code login (Playwright storage_state working).
- **SC-003**: LinkedIn Poster Skill generates 2-3 posts per week autonomously; 80%+ of drafts approved by user without modification.
- **SC-004**: Plan.md files created for all tasks with 3+ steps; 90%+ of tasks completed via Ralph Wiggum loop without human re-prompting.
- **SC-005**: Google Workspace MCP Server sends emails with 100% success rate (no silent failures); all failures logged with retry strategy.
- **SC-006**: All actions requiring approval (payments, bulk email, social) create approval files BEFORE execution; 0% of sensitive actions execute without approval.
- **SC-007**: Approval files expire correctly; 100% of expired files auto-move to inbox by deadline.
- **SC-008**: Scheduled CEO Briefing executes every Sunday 8 PM ± 30 seconds with no missed executions over 4-week observation period.
- **SC-009**: All 9+ mandatory Agent Skills exist in `.claude/skills/` with valid SKILL.md; skills auto-discovered and invocable.
- **SC-010**: System audit logs 100% of sensitive actions with timestamps, approval status, and outcomes. 90+ day retention.

### Test Coverage Requirements

- **Unit Tests**:
  - Watcher parsing logic (70%+ coverage)
  - Skill decision logic (80%+ coverage)
  - Plan.md creation and validation (85%+ coverage)
  - Approval file lifecycle (90%+ coverage)

- **Integration Tests**:
  - WhatsApp watcher → Needs_Action file creation
  - LinkedIn skill → Approval file → Published post
  - Plan.md creation → Ralph loop → Task completion
  - Approval workflow → MCP server → External action → Log
  - Scheduler → Skill execution → Dashboard update

- **E2E Tests** (3 core flows):
  1. **Email Flow**: Email arrives → Gmail Watcher detects → Skill triages → Approval created → User approves → MCP sends reply → Task moves to Done.
  2. **Social Media Flow**: Business goal defined → LinkedIn Skill drafts post → User approves → Post publishes → Dashboard shows engagement metrics.
  3. **Multi-Step Task Flow**: Complex task dropped in Needs_Action → Plan.md created → Ralph loop executes steps → Task marked complete.

### Mock Test Requirements

All tests MUST use mock data to enable CI/CD without credentials:

- **Mocked External APIs**:
  - Gmail API responses (mock message objects, credentials)
  - WhatsApp Web selectors (mock DOM elements for Playwright)
  - LinkedIn API responses (mock post IDs, success codes)
  - Google Workspace MCP (mock server responses)

- **Test Fixtures**:
  - `fixtures/sample_emails/*.md` (10 test emails with various priorities)
  - `fixtures/sample_whatsapp/*.json` (5 test messages with keywords)
  - `fixtures/sample_tasks/*.md` (3 complex tasks for Ralph loop testing)
  - `fixtures/business_goals_test.md` (test Business_Goals for skill alignment)

- **Dry-Run Mode**: All watchers support `--dry-run` flag that logs intended actions without executing.

### Real Credential Test Requirements

For pre-deployment validation only:

- **Real Gmail**: 1 test email with "URGENT" keyword → Verify watcher creates file within 60s.
- **Real WhatsApp**: 1 test message to bot account → Verify session persists.
- **Real LinkedIn**: 1 test post draft → Verify LinkedIn API connectivity.
- **Real Google Workspace MCP**: 1 test email draft → Verify MCP can read/write Gmail.

**Credentials**: Stored in `.env.test` (never committed); rotated after each test run.

---

## Distinction: What's Done vs. What Needs Implementation

### Already Complete (Bronze Tier)

- Gmail Watcher with priority scoring, historical context, daily digest
- Company Handbook with decision-making rules
- Agent Skills: email-triage, ceo-briefing, linkedin-poster, process-tasks, mcp-tool-writer, skill-writer
- Vault structure (/Needs_Action, /Pending_Approval, /Done, /Logs)
- PM2 support with graceful shutdown
- CLI with `ai-employee run orchestrator` and `ai-employee run watcher gmail`
- Basic orchestrator.py that watches folders

### NEW for Silver Tier (Requires Implementation)

| Component | Status | Complexity | Notes |
|-----------|--------|-----------|-------|
| **WhatsApp Watcher** | Not started | Medium | Playwright-based; session persistence critical |
| **LinkedIn Poster Skill** | Partial (skeleton exists) | Medium | Must integrate Business_Goals.md analysis |
| **Plan.md Creator Logic** | Partial (basic structure) | High | Multi-step task detection + Ralph loop logic |
| **Ralph Wiggum Loop** | Partial (bash script exists) | High | Integration with orchestrator.py; stop hook detection |
| **Google Workspace MCP** | Not started | Medium | Server setup + Claude integration |
| **Approval Workflow** | Partial (files exist) | Medium | Add expiration logic + status tracking |
| **Scheduler Integration** | Not started | Low | cron hook in orchestrator.py |
| **Agent Skills (5 more)** | Partial (3 exist) | Medium | whatsapp-handler, approval-handler, dashboard-updater |
| **Mock Test Suite** | Not started | Medium | pytest fixtures + mocked APIs |
| **Integration Tests** | Not started | High | E2E validation of all workflows |

---

## Technical Architecture (Silver Tier)

### Perception → Reasoning → Action → Logging

```
Gmail/WhatsApp/Files (External)
         ↓
    Watchers (Python)
         ↓
    /Needs_Action/ (Vault)
         ↓
    Orchestrator.py (scheduling)
         ↓
    Claude Code (Reasoning via Agent Skills)
         ↓
    Create /Plans/PLAN_*.md
         ↓
    Ralph Wiggum Loop (persistent execution)
         ↓
    Skill Creates /Pending_Approval/*
         ↓
    User Moves to /Approved/
         ↓
    Orchestrator Detects → Calls MCP Server
         ↓
    External Action (Send Email, Post LinkedIn)
         ↓
    /Logs/YYYY-MM-DD.json (Audit Trail)
         ↓
    /Done/ (Task Completion)
```

### File Naming Convention (Silver Tier)

All task files follow strict pattern for orchestrator.py parsing:

- Email: `GMAIL_<message_id>.md`
- WhatsApp: `WHATSAPP_<chat_id>_<timestamp>.md`
- Manual task: `TASK_<uuid>.md`
- Plan: `PLAN_<task_id>.md`
- Approval: `APPROVAL_<action_type>_<recipient>_<timestamp>.md`
- Log: `YYYY-MM-DD.json` (structured JSON array of actions)
