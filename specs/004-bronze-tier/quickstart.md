# Quickstart: Bronze Tier - Cloud-Native Foundation

**Target Audience**: Developers setting up Bronze Tier for the first time
**Time Estimate**: 15-20 minutes
**Prerequisites**: Docker Desktop 4.x+, Git, Anthropic API key

---

## Step 1: Clone and Setup (2 minutes)

```bash
# Clone repository
git clone <repo-url>
cd AI_Employee_Vault

# Checkout Bronze tier branch
git checkout 004-bronze-tier

# Copy environment template
cp deploy/.env.example deploy/.env
```

---

## Step 2: Configure Environment Variables (5 minutes)

Edit `deploy/.env`:

```bash
# Required: Anthropic API
ANTHROPIC_API_KEY=sk-ant-your-key-here
ANTHROPIC_MODEL=claude-sonnet-4-5

# Required: Gmail (OAuth2 setup required separately)
GMAIL_USER_EMAIL=your-email@gmail.com

# Required: Vault paths
VAULT_PATH=/app/vault
VAULT_DB_PATH=/app/data/vault.db

# Optional: Logging
LOG_LEVEL=INFO

# Optional: Observability ports
PROMETHEUS_PORT=9090
GRAFANA_PORT=3000

# Provider selection (Bronze tier: only claude)
PRIMARY_LLM_PROVIDER=claude
```

**Gmail OAuth2 Setup**:
1. Follow Google Workspace MCP server docs to get OAuth2 credentials
2. Credentials are handled by MCP server (already configured in project)
3. First run will prompt for browser authentication

---

## Step 3: Start Services (3 minutes)

```bash
# From repository root
cd deploy
docker-compose up

# Expected output:
# ✅ api-gateway started on port 8000
# ✅ claude-provider started on port 8002
# ✅ vault started on port 8001
# ✅ gmail-watcher started (no exposed port)
# ✅ prometheus started on port 9090
# ✅ grafana started on port 3000
```

**First-time startup**:
- Docker will pull images (Python 3.11, Prometheus, Grafana)
- Services will initialize SQLite database
- Vault folder structure created automatically

---

## Step 4: Verify Health (2 minutes)

### 4.1 API Gateway Health

```bash
curl http://localhost:8000/health

# Expected response:
{
  "status": "healthy",
  "services": {
    "api_gateway": {"status": "up"},
    "vault": {"status": "up"},
    "claude_provider": {"status": "up"},
    "gmail_watcher": {"status": "up"}
  }
}
```

### 4.2 Individual Service Health

```bash
# Vault Service
curl http://localhost:8001/health

# Claude Provider
curl http://localhost:8002/health

# Expected: {"status": "up", "provider": "claude", ...}
```

### 4.3 Prometheus Metrics

```bash
# Check metrics are exposed
curl http://localhost:8000/metrics | grep http_requests_total
curl http://localhost:8001/metrics | grep vault_pending_tasks
```

### 4.4 Grafana Dashboard

1. Open http://localhost:3000 in browser
2. Login: admin / admin (change password on first login)
3. Navigate to "Bronze Tier Dashboard"
4. Should see:
   - Service health status (all green)
   - Request rate (near zero initially)
   - Provider latency (Claude API)

---

## Step 5: Test Email Triage Workflow (5 minutes)

### 5.1 Send Test Email

Send email to your configured Gmail account with:
- **Subject**: [URGENT] Test AI Employee
- **Body**: Please draft a response thanking the sender for their message.

### 5.2 Watch Gmail Watcher Logs

```bash
docker-compose logs -f gmail-watcher

# Expected log (within 2 minutes):
# INFO: Polling Gmail for unread important emails
# INFO: Found 1 new email: [URGENT] Test AI Employee
# INFO: Creating task via Vault API
# INFO: Task created: <task-id>
```

### 5.3 Verify Task Creation

```bash
# List tasks in Needs_Action folder
curl http://localhost:8000/vault/tasks?folder=Needs_Action

# Expected: Array with 1 task
```

### 5.4 Check Vault Filesystem

```bash
ls -la vault/Needs_Action/

# Expected: <task-id>.md file with email content
```

### 5.5 Trigger Plan Generation (Manual for Bronze Tier)

```bash
# Get task ID from previous step
TASK_ID=<task-id-from-response>

# Call Claude Provider via API Gateway
curl -X POST http://localhost:8000/llm/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Generate action plan for task: Draft thank you email",
    "max_tokens": 500
  }'

# Expected: LLM response with action steps
```

### 5.6 Verify Plan Creation

```bash
ls -la vault/Plans/

# Expected: <task-id>-plan.md file with action steps
```

---

## Step 6: View Observability (2 minutes)

### 6.1 Prometheus Targets

1. Open http://localhost:9090
2. Go to **Status > Targets**
3. Verify all services are UP:
   - api-gateway (localhost:8000/metrics)
   - vault (localhost:8001/metrics)
   - claude-provider (localhost:8002/metrics)

### 6.2 Grafana Metrics

1. Open http://localhost:3000
2. Go to **Bronze Tier Dashboard**
3. Verify metrics:
   - **Service Health**: All 4 services green
   - **Request Rate**: Spike from test workflow
   - **Vault Queue**: 0 pending tasks (processed successfully)
   - **Claude Latency**: ~800-1200ms (typical API latency)

---

## Step 7: Shutdown (1 minute)

```bash
# Graceful shutdown
docker-compose down

# Expected output:
# Stopping all containers...
# Removing containers...
# Network removed

# Data persists in:
# - vault/ folder (task files)
# - volumes/vault-db (SQLite database)
```

---

## Troubleshooting

### Issue: Services fail to start

**Symptom**: `docker-compose up` shows errors

**Solutions**:
1. Check `.env` file exists and has all required variables
2. Verify Docker Desktop is running (4GB+ RAM allocated)
3. Check ports 8000, 8001, 8002, 9090, 3000 are not in use
4. View logs: `docker-compose logs <service-name>`

### Issue: Gmail Watcher can't authenticate

**Symptom**: `gmail-watcher` logs show OAuth2 errors

**Solutions**:
1. Ensure `GMAIL_USER_EMAIL` is correct in `.env`
2. Run OAuth2 flow manually (see Google Workspace MCP docs)
3. Check Gmail API is enabled in Google Cloud Console

### Issue: Claude Provider returns 401

**Symptom**: `/llm/generate` returns "Unauthorized"

**Solutions**:
1. Verify `ANTHROPIC_API_KEY` is valid (starts with `sk-ant-`)
2. Check API key has sufficient credits (login to Anthropic Console)
3. Test API key directly: `curl -H "x-api-key: $ANTHROPIC_API_KEY" https://api.anthropic.com/v1/messages`

### Issue: Vault Service returns 507 (Insufficient Storage)

**Symptom**: Task creation fails with 507 error

**Solutions**:
1. Check disk space: `df -h`
2. Clear old vault files: `rm -rf vault/Done/*` (archive manually if needed)
3. Increase Docker Desktop disk allocation (Settings > Resources)

### Issue: Grafana dashboard is blank

**Symptom**: Dashboard shows no metrics

**Solutions**:
1. Wait 30 seconds for first scrape interval
2. Check Prometheus is scraping: http://localhost:9090/targets
3. Verify services expose `/metrics` endpoint
4. Refresh Grafana dashboard (top-right refresh icon)

---

## Next Steps

✅ **Bronze Tier Complete** - System is running locally

**Silver Tier** (estimated 20-30 hours):
1. Deploy to cloud VM (EC2, GCE)
2. Add Gemini provider (multi-LLM fallback)
3. Migrate SQLite → PostgreSQL
4. Add S3 storage for vault files
5. Implement task queue (Celery + Redis)

**See**: `specs/005-silver-tier/spec.md` (to be created)

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                        Developer Laptop                      │
│                                                               │
│  ┌───────────────────────────────────────────────────────┐  │
│  │                    Docker Compose                      │  │
│  │                                                         │  │
│  │  ┌─────────────┐      ┌──────────────┐                │  │
│  │  │ API Gateway │─────▶│ Vault Service│                │  │
│  │  │   :8000     │      │    :8001     │                │  │
│  │  └──────┬──────┘      └──────┬───────┘                │  │
│  │         │                    │                         │  │
│  │         │                    ▼                         │  │
│  │         │              ┌──────────┐                    │  │
│  │         │              │  SQLite  │                    │  │
│  │         │              │   DB     │                    │  │
│  │         │              └──────────┘                    │  │
│  │         │                    │                         │  │
│  │         │                    ▼                         │  │
│  │         │              ┌──────────┐                    │  │
│  │         │              │  Vault/  │                    │  │
│  │         │              │   FS     │                    │  │
│  │         │              └──────────┘                    │  │
│  │         │                                              │  │
│  │         ▼                                              │  │
│  │  ┌──────────────┐                                     │  │
│  │  │Claude Provider│──────▶ Anthropic API               │  │
│  │  │    :8002     │         (claude-sonnet-4-5)        │  │
│  │  └──────────────┘                                     │  │
│  │                                                         │  │
│  │  ┌───────────────┐                                    │  │
│  │  │ Gmail Watcher │──────▶ Gmail API                   │  │
│  │  │  (no port)    │         (MCP Server)               │  │
│  │  └───────┬───────┘                                    │  │
│  │          │                                             │  │
│  │          └────────▶ API Gateway (create task)         │  │
│  │                                                         │  │
│  │  ┌────────────┐     ┌─────────┐                       │  │
│  │  │ Prometheus │────▶│ Grafana │                       │  │
│  │  │   :9090    │     │  :3000  │                       │  │
│  │  └────────────┘     └─────────┘                       │  │
│  │       ▲                                                │  │
│  │       └──────────── /metrics (all services)           │  │
│  └───────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

---

**Document Version**: 1.0.0
**Last Updated**: 2026-01-18
**Maintained By**: AI Employee Team
