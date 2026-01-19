# Bronze Tier Deployment Guide

## Prerequisites

1. **Docker & Docker Compose** installed
2. **Authentication Configs** for CLI tools:
   - Claude: `~/.config/claude/` (authenticated session)
   - Gemini: `~/.config/gemini/` (if using Gemini)
   - Qwen: `~/.config/qwen/` (if using Qwen)
3. **Gmail Credentials** (for Gmail watcher):
   - `credentials.json` from Google Cloud Console
   - Enable Gmail API in your project

## Quick Start

### 1. Create Environment File

```bash
cd deploy
cp .env.example .env
```

Edit `.env` and configure:

```bash
# Required: Choose your LLM provider
LLM_PROVIDER=claude  # or gemini, or qwen

# Required: API keys (based on your provider)
ANTHROPIC_API_KEY=sk-ant-your-actual-key-here

# Required: Gmail configuration
GMAIL_USER_EMAIL=your-email@gmail.com
```

### 2. Setup Gmail Authentication

```bash
# Place your credentials.json in project root
cp /path/to/your/credentials.json ../credentials.json

# First run will trigger OAuth2 flow
# Token will be saved to token.pickle
```

### 3. Start the AI Employee

```bash
# From deploy/ directory
docker-compose up -d

# View logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f ai-employee
```

### 4. Verify It's Working

```bash
# Check PM2 processes inside container
docker-compose exec ai-employee pm2 list

# Check vault directories were created
ls -la ../vault/

# Drop a test file to trigger Ralph Loop
echo "# Test Task" > ../vault/Needs_Action/test-task.md
```

## Architecture Overview

```
┌─────────────────────────────────────────┐
│   Docker Container (ai-employee)        │
│                                         │
│  ┌─────────────────────────────────┐   │
│  │   PM2 Process Manager           │   │
│  │                                 │   │
│  │  - gmail-watcher (Python)       │   │
│  │  - whatsapp-watcher (future)    │   │
│  └─────────────────────────────────┘   │
│                                         │
│  ┌─────────────────────────────────┐   │
│  │   Ralph Loop (Manual/Cron)      │   │
│  │   - Watches vault/Needs_Action  │   │
│  │   - Calls CLI (claude/gemini)   │   │
│  └─────────────────────────────────┘   │
│                                         │
│  ┌─────────────────────────────────┐   │
│  │   Volume Mounts                 │   │
│  │   - vault/ (persistent)         │   │
│  │   - ~/.config (auth, ro)        │   │
│  │   - .claude/skills (ro)         │   │
│  └─────────────────────────────────┘   │
└─────────────────────────────────────────┘
```

## Volume Mounts Explained

| Host Path | Container Path | Purpose |
|-----------|---------------|---------|
| `../vault/` | `/app/vault/` | Persistent task storage (Needs_Action, Done, etc.) |
| `~/.config/` | `/root/.config/` | CLI authentication (read-only) |
| `../.claude/` | `/app/.claude/` | Agent skills (read-only) |

## Directory Structure (Vault)

```
vault/
├── Inbox/              # Incoming raw data
├── Needs_Action/       # Tasks waiting for agent processing
├── Plans/              # Generated implementation plans
├── Pending_Approval/   # Awaiting human approval (HITL)
├── Approved/           # Approved for execution
├── Done/               # Completed tasks (archive)
├── Errors/             # Failed tasks for debugging
└── Logs/               # PM2 and watcher logs
```

## Provider Switching (FR-003)

Switch between LLM providers without code changes:

```bash
# In deploy/.env
LLM_PROVIDER=claude   # Uses Claude Sonnet 4.5
# or
LLM_PROVIDER=gemini   # Uses Gemini 2.0 Flash
# or
LLM_PROVIDER=qwen     # Uses Qwen-Max
```

The ralph-loop.sh automatically selects the correct CLI command based on `LLM_PROVIDER`.

## Troubleshooting

### Gmail Watcher Not Starting

```bash
# Check logs
docker-compose logs gmail-watcher

# Verify credentials.json is mounted
docker-compose exec ai-employee ls -la /app/credentials.json

# Trigger OAuth2 flow manually
docker-compose exec ai-employee python3 services/watchers/gmail_watcher.py
```

### CLI Not Authenticated

```bash
# Verify auth configs are mounted
docker-compose exec ai-employee ls -la /root/.config/claude/

# Re-authenticate outside container first
claude logout
claude login

# Then restart container
docker-compose restart
```

### Skills Not Visible

```bash
# Check skills mount
docker-compose exec ai-employee ls -la /app/.claude/skills/

# Verify on host
ls -la ../.claude/skills/
```

### Ralph Loop Not Processing

```bash
# Test ralph-loop manually
docker-compose exec ai-employee bash /app/scripts/ralph-loop.sh \
  "Process the test task in vault/Needs_Action" \
  "TASK_COMPLETED" \
  "/app/vault/Needs_Action/test-task.md"
```

## Verification Commands (T013-T015)

### T013: Run docker-compose up

```bash
cd deploy
docker-compose up -d
docker-compose ps
```

Expected output:
```
NAME                SERVICE             STATUS
ai-employee         ai-employee         running
```

### T014: Drop file in vault/Needs_Action

```bash
# Create test task
cat > ../vault/Needs_Action/test-workflow-$(date +%Y%m%d).md << 'EOF'
---
type: test
priority: high
status: pending
---

# Test Workflow

This is a test task to verify the Bronze Tier workflow.

## Required Action

Reply with: "WORKFLOW_TEST_COMPLETED"
EOF
```

### T015: Verify ralph-loop triggers and processes

```bash
# Run ralph-loop manually (Bronze tier doesn't auto-trigger)
docker-compose exec ai-employee bash /app/scripts/ralph-loop.sh \
  "Process the test workflow task in vault/Needs_Action. When complete, output WORKFLOW_TEST_COMPLETED" \
  "WORKFLOW_TEST_COMPLETED"

# Check if file was processed
ls -la ../vault/Needs_Action/
ls -la ../vault/Done/  # Should be moved here if completed
```

## Resource Limits

Bronze Tier runs with conservative limits:

- **CPU**: 2.0 cores
- **Memory**: 4GB

Adjust in `docker-compose.yml` if needed.

## Next Steps

After Bronze Tier is working:

1. **Silver Tier**: Add more watchers (WhatsApp, LinkedIn)
2. **Gold Tier**: Auto-trigger Ralph Loop on file system events
3. **Platinum Tier**: Distributed deployment, advanced observability

## Support

- Check logs: `docker-compose logs -f`
- Restart services: `docker-compose restart`
- Stop all: `docker-compose down`
- Remove volumes: `docker-compose down -v` (⚠️ deletes vault data)
