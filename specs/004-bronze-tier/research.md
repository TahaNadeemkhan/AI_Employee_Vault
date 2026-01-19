# Research: Bronze Tier - Cloud-Native Foundation

**Created**: 2026-01-18
**Phase**: 0 (Outline & Research)
**Status**: Complete

## Overview

Research for Bronze Tier cloud-native architecture decisions. All technical choices align with Constitution v2.0.0 requirements for containerization, provider abstraction, and production-ready observability.

## Technology Decisions

### 1. Container Orchestration: Docker Compose

**Decision**: Use Docker Compose for Bronze tier local development

**Rationale**:
- Constitution mandates containerization from day 1 (Principle I)
- Bronze tier target is developer laptop (not production cloud)
- Docker Compose provides sufficient orchestration for 4 services locally
- Easier onboarding for developers vs. Kubernetes
- Same containers can be deployed to cloud VM in Silver tier without modification

**Alternatives Considered**:
- **Kubernetes (minikube)**: Rejected - overkill for Bronze tier, adds complexity
- **Standalone Docker**: Rejected - manual networking and service discovery painful
- **Podman Compose**: Rejected - less mature, Docker Desktop more common

**Best Practices**:
- Use named volumes for persistent data (SQLite database, vault files)
- Health checks in docker-compose.yml for automatic restarts
- Resource limits (memory: 1GB per service) to prevent laptop resource exhaustion
- Separate networks for service isolation (internal network for backend services)

---

### 2. API Framework: FastAPI

**Decision**: Use FastAPI for all 4 microservices

**Rationale**:
- Constitution Tech Stack Requirements mandate FastAPI for all tiers
- Automatic OpenAPI/Swagger documentation (supports contract-first design)
- Native async/await support (critical for Gmail polling, Claude API calls)
- Pydantic integration for type-safe request/response validation
- Built-in dependency injection (useful for health checks, metrics)

**Alternatives Considered**:
- **Flask**: Rejected - no native async, no automatic validation
- **Django**: Rejected - too heavy for microservices, ORM not needed
- **aiohttp**: Rejected - lower-level, no automatic docs

**Best Practices**:
- Use APIRouter for modular endpoint organization
- Pydantic BaseSettings for environment variable validation
- Dependency injection for database connections, provider clients
- lifespan events for startup/shutdown (initialize SQLite, close connections)

---

### 3. LLM Provider Abstraction: Abstract Base Class

**Decision**: Define `LLMProvider` abstract base class with `generate()` and `health_check()` methods

**Rationale**:
- Constitution Principle VIII requires provider-agnostic architecture
- Bronze uses Claude only, but Silver will add Gemini (must be hot-swappable)
- ABC enforces contract compliance at import time
- Enables dependency injection in API Gateway (switch via env var)

**Interface Design**:
```python
from abc import ABC, abstractmethod
from pydantic import BaseModel

class LLMRequest(BaseModel):
    prompt: str
    max_tokens: int = 1000
    temperature: float = 0.7

class LLMResponse(BaseModel):
    text: str
    provider: str
    model: str
    tokens_used: int

class LLMProvider(ABC):
    @abstractmethod
    async def generate(self, request: LLMRequest) -> LLMResponse:
        """Generate text completion from prompt."""
        pass

    @abstractmethod
    async def health_check(self) -> bool:
        """Check provider API availability."""
        pass
```

**Alternatives Considered**:
- **Protocol (structural typing)**: Rejected - no runtime enforcement
- **Plugin system**: Rejected - over-engineering for Bronze tier
- **Separate repos per provider**: Rejected - adds deployment complexity

**Best Practices**:
- Use Pydantic models for request/response (type safety + validation)
- Async methods (all providers use HTTP APIs)
- Include provider metadata in response (enables cost tracking in Silver)

---

### 4. Observability: Prometheus + Grafana

**Decision**: Use Prometheus for metrics collection, Grafana for dashboards

**Rationale**:
- Constitution Principle IX requires observability from day 1
- Prometheus is industry standard for time-series metrics
- Grafana provides pre-built dashboards (faster Bronze tier implementation)
- Both run as Docker containers (fits cloud-native architecture)
- Prometheus pull model works well with microservices (no agent installation)

**Metrics to Expose**:
- **Request counts**: `http_requests_total{service, endpoint, method, status}`
- **Latency**: `http_request_duration_seconds{service, endpoint}` (histogram with p50, p95, p99)
- **Provider health**: `llm_provider_up{provider}` (gauge: 1=up, 0=down)
- **Error rate**: `http_requests_errors_total{service, error_type}`
- **Vault queue depth**: `vault_pending_tasks{folder}` (gauge)

**Alternatives Considered**:
- **Datadog**: Rejected - requires account, costs money
- **New Relic**: Rejected - same as Datadog
- **OpenTelemetry alone**: Rejected - needs backend (Prometheus is that backend)

**Best Practices**:
- Use `prometheus-client` Python library
- Expose metrics on `/metrics` endpoint (separate from `/health`)
- Scrape interval: 15 seconds (Constitution requirement)
- Grafana dashboard JSON in git (version-controlled)

---

### 5. Vault Storage: SQLite + Local Filesystem

**Decision**: Use SQLite for metadata, local filesystem for markdown file content

**Rationale**:
- Bronze tier runs on local laptop (no cloud storage needed)
- SQLite is zero-config, no server process required
- Fast queries for file metadata (creation date, status, folder)
- Markdown files stored on filesystem for Obsidian compatibility
- Silver tier will migrate to PostgreSQL + S3 without API changes

**Schema Design**:
```sql
CREATE TABLE tasks (
    id TEXT PRIMARY KEY,  -- UUID
    file_path TEXT NOT NULL,
    folder TEXT NOT NULL,  -- Inbox, Needs_Action, Plans, etc.
    status TEXT NOT NULL,  -- pending, in_progress, done
    source TEXT,           -- email, manual
    priority TEXT,         -- high, medium, low
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_tasks_folder ON tasks(folder);
CREATE INDEX idx_tasks_status ON tasks(status);
```

**Alternatives Considered**:
- **PostgreSQL**: Rejected - overkill for Bronze tier, requires container
- **JSON files**: Rejected - no query capability, slow filtering
- **In-memory only**: Rejected - data loss on restart

**Best Practices**:
- Store only metadata in SQLite (file paths, timestamps, status)
- Store markdown content on filesystem (enables Obsidian sync)
- Use UUIDs for task IDs (avoid collisions, portable to distributed DB)
- Add updated_at trigger for automatic timestamp updates

---

### 6. Gmail Integration: MCP Server + Polling

**Decision**: Use Google Workspace MCP server for Gmail API access, poll every 2 minutes

**Rationale**:
- MCP server already available in project (mcp__google_workspace__)
- OAuth2 authentication pre-configured
- Polling is simpler than webhooks for Bronze tier (no public endpoint needed)
- 2-minute interval balances responsiveness vs. API quota usage

**Integration Pattern**:
```python
# Gmail Watcher service calls MCP server via API Gateway
async def poll_gmail():
    while True:
        messages = await mcp_client.search_gmail_messages(
            query="is:unread is:important",
            user_google_email=GMAIL_USER
        )
        for msg in messages:
            content = await mcp_client.get_gmail_message_content(msg.id)
            await vault_api.create_task(content)
        await asyncio.sleep(120)  # 2 minutes
```

**Alternatives Considered**:
- **Gmail Push Notifications (webhooks)**: Rejected - requires public URL, complex setup
- **IMAP**: Rejected - Google deprecating IMAP, OAuth2 harder
- **Polling every 30 seconds**: Rejected - exceeds API quotas (10k/day)

**Best Practices**:
- Mark emails as processed (avoid duplicate tasks)
- Exponential backoff on API failures (rate limit handling)
- Structured logging of poll cycles (detect stuck watchers)

---

### 7. Configuration Management: .env File

**Decision**: Use .env file for all secrets and configuration

**Rationale**:
- Constitution Principle V requires no hardcoded secrets
- .env file is simple, understood by all developers
- Docker Compose natively loads .env (no custom loader needed)
- Silver tier will use Docker secrets (same env var interface)

**Required Environment Variables**:
```bash
# Anthropic
ANTHROPIC_API_KEY=sk-ant-...
ANTHROPIC_MODEL=claude-sonnet-4-5

# Gmail
GMAIL_USER_EMAIL=user@example.com
# (OAuth2 credentials handled by MCP server)

# Vault
VAULT_PATH=/app/vault
VAULT_DB_PATH=/app/data/vault.db

# Observability
LOG_LEVEL=INFO
PROMETHEUS_PORT=9090
GRAFANA_PORT=3000

# Provider Selection
PRIMARY_LLM_PROVIDER=claude
```

**Alternatives Considered**:
- **Hardcoded in code**: Rejected - violates Constitution Principle V
- **Command-line arguments**: Rejected - doesn't work with Docker Compose
- **Config files (YAML/TOML)**: Rejected - secrets in files risky (git accidents)

**Best Practices**:
- .env file in .gitignore (never committed)
- .env.example checked in (documents required variables)
- Pydantic BaseSettings for validation (fail fast on missing vars)
- Mask secrets in logs (regex-based redaction)

---

## Architecture Decisions

### Service Communication Pattern

**Decision**: API Gateway as single entry point, services communicate via REST

**Pattern**:
```
Gmail Watcher → API Gateway → Vault Service (create task)
API Gateway → Vault Service (list pending tasks)
API Gateway → Claude Provider (generate plan)
API Gateway → Vault Service (create plan)
```

**Rationale**:
- API Gateway enforces authentication (future Silver tier requirement)
- Single point for observability (all traffic instrumented)
- Services don't need to know each other's URLs (gateway routes)
- Kubernetes-ready (Ingress controller in Gold tier replaces gateway)

**Alternatives Considered**:
- **Service mesh (Istio)**: Rejected - overkill for Bronze tier
- **Direct service-to-service calls**: Rejected - creates tight coupling
- **Message queue (RabbitMQ)**: Rejected - async not needed yet (Silver tier)

---

### Health Check Strategy

**Decision**: Two-level health checks (liveness + readiness)

**Implementation**:
```python
@app.get("/health/live")
async def liveness():
    """Container is alive (doesn't check dependencies)."""
    return {"status": "ok"}

@app.get("/health/ready")
async def readiness():
    """Service is ready (checks dependencies)."""
    # Check database connection
    await db.execute("SELECT 1")
    # Check provider API (for claude-provider service)
    await provider.health_check()
    return {"status": "ready"}
```

**Rationale**:
- Kubernetes uses liveness (restart container) vs. readiness (remove from load balancer)
- Bronze tier uses Docker Compose restart policies (same concept)
- Prevents cascading failures (don't restart if dependency is down)

---

## Risk Analysis

### Risk 1: Gmail API Quota Limits

**Mitigation**:
- Poll every 2 minutes (720 requests/day, well under 10k quota)
- Exponential backoff on 429 errors (automatic retry)
- Log quota usage in Prometheus (alert if approaching limit)

### Risk 2: SQLite Concurrency (Bronze Tier)

**Mitigation**:
- SQLite handles concurrent reads well (only 1 writer: Vault Service)
- WAL mode enabled (write-ahead logging for better concurrency)
- Silver tier will migrate to PostgreSQL (designed in API from start)

### Risk 3: Vault Filesystem Storage Full

**Mitigation**:
- Vault Service checks disk space before write (return 507 if <1GB free)
- Queue tasks in memory (max 100) until space available
- Prometheus metric for disk usage (alert at 80% full)

---

## Validation

All research decisions align with:
- ✅ Constitution Principle I (Cloud-Native First)
- ✅ Constitution Principle IV (Enterprise Architecture)
- ✅ Constitution Principle VIII (Provider Agnostic)
- ✅ Constitution Principle IX (Production-Ready Always)

**Status**: Research complete, ready for Phase 1 (Data Model & Contracts)
