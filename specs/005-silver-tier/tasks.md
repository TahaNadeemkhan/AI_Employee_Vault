# Tasks: Silver Tier - Functional Assistant

**Input**: Design documents from `/mnt/d/piaic/AI_Employee_Vault/specs/005-silver-tier/`
**Prerequisites**: plan.md (complete), spec.md (complete)

**Tests**: TDD approach mandatory. All tests use mocks (no external credentials in CI/CD). Real credential tests in separate files for pre-deployment validation only.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[P1/P2/P3]**: Priority level from spec (P1 = MVP scope)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Single project structure**: `src/`, `tests/`, `.claude/skills/` at repository root
- All paths relative to `/mnt/d/piaic/AI_Employee_Vault/`

---

## Phase 0: Environment Setup & Mock Infrastructure (Days 1-2)

**Purpose**: Set up test fixtures, mock infrastructure, and development environment for all user stories.

**⚠️ CRITICAL**: All mocks must be ready before any TDD cycles begin.

### Fixture Creation

- [ ] T001 [P] [Setup] Create `fixtures/sample_emails/` directory with 10 test email files (URGENT, normal, spam, large attachments, special characters)
- [ ] T002 [P] [Setup] Create `fixtures/sample_whatsapp/` directory with 5 test WhatsApp message JSON files (keywords, no keywords, duplicate IDs, URLs, timestamps)
- [ ] T003 [P] [Setup] Create `fixtures/sample_tasks/` directory with 3 complex multi-step task files (3-step, 5-step, 10-step with dependencies)
- [ ] T004 [P] [Setup] Create `fixtures/business_goals_test.md` with test revenue targets ($10k Q1, $4.5k MTD, 3 strategic objectives)
- [ ] T005 [P] [Setup] Create `fixtures/company_handbook_test.md` with test decision rules and tone guidelines

### Mock Infrastructure

- [ ] T006 [P] [Setup] Create `tests/mocks/mock_playwright.py` with Playwright DOM simulation (selectors, state storage, QR code detection)
- [ ] T007 [P] [Setup] Create `tests/mocks/mock_gmail_api.py` with Gmail API response mocks (message list, get, create draft, send)
- [ ] T008 [P] [Setup] Create `tests/mocks/mock_linkedin_api.py` with LinkedIn API response mocks (post creation, rate limits, success codes)
- [ ] T009 [P] [Setup] Create `tests/mocks/mock_mcp_server.py` with Google Workspace MCP server response mocks (tools, errors, retry scenarios)

### Testing Framework Configuration

- [ ] T010 [Setup] Update `pyproject.toml` with pytest configuration (test discovery, markers, coverage threshold 80%)
- [ ] T011 [Setup] Create `pytest.ini` with test patterns and fixtures discovery
- [ ] T012 [Setup] Add `pytest-mock`, `pytest-asyncio`, `pytest-cov` to dependencies in `pyproject.toml`
- [ ] T013 [Setup] Create `.github/workflows/ci.yml` for CI/CD pipeline (lint → unit → integration → coverage check)
- [ ] T014 [Setup] Create `tests/conftest.py` with shared fixtures (vault_path, temp_dirs, mock_time)

**Checkpoint Phase 0**: Run `pytest tests/mocks/` and verify all mocks return expected structures without external API calls.

---

## Phase 1: Foundational Prerequisites (Days 2-3)

**Purpose**: Shared components that ALL user stories depend on. MUST be complete before ANY user story implementation.

**⚠️ CRITICAL**: No user story work can begin until this phase is complete.

### Shared Utilities

- [ ] T015 [P] [Foundation] Create `src/ai_employee/utils/file_utils.py` with functions: read_yaml_frontmatter(), write_yaml_frontmatter(), move_file_with_logging()
- [ ] T016 [P] [Foundation] Create `src/ai_employee/utils/time_utils.py` with functions: parse_timestamp(), is_expired(), calculate_expiration()
- [ ] T017 [P] [Foundation] Create `src/ai_employee/utils/validation_utils.py` with functions: validate_email(), validate_file_path(), validate_cron_expression()
- [ ] T018 [P] [Foundation] Create unit tests for file_utils in `tests/unit/utils/test_file_utils.py` (8 tests: read, write, move, error handling)
- [ ] T019 [P] [Foundation] Create unit tests for time_utils in `tests/unit/utils/test_time_utils.py` (6 tests: parse, expiry, calculation)
- [ ] T020 [P] [Foundation] Create unit tests for validation_utils in `tests/unit/utils/test_validation_utils.py` (9 tests: email, path, cron validation)

### Base Watcher Enhancements

- [ ] T021 [Foundation] Enhance `src/ai_employee/core/base_watcher.py` with `--dry-run` flag support (log actions without executing)
- [ ] T022 [Foundation] Add `run_cycle()` abstract method to BaseWatcher with timing metrics
- [ ] T023 [Foundation] Create unit tests for BaseWatcher in `tests/unit/core/test_base_watcher.py` (5 tests: initialization, dry-run mode, metrics, error handling, cycle execution)

### Vault Helper

- [ ] T024 [Foundation] Enhance `src/ai_employee/utils/vault.py` with functions: count_files_in_folder(), get_recent_activity(), get_pending_approvals()
- [ ] T025 [Foundation] Create unit tests for vault helpers in `tests/unit/utils/test_vault.py` (7 tests: count, activity, approvals)

**Checkpoint Phase 1**: Run `pytest tests/unit/` and verify >85% coverage on all foundational modules.

---

## Phase 2: US1 - WhatsApp Watcher Integration (Priority: P1) 🎯 MVP (Days 3-5)

**Goal**: Implement WhatsApp Watcher with Playwright persistent session to maintain login across restarts.

**Independent Test**: Send WhatsApp message with "urgent" keyword → Run watcher → Verify `/Needs_Action/WHATSAPP_*.md` created within 60 seconds.

### TDD Cycle: RED (Write Failing Tests First)

- [ ] T026 [P] [US1] Create `tests/unit/watchers/test_whatsapp_session.py` with test_session_saved_after_login() (should FAIL initially)
- [ ] T027 [P] [US1] Add test_session_loaded_on_restart() to test_whatsapp_session.py (should FAIL initially)
- [ ] T028 [P] [US1] Add test_session_expiry_detected() with mock QR code selector (should FAIL initially)
- [ ] T029 [US1] Run tests and confirm all 3 tests FAIL (no implementation yet)

### TDD Cycle: GREEN (Implement to Pass Tests)

- [ ] T030 [US1] Update `src/ai_employee/watchers/whatsapp_watcher.py` - modify `_init_browser()` to use `launch_persistent_context(user_data_dir='whatsapp_session/')`
- [ ] T031 [US1] Add `_save_session()` method to WhatsAppWatcher that calls `context.storage_state(path='whatsapp_session/state.json')`
- [ ] T032 [US1] Add `_validate_session()` method with QR code detection logic (check for QR code selectors)
- [ ] T033 [US1] Add retry logic with exponential backoff (3 attempts: 2s, 4s, 8s delays) in `_validate_session()`
- [ ] T034 [US1] Run tests and confirm all 3 session tests now PASS

### Implementation: Message Parsing & File Creation

- [ ] T035 [P] [US1] Create `tests/unit/watchers/test_whatsapp_parser.py` with tests for parsing message fields (sender, timestamp, text, chat_id)
- [ ] T036 [US1] Implement `_parse_message()` method in whatsapp_watcher.py to extract all message fields
- [ ] T037 [US1] Implement `_create_needs_action_file()` method to write `WHATSAPP_<chat_id>_<timestamp>.md` with YAML frontmatter
- [ ] T038 [US1] Add keyword detection logic using Company_Handbook.md keywords (urgent, invoice, payment, help)
- [ ] T039 [US1] Run parser tests and verify all pass

### Integration Tests

- [ ] T040 [US1] Create `tests/integration/test_whatsapp_to_needs_action.py` with full watcher cycle test (mock DOM → parse → file creation)
- [ ] T041 [US1] Add test_watcher_restart_without_qr() - restart watcher with existing session, verify no QR scan required
- [ ] T042 [US1] Add test_duplicate_message_idempotency() - verify same message ID doesn't create duplicate files
- [ ] T043 [US1] Run integration tests and verify all pass

### CLI & Session Management

- [ ] T044 [US1] Add `session` command group to `src/ai_employee/core/cli.py` with `whatsapp` subcommand
- [ ] T045 [US1] Implement `session whatsapp --reset` flag to clear session directory with user confirmation
- [ ] T046 [US1] Create unit tests for CLI session commands in `tests/unit/core/test_cli_session.py`

### TDD Cycle: REFACTOR

- [ ] T047 [US1] Extract session management to `src/ai_employee/watchers/session_manager.py` class (SessionManager with save(), load(), validate() methods)
- [ ] T048 [US1] Refactor WhatsAppWatcher to use SessionManager
- [ ] T049 [US1] Run all US1 tests again and verify still passing after refactor

**Checkpoint US1**: Run `ai-employee run watcher whatsapp --dry-run` and verify session persistence, message detection, file creation (with mocks).

---

## Phase 3: US2 - LinkedIn Sales Posting Skill (Priority: P1) 🎯 MVP (Days 6-7)

**Goal**: Enhance LinkedIn Poster skill to read Business_Goals.md and align posts with revenue targets.

**Independent Test**: Trigger `linkedin-poster` skill → Verify `/Pending_Approval/LINKEDIN_*.md` created with revenue progress mention.

### TDD Cycle: RED (Write Failing Tests First)

- [ ] T050 [P] [US2] Create `tests/unit/integrations/test_business_goals_parser.py` with test_parse_revenue_targets() (should FAIL initially)
- [ ] T051 [P] [US2] Add test_parse_strategic_objectives() to business goals parser tests (should FAIL initially)
- [ ] T052 [P] [US2] Add test_handle_missing_goals_gracefully() (should FAIL initially)
- [ ] T053 [US2] Run tests and confirm all parser tests FAIL (no implementation yet)

### TDD Cycle: GREEN (Implement Parser)

- [ ] T054 [US2] Create `src/ai_employee/utils/business_goals.py` with BusinessGoalsParser class
- [ ] T055 [US2] Implement `parse()` method to extract revenue_target, current_mtd, q1_objectives from Business_Goals.md
- [ ] T056 [US2] Add Pydantic model BusinessGoals with typed fields (revenue_target: int, current_mtd: int, objectives: List[str])
- [ ] T057 [US2] Add validation for missing sections (return defaults if sections not found)
- [ ] T058 [US2] Run parser tests and verify all now PASS

### TDD Cycle: RED (Goal Alignment Tests)

- [ ] T059 [P] [US2] Create `tests/unit/integrations/test_linkedin_alignment.py` with test_calculate_alignment_score_with_revenue_mention() (should FAIL)
- [ ] T060 [P] [US2] Add test_calculate_alignment_score_without_goals() (should FAIL)
- [ ] T061 [US2] Run alignment tests and confirm FAIL

### TDD Cycle: GREEN (Implement Alignment Scoring)

- [ ] T062 [US2] Add `calculate_alignment_score(post_text: str, goals: BusinessGoals)` function to business_goals.py
- [ ] T063 [US2] Implement scoring logic: +40 for revenue mention, +30 for objectives mention, +30 for strategic focus mention (max 100)
- [ ] T064 [US2] Run alignment tests and verify now PASS

### Skill Enhancement

- [ ] T065 [US2] Update `.claude/skills/linkedin-poster/SKILL.md` - add Step 1.5: "Read and parse vault/Business_Goals.md using BusinessGoalsParser"
- [ ] T066 [US2] Update SKILL.md to include goal alignment score in approval request metadata
- [ ] T067 [US2] Add post template examples that mention revenue progress (e.g., "We've hit $4,500 this month toward our $10,000 Q1 goal!")

### Integration Tests

- [ ] T068 [US2] Create `tests/integration/test_linkedin_skill_with_goals.py` - full skill execution with mock Business_Goals.md
- [ ] T069 [US2] Add test_skill_generates_post_with_revenue_mention() - verify post text includes revenue progress
- [ ] T070 [US2] Add test_skill_calculates_alignment_score() - verify score ≥60 for goal-aligned posts
- [ ] T071 [US2] Run integration tests and verify all pass

### TDD Cycle: REFACTOR

- [ ] T072 [US2] Extract post generation logic from SKILL.md to `src/ai_employee/integrations/linkedin/post_generator.py`
- [ ] T073 [US2] Ensure BusinessGoalsParser is reusable by other skills
- [ ] T074 [US2] Run all US2 tests again and verify still passing after refactor

**Checkpoint US2**: Invoke `linkedin-poster` skill with test Business_Goals.md and verify draft post created with >60 alignment score.

---

## Phase 4: US3 - Plan.md Creation & Ralph Loop (Priority: P1) 🎯 MVP (Days 8-13)

**Goal**: Implement multi-step task detection, Plan.md generation, and Ralph Wiggum loop integration for persistent execution.

**Independent Test**: Drop complex 3-step task in `/Needs_Action` → Verify `Plan.md` created in `/Plans` → Loop continues until task in `/Done`.

### Part A: Multi-Step Task Detection (Days 8-9)

#### TDD Cycle: RED (Write Failing Tests)

- [ ] T075 [P] [US3] Create `tests/unit/core/test_task_analyzer.py` with test_detect_multi_step_task_with_3_steps() (should FAIL)
- [ ] T076 [P] [US3] Add test_detect_single_step_task() - should return False (should FAIL)
- [ ] T077 [P] [US3] Add test_confidence_score_calculation() - verify 0-100 range (should FAIL)
- [ ] T078 [US3] Run analyzer tests and confirm all FAIL

#### TDD Cycle: GREEN (Implement Detection)

- [ ] T079 [US3] Create `src/ai_employee/core/task_analyzer.py` with TaskAnalyzer class
- [ ] T080 [US3] Implement `is_multi_step(task_text: str)` method with heuristics: 3+ action verbs, numbered steps, multiple recipients
- [ ] T081 [US3] Implement `calculate_confidence()` method returning 0-100 score
- [ ] T082 [US3] Run analyzer tests and verify all now PASS

### Part B: Plan.md Generation (Days 9-10)

#### TDD Cycle: RED (Write Failing Tests)

- [ ] T083 [P] [US3] Create `tests/unit/core/test_plan_generator.py` with test_generate_plan_format() (should FAIL)
- [ ] T084 [P] [US3] Add test_plan_includes_checkboxes() - verify [ ] for each step (should FAIL)
- [ ] T085 [P] [US3] Add test_plan_yaml_frontmatter() - verify source_file, created, status fields (should FAIL)
- [ ] T086 [US3] Run plan generator tests and confirm all FAIL

#### TDD Cycle: GREEN (Implement Generator)

- [ ] T087 [US3] Create `src/ai_employee/core/plan_generator.py` with PlanGenerator class
- [ ] T088 [US3] Implement `generate_plan(task: dict)` method with template: objective, steps (with [ ] checkboxes), dependencies, estimated duration
- [ ] T089 [US3] Add YAML frontmatter generation: source_file, created (ISO timestamp), status (active)
- [ ] T090 [US3] Save to `vault/Plans/PLAN_<task_id>.md` with proper formatting
- [ ] T091 [US3] Run plan generator tests and verify all now PASS

### Part C: Process-Tasks Skill Enhancement (Day 10)

- [ ] T092 [US3] Update `.claude/skills/process-tasks/SKILL.md` - add conditional step: "If is_multi_step() returns True with confidence ≥70%, create Plan.md"
- [ ] T093 [US3] Add Plan.md creation instructions to SKILL.md workflow
- [ ] T094 [US3] Create `tests/integration/test_process_tasks_creates_plan.py` - full skill execution with multi-step task fixture
- [ ] T095 [US3] Run integration test and verify Plan.md created for 3+ step tasks, not created for single-step tasks

### Part D: Ralph Loop Integration (Days 11-13)

#### TDD Cycle: RED (Write Failing Tests)

- [ ] T096 [P] [US3] Create `tests/unit/core/test_ralph_manager.py` with test_ralph_loop_starts_for_plan() (should FAIL)
- [ ] T097 [P] [US3] Add test_ralph_loop_stops_when_file_in_done() (should FAIL)
- [ ] T098 [P] [US3] Add test_ralph_loop_max_iterations_limit() - verify exits after 10 iterations (should FAIL)
- [ ] T099 [US3] Run Ralph manager tests and confirm all FAIL

#### TDD Cycle: GREEN (Implement Ralph Manager)

- [ ] T100 [US3] Create `src/ai_employee/core/ralph_manager.py` with RalphLoopManager class
- [ ] T101 [US3] Implement `start_loop(plan_path: str, task_file: str)` method that invokes `scripts/ralph-loop.sh` in subprocess
- [ ] T102 [US3] Add loop parameters: prompt (task objective), promise ("TASK_COMPLETE"), file_to_watch (source file path)
- [ ] T103 [US3] Implement `monitor_loops()` method to track active loop PIDs and iteration counts
- [ ] T104 [US3] Run Ralph manager tests and verify all now PASS

#### Stop Hook Implementation

- [ ] T105 [US3] Update `scripts/ralph-loop.sh` - add file existence check in `vault/Needs_Action/` vs `vault/Done/`
- [ ] T106 [US3] Add exit condition: when source file moved to `/Done`, log "Task completed" and exit loop
- [ ] T107 [US3] Add max iteration limit (10) with exit condition: log "Max iterations reached" and move file to `/Inbox`
- [ ] T108 [US3] Create `tests/integration/test_ralph_loop_execution.py` with test_loop_exits_on_file_in_done()
- [ ] T109 [US3] Add test_loop_exits_after_max_iterations() with iteration counter verification
- [ ] T110 [US3] Run integration tests and verify stop hooks work correctly

#### Orchestrator Integration

- [ ] T111 [US3] Update `src/ai_employee/core/orchestrator.py` - add RalphLoopManager initialization in `__init__()`
- [ ] T112 [US3] Add `_monitor_plans_folder()` method that checks `vault/Plans/` for new Plan.md files every cycle
- [ ] T113 [US3] When new Plan.md detected, invoke `ralph_manager.start_loop(plan_path, source_file)`
- [ ] T114 [US3] Add loop status tracking to orchestrator state
- [ ] T115 [US3] Create `tests/integration/test_orchestrator_ralph_integration.py` with test_plan_triggers_ralph_loop()
- [ ] T116 [US3] Run integration test and verify orchestrator detects Plan.md and starts loop

### Dashboard Integration

- [ ] T117 [US3] Update `vault/dashboard.md` template to include "Active Ralph Loops: X" section
- [ ] T118 [US3] Add loop details: file path, iteration count, last iteration timestamp
- [ ] T119 [US3] Create `.claude/skills/dashboard-updater/SKILL.md` for dashboard refresh logic
- [ ] T120 [US3] Test dashboard update by triggering Ralph loop and verifying dashboard shows active loop count

### E2E Test

- [ ] T121 [US3] Create `tests/e2e/test_multi_step_task_flow.py` - drop task → Plan.md created → Ralph loop runs → Task in /Done
- [ ] T122 [US3] Run E2E test with full workflow simulation (may take 2-3 minutes with loop iterations)

### TDD Cycle: REFACTOR

- [ ] T123 [US3] Extract common loop logic from ralph-loop.sh to `src/ai_employee/core/loop_executor.py`
- [ ] T124 [US3] Optimize loop monitoring to use file watchers instead of polling
- [ ] T125 [US3] Run all US3 tests again and verify still passing after refactor

**Checkpoint US3**: Drop 5-step task in `/Needs_Action`, verify Plan.md created, Ralph loop runs until task moves to `/Done` (all with dry-run mode and mocks).

---

## Phase 5: US4 - Google Workspace MCP Integration (Priority: P1) 🎯 MVP (Days 14-16)

**Goal**: Implement Google Workspace MCP server for Gmail and Calendar actions with standardized tool interface.

**Independent Test**: Claude calls `google_workspace.gmail.create_draft` → Verify draft appears in Gmail → Claude calls `google_workspace.gmail.send` → Verify email sent.

### TDD Cycle: RED (Write Failing Tests First)

- [ ] T126 [P] [US4] Create `tests/unit/integrations/test_mcp_server_init.py` with test_mcp_server_starts() (should FAIL)
- [ ] T127 [P] [US4] Create `tests/unit/integrations/test_mcp_gmail_tools.py` with test_gmail_create_draft_mock() (should FAIL)
- [ ] T128 [P] [US4] Add test_gmail_send_email_mock() to gmail tools tests (should FAIL)
- [ ] T129 [P] [US4] Create `tests/unit/integrations/test_mcp_calendar_tools.py` with test_calendar_create_event_mock() (should FAIL)
- [ ] T130 [US4] Run all MCP tests and confirm all FAIL (no implementation yet)

### TDD Cycle: GREEN (Implement MCP Server)

- [ ] T131 [US4] Create `src/ai_employee/integrations/mcp/workspace_server.py` with server initialization using `workspace-mcp>=1.7.1`
- [ ] T132 [US4] Configure OAuth credentials loading from `GMAIL_CREDENTIALS_PATH` environment variable in `.env`
- [ ] T133 [US4] Implement health check endpoint that returns `{"status": "ok", "tools": [...]}` on `/health`
- [ ] T134 [US4] Run server initialization test and verify PASS

### Gmail Tools Implementation

- [ ] T135 [US4] Expose `gmail.create_draft(subject: str, body: str, to: str, attachments: List[str])` tool in workspace_server.py
- [ ] T136 [US4] Expose `gmail.send(draft_id: str)` and `gmail.send_direct(subject, body, to)` tools
- [ ] T137 [US4] Expose `gmail.list_messages(query: str, max_results: int)` tool
- [ ] T138 [US4] Add error handling for Gmail API errors (invalid recipient, attachment too large, rate limits)
- [ ] T139 [US4] Implement rate limiting: 100 requests/minute using token bucket algorithm
- [ ] T140 [US4] Run gmail tools tests and verify all now PASS

### Calendar Tools Implementation

- [ ] T141 [US4] Expose `calendar.create_event(summary: str, start: str, end: str, attendees: List[str])` tool in workspace_server.py
- [ ] T142 [US4] Expose `calendar.list_events(time_min: str, time_max: str)` tool
- [ ] T143 [US4] Add timezone handling (default to UTC, allow override)
- [ ] T144 [US4] Add conflict detection logic (check for overlapping events)
- [ ] T145 [US4] Run calendar tools tests and verify all now PASS

### Orchestrator Integration

- [ ] T146 [US4] Update `src/ai_employee/core/orchestrator.py` - add MCP server startup in `start()` method
- [ ] T147 [US4] Add graceful shutdown hook for MCP server in orchestrator `stop()` method
- [ ] T148 [US4] Add MCP call logging to `vault/Logs/YYYY-MM-DD.json` with fields: timestamp, tool_name, request_id, status, error (if any)
- [ ] T149 [US4] Create `tests/integration/test_mcp_server_lifecycle.py` with test_mcp_starts_with_orchestrator() and test_mcp_stops_on_sigterm()
- [ ] T150 [US4] Run integration tests and verify MCP server lifecycle managed correctly

### Error Handling & Retry Logic

- [ ] T151 [US4] Add OAuth token refresh logic with exponential backoff (retry on 401 errors)
- [ ] T152 [US4] Add rate limit handling (detect 429 errors, backoff for 60 seconds)
- [ ] T153 [US4] Add request ID generation for all MCP calls (UUID format)
- [ ] T154 [US4] Create `tests/unit/integrations/test_mcp_error_handling.py` with 5 tests: token expiry, rate limit, invalid params, network error, timeout
- [ ] T155 [US4] Run error handling tests and verify all PASS

### Integration Tests

- [ ] T156 [US4] Create `tests/integration/test_mcp_gmail_draft_creation.py` - full draft creation flow with mock Gmail API
- [ ] T157 [US4] Add test_mcp_gmail_send_email() - verify email sending workflow
- [ ] T158 [US4] Add test_mcp_calendar_event_creation() - verify calendar event workflow
- [ ] T159 [US4] Run all integration tests and verify PASS

### TDD Cycle: REFACTOR

- [ ] T160 [US4] Extract common MCP error handling to `src/ai_employee/integrations/mcp/error_handler.py`
- [ ] T161 [US4] Extract rate limiter to `src/ai_employee/integrations/mcp/rate_limiter.py` for reuse
- [ ] T162 [US4] Run all US4 tests again and verify still passing after refactor

**Checkpoint US4**: Start orchestrator with MCP server, invoke `gmail.create_draft` via Claude, verify draft created (with mocks). Check audit log for MCP call record.

---

## Phase 6: US5 - HITL Approval Workflow (Priority: P1) 🎯 MVP (Days 17-19)

**Goal**: Implement 24-hour expiration for approval requests and auto-move to /Inbox with timeout enforcement.

**Independent Test**: Trigger sensitive action (payment > $100) → Verify approval file created in `/Pending_Approval` → Wait 24h (simulated) → Verify file moved to `/Inbox` with expiration notice.

### TDD Cycle: RED (Write Failing Tests First)

- [ ] T163 [P] [US5] Create `tests/unit/core/test_expiration_manager.py` with test_detect_expired_approval() (should FAIL)
- [ ] T164 [P] [US5] Add test_approval_not_expired_within_24h() (should FAIL)
- [ ] T165 [P] [US5] Add test_calculate_expiration_timestamp() (should FAIL)
- [ ] T166 [US5] Run expiration manager tests and confirm all FAIL

### TDD Cycle: GREEN (Implement Expiration Detection)

- [ ] T167 [US5] Create `src/ai_employee/core/expiration_manager.py` with ExpirationManager class
- [ ] T168 [US5] Implement `check_expirations(approval_folder: str)` method that reads all files in `/Pending_Approval`
- [ ] T169 [US5] Read `expires` field from YAML frontmatter and compare with current UTC timestamp
- [ ] T170 [US5] Return list of expired files with expiration details
- [ ] T171 [US5] Run expiration detection tests and verify all now PASS

### TDD Cycle: RED (Auto-Move Tests)

- [ ] T172 [P] [US5] Add test_move_expired_to_inbox() to expiration manager tests (should FAIL)
- [ ] T173 [P] [US5] Add test_add_expiration_notice_to_file() (should FAIL)
- [ ] T174 [P] [US5] Add test_move_source_file_back_to_needs_action() (should FAIL)
- [ ] T175 [US5] Run auto-move tests and confirm all FAIL

### TDD Cycle: GREEN (Implement Auto-Move)

- [ ] T176 [US5] Implement `move_expired_to_inbox(file_path: str)` method in ExpirationManager
- [ ] T177 [US5] Rename file with "EXPIRED_" prefix and move to `vault/Inbox/`
- [ ] T178 [US5] Add expiration notice to file content: "⏰ EXPIRED: This approval request expired at <timestamp>. Please review and resubmit if needed."
- [ ] T179 [US5] Update source file status to "expired" and move back to `/Needs_Action`
- [ ] T180 [US5] Run auto-move tests and verify all now PASS

### Status Tracking Implementation

- [ ] T181 [US5] Create `src/ai_employee/core/approval_manager.py` with ApprovalManager class for status tracking
- [ ] T182 [US5] Implement `track_status(file_path: str, status: str)` method with statuses: pending, approved, rejected, expired
- [ ] T183 [US5] Log all status changes to `vault/Logs/YYYY-MM-DD.json` with fields: timestamp, file_path, old_status, new_status, actor
- [ ] T184 [US5] Create `tests/unit/core/test_approval_manager.py` with 6 tests: status transitions, logging, validation
- [ ] T185 [US5] Run approval manager tests and verify all PASS

### Orchestrator Integration

- [ ] T186 [US5] Update `src/ai_employee/core/orchestrator.py` - add ExpirationManager initialization in `__init__()`
- [ ] T187 [US5] Add `_check_expirations()` method to orchestrator main loop (run every cycle)
- [ ] T188 [US5] Detect expired files and invoke `expiration_manager.move_expired_to_inbox()` for each
- [ ] T189 [US5] Log expiration actions to audit trail
- [ ] T190 [US5] Create `tests/integration/test_approval_expiration_flow.py` with test_approval_expires_and_moves()
- [ ] T191 [US5] Run integration test with mock time (freezegun or similar) to simulate 24-hour passage

### Dashboard Integration

- [ ] T192 [US5] Update `vault/dashboard.md` template to include "Pending Approvals: X (oldest: Yh ago)"
- [ ] T193 [US5] Update `.claude/skills/dashboard-updater/SKILL.md` to calculate pending approvals count and age
- [ ] T194 [US5] Create `tests/unit/skills/test_dashboard_updater.py` with 4 tests: count calculation, age calculation, sorting by oldest first
- [ ] T195 [US5] Run dashboard updater tests and verify PASS

### Integration Tests

- [ ] T196 [US5] Create `tests/integration/test_approval_workflow.py` with full workflow: create → pending → approved → executed → logged
- [ ] T197 [US5] Add test_approval_rejected_workflow() - verify rejected files not executed
- [ ] T198 [US5] Add test_approval_expired_workflow() - verify expired files moved to inbox
- [ ] T199 [US5] Run all approval workflow integration tests and verify PASS

### TDD Cycle: REFACTOR

- [ ] T200 [US5] Extract common approval file operations to `src/ai_employee/utils/approval_utils.py`
- [ ] T201 [US5] Add grace period logic (1 hour) to expiration detection to handle clock skew
- [ ] T202 [US5] Run all US5 tests again and verify still passing after refactor

**Checkpoint US5**: Create approval file with 1-minute expiration (for testing), wait 2 minutes, verify file moved to /Inbox with notice. Check audit log for status transitions.

---

## Phase 7: US6 - Scheduling Integration (Priority: P2) (Days 20-21)

**Goal**: Add cron-based task scheduling to orchestrator.py for automated task execution.

**Independent Test**: Configure cron job `0 20 * * 0` (Sunday 8 PM) → Verify orchestrator triggers `ceo-briefing` skill → Check `/Briefings` for generated report.

### TDD Cycle: RED (Write Failing Tests First)

- [ ] T203 [P] [US6] Create `tests/unit/core/test_scheduler.py` with test_parse_cron_expression() (should FAIL)
- [ ] T204 [P] [US6] Add test_register_scheduled_job() (should FAIL)
- [ ] T205 [P] [US6] Add test_job_executes_at_scheduled_time() (should FAIL)
- [ ] T206 [US6] Run scheduler tests and confirm all FAIL

### TDD Cycle: GREEN (Implement Scheduler)

- [ ] T207 [US6] Create `src/ai_employee/core/scheduler.py` with SchedulerManager class
- [ ] T208 [US6] Implement `parse_cron(cron_expr: str)` method to validate and parse 5-field cron expressions
- [ ] T209 [US6] Implement `register_job(name: str, cron: str, skill: str)` method using `schedule` library
- [ ] T210 [US6] Implement `check_pending_jobs()` method to execute jobs at scheduled times (within 30 seconds)
- [ ] T211 [US6] Run scheduler tests and verify all now PASS

### Configuration File

- [ ] T212 [US6] Create `config/scheduled_tasks.yaml` with format: `{ "name": "ceo-briefing", "cron": "0 20 * * 0", "skill": "ceo-briefing" }`
- [ ] T213 [US6] Add 3 example scheduled tasks: CEO briefing (Sunday 8 PM), LinkedIn poster (Monday 9 AM), dashboard update (every hour)
- [ ] T214 [US6] Implement `load_scheduled_tasks(config_path: str)` method in SchedulerManager to parse YAML
- [ ] T215 [US6] Add validation for invalid cron expressions (log warnings, skip invalid jobs)
- [ ] T216 [US6] Create `tests/unit/core/test_scheduler_config.py` with 5 tests: load valid config, invalid cron, missing fields, empty file, malformed YAML
- [ ] T217 [US6] Run config tests and verify all PASS

### Orchestrator Integration

- [ ] T218 [US6] Update `src/ai_employee/core/orchestrator.py` - add SchedulerManager initialization in `__init__()`
- [ ] T219 [US6] Load scheduled tasks config on orchestrator startup: `scheduler.load_scheduled_tasks('config/scheduled_tasks.yaml')`
- [ ] T220 [US6] Add `scheduler.check_pending_jobs()` call to main orchestrator loop
- [ ] T221 [US6] Log scheduled task execution to `vault/Logs/YYYY-MM-DD.json` with fields: timestamp, task_name, cron_expr, skill_invoked, status
- [ ] T222 [US6] Create `tests/integration/test_scheduler_orchestrator.py` with test_scheduled_task_executes()
- [ ] T223 [US6] Run integration test with mock time to simulate cron trigger
- [ ] T224 [US6] Add test_multiple_scheduled_tasks() - verify multiple jobs run sequentially without blocking
- [ ] T225 [US6] Run multi-task test and verify PASS

### Error Handling

- [ ] T226 [US6] Add catch-up logic for missed jobs (if orchestrator was down during scheduled time)
- [ ] T227 [US6] Implement job timeout (5 minutes) to prevent long-running jobs from blocking scheduler
- [ ] T228 [US6] Add retry logic: if job fails, queue for retry in 5 minutes (max 3 retries)
- [ ] T229 [US6] Create `tests/unit/core/test_scheduler_errors.py` with 4 tests: missed job, timeout, retry, max retries exceeded
- [ ] T230 [US6] Run error handling tests and verify all PASS

### TDD Cycle: REFACTOR

- [ ] T231 [US6] Extract cron parsing to external library (croniter) for better validation
- [ ] T232 [US6] Move job execution to separate thread pool to prevent blocking
- [ ] T233 [US6] Run all US6 tests again and verify still passing after refactor

**Checkpoint US6**: Add cron job to config, start orchestrator, use mock time to trigger job 30s before scheduled time, verify skill executes within 30s window. Check logs for execution record.

---

## Phase 8: US7 - All AI as Agent Skills (Priority: P1) 🎯 MVP (Days 22-23)

**Goal**: Create 4 new Agent Skills (whatsapp-handler, approval-handler, dashboard-updater, plan-creator) and ensure all 9+ skills are discoverable and invocable.

**Independent Test**: Run `claude --list-skills` → Verify all 9+ skills listed → Invoke each skill and verify execution without errors.

### Skill 1: whatsapp-handler

- [ ] T234 [P] [US7] Create `.claude/skills/whatsapp-handler/SKILL.md` with frontmatter: name, description, user-invocable: true
- [ ] T235 [US7] Add workflow steps to SKILL.md: 1) Read WHATSAPP_*.md from /Needs_Action, 2) Extract urgency and keywords, 3) Respond or escalate to user
- [ ] T236 [US7] Add tool dependencies: Read, Write, Edit, Bash
- [ ] T237 [US7] Add error handling instructions for missing sender or malformed messages
- [ ] T238 [US7] Create `tests/integration/test_whatsapp_handler_skill.py` with test_skill_processes_whatsapp_message()
- [ ] T239 [US7] Run test and verify skill creates response draft in `/Pending_Approval`

### Skill 2: approval-handler

- [ ] T240 [P] [US7] Create `.claude/skills/approval-handler/SKILL.md` with frontmatter: name, description, user-invocable: false (orchestrator-only)
- [ ] T241 [US7] Add workflow steps: 1) Check /Pending_Approval for new files, 2) Create approval request with metadata (expires in 24h), 3) Update status tracking
- [ ] T242 [US7] Add approval criteria: financial impact >$50, new email recipients, social media posts
- [ ] T243 [US7] Add tool dependencies: Read, Edit
- [ ] T244 [US7] Create `tests/integration/test_approval_handler_skill.py` with test_skill_creates_approval_request()
- [ ] T245 [US7] Run test and verify approval file created with correct expiration timestamp

### Skill 3: dashboard-updater

- [ ] T246 [P] [US7] Create `.claude/skills/dashboard-updater/SKILL.md` with frontmatter: name, description, user-invocable: false
- [ ] T247 [US7] Add workflow steps: 1) Count files in /Needs_Action, /Done, /Pending_Approval, 2) Get recent activity (last 5 files), 3) Get pending approvals with age, 4) Update dashboard.md
- [ ] T248 [US7] Add tool dependencies: Read, Edit, Bash (for ls commands)
- [ ] T249 [US7] Add error handling for missing dashboard.md (create new if not exists)
- [ ] T250 [US7] Create `tests/integration/test_dashboard_updater_skill.py` with test_skill_updates_all_sections()
- [ ] T251 [US7] Run test and verify dashboard shows correct counts and activity

### Skill 4: plan-creator

- [ ] T252 [P] [US7] Create `.claude/skills/plan-creator/SKILL.md` with frontmatter: name, description, user-invocable: false
- [ ] T253 [US7] Add workflow steps: 1) Analyze task complexity, 2) Generate Plan.md with objective, steps ([ ] checkboxes), dependencies, 3) Save to /Plans
- [ ] T254 [US7] Add multi-step detection criteria: 3+ action verbs, numbered steps, multiple recipients
- [ ] T255 [US7] Add tool dependencies: Read, Write
- [ ] T256 [US7] Create `tests/integration/test_plan_creator_skill.py` with test_skill_generates_plan_for_multi_step_task()
- [ ] T257 [US7] Run test and verify Plan.md created with correct format

### Skill Discovery & Validation

- [ ] T258 [US7] Create validation script `scripts/validate_skills.py` that checks all skills have valid SKILL.md frontmatter
- [ ] T259 [US7] Validate frontmatter fields: name (required), description (required), user-invocable (required, boolean)
- [ ] T260 [US7] Run validation script on all 9+ skills and ensure no errors
- [ ] T261 [US7] Create `tests/integration/test_skill_discovery.py` with test_all_skills_discoverable() - verify 9+ skills found
- [ ] T262 [US7] Add test_skill_invocation() - attempt to invoke each skill and verify no immediate errors
- [ ] T263 [US7] Run skill discovery tests and verify all PASS

### Skill Integration Tests

- [ ] T264 [P] [US7] Create `tests/integration/test_invoke_whatsapp_handler.py` - full skill execution with mock WhatsApp file
- [ ] T265 [P] [US7] Create `tests/integration/test_invoke_approval_handler.py` - full skill execution with mock sensitive action
- [ ] T266 [P] [US7] Create `tests/integration/test_invoke_dashboard_updater.py` - full skill execution with mock vault state
- [ ] T267 [P] [US7] Create `tests/integration/test_invoke_plan_creator.py` - full skill execution with mock multi-step task
- [ ] T268 [US7] Run all skill integration tests and verify PASS

**Checkpoint US7**: Run `scripts/validate_skills.py` and verify all 9+ skills pass validation. Invoke each skill via CLI and verify no errors. Check that all skills reference Company_Handbook.md for decision-making.

---

## Phase 9: Test Suite Completion (>80% Coverage) (Days 24-25)

**Goal**: Achieve >80% test coverage across all modules with focus on critical paths and error scenarios.

### Coverage Analysis

- [ ] T269 [Coverage] Run `pytest --cov=src --cov-report=html --cov-report=term` to generate coverage report
- [ ] T270 [Coverage] Identify all modules with <80% coverage from report
- [ ] T271 [Coverage] Create priority list: orchestrator, watchers (WhatsApp, Gmail), skills, MCP server, approval manager, scheduler
- [ ] T272 [Coverage] Document uncovered lines in each priority module

### Unit Tests for Critical Paths

- [ ] T273 [P] [Coverage] Add missing unit tests for `orchestrator.py`: main loop, error handling, graceful shutdown (target: 85%+ coverage)
- [ ] T274 [P] [Coverage] Add missing unit tests for `whatsapp_watcher.py`: session validation, message parsing, error recovery (target: 85%+)
- [ ] T275 [P] [Coverage] Add missing unit tests for `linkedin_poster.py`: goal parsing, alignment scoring, error handling (target: 85%+)
- [ ] T276 [P] [Coverage] Add missing unit tests for `workspace_server.py`: tool execution, rate limiting, OAuth refresh (target: 85%+)
- [ ] T277 [P] [Coverage] Add missing unit tests for `approval_manager.py`: status transitions, logging, expiration detection (target: 90%+)
- [ ] T278 [P] [Coverage] Add missing unit tests for `scheduler.py`: cron parsing, job execution, error scenarios (target: 85%+)
- [ ] T279 [Coverage] Run unit tests and verify critical modules reach target coverage

### Error Path Testing

- [ ] T280 [P] [Coverage] Add error path tests for orchestrator: watcher crash, skill invocation failure, MCP server crash
- [ ] T281 [P] [Coverage] Add error path tests for watchers: network timeout, auth failure, malformed data
- [ ] T282 [P] [Coverage] Add error path tests for skills: missing files, invalid data, tool failure
- [ ] T283 [P] [Coverage] Add error path tests for MCP server: API rate limit, invalid credentials, network error
- [ ] T284 [Coverage] Run error path tests and verify all edge cases covered

### Integration Tests for Major Workflows

- [ ] T285 [P] [Coverage] Create `tests/integration/test_watcher_to_orchestrator_to_skill.py` - watcher detects → orchestrator processes → skill executes
- [ ] T286 [P] [Coverage] Create `tests/integration/test_skill_to_approval_to_mcp.py` - skill creates approval → user approves → MCP executes
- [ ] T287 [P] [Coverage] Create `tests/integration/test_scheduler_to_skill_to_logs.py` - scheduler triggers → skill runs → audit logged
- [ ] T288 [Coverage] Run workflow integration tests and verify all PASS

### E2E Tests for Complete User Flows

- [ ] T289 [E2E] Create `tests/e2e/test_email_flow.py` - Email arrives → Gmail Watcher detects → Skill triages → Approval created → User approves → MCP sends reply → Task in /Done
- [ ] T290 [E2E] Create `tests/e2e/test_social_media_flow.py` - Business goal defined → LinkedIn Skill drafts → User approves → Post publishes → Dashboard updates
- [ ] T291 [E2E] Create `tests/e2e/test_multi_step_task_flow.py` - Complex task dropped → Plan.md created → Ralph loop executes → Task marked complete
- [ ] T292 [E2E] Run all E2E tests with full workflow simulation (target: <5 minutes total runtime with mocks)
- [ ] T293 [E2E] Add E2E test for approval expiration flow - create approval → simulate 24h → verify moved to inbox
- [ ] T294 [E2E] Add E2E test for scheduler flow - configure cron → simulate time trigger → verify skill executed

### Final Coverage Validation

- [ ] T295 [Coverage] Run full test suite: `pytest tests/ --cov=src --cov-report=html --cov-report=term-missing`
- [ ] T296 [Coverage] Verify overall coverage ≥80% (GATE: must pass to proceed)
- [ ] T297 [Coverage] Verify all critical modules ≥85% coverage
- [ ] T298 [Coverage] Document any intentionally untested code (e.g., debug-only paths)

**Checkpoint Phase 9**: Coverage report shows ≥80% overall, ≥85% for critical modules. All 50+ unit tests pass, 15+ integration tests pass, 5+ E2E tests pass. Total test runtime <5 minutes.

---

## Phase 10: Refactoring & Optimization (Day 26)

**Goal**: Refactor code for maintainability, performance, and clarity without breaking tests.

### Extract Shared Logic

- [ ] T299 [P] [Refactor] Move common file operations to `src/shared/file_utils.py`: read_with_frontmatter(), write_with_frontmatter(), atomic_move()
- [ ] T300 [P] [Refactor] Move common time operations to `src/shared/time_utils.py`: parse_iso_timestamp(), format_relative_time(), calculate_age()
- [ ] T301 [P] [Refactor] Move common validation to `src/shared/validation_utils.py`: validate_cron(), validate_email(), validate_yaml_frontmatter()
- [ ] T302 [Refactor] Update all imports across codebase to use shared utilities
- [ ] T303 [Refactor] Run full test suite and verify no regressions from extraction

### Performance Optimization

- [ ] T304 [Perf] Profile orchestrator cycle time with `cProfile`: target <5s per cycle
- [ ] T305 [Perf] Optimize watcher polling: reduce Gmail API calls using `If-Modified-Since` headers
- [ ] T306 [Perf] Add caching for Business_Goals.md parsing (cache for 1 hour, invalidate on file change)
- [ ] T307 [Perf] Optimize Plan.md detection: use file system watchers instead of polling
- [ ] T308 [Perf] Profile watcher memory usage: target <300MB per watcher process
- [ ] T309 [Perf] Add memory profiling to CI/CD pipeline (fail if >300MB)
- [ ] T310 [Perf] Run performance tests and verify all targets met

### Error Handling Improvements

- [ ] T311 [P] [Refactor] Create structured error classes in `src/ai_employee/exceptions.py`: WatcherError, ApprovalError, MCPError, SkillError, SchedulerError
- [ ] T312 [P] [Refactor] Add error recovery strategies: retry with backoff, fallback to default, notify user
- [ ] T313 [P] [Refactor] Improve error logging: add context (file path, timestamp, stack trace) to all error logs
- [ ] T314 [Refactor] Replace generic exceptions with structured errors across codebase
- [ ] T315 [Refactor] Add error context to all log entries in JSON format
- [ ] T316 [Refactor] Run test suite and verify error handling improvements work correctly

### Code Quality

- [ ] T317 [Refactor] Run `black` formatter on all Python files
- [ ] T318 [Refactor] Run `mypy` type checker and fix all type errors (target: 0 errors)
- [ ] T319 [Refactor] Run `pylint` and fix all critical issues (target: score ≥8.5/10)
- [ ] T320 [Refactor] Remove dead code and unused imports with `autoflake`
- [ ] T321 [Refactor] Run full test suite after all quality improvements and verify 100% PASS

**Checkpoint Phase 10**: Orchestrator cycle <5s, watcher memory <300MB, no code duplication, all tests still passing. Code quality score ≥8.5/10.

---

## Phase 11: Documentation & Polish (Day 27)

**Goal**: Complete comprehensive documentation for Silver Tier features and prepare for deployment.

### README Updates

- [ ] T322 [P] [Docs] Update `README.md` - add Silver Tier Features section with all 7 new capabilities
- [ ] T323 [P] [Docs] Add setup instructions for WhatsApp Watcher (Playwright installation, session management, QR code login)
- [ ] T324 [P] [Docs] Add setup instructions for LinkedIn Poster (Business_Goals.md format, approval workflow)
- [ ] T325 [P] [Docs] Add setup instructions for Google Workspace MCP (OAuth credentials, service account, API enablement)
- [ ] T326 [P] [Docs] Add troubleshooting guide with common errors: session expiry, rate limits, approval timeout, loop stuck
- [ ] T327 [Docs] Add screenshots for: WhatsApp login, approval file format, dashboard example, Ralph loop logs
- [ ] T328 [Docs] Test README instructions with fresh user (clean VM) and document any missing steps

### Architecture Documentation

- [ ] T329 [P] [Docs] Create `docs/architecture-silver.md` with Silver Tier architecture diagram in Mermaid format
- [ ] T330 [Docs] Document orchestrator workflow: watcher detection → file creation → skill invocation → approval → MCP execution → logging
- [ ] T331 [Docs] Document Ralph loop integration: Plan.md creation → loop start → iteration → stop hook → completion
- [ ] T332 [Docs] Explain all 7 Silver Tier components and their interactions
- [ ] T333 [Docs] Add sequence diagrams for 3 major flows: email, social media, multi-step task

### Deployment Guide

- [ ] T334 [P] [Docs] Create `docs/deployment-silver.md` with deployment to single VM (Ubuntu 22.04+)
- [ ] T335 [Docs] Add Docker Compose setup instructions: `docker-compose up -d`, volume mounts, network configuration
- [ ] T336 [Docs] Document all environment variables in `.env.example`: GMAIL_CREDENTIALS_PATH, WHATSAPP_SESSION_PATH, LINKEDIN_API_KEY, LLM_PROVIDER, etc.
- [ ] T337 [Docs] Add health check instructions: verify all watchers running, orchestrator healthy, MCP server responding
- [ ] T338 [Docs] Add rollback procedures: stop orchestrator, restore vault backup, revert to Bronze tier
- [ ] T339 [Docs] Test deployment guide on clean Ubuntu 22.04 VM and verify all steps work

### User Guide

- [ ] T340 [P] [Docs] Create `docs/user-guide-silver.md` with "How to" sections for all features
- [ ] T341 [Docs] Document how to use WhatsApp Watcher: QR login, keyword configuration, session reset
- [ ] T342 [Docs] Document how to approve actions: file format, move to /Approved, rejection process
- [ ] T343 [Docs] Document how to configure scheduled tasks: cron syntax, add new task, edit config
- [ ] T344 [Docs] Document how to create custom Agent Skills: SKILL.md format, frontmatter requirements, tool dependencies
- [ ] T345 [Docs] Add FAQs: "What if WhatsApp session expires?", "How do I add new keywords?", "Can I extend approval timeout?", "How do I debug Ralph loop?"
- [ ] T346 [Docs] Add screenshots for each feature with step-by-step annotations

### API Documentation

- [ ] T347 [Docs] Create `docs/api-reference.md` documenting all MCP server tools: gmail.create_draft, gmail.send, calendar.create_event
- [ ] T348 [Docs] Document all tool parameters, return values, error codes
- [ ] T349 [Docs] Add example API calls with curl commands for testing

### Final Polish

- [ ] T350 [P] [Polish] Create `CHANGELOG.md` with Silver Tier release notes (all new features, breaking changes, migration guide from Bronze)
- [ ] T351 [P] [Polish] Update `pyproject.toml` version to `0.2.0` (Silver Tier release)
- [ ] T352 [P] [Polish] Create `docs/quickstart.md` with 5-minute getting started guide
- [ ] T353 [Polish] Run quickstart validation: fresh user follows guide and gets first WhatsApp message processed in <10 minutes
- [ ] T354 [Polish] Create demo video (3 minutes): WhatsApp watcher → Plan.md creation → LinkedIn post approval → Dashboard update
- [ ] T355 [Polish] Peer review all documentation for clarity, accuracy, completeness

**Checkpoint Phase 11**: All documentation complete and tested by fresh user. Demo video recorded. README has screenshots. Deployment guide tested on clean VM.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 0 (Setup)**: No dependencies - can start immediately
- **Phase 1 (Foundation)**: Depends on Phase 0 completion - BLOCKS all user stories
- **Phase 2 (US1)**: Depends on Phase 1 - WhatsApp Watcher
- **Phase 3 (US2)**: Depends on Phase 1 - LinkedIn Poster (can run parallel with Phase 2)
- **Phase 4 (US3)**: Depends on Phase 1 - Plan.md & Ralph Loop (can run parallel with Phases 2-3)
- **Phase 5 (US4)**: Depends on Phase 1 - MCP Server (can run parallel with Phases 2-4)
- **Phase 6 (US5)**: Depends on Phase 1 - Approval Workflow (can run parallel with Phases 2-5)
- **Phase 7 (US6)**: Depends on Phase 1 - Scheduler (can run parallel with Phases 2-6)
- **Phase 8 (US7)**: Depends on Phases 2-7 completion - Agent Skills integration
- **Phase 9 (Coverage)**: Depends on Phases 1-8 completion - Test all features
- **Phase 10 (Refactor)**: Depends on Phase 9 completion - Optimize after tests pass
- **Phase 11 (Docs)**: Depends on Phase 10 completion - Document final implementation

### User Story Independence

- **US1 (WhatsApp)**: Can implement after Foundation - No dependencies on other stories
- **US2 (LinkedIn)**: Can implement after Foundation - No dependencies on other stories
- **US3 (Plan.md)**: Can implement after Foundation - No dependencies on other stories
- **US4 (MCP)**: Can implement after Foundation - No dependencies on other stories
- **US5 (Approval)**: Can implement after Foundation - No dependencies on other stories
- **US6 (Scheduler)**: Can implement after Foundation - Integrates with US2 (LinkedIn scheduling)
- **US7 (Skills)**: Depends on US1-US6 - Wraps all functionality as skills

### Parallel Opportunities

**Maximum parallelization with 4 developers:**

1. **Developer A**: Phase 1 (Foundation) → Phase 2 (US1 WhatsApp) → Phase 9 tests
2. **Developer B**: Wait for Phase 1 → Phase 3 (US2 LinkedIn) → Phase 9 tests
3. **Developer C**: Wait for Phase 1 → Phase 4 (US3 Plan.md) → Phase 5 (US4 MCP) → Phase 9 tests
4. **Developer D**: Wait for Phase 1 → Phase 6 (US5 Approval) → Phase 7 (US6 Scheduler) → Phase 9 tests
5. **All together**: Phase 8 (US7 Skills) → Phase 10 (Refactor) → Phase 11 (Docs)

**Sequential execution (1 developer):**

Phase 0 → Phase 1 → Phase 2 → Phase 3 → Phase 4 → Phase 5 → Phase 6 → Phase 7 → Phase 8 → Phase 9 → Phase 10 → Phase 11

**MVP First approach (fastest to demo):**

Phase 0 → Phase 1 → Phase 2 (US1 WhatsApp) → **DEMO** → Phase 3 (US2 LinkedIn) → **DEMO** → Continue with remaining phases

---

## Implementation Strategy

### TDD Approach (Mandatory)

For EVERY feature:

1. **RED**: Write tests that FAIL (no implementation yet)
2. **GREEN**: Implement minimal code to make tests PASS
3. **REFACTOR**: Improve code quality while keeping tests GREEN

### Test Organization

- **Unit Tests** (`tests/unit/`): Test individual functions/classes with mocks (target: 85%+ coverage)
- **Integration Tests** (`tests/integration/`): Test component interactions with mocks (target: all workflows covered)
- **E2E Tests** (`tests/e2e/`): Test complete user flows with mocks (target: 3 major flows)
- **Real Credential Tests** (`tests/real/`): Pre-deployment validation only (NOT in CI/CD)

### Mock vs Real Tests

**All CI/CD tests use mocks** (no external credentials):
- `tests/mocks/mock_playwright.py` - WhatsApp DOM
- `tests/mocks/mock_gmail_api.py` - Gmail API
- `tests/mocks/mock_linkedin_api.py` - LinkedIn API
- `tests/mocks/mock_mcp_server.py` - MCP server

**Real credential tests** (manual pre-deployment only):
- `tests/real/test_gmail_real.py` - 1 test email
- `tests/real/test_whatsapp_real.py` - 1 test message
- `tests/real/test_linkedin_real.py` - 1 test post
- `tests/real/test_mcp_real.py` - 1 test email draft

Credentials stored in `.env.test` (NEVER committed), rotated after each test run.

---

## Definition of Done (Silver Tier)

- [ ] All 355 tasks completed and checked off
- [ ] All 11 phases passed checkpoint gates
- [ ] Test coverage ≥80% overall, ≥85% critical modules
- [ ] All E2E tests passing (3 major flows)
- [ ] All documentation complete and tested by fresh user
- [ ] Code quality score ≥8.5/10 (pylint)
- [ ] Performance targets met: orchestrator <5s, watcher <300MB
- [ ] Demo video recorded and reviewed
- [ ] Deployment tested on clean VM
- [ ] All 7 Silver Tier features functional:
  - WhatsApp Watcher with session persistence ✅
  - LinkedIn Poster with Business_Goals.md alignment ✅
  - Plan.md creation with Ralph Wiggum loop ✅
  - Google Workspace MCP server ✅
  - HITL approval workflow with 24h expiration ✅
  - Scheduler integration with cron support ✅
  - All 9+ Agent Skills discoverable and invocable ✅

---

## Notes

- **[P]** tasks can run in parallel (different files, no shared state)
- **[Story]** label maps task to user story for traceability
- Each user story is independently completable and testable
- TDD cycle (RED → GREEN → REFACTOR) is MANDATORY for all features
- All tests use mocks; real credential tests separate and manual only
- Verify tests FAIL before implementing (RED phase)
- Commit after each task or logical group
- Stop at any checkpoint to validate independently
- Run full test suite before moving to next phase

---

*This tasks.md follows Spec-Driven Development (SDD) methodology with TDD approach and adheres to the AI Employee Vault Constitution v2.0.0.*
