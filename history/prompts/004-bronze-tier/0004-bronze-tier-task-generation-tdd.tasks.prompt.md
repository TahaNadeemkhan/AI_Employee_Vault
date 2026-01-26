---
id: 0004
title: Bronze Tier Task Generation with TDD Commands
stage: tasks
date: 2026-01-18
surface: agent
model: claude-sonnet-4-5
feature: 004-bronze-tier
branch: 004-bronze-tier
user: developer
command: /sp.tasks
labels: ["bronze-tier", "tasks", "tdd", "commands", "verification"]
links:
  spec: specs/004-bronze-tier/spec.md
  ticket: null
  adr: null
  pr: null
files:
 - specs/004-bronze-tier/tasks.md (created with TDD commands)
tests:
 - Task count: 114 total (51 marked [P] for parallel)
 - TDD workflow: RED-GREEN-REFACTOR-VERIFY
 - Coverage: >80% required per Constitution
---

## Prompt

User command: `/sp.tasks`

User feedback (Urdu/English): "yar ek cheez tasks.md mai TDD (test driven development) approach honi chiye har cheeez ka test likha hona chiye or har bari phase ki commands mjhe bh dena taa k mai bh run karskun ayesay chlyeingy hum taa k mai bh dekh skun k sab chlrha hai ya nh"

Translation: "Listen, one thing - tasks.md should have TDD approach, everything should have tests written, and every phase's commands should be given to me too so that I can run them, this is how we'll proceed so that I can see if everything is working or not"

Context: After completing architecture planning (0003), user invoked task generation workflow with specific requirement for runnable commands at each phase to verify progress.

## Response snapshot

Generated complete tasks.md with 114 tasks organized by TDD workflow and user stories, with **runnable commands for every phase**.

**TDD Approach Implemented**:
- 🔴 **RED**: Write failing test first (every test task includes command to run and verify it fails)
- 🟢 **GREEN**: Write minimal code to pass test (every implementation task includes verification command)
- 🔵 **REFACTOR**: Improve code while keeping tests green
- ✅ **VERIFY**: Phase checkpoint commands to confirm completion

**Task Organization** (114 total tasks):
1. **Phase 1: Setup** (5 tasks) - Directory structure, .env, .gitignore with bash commands
2. **Phase 2: Foundational** (6 tasks) - Shared abstractions with TDD cycle (RED→GREEN→VERIFY)
3. **Phase 3: US1 - Containerization** (32 tasks) - Docker compose, 4 services, health checks
4. **Phase 4: US2 - Email Triage** (25 tasks) - Vault CRUD, Gmail watcher, Claude integration
5. **Phase 5: US3 - Monitoring** (17 tasks) - Prometheus + Grafana with dashboard
6. **Phase 6: US4 - Vault API** (10 tasks) - Edge cases, validation, concurrency testing
7. **Phase 7: US5 - Configuration** (9 tasks) - Env var validation, secret masking
8. **Phase 8: E2E & Polish** (10 tasks) - Final integration, documentation, security

**Runnable Commands Added**:

**Phase 1 Example**:
```bash
# T001: Create directory structure
mkdir -p services/{api-gateway,claude-provider,vault,gmail-watcher}
mkdir -p shared/{providers,logging,metrics}
# ... (all commands provided)

# Verification command
ls -la services/ shared/ tests/ deploy/ vault/
```

**Phase 2 Example (TDD Cycle)**:
```bash
# 🔴 RED: T006 - Write failing test
pytest tests/unit/test_llm_provider_base.py -v
# Expected: ModuleNotFoundError (test should FAIL)

# 🟢 GREEN: T008 - Implement code
cat > shared/providers/base.py << 'EOF'
[complete implementation]
EOF

# Verify test now PASSES
pytest tests/unit/test_llm_provider_base.py -v
# Expected: PASSED
```

**Phase 3 Verification**:
```bash
# Start all services
docker-compose -f deploy/docker-compose.yml up

# Verify health (in another terminal)
curl http://localhost:8000/health  # API Gateway
curl http://localhost:8001/health  # Vault
curl http://localhost:8002/health  # Claude Provider
```

**Quick Start Guide** added at end:
- Phase-by-phase commands (copy-paste ready)
- Troubleshooting commands
- Final verification workflow
- Git commit command with message

**Key Features**:
1. Every test task shows command to run and expected FAILURE
2. Every implementation task shows command to run and expected SUCCESS
3. Every phase has ✅ VERIFY section with commands
4. Troubleshooting section for common issues
5. Complete workflow from setup → E2E test → commit

## Outcome

- ✅ Impact: Complete task breakdown with 114 actionable tasks, full TDD workflow, and runnable commands at every step
- 🧪 Tests: TDD approach enforced (RED→GREEN→REFACTOR), >80% coverage required, 51 tasks marked [P] for parallel execution
- 📁 Files: tasks.md (1037 lines with complete implementation commands)
- 🔁 Next prompts: Begin implementation starting with Phase 1 (Setup), follow TDD workflow
- 🧠 Reflection: User requested practical, hands-on approach with verification commands. Tasks.md now includes actual bash commands user can copy-paste to terminal at each step, see tests fail (RED), implement code, see tests pass (GREEN), and verify phase completion. This enables user to follow along and confirm system works at every checkpoint. Added emoji markers (🔴🟢🔵✅) for visual clarity of TDD phases.

## Evaluation notes (flywheel)

- Failure modes observed: None - task generation completed with TDD commands
- Graders run and results (PASS/FAIL): Format validation PASSED (all 114 tasks follow checklist format with IDs, story labels, file paths)
- Prompt variant (if applicable): Enhanced with runnable commands per user request (Urdu feedback)
- Next experiment (smallest change to try): User to run Phase 1 setup commands and verify directory structure, then proceed to Phase 2 TDD workflow
