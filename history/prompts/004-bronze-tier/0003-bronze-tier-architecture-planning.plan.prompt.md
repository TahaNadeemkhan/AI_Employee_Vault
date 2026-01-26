---
id: 0003
title: Bronze Tier Architecture Planning
stage: plan
date: 2026-01-18
surface: agent
model: claude-sonnet-4-5
feature: 004-bronze-tier
branch: 004-bronze-tier
user: developer
command: /sp.plan
labels: ["bronze-tier", "architecture", "microservices", "cloud-native", "planning"]
links:
  spec: specs/004-bronze-tier/spec.md
  ticket: null
  adr: null
  pr: null
files:
 - specs/004-bronze-tier/plan.md (created)
 - specs/004-bronze-tier/research.md (created)
 - specs/004-bronze-tier/data-model.md (created)
 - specs/004-bronze-tier/contracts/vault-api.yaml (created)
 - specs/004-bronze-tier/contracts/claude-provider-api.yaml (created)
 - specs/004-bronze-tier/contracts/api-gateway.yaml (created)
 - specs/004-bronze-tier/quickstart.md (created)
 - CLAUDE.md (updated with Bronze tier tech stack)
tests:
 - Constitution Check: PASS (all 10 principles satisfied)
 - Architecture validation: PASS (microservices, cloud-native, provider-agnostic)
---

## Prompt

User command: `/sp.plan`

Context: After completing specification (0001) and clarification scan (0002), user invoked planning workflow to create architecture design and technical implementation plan for Bronze Tier.

## Response snapshot

Executed complete `/sp.plan` workflow with Phase 0 (Research), Phase 1 (Design & Contracts), and Phase 2 (Constitution Re-Check).

**Phase 0: Research** - 7 technology decisions documented:
1. **Docker Compose** for local orchestration (Bronze tier target)
2. **FastAPI** for all microservices (async, auto-docs, Pydantic integration)
3. **LLMProvider ABC** for provider abstraction (enables Silver tier multi-LLM)
4. **Prometheus + Grafana** for observability (metrics from day 1)
5. **SQLite + Local FS** for vault storage (Bronze tier simplicity)
6. **MCP Server + 2-min polling** for Gmail integration
7. **.env file** for configuration (no hardcoded secrets)

**Architecture Patterns**:
- API Gateway as single entry point (Kubernetes-ready)
- Two-level health checks (liveness + readiness)
- Exponential backoff for rate limit handling

**Phase 1: Design & Contracts** - Complete data model and API specifications:

**Data Model** (4 entities):
- **Task**: Lifecycle Inbox → Needs_Action → Plans → Done (Pydantic + SQLite + markdown files)
- **ActionPlan**: Claude-generated steps with risk assessment (approval_required flag)
- **ApprovalRequest**: HITL workflow for >$50 or reputation risk (24h expiration)
- **ProviderHealth**: Real-time LLM status (exposed via /health + Prometheus)

**API Contracts** (OpenAPI 3.1.0):
- **Vault Service**: 15 REST endpoints (CRUD for tasks, plans, approvals + health/metrics)
- **Claude Provider**: 3 endpoints (/generate, /health, /metrics)
- **API Gateway**: Proxy + aggregated health across all services

**Project Structure**:
- 4 microservices: services/api-gateway, services/claude-provider, services/vault, services/gmail-watcher
- Shared abstractions: shared/providers/base.py (LLMProvider ABC), shared/logging, shared/metrics
- Tests: unit/, integration/, e2e/ (TDD workflow)
- Deploy: docker-compose.yml, Prometheus, Grafana provisioning

**Quickstart Guide**: 7-step developer onboarding (15-20 minutes to running system)

**Agent Context**: Updated CLAUDE.md with Python 3.11+, FastAPI, SQLite, microservices architecture

**Phase 2: Constitution Re-Check** - ✅ PASS (all 10 principles satisfied, no violations)

## Outcome

- ✅ Impact: Complete architecture plan for Bronze Tier cloud-native foundation with microservices, provider abstraction, and production-ready observability
- 🧪 Tests: Constitution Check PASSED (all 10 principles), Architecture validation PASSED
- 📁 Files: plan.md, research.md, data-model.md, 3 OpenAPI contracts, quickstart.md, CLAUDE.md updated
- 🔁 Next prompts: /sp.tasks to generate actionable, dependency-ordered task breakdown (~30-40 tasks)
- 🧠 Reflection: Planning workflow executed cleanly with no constitution violations. Research phase resolved all technology choices upfront (FastAPI, Docker Compose, LLMProvider ABC). Data model designed for Bronze tier simplicity (SQLite) while maintaining Silver tier migration path (PostgreSQL + S3). API contracts follow REST best practices (OpenAPI 3.1.0, Pydantic schemas). Quickstart guide ensures 15-20 minute onboarding. Ready for implementation.

## Evaluation notes (flywheel)

- Failure modes observed: None - planning completed successfully with all phases
- Graders run and results (PASS/FAIL): Constitution Check PASSED (10/10 principles satisfied)
- Prompt variant (if applicable): none
- Next experiment (smallest change to try): Generate tasks.md via /sp.tasks, then begin TDD implementation (red-green-refactor)
