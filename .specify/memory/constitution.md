<!--
Sync Impact Report:
- Version change: 1.1.0 → 2.0.0
- MAJOR version bump rationale: Complete architectural shift to cloud-native, multi-provider design.
  This is backward-incompatible with the previous local-only Claude Code architecture.
- Modified Principles:
  - VII. Agent Skills as First-Class Citizens → VIII. Provider Agnostic (Multi-LLM)
  - Added: I. Cloud-Native First (new principle)
  - Renamed: III. Iterative Tiered Delivery → III. Clear Tier Progression (Bronze→Platinum)
  - Added: IX. Production-Ready Always (new principle)
  - Expanded: V. Security & Privacy with secrets management requirements
- Added Sections:
  - Tech Stack Requirements
  - Deployment Standards
- Templates requiring updates:
  - ✅ plan-template.md: Add "Cloud-Native Check" and "Provider Abstraction Check"
  - ✅ spec-template.md: Add "Deployment Target" and "Provider Requirements" fields
  - ✅ tasks-template.md: Add "Containerization" and "Multi-Provider Testing" task types
- Follow-up TODOs:
  - Refactor existing codebase to microservices architecture
  - Implement LLMProvider interface abstraction layer
  - Create Docker Compose files for Bronze/Silver tiers
  - Add Prometheus metrics to all services
-->

# AI Employee Vault Constitution

## Core Principles

### I. Cloud-Native First
**Build for Production from Day 1.**

All services MUST be designed as containerized, cloud-deployable microservices from the start:

1. **Containers**: Every service has a Dockerfile. Local dev uses Docker Compose.
2. **12-Factor App**: Configuration via environment variables, stateless services, logs to stdout.
3. **API-First**: All components expose REST/gRPC APIs. No direct file system coupling.
4. **Kubernetes-Ready**: Architecture must support deployment to K8s without refactoring.

**Rationale**: Prevents "it works on my machine" issues. Ensures production deployment is not an afterthought requiring major rewrites.

### II. Spec-Driven Development (SDD)
**No Code Without a Spec.**

Every feature or significant change must start with a specification in `specs/`. The flow is strictly: `Spec` → `Plan` → `Tasks` → `Code`. This prevents scope creep and ensures we build the right thing.

**Violations**: Starting implementation before spec approval is a breach of this constitution.

### III. Clear Tier Progression (Bronze → Platinum)
**Complete & Verify Before Advancing.**

We adhere to strict tier definitions:

- **Bronze**: Local dev, single provider (Claude), `docker-compose up`, 8-12 hours
- **Silver**: Production-ready single VM, multi-provider fallback, PostgreSQL+S3, 20-30 hours
- **Gold**: Kubernetes, auto-scaling, full observability, 3-provider fallback, 40+ hours
- **Platinum**: Multi-region HA, 99.9% SLA, enterprise-grade, 60+ hours

**Rule**: Do NOT implement Silver features if Bronze is buggy. Each tier must be fully functional and tested before advancing.

### IV. Enterprise Architecture
**Quality Over Speed.**

This is not a script collection. It is an enterprise application:

1. **Structure**: Microservices in `services/`, shared code in `shared/`
2. **Typing**: Python type hints mandatory (Pydantic models for APIs)
3. **Logging**: Structured logging (JSON format) to stdout, no `print()` statements
4. **Error Handling**: Graceful degradation with explicit exception handling
5. **Health Checks**: Every service exposes `/health` endpoint

### V. Security & Privacy (Zero Trust)
**Secrets Never in Code.**

1. **Secrets Management**:
   - Bronze: `.env` file (local only, never committed)
   - Silver: Docker secrets or environment variables
   - Gold: Kubernetes secrets
   - Platinum: HashiCorp Vault or cloud KMS
2. **Local-First**: User data in local vault by default. Cloud sync requires explicit approval.
3. **Least Privilege**: Services only access resources they need. Cloud agents NEVER have local secrets.
4. **Audit Trail**: All sensitive actions logged with timestamp, user, and approval status.

**Violations**: Committing API keys or hardcoding credentials is immediate rollback.

### VI. Test-Driven Development (TDD)
**Red-Green-Refactor is Non-Negotiable.**

Tests MUST be written before or in parallel with implementation:

1. **Unit Tests**: Every service has >80% coverage
2. **Integration Tests**: API contracts, database interactions, MCP integrations
3. **E2E Tests**: Full workflow tests (Bronze: 1 flow, Silver: 3 flows, Gold: 5+ flows)
4. **CI/CD**: Tests run on every commit, blocking merges on failure

**Violations**: Code without tests cannot be merged.

### VII. Human-in-the-Loop (HITL)
**Explicit Approval for Risky Actions.**

Any action with financial impact (>$50) or reputation risk requires human approval:

1. **Approval Workflow**: System creates approval file in `/Pending_Approval`
2. **Timeout**: Approvals expire after 24 hours
3. **Audit**: All approvals/rejections logged permanently
4. **Override**: Emergency override requires two-factor authentication

**Examples**: Payments, public social media posts, bulk email sends, subscription cancellations.

### VIII. Provider Agnostic (Multi-LLM)
**Zero Vendor Lock-In.**

The system MUST support multiple LLM providers seamlessly:

1. **Provider Interface**: Abstract `LLMProvider` class that all providers implement
2. **Hot-Swap**: Change provider with single environment variable: `PRIMARY_LLM_PROVIDER=gemini`
3. **Fallback Chain**: If primary fails, auto-fallback to secondary, then tertiary
4. **Cost Optimization**: Route simple tasks to cheaper models (Bronze: Claude, Silver: +Gemini, Gold: +Qwen+GPT)
5. **Health Checks**: Monitor provider availability and auto-route around failures

**Supported Providers** (all optional):
- Claude (Anthropic API)
- Gemini (Google AI Studio)
- Qwen (Alibaba Cloud)
- GPT-4o (OpenAI)

**Rationale**: Prevents catastrophic failure if one provider has downtime or cost issues. Enables cost optimization by using cheaper models for simple tasks.

### IX. Production-Ready Always
**Observability is Not Optional.**

Every service must be production-ready from Bronze tier:

1. **Metrics**: Prometheus-compatible metrics exposed on `/metrics`
   - Request counts, latency percentiles (p50, p95, p99)
   - Error rates, queue depths, provider health
2. **Logging**: Structured JSON logs with trace IDs for request correlation
3. **Tracing**: OpenTelemetry instrumentation (enabled Gold+)
4. **Alerts**: AlertManager rules for critical failures:
   - Provider down >5 minutes
   - Error rate >5%
   - Queue depth >100 tasks
   - Cost exceeds budget threshold
5. **Dashboards**: Grafana dashboard showing system health from day 1

**Rationale**: Can't fix what you can't measure. Production issues without metrics are debugging nightmares.

### X. Agent Skills as First-Class Citizens
**Logic Lives in Skills (Provider-Agnostic).**

All AI reasoning MUST be implemented as **Agent Skills**:

1. **Structure**: `.claude/skills/[skill-name]/SKILL.md` (or `.gemini/`, `.qwen/` for provider-specific)
2. **Scripts**: Heavy logic in `scripts/` subdirectory to minimize token usage
3. **Discovery**: Auto-discoverable via frontmatter (name + description)
4. **Provider-Neutral**: Skills should work across Claude, Gemini, Qwen with minimal changes
5. **No Standalone AI**: Python scripts only for sensors (watchers) or actions (MCP), not reasoning

**Exceptions**: Provider-specific optimizations allowed in separate skill variants (e.g., `.claude/skills/` vs `.gemini/skills/`).

## Tech Stack Requirements

### Mandatory Technologies

| Component | Bronze | Silver | Gold | Platinum |
|-----------|--------|--------|------|----------|
| **Container** | Docker Compose | Docker Compose | Kubernetes | Multi-cluster K8s |
| **API Framework** | FastAPI | FastAPI | FastAPI | FastAPI |
| **Database** | SQLite | PostgreSQL | PostgreSQL | CockroachDB |
| **Cache** | - | Redis | Redis | Redis Cluster |
| **Object Storage** | Local FS | S3-compatible | S3 multi-region | S3 geo-replicated |
| **Task Queue** | - | Celery + Redis | Celery + Redis | Kafka + Celery |
| **Metrics** | Prometheus | Prometheus | Prometheus | Prometheus + Thanos |
| **Logging** | stdout | Fluentd | ELK Stack | ELK + long-term storage |
| **Tracing** | - | - | Jaeger | Jaeger + sampling |

### Allowed LLM Providers

All providers are **optional** and configurable via environment:

- Anthropic Claude (via Anthropic API)
- Google Gemini (via Google AI Studio API)
- Alibaba Qwen (via Alibaba Cloud API)
- OpenAI GPT-4o (via OpenAI API)

**Rule**: No provider-specific code outside of `services/llm-<provider>/` directories.

## Deployment Standards

### Bronze Tier (Local Development)
- **Target**: Developer laptop
- **Command**: `docker-compose up`
- **SLA**: None (dev only)
- **Cost**: $0/month

### Silver Tier (Single-Instance Production)
- **Target**: Single cloud VM (EC2, GCE, Azure VM)
- **Command**: `docker-compose up -d` on cloud VM
- **SLA**: Best effort (no HA)
- **Cost**: $50-100/month
- **Monitoring**: Prometheus + Grafana

### Gold Tier (Scalable Production)
- **Target**: Kubernetes cluster (EKS, GKE, AKS)
- **Command**: `kubectl apply -f deploy/kubernetes/`
- **SLA**: 99% uptime
- **Cost**: $200-500/month
- **Monitoring**: Full observability stack (Prometheus, Jaeger, ELK)
- **Auto-scaling**: HPA based on CPU and queue depth

### Platinum Tier (Enterprise HA)
- **Target**: Multi-region Kubernetes (3+ regions)
- **Command**: Terraform + GitOps (ArgoCD)
- **SLA**: 99.9% uptime with <30s global failover
- **Cost**: $1000+/month
- **Monitoring**: Global dashboards with cross-region correlation
- **Disaster Recovery**: Active-active with automated failover

## Governance

This Constitution is the supreme law of the codebase. It supersedes any "quick hacks" or "temporary fixes".

### Amendment Procedure

Changes to this Constitution require:

1. **Documented Reason**: Why is the change needed? (e.g., "New tier added", "Security vulnerability")
2. **Version Bump**:
   - **MAJOR**: Backward-incompatible changes (e.g., removing a principle, architectural shift)
   - **MINOR**: New principle added or materially expanded
   - **PATCH**: Clarifications, typo fixes, non-semantic refinements
3. **Template Sync**: Update all dependent templates (plan, spec, tasks)
4. **Approval**: Requires review from at least one other developer (or self-approval if solo)

### Compliance

All Pull Requests, Specs, and Plans MUST be checked against these 10 Principles:

- **Pre-Merge Checklist**:
  - [ ] Spec exists (Principle II)
  - [ ] Tests written (Principle VI)
  - [ ] Containerized (Principle I)
  - [ ] Provider-agnostic (Principle VIII)
  - [ ] Metrics exposed (Principle IX)
  - [ ] Secrets in env vars (Principle V)
  - [ ] HITL for risky actions (Principle VII)
  - [ ] Agent Skills used (Principle X)

**Violations**: Plans violating TDD, SDD, Cloud-Native, or Provider Agnostic principles MUST be rejected.

### Runtime Guidance

For agent-specific runtime development guidance, see:
- `.claude/CLAUDE.md` (Claude-specific rules)
- `.gemini/GEMINI.md` (Gemini-specific rules)
- `.qwen/QWEN.md` (Qwen-specific rules)

**Version**: 2.0.0 | **Ratified**: 2026-01-15 | **Last Amended**: 2026-01-18
