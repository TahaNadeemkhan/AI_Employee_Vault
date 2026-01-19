# Implementation Plan: Silver Tier - Functional Assistant

**Branch**: `005-silver-tier` | **Date**: 2026-01-19 | **Spec**: `specs/005-silver-tier/spec.md`

## Summary

Enhance the AI Employee from Bronze to Silver Tier by adding WhatsApp Watcher (Playwright session persistence), LinkedIn Poster enhancements (Business_Goals.md alignment), Plan.md creation with Ralph loop integration, Google Workspace MCP server, HITL approval workflow with expiration, scheduler integration (cron), 4 new Agent Skills, comprehensive test suite (>80% coverage), and complete documentation. All delivered over 11 phases in 27 days using TDD approach.

## Technical Context

**Language/Version**: Python 3.13
**Primary Dependencies**: Playwright 1.40.0, workspace-mcp 1.7.1, Pydantic 2.12.5, FastAPI 0.109+, pytest 9.0.2+
**Storage**: SQLite (metadata), Local filesystem (vault files)
**Testing**: pytest with pytest-mock, coverage.py
**Target Platform**: Docker Compose (Bronze), Single VM (Silver future)
**Project Type**: Microservices with CLI-Agent Architecture
**Performance Goals**: <5s watcher cycles, <60s message detection, <2min approval execution
**Constraints**: 80%+ test coverage, TDD approach, <300MB memory per watcher
**Scale/Scope**: 10+ concurrent watchers, 100+ daily tasks, 50+ Agent Skills

## Constitution Check

**GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.**

- **Cloud-Native**: Yes, Docker Compose ready. ✅
- **Spec-Driven Development**: Yes, following spec.md → plan.md → tasks.md. ✅
- **Clear Tier Progression**: Bronze complete, Silver next. ✅
- **Enterprise Architecture**: Microservices pattern, structured logging, health checks. ✅
- **Security & Privacy**: .env secrets, no hardcoded credentials. ✅
- **Test-Driven Development**: TDD mandatory (Red-Green-Refactor). ✅
- **Human-in-the-Loop**: HITL approval workflow with 24-hour expiration. ✅
- **Provider Agnostic**: Ralph loop supports multi-provider via LLM_PROVIDER env. ✅
- **Production-Ready**: Prometheus metrics, JSON logging, graceful shutdown. ✅
- **Agent Skills as First-Class**: All logic in `.claude/skills/`. ✅

## Project Structure

### Documentation (this feature)

```text
specs/005-silver-tier/
├── spec.md              # Feature specification (COMPLETE)
├── plan.md              # This file (implementation plan)
└── tasks.md             # Phase 2 output (/sp.tasks command)
```

### Source Code (repository root)

```text
src/
├── ai_employee/
│   ├── watchers/
│   │   ├── whatsapp_watcher.py        # EXISTS (needs session persistence enhancement)
│   │   └── gmail_watcher.py            # EXISTS
│   ├── core/
│   │   ├── orchestrator.py             # EXISTS (needs scheduler integration)
│   │   ├── cli.py                      # EXISTS
│   │   └── base_watcher.py             # EXISTS
│   ├── integrations/
│   │   ├── linkedin/
│   │   │   ├── linkedin_poster.py      # EXISTS (needs Business_Goals.md integration)
│   │   │   └── linkedin_scheduler.py   # EXISTS
│   │   └── mcp/
│   │       └── workspace_server.py     # NEW (Google Workspace MCP)
│   └── utils/
│       ├── vault.py                    # EXISTS
│       └── logging.py                  # EXISTS
└── shared/
    ├── providers/                      # EXISTS (LLM provider abstraction)
    ├── logging/                        # EXISTS
    └── metrics/                        # EXISTS

.claude/skills/
├── email-triage/                       # EXISTS
├── linkedin-poster/                    # EXISTS (needs enhancement)
├── process-tasks/                      # EXISTS (needs Plan.md logic)
├── ceo-briefing/                       # EXISTS
├── skill-writer/                       # EXISTS
├── mcp-tool-writer/                    # EXISTS
├── whatsapp-handler/                   # NEW
├── approval-handler/                   # NEW
├── dashboard-updater/                  # NEW
└── plan-creator/                       # NEW

scripts/
├── ralph-loop.sh                       # EXISTS (needs orchestrator integration)
└── entrypoint.sh                       # EXISTS

tests/
├── unit/
│   ├── watchers/
│   │   ├── test_whatsapp_watcher.py    # NEW
│   │   ├── test_gmail_watcher.py       # EXISTS
│   │   └── test_base_watcher.py        # NEW
│   ├── integrations/
│   │   ├── test_linkedin_poster.py     # NEW
│   │   └── test_mcp_workspace.py       # NEW
│   ├── core/
│   │   ├── test_orchestrator.py        # NEW
│   │   └── test_cli.py                 # EXISTS
│   └── skills/
│       ├── test_email_triage.py        # NEW
│       ├── test_linkedin_poster_skill.py # NEW
│       └── test_process_tasks.py       # NEW
├── integration/
│   ├── test_whatsapp_to_needs_action.py  # NEW
│   ├── test_linkedin_approval_flow.py    # NEW
│   ├── test_plan_creation_and_ralph.py   # NEW
│   └── test_approval_workflow.py         # NEW
└── e2e/
    ├── test_email_flow.py               # NEW
    ├── test_social_media_flow.py        # NEW
    └── test_multi_step_task_flow.py     # NEW

fixtures/
├── sample_emails/                       # NEW
├── sample_whatsapp/                     # NEW
├── sample_tasks/                        # NEW
└── business_goals_test.md               # NEW
```

**Structure Decision**: Single project structure maintained. Watchers are Python sensors, orchestrator.py manages scheduling, Agent Skills contain all reasoning logic. Ralph loop script dispatches to Claude/Gemini/Qwen based on LLM_PROVIDER env variable.

---

## Phase 0: Environment Setup & Mock Infrastructure (Days 1-2)

**Objective**: Set up test fixtures, mock infrastructure, and development environment.

### Tasks

1. **Create Test Fixtures Structure**
   - Create `fixtures/sample_emails/` with 10 test emails (URGENT, normal, spam)
   - Create `fixtures/sample_whatsapp/` with 5 test WhatsApp messages (JSON format)
   - Create `fixtures/sample_tasks/` with 3 complex multi-step tasks
   - Create `fixtures/business_goals_test.md` with test revenue targets

   **Acceptance Criteria**:
   - All fixtures have realistic data with proper formatting
   - YAML frontmatter follows vault conventions
   - Each fixture includes edge cases (empty fields, special characters, large amounts)

2. **Setup Mock Test Infrastructure**
   - Create `tests/mocks/mock_playwright.py` for Playwright DOM simulation
   - Create `tests/mocks/mock_gmail_api.py` for Gmail API responses
   - Create `tests/mocks/mock_linkedin_api.py` for LinkedIn API responses
   - Create `tests/mocks/mock_mcp_server.py` for Google Workspace MCP

   **Acceptance Criteria**:
   - Mocks return realistic data structures
   - Support dry-run mode with `--dry-run` flag
   - No external API calls during tests

3. **Configure pytest and Coverage**
   - Update `pyproject.toml` with pytest configuration
   - Add coverage.py with 80%+ threshold
   - Create `pytest.ini` with test discovery patterns
   - Setup GitHub Actions workflow for CI/CD

   **Acceptance Criteria**:
   - `pytest` runs without errors
   - Coverage report generated in HTML format
   - CI/CD pipeline triggers on all commits to `005-silver-tier` branch

### Testing Strategy (Phase 0)

- **Unit Tests**: Mock infrastructure validation (each mock returns expected structure)
- **Integration Tests**: N/A (fixtures only)
- **E2E Tests**: N/A

### Dependencies

None (first phase)

### Risk Mitigation

- **Risk**: Fixtures don't match real data → Mitigation: Review against production samples
- **Risk**: Mocks too simple → Mitigation: Include error scenarios in mocks

---

## Phase 1: WhatsApp Watcher - Session Persistence (Days 3-5)

**Objective**: Implement Playwright persistent session for WhatsApp Watcher to maintain login across restarts.

### TDD Cycle

**RED**: Write failing tests for session persistence

1. `test_whatsapp_session_persistence()` - Verify session saved to disk
2. `test_whatsapp_resume_without_qr()` - Verify login resumes without QR code
3. `test_whatsapp_session_expiry_detection()` - Verify QR code prompt detection

**GREEN**: Implement session persistence

1. Update `whatsapp_watcher.py` to use `launch_persistent_context()` with `user_data_dir`
2. Save session state to `whatsapp_session/state.json` after successful login
3. Add session validation check before each polling cycle

**REFACTOR**: Extract session management to `SessionManager` class

### Tasks

1. **Implement Playwright Persistent Context**
   - Modify `WhatsAppWatcher._init_browser()` to use `launch_persistent_context()`
   - Set `user_data_dir=self.session_path` for persistent storage
   - Add `storage_state()` call after successful login

   **Acceptance Criteria**:
   - Session files created in `whatsapp_session/` directory
   - Browser context reuses session on restart
   - No QR code required after first login

2. **Add Session Validation**
   - Implement `_validate_session()` method to check for QR code prompt
   - Add retry logic with exponential backoff (3 attempts, 2s/4s/8s)
   - Log clear error messages when session expires

   **Acceptance Criteria**:
   - Session expiry detected within 5 seconds
   - Error log includes recovery instructions
   - Watcher gracefully exits on persistent session failure

3. **Add Session Management CLI Command**
   - Add `ai-employee session whatsapp --reset` command to CLI
   - Implement session cleanup function

   **Acceptance Criteria**:
   - `--reset` flag clears session directory
   - User prompted before deletion
   - Success confirmation displayed

### Testing Strategy (Phase 1)

- **Unit Tests**:
  - `test_session_saved_after_login()` - Verify `state.json` created
  - `test_session_loaded_on_restart()` - Mock persistent context reuse
  - `test_session_expiry_detected()` - Mock QR code selector found

- **Integration Tests**:
  - `test_whatsapp_watcher_with_mock_session()` - Full watcher cycle with mock session
  - `test_watcher_restart_without_qr()` - Restart watcher, verify no QR scan

- **E2E Tests**: N/A (requires real WhatsApp account)

### Dependencies

- Phase 0 (mock infrastructure)

### Risk Mitigation

- **Risk**: WhatsApp UI changes break selectors → Mitigation: Multiple selector fallbacks
- **Risk**: Session corruption → Mitigation: Auto-cleanup and retry logic

---

## Phase 2: LinkedIn Poster - Business_Goals.md Integration (Days 6-7)

**Objective**: Enhance LinkedIn Poster skill to read Business_Goals.md and align posts with revenue targets.

### TDD Cycle

**RED**: Write failing tests for Business_Goals.md parsing

1. `test_business_goals_parser()` - Verify revenue target extraction
2. `test_post_alignment_score()` - Verify goal alignment calculation
3. `test_post_generation_with_goals()` - Verify post mentions revenue progress

**GREEN**: Implement Business_Goals.md parser

1. Create `BusinessGoalsParser` class in `linkedin_poster.py`
2. Extract revenue targets, current MTD, and strategic focus
3. Generate posts that reference goals

**REFACTOR**: Extract parser to `src/ai_employee/utils/business_goals.py`

### Tasks

1. **Implement Business_Goals.md Parser**
   - Create `BusinessGoalsParser` class with `parse()` method
   - Extract revenue targets, current MTD, and Q1 objectives
   - Add validation for missing or malformed data

   **Acceptance Criteria**:
   - Parser extracts all fields from `Business_Goals.md`
   - Returns Pydantic model with typed fields
   - Handles missing sections gracefully

2. **Update LinkedIn Poster Skill**
   - Modify `.claude/skills/linkedin-poster/SKILL.md` instructions
   - Add Step 1.5: "Read and parse Business_Goals.md"
   - Update post templates to include goal alignment

   **Acceptance Criteria**:
   - Skill reads `vault/Business_Goals.md` before drafting posts
   - Posts mention revenue progress (e.g., "We've generated $4,500 this month toward our $10,000 goal")
   - Alignment score calculated and included in approval request

3. **Add Goal Alignment Scoring**
   - Implement `calculate_alignment_score()` function
   - Score based on: mentions revenue, mentions strategic focus, mentions active projects
   - Include score in approval request metadata

   **Acceptance Criteria**:
   - Score range: 0-100
   - Score ≥60 for posts mentioning revenue or goals
   - Score displayed in approval request

### Testing Strategy (Phase 2)

- **Unit Tests**:
  - `test_parse_business_goals()` - Verify parser extracts all fields
  - `test_calculate_alignment_score()` - Verify scoring logic
  - `test_generate_post_with_goals()` - Verify post references goals

- **Integration Tests**:
  - `test_linkedin_skill_with_business_goals()` - Full skill execution with mock Business_Goals.md

- **E2E Tests**: N/A (requires LinkedIn account)

### Dependencies

- Phase 0 (fixtures)

### Risk Mitigation

- **Risk**: Business_Goals.md structure changes → Mitigation: Flexible parser with optional fields
- **Risk**: No goals defined → Mitigation: Generate generic posts without goal references

---

## Phase 3: Plan.md Creation & Multi-Step Task Detection (Days 8-10)

**Objective**: Implement multi-step task detection and Plan.md generation in process-tasks skill.

### TDD Cycle

**RED**: Write failing tests for multi-step detection

1. `test_detect_multi_step_task()` - Verify 3+ step detection
2. `test_generate_plan_with_checkboxes()` - Verify Plan.md format
3. `test_plan_created_in_plans_folder()` - Verify file creation

**GREEN**: Implement multi-step detection logic

1. Add `is_multi_step()` function to analyze task complexity
2. Create `PlanGenerator` class with `generate_plan()` method
3. Update `process-tasks` skill to check for multi-step tasks

**REFACTOR**: Extract plan generation to `src/ai_employee/core/plan_generator.py`

### Tasks

1. **Implement Multi-Step Task Detection**
   - Create `TaskAnalyzer` class with `is_multi_step()` method
   - Heuristics: 3+ action verbs, explicit numbered steps, multiple recipients
   - Return boolean + confidence score

   **Acceptance Criteria**:
   - Detects tasks with 3+ steps (80%+ accuracy on test fixtures)
   - Returns confidence score 0-100
   - Logs reasoning for detection

2. **Implement Plan.md Generator**
   - Create `PlanGenerator` class with `generate_plan()` method
   - Template includes: objective, steps (with checkboxes), dependencies, estimated duration
   - Save to `vault/Plans/PLAN_<task_id>.md`

   **Acceptance Criteria**:
   - Plan.md follows template format
   - All steps have `[ ]` checkboxes
   - YAML frontmatter includes: `source_file`, `created`, `status`

3. **Update process-tasks Skill**
   - Modify `.claude/skills/process-tasks/SKILL.md` to add Plan.md creation step
   - Add conditional: "If task has 3+ steps, create Plan.md"
   - Update dashboard to show active plans count

   **Acceptance Criteria**:
   - Skill creates Plan.md for multi-step tasks
   - Single-step tasks skip Plan.md creation
   - Dashboard shows "Active Plans: 2"

### Testing Strategy (Phase 3)

- **Unit Tests**:
  - `test_detect_multi_step_task()` - Verify detection logic
  - `test_generate_plan_format()` - Verify Plan.md structure
  - `test_plan_yaml_frontmatter()` - Verify metadata

- **Integration Tests**:
  - `test_process_tasks_creates_plan()` - Full skill execution with multi-step task

- **E2E Tests**: N/A

### Dependencies

- Phase 0 (fixtures)
- Phase 1 (watcher outputs to test)

### Risk Mitigation

- **Risk**: False positives in detection → Mitigation: Confidence threshold (≥70%)
- **Risk**: Plan.md template too rigid → Mitigation: Allow custom sections

---

## Phase 4: Ralph Loop Integration (Days 11-13)

**Objective**: Integrate Ralph Wiggum loop with orchestrator.py for persistent task execution.

### TDD Cycle

**RED**: Write failing tests for Ralph loop integration

1. `test_ralph_loop_invoked_for_plan()` - Verify loop starts when Plan.md exists
2. `test_ralph_loop_stops_on_done()` - Verify loop exits when file in /Done
3. `test_ralph_loop_max_iterations()` - Verify 10 iteration limit

**GREEN**: Implement orchestrator integration

1. Add `RalphLoopManager` class to orchestrator.py
2. Detect Plan.md files in `vault/Plans/`
3. Invoke `scripts/ralph-loop.sh` with file path as stop hook

**REFACTOR**: Extract loop logic to `src/ai_employee/core/ralph_manager.py`

### Tasks

1. **Create RalphLoopManager**
   - Implement `RalphLoopManager` class with `start_loop()` method
   - Monitor `vault/Plans/` for new files
   - Invoke `ralph-loop.sh` with parameters: prompt, promise, file_to_watch

   **Acceptance Criteria**:
   - Loop starts when Plan.md detected
   - Loop parameters include: task objective, "TASK_COMPLETE", source file path
   - Loop runs in background subprocess

2. **Implement Stop Hook Detection**
   - Modify `ralph-loop.sh` to check file existence in `vault/Needs_Action/`
   - Exit loop when file moved to `vault/Done/`
   - Log iteration count and reason for exit

   **Acceptance Criteria**:
   - Loop exits when source file in /Done
   - Loop exits after 10 iterations (max)
   - Exit reason logged in vault/Logs/

3. **Add Loop Status to Dashboard**
   - Update dashboard.md to show "Active Ralph Loops: 2"
   - Include loop file path and iteration count
   - Add timestamp for last iteration

   **Acceptance Criteria**:
   - Dashboard shows active loops
   - Loop count decrements when loop exits
   - Iteration count updates in real-time

### Testing Strategy (Phase 4)

- **Unit Tests**:
  - `test_ralph_manager_start_loop()` - Verify subprocess invocation
  - `test_ralph_loop_stop_hook()` - Verify file detection logic
  - `test_ralph_loop_max_iterations()` - Verify limit enforcement

- **Integration Tests**:
  - `test_plan_triggers_ralph_loop()` - Full workflow from Plan.md to loop start
  - `test_ralph_loop_completes_task()` - Loop runs until task in /Done

- **E2E Tests**:
  - `test_multi_step_task_flow()` - Drop task → Plan.md created → Ralph loop runs → Task in /Done

### Dependencies

- Phase 3 (Plan.md generation)
- Existing `scripts/ralph-loop.sh`

### Risk Mitigation

- **Risk**: Loop runs indefinitely → Mitigation: 10 iteration limit + timeout
- **Risk**: Orphaned loops → Mitigation: PID tracking and cleanup on orchestrator restart

---

## Phase 5: Google Workspace MCP Server (Days 14-16)

**Objective**: Implement Google Workspace MCP server for Gmail and Calendar actions.

### TDD Cycle

**RED**: Write failing tests for MCP server

1. `test_mcp_server_starts()` - Verify server starts on port
2. `test_gmail_create_draft()` - Verify draft creation
3. `test_gmail_send_email()` - Verify email sending

**GREEN**: Implement MCP server

1. Install `workspace-mcp` package (already in pyproject.toml)
2. Create `src/ai_employee/integrations/mcp/workspace_server.py`
3. Expose tools: `gmail.create_draft`, `gmail.send`, `calendar.create_event`

**REFACTOR**: Add error handling and retry logic

### Tasks

1. **Setup Google Workspace MCP Server**
   - Install `workspace-mcp>=1.7.1` (already in dependencies)
   - Create `workspace_server.py` with server initialization
   - Configure OAuth credentials from `.env`

   **Acceptance Criteria**:
   - Server starts without errors
   - Credentials loaded from `GMAIL_CREDENTIALS_PATH` env var
   - Health check endpoint responds with 200

2. **Implement Gmail Tools**
   - Expose `gmail.create_draft(subject, body, to, attachments)`
   - Expose `gmail.send(draft_id)` or `gmail.send_direct(subject, body, to)`
   - Expose `gmail.list_messages(query, max_results)`

   **Acceptance Criteria**:
   - Tools callable from Claude Code via MCP
   - Errors return structured JSON with error code
   - Rate limiting implemented (100 requests/minute)

3. **Implement Calendar Tools**
   - Expose `calendar.create_event(summary, start, end, attendees)`
   - Expose `calendar.list_events(time_min, time_max)`

   **Acceptance Criteria**:
   - Events created with correct timezone
   - Attendees receive invitations
   - Conflicts detected and logged

4. **Add MCP Server to Orchestrator**
   - Start MCP server in orchestrator.py on startup
   - Add graceful shutdown hook
   - Log all MCP calls to audit trail

   **Acceptance Criteria**:
   - MCP server starts with orchestrator
   - Server stops cleanly on SIGTERM
   - All calls logged with request ID

### Testing Strategy (Phase 5)

- **Unit Tests**:
  - `test_mcp_server_initialization()` - Verify server starts
  - `test_gmail_create_draft_mock()` - Mock Gmail API call
  - `test_calendar_create_event_mock()` - Mock Calendar API call

- **Integration Tests**:
  - `test_mcp_gmail_draft_creation()` - Full draft creation flow
  - `test_mcp_error_handling()` - Verify error responses

- **E2E Tests**: N/A (requires real Gmail account for pre-deployment validation)

### Dependencies

- Phase 0 (mock Gmail API)

### Risk Mitigation

- **Risk**: OAuth token expiry → Mitigation: Auto-refresh with exponential backoff
- **Risk**: API rate limits → Mitigation: Rate limiter with queue
- **Risk**: MCP server crash → Mitigation: Supervisor process restarts server

---

## Phase 6: HITL Approval Workflow with Expiration (Days 17-19)

**Objective**: Implement 24-hour expiration for approval requests and auto-move to /Inbox.

### TDD Cycle

**RED**: Write failing tests for expiration logic

1. `test_approval_expires_after_24h()` - Verify expiration detection
2. `test_expired_approval_moved_to_inbox()` - Verify auto-move
3. `test_approval_status_tracking()` - Verify status updates

**GREEN**: Implement expiration logic

1. Add `ExpirationManager` class to orchestrator.py
2. Check approval file timestamps on each cycle
3. Move expired files to /Inbox with notice

**REFACTOR**: Extract to `src/ai_employee/core/approval_manager.py`

### Tasks

1. **Implement Expiration Detection**
   - Add `ExpirationManager` class with `check_expirations()` method
   - Read `expires` field from YAML frontmatter
   - Compare with current timestamp

   **Acceptance Criteria**:
   - Expiration checked every orchestrator cycle
   - Expired files detected within 60 seconds
   - Expiration logged with reason

2. **Implement Auto-Move to Inbox**
   - Move expired approval files to `vault/Inbox/`
   - Add expiration notice to file content
   - Update source file status to "expired"

   **Acceptance Criteria**:
   - Expired files in /Inbox with "EXPIRED" prefix
   - Notice includes: expiration time, reason, next steps
   - Source file moved back to /Needs_Action

3. **Add Approval Status Tracking**
   - Track approval status: pending, approved, rejected, expired
   - Log all status changes to audit trail
   - Update dashboard with pending approvals count

   **Acceptance Criteria**:
   - Status tracked in YAML frontmatter
   - All changes logged to `vault/Logs/YYYY-MM-DD.json`
   - Dashboard shows "Pending Approvals: 3 (oldest: 18 hours ago)"

### Testing Strategy (Phase 6)

- **Unit Tests**:
  - `test_detect_expiration()` - Verify timestamp comparison
  - `test_move_expired_to_inbox()` - Verify file movement
  - `test_status_tracking()` - Verify log entries

- **Integration Tests**:
  - `test_approval_workflow_with_expiration()` - Full workflow with mock time
  - `test_expired_file_recovery()` - Verify source file moved back

- **E2E Tests**:
  - `test_approval_expires_naturally()` - Create approval, wait 24h (simulated), verify move

### Dependencies

- Phase 5 (approval workflow from orchestrator.py already exists)

### Risk Mitigation

- **Risk**: Time zone issues → Mitigation: Use UTC timestamps consistently
- **Risk**: Clock skew → Mitigation: Add 1-hour grace period

---

## Phase 7: Scheduler Integration (Cron Support) (Days 20-21)

**Objective**: Add cron-based task scheduling to orchestrator.py.

### TDD Cycle

**RED**: Write failing tests for scheduler

1. `test_schedule_task()` - Verify cron job registration
2. `test_scheduled_task_executes()` - Verify task runs at scheduled time
3. `test_multiple_scheduled_tasks()` - Verify multiple cron jobs

**GREEN**: Implement scheduler

1. Add `schedule` library (already in dependencies)
2. Create `SchedulerManager` class
3. Parse cron expressions and register jobs

**REFACTOR**: Extract to `src/ai_employee/core/scheduler.py`

### Tasks

1. **Implement SchedulerManager**
   - Create `SchedulerManager` class with `register_job()` method
   - Parse cron expressions (e.g., `0 20 * * 0` for Sunday 8 PM)
   - Execute registered jobs at scheduled times

   **Acceptance Criteria**:
   - Supports standard cron syntax (5 fields)
   - Jobs run within 30 seconds of scheduled time
   - Multiple jobs run sequentially

2. **Add Scheduled Tasks Configuration**
   - Create `config/scheduled_tasks.yaml` with task definitions
   - Format: `{ "name": "ceo-briefing", "cron": "0 20 * * 0", "skill": "ceo-briefing" }`
   - Load config on orchestrator startup

   **Acceptance Criteria**:
   - Config file parsed without errors
   - Invalid cron expressions logged as warnings
   - Jobs registered on startup

3. **Integrate Scheduler with Orchestrator**
   - Add scheduler to orchestrator main loop
   - Check for pending jobs every cycle
   - Log scheduled task execution

   **Acceptance Criteria**:
   - Scheduler runs in main orchestrator loop
   - Jobs execute at correct times
   - All executions logged

### Testing Strategy (Phase 7)

- **Unit Tests**:
  - `test_parse_cron_expression()` - Verify cron parsing
  - `test_register_job()` - Verify job registration
  - `test_execute_scheduled_job()` - Verify job execution

- **Integration Tests**:
  - `test_scheduler_with_orchestrator()` - Full scheduler integration
  - `test_multiple_cron_jobs()` - Multiple jobs running

- **E2E Tests**: N/A (requires time simulation)

### Dependencies

- Phase 5 (skill invoker)

### Risk Mitigation

- **Risk**: Missed scheduled tasks → Mitigation: Catch-up logic for missed jobs
- **Risk**: Long-running jobs block scheduler → Mitigation: Run jobs in separate threads

---

## Phase 8: Agent Skills Expansion (4 New Skills) (Days 22-23)

**Objective**: Create 4 new Agent Skills: whatsapp-handler, approval-handler, dashboard-updater, plan-creator.

### TDD Cycle

**RED**: Write failing tests for each skill

1. `test_whatsapp_handler_skill()` - Verify WhatsApp message processing
2. `test_approval_handler_skill()` - Verify approval creation
3. `test_dashboard_updater_skill()` - Verify dashboard updates
4. `test_plan_creator_skill()` - Verify Plan.md generation

**GREEN**: Implement each skill

**REFACTOR**: Ensure all skills follow template

### Tasks

1. **Create whatsapp-handler Skill**
   - Create `.claude/skills/whatsapp-handler/SKILL.md`
   - Instructions: Read WHATSAPP_*.md files, extract urgency, respond or escalate
   - Tools: Read, Write, Edit, Bash

   **Acceptance Criteria**:
   - Skill auto-discovered by Claude Code
   - Processes WhatsApp messages from /Needs_Action
   - Creates response drafts in /Pending_Approval

2. **Create approval-handler Skill**
   - Create `.claude/skills/approval-handler/SKILL.md`
   - Instructions: Check /Pending_Approval for new files, create approval requests
   - Tools: Read, Write, Edit

   **Acceptance Criteria**:
   - Skill detects files requiring approval
   - Creates approval requests with metadata
   - Updates status tracking

3. **Create dashboard-updater Skill**
   - Create `.claude/skills/dashboard-updater/SKILL.md`
   - Instructions: Update dashboard.md with counts, recent activity, pending approvals
   - Tools: Read, Edit

   **Acceptance Criteria**:
   - Skill updates all dashboard sections
   - Counts accurate (Needs_Action, Done, Pending_Approval)
   - Recent activity sorted chronologically

4. **Create plan-creator Skill**
   - Create `.claude/skills/plan-creator/SKILL.md`
   - Instructions: Analyze task, generate Plan.md with steps and checkboxes
   - Tools: Read, Write

   **Acceptance Criteria**:
   - Skill detects multi-step tasks
   - Generates Plan.md in correct format
   - Includes all required sections

### Testing Strategy (Phase 8)

- **Unit Tests**:
  - `test_whatsapp_handler_logic()` - Verify message processing
  - `test_approval_handler_logic()` - Verify approval creation
  - `test_dashboard_updater_logic()` - Verify count calculation
  - `test_plan_creator_logic()` - Verify plan generation

- **Integration Tests**:
  - `test_invoke_whatsapp_handler()` - Full skill execution
  - `test_invoke_approval_handler()` - Full skill execution
  - `test_invoke_dashboard_updater()` - Full skill execution
  - `test_invoke_plan_creator()` - Full skill execution

- **E2E Tests**: Covered in Phase 10

### Dependencies

- All previous phases (skills use components from other phases)

### Risk Mitigation

- **Risk**: Skills too complex → Mitigation: Keep logic minimal, delegate to Python modules
- **Risk**: Skills not discovered → Mitigation: Validate frontmatter format

---

## Phase 9: Test Suite Completion (>80% Coverage) (Days 24-25)

**Objective**: Achieve >80% test coverage across all modules.

### TDD Cycle

**RED**: Identify untested code paths via coverage report

**GREEN**: Write tests for uncovered code

**REFACTOR**: Remove redundant tests

### Tasks

1. **Run Coverage Analysis**
   - Run `pytest --cov=src --cov-report=html`
   - Identify modules with <80% coverage
   - Prioritize critical paths (orchestrator, watchers, skills)

   **Acceptance Criteria**:
   - Coverage report generated
   - All modules identified
   - Priority list created

2. **Write Missing Unit Tests**
   - Focus on edge cases, error paths, validation logic
   - Target modules: orchestrator.py, whatsapp_watcher.py, linkedin_poster.py

   **Acceptance Criteria**:
   - All critical modules ≥85% coverage
   - All error paths tested
   - All validation logic tested

3. **Write Missing Integration Tests**
   - Test interactions between components
   - Focus on: watcher → orchestrator → skill → MCP → logs

   **Acceptance Criteria**:
   - All major workflows covered
   - Cross-component interactions tested
   - Mocks used appropriately

4. **Write E2E Tests**
   - Test complete user flows:
     - Email arrives → Triage → Approval → MCP sends reply → Done
     - WhatsApp message → Plan.md → Ralph loop → Done
     - LinkedIn post → Approval → Publish → Dashboard update

   **Acceptance Criteria**:
   - All 3 flows pass end-to-end
   - Tests run in <5 minutes
   - No external dependencies (mocks only)

### Testing Strategy (Phase 9)

- **Unit Tests**: 50+ tests, 85%+ coverage
- **Integration Tests**: 15+ tests, all major workflows
- **E2E Tests**: 3 tests, full user flows

### Dependencies

- All previous phases (tests for all components)

### Risk Mitigation

- **Risk**: Tests brittle → Mitigation: Use fixtures and factories
- **Risk**: Tests slow → Mitigation: Parallelize with pytest-xdist

---

## Phase 10: Refactoring & Optimization (Day 26)

**Objective**: Refactor code for maintainability, performance, and clarity.

### Tasks

1. **Extract Shared Logic**
   - Move common functions to `src/shared/`
   - Create utility modules: `file_utils.py`, `time_utils.py`, `validation_utils.py`

   **Acceptance Criteria**:
   - No code duplication
   - Shared functions tested independently
   - All imports updated

2. **Optimize Performance**
   - Profile orchestrator cycle time (target: <5s)
   - Optimize watcher polling (reduce API calls)
   - Add caching for Business_Goals.md parsing

   **Acceptance Criteria**:
   - Orchestrator cycle <5s
   - Watcher memory usage <300MB
   - No unnecessary API calls

3. **Improve Error Handling**
   - Add structured error classes: `WatcherError`, `ApprovalError`, `MCPError`
   - Add error recovery strategies
   - Log errors with context

   **Acceptance Criteria**:
   - All exceptions caught and logged
   - User-friendly error messages
   - Recovery strategies documented

### Testing Strategy (Phase 10)

- **Unit Tests**: Verify refactored functions
- **Integration Tests**: Verify performance improvements
- **E2E Tests**: Verify no regressions

### Dependencies

- Phase 9 (all code complete)

### Risk Mitigation

- **Risk**: Refactoring breaks tests → Mitigation: Run full test suite after each change
- **Risk**: Performance regressions → Mitigation: Profile before and after

---

## Phase 11: Documentation & Handoff (Day 27)

**Objective**: Complete documentation for Silver Tier features.

### Tasks

1. **Update README.md**
   - Add Silver Tier features section
   - Add setup instructions for WhatsApp, LinkedIn, MCP
   - Add troubleshooting guide

   **Acceptance Criteria**:
   - README covers all new features
   - Setup steps tested by fresh user
   - Screenshots included

2. **Create Architecture Documentation**
   - Document Silver Tier architecture diagram
   - Explain orchestrator workflow
   - Explain Ralph loop integration

   **Acceptance Criteria**:
   - Architecture doc in `docs/architecture-silver.md`
   - Diagrams in Mermaid format
   - All components explained

3. **Create Deployment Guide**
   - Document deployment to single VM
   - Include Docker Compose setup
   - Include environment variable reference

   **Acceptance Criteria**:
   - Deployment guide in `docs/deployment-silver.md`
   - All env vars documented
   - Tested on clean VM

4. **Create User Guide**
   - Document how to use WhatsApp Watcher
   - Document how to approve actions
   - Document how to configure scheduled tasks

   **Acceptance Criteria**:
   - User guide in `docs/user-guide-silver.md`
   - Screenshots for each feature
   - FAQs included

### Testing Strategy (Phase 11)

- **Manual Testing**: Follow all documentation steps
- **User Acceptance Testing**: Fresh user follows guides

### Dependencies

- All previous phases (documentation covers all features)

### Risk Mitigation

- **Risk**: Documentation outdated → Mitigation: Review during Phase 11 only
- **Risk**: Missing steps → Mitigation: Peer review by another developer

---

## Overall Testing Strategy

### Mock Test Requirements

All tests use mocked external APIs:

- **Mocked Gmail API**: `tests/mocks/mock_gmail_api.py`
- **Mocked WhatsApp DOM**: `tests/mocks/mock_playwright.py`
- **Mocked LinkedIn API**: `tests/mocks/mock_linkedin_api.py`
- **Mocked Google Workspace MCP**: `tests/mocks/mock_mcp_server.py`

### Real Credential Test Requirements

Pre-deployment validation only:

1. **Real Gmail**: 1 test email with "URGENT" keyword → Verify watcher creates file within 60s
2. **Real WhatsApp**: 1 test message to bot account → Verify session persists
3. **Real LinkedIn**: 1 test post draft → Verify LinkedIn API connectivity
4. **Real Google Workspace MCP**: 1 test email draft → Verify MCP can read/write Gmail

**Credentials**: Stored in `.env.test` (never committed), rotated after each test run.

### Test Coverage Goals

- **Unit Tests**: >85% coverage
- **Integration Tests**: All major workflows
- **E2E Tests**: 3 complete user flows

### CI/CD Pipeline

- **Trigger**: All commits to `005-silver-tier` branch
- **Steps**:
  1. Run linter (black, mypy)
  2. Run unit tests
  3. Run integration tests
  4. Generate coverage report
  5. Fail if coverage <80%

---

## Risk Analysis & Mitigation

### Top Risks

1. **WhatsApp UI Changes Break Selectors**
   - **Impact**: High (watcher stops working)
   - **Mitigation**: Multiple selector fallbacks, selector validation on startup
   - **Blast Radius**: Single watcher
   - **Kill Switch**: Manual watcher disable via CLI

2. **Ralph Loop Runs Indefinitely**
   - **Impact**: Medium (resource exhaustion)
   - **Mitigation**: 10 iteration limit, 10-minute timeout, PID tracking
   - **Blast Radius**: Single task
   - **Kill Switch**: `kill -9 <ralph_pid>`

3. **MCP Server Crash Mid-Send**
   - **Impact**: Medium (orphaned approval files)
   - **Mitigation**: Supervisor process, transaction logging, manual retry
   - **Blast Radius**: Single email
   - **Kill Switch**: Restart MCP server

---

## Deployment Strategy

### Bronze Tier (Current)

- **Command**: `docker-compose up`
- **Components**: Orchestrator, Gmail Watcher, Agent Skills
- **Status**: Implemented

### Silver Tier (This Release)

- **Command**: `docker-compose up`
- **New Components**: WhatsApp Watcher, LinkedIn Poster, MCP Server, Ralph Loop, Scheduler
- **Status**: To be implemented

### Future (Gold Tier)

- **Target**: Kubernetes cluster
- **Command**: `kubectl apply -f deploy/kubernetes/`
- **Status**: Not in scope

---

## Acceptance Criteria (Silver Tier)

### Functional Requirements

- **FR-001**: ✅ WhatsApp Watcher polls every 30 seconds with persistent session
- **FR-002**: ✅ LinkedIn Poster reads Business_Goals.md and aligns posts
- **FR-003**: ✅ Plan.md created for 3+ step tasks
- **FR-004**: ✅ Ralph Wiggum loop persists until task in /Done
- **FR-005**: ✅ Google Workspace MCP exposes Gmail and Calendar tools
- **FR-006**: ✅ Approval files expire after 24 hours
- **FR-007**: ✅ Scheduler executes cron-based tasks
- **FR-008**: ✅ All 9+ Agent Skills auto-discovered

### Success Criteria

- **SC-001**: ✅ WhatsApp messages detected within 60 seconds
- **SC-002**: ✅ WhatsApp session persists across 10+ restarts
- **SC-003**: ✅ LinkedIn posts mention revenue progress
- **SC-004**: ✅ Plan.md created for all multi-step tasks
- **SC-005**: ✅ MCP server 100% success rate (no silent failures)
- **SC-006**: ✅ Approval workflow prevents unauthorized actions
- **SC-007**: ✅ Scheduled tasks execute within 30 seconds of cron time
- **SC-008**: ✅ Test coverage >80%

---

## Definition of Done

- [ ] All 11 phases completed
- [ ] All acceptance criteria met
- [ ] Test coverage >80%
- [ ] All E2E tests passing
- [ ] Documentation complete
- [ ] Code reviewed
- [ ] Deployed to staging environment
- [ ] User acceptance testing passed

---

## Complexity Tracking

No Constitution violations. All requirements follow established principles.

---

## Follow-Up Tasks (Gold Tier)

- Kubernetes deployment
- Multi-region failover
- 3-provider LLM fallback
- Auto-scaling based on queue depth
- Full observability stack (Jaeger, ELK)

---

*This plan follows Spec-Driven Development (SDD) methodology and adheres to the AI Employee Vault Constitution v2.0.0.*

---

### Critical Files for Implementation

Based on this plan, the 5 most critical files for implementing Silver Tier are:

- `/mnt/d/piaic/AI_Employee_Vault/src/ai_employee/watchers/whatsapp_watcher.py` - Needs session persistence enhancement with `launch_persistent_context()`
- `/mnt/d/piaic/AI_Employee_Vault/src/ai_employee/core/orchestrator.py` - Needs Ralph loop integration, expiration manager, and scheduler integration
- `/mnt/d/piaic/AI_Employee_Vault/.claude/skills/linkedin-poster/SKILL.md` - Needs Business_Goals.md parser integration
- `/mnt/d/piaic/AI_Employee_Vault/.claude/skills/process-tasks/SKILL.md` - Needs multi-step task detection and Plan.md generation logic
- `/mnt/d/piaic/AI_Employee_Vault/scripts/ralph-loop.sh` - Needs orchestrator integration and stop hook enhancement
