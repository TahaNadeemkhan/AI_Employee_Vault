# Quick Start Guide - Professional Structure

Get your AI Employee running in 10 minutes with the new enterprise-grade structure!

---

## ⚡ 1-Minute Test (Verify Installation)

```bash
cd /mnt/d/piaic/AI_Employee_Vault

# Test basic workflow
echo "# Test Task\nVerify AI Employee works" > vault/Inbox/quick-test.md
claude --skill process-tasks

# Check result
ls vault/Done/ | grep quick-test
cat vault/dashboard.md
```

**Expected:** File moved from vault/Inbox → vault/Needs_Action → vault/Done, dashboard updated.

---

## 🚀 5-Minute Silver Tier Demo

### 1. Test Orchestrator

```bash
# Run orchestrator once
uv run python run_orchestrator.py

# Or using Python module
uv run python -m ai_employee
```

### 2. Test LinkedIn Poster

```bash
# Create sample accomplishment
cat > vault/Done/demo-win.md << 'EOF'
# Completed AI Employee Setup
Successfully built Silver Tier AI Employee with professional structure.
Features: Gmail monitoring, WhatsApp alerts, LinkedIn automation with API.
Impact: Saved 10+ hours/week on routine tasks.
Date: 2026-01-14
EOF

# Generate LinkedIn post
uv run python run_linkedin_poster.py

# Review post
cat vault/Pending_Approval/LINKEDIN_POST-*.md | head -100
```

### 3. Test Watchers

```bash
# Test Gmail watcher
uv run python run_gmail_watcher.py

# Test WhatsApp watcher
uv run python run_whatsapp_watcher.py

# Test Filesystem watcher
uv run python run_filesystem_watcher.py
```

### 4. Start All with PM2 (Background)

```bash
# Start all processes
pm2 start config/ecosystem.config.js

# Monitor
pm2 monit

# View logs
pm2 logs
```

---

## 🎯 First Real Use Case

### Scenario: Automate Client Follow-up

1. **Add task:**
```bash
cat > vault/Inbox/client-followup.md << 'EOF'
# Client Follow-up: ABC Corp

Client: ABC Corporation
Project: Website Redesign
Status: Completed
Invoice: $2,500 sent on Jan 10
Next: Follow up if no payment by Jan 17

Actions:
- [ ] Check if invoice paid
- [ ] Send reminder if needed
- [ ] Update Business_Goals.md with revenue
EOF
```

2. **Let AI Employee process:**
```bash
# If PM2 running: waits for next cycle
# Or process manually:
uv run python run_orchestrator.py
```

3. **Generate CEO briefing Monday:**
```bash
# Setup cron (Linux/WSL)
bash scripts/setup/setup_cron.sh

# Or Task Scheduler (Windows - Run as Admin)
powershell -ExecutionPolicy Bypass -File scripts/setup/setup_task_scheduler.ps1
```

4. **Share on LinkedIn:**
```bash
# Generate post about the completed project
uv run python run_linkedin_poster.py

# Review in vault/Pending_Approval/
# Approve by moving to vault/Approved/
# Orchestrator will post automatically (if API mode) or provide manual instructions
```

---

## 📧 Gmail Monitoring Setup (5 min)

### Get Gmail Credentials

1. **Go to:** https://console.cloud.google.com/
2. **Create project:** "AI-Employee"
3. **Enable Gmail API**
4. **Create OAuth 2.0 Credentials:**
   - Application type: Desktop app
   - Name: AI Employee Gmail Watcher
5. **Download credentials.json** → Save to project root
6. **Set environment variable in .env:**
```bash
GMAIL_CREDENTIALS_PATH=credentials.json
VAULT_PATH=/mnt/d/piaic/AI_Employee_Vault/vault
```

7. **First run:**
```bash
uv run python run_gmail_watcher.py
# Browser opens → Login → Allow access
# token.pickle created for future runs
```

### Test It

1. Send yourself an important email
2. Run watcher: `uv run python run_gmail_watcher.py`
3. Check: `ls vault/Needs_Action/ | grep gmail`

---

## 💬 WhatsApp Monitoring Setup (3 min)

```bash
# Set environment variable in .env
VAULT_PATH=/mnt/d/piaic/AI_Employee_Vault/vault
WHATSAPP_SESSION_PATH=whatsapp_session_data

# First run - QR code auth
uv run python run_whatsapp_watcher.py

# Scan QR code with phone
# Session saved to whatsapp_session_data/

# Send yourself: "URGENT: Test message"
# Watcher creates file in vault/Needs_Action/
```

---

## 🔄 PM2 Production Setup

```bash
# Start everything
pm2 start config/ecosystem.config.js

# Save for auto-restart
pm2 save
pm2 startup  # Follow instructions

# Monitor health
pm2 monit

# View specific logs
pm2 logs gmail-watcher
pm2 logs whatsapp-watcher
pm2 logs orchestrator
pm2 logs filesystem-watcher

# Stop all
pm2 stop config/ecosystem.config.js

# Restart all
pm2 restart config/ecosystem.config.js

# Delete all
pm2 delete config/ecosystem.config.js
```

---

## 📅 Weekly LinkedIn Scheduler

The LinkedIn scheduler generates posts weekly on Monday at 9 AM.

### Manual Run:
```bash
uv run python -m ai_employee.integrations.linkedin.scheduler
```

### Or using wrapper:
```bash
uv run python run_linkedin_poster.py
```

---

## 🎓 Learning Path

### Day 1: Core Features
- ✅ Run orchestrator: `uv run python run_orchestrator.py`
- ✅ Generate LinkedIn post: `uv run python run_linkedin_poster.py`
- ✅ Check vault structure: `ls -R vault/`
- ✅ View logs: `cat vault/Logs/*.log`

### Day 2: Watchers
- ✅ Setup Gmail monitoring
- ✅ Setup WhatsApp monitoring
- ✅ Verify files created in `vault/Needs_Action/`
- ✅ Test end-to-end workflow

### Day 3: Production
- ✅ Deploy with PM2: `pm2 start config/ecosystem.config.js`
- ✅ Setup cron: `bash scripts/setup/setup_cron.sh`
- ✅ Monitor for 24 hours
- ✅ Review logs in `vault/Logs/`

### Week 1: Optimization
- ✅ Customize `.env` configuration
- ✅ Update `vault/Business_Goals.md` with real targets
- ✅ Fine-tune check intervals in `.env`
- ✅ Add custom LinkedIn post templates

---

## 🛠️ Configuration

### Environment Variables

Copy and customize:
```bash
cp config/.env.example .env
nano .env
```

**Important variables:**
```bash
# Vault location
VAULT_PATH=/mnt/d/piaic/AI_Employee_Vault/vault

# Orchestrator settings
CHECK_INTERVAL=60
ENABLE_HITL=true
ENABLE_PLANS=true
ENABLE_SKILLS=true

# LinkedIn API mode
LINKEDIN_MODE=api
LINKEDIN_ACCESS_TOKEN=your_token_here
LINKEDIN_REQUIRE_APPROVAL=true

# Gmail settings
GMAIL_CREDENTIALS_PATH=credentials.json
GMAIL_TOKEN_PATH=token.pickle

# WhatsApp settings
WHATSAPP_SESSION_PATH=whatsapp_session_data
```

### Adjust Check Intervals

**In .env file:**
```bash
CHECK_INTERVAL=60  # Orchestrator check every 60 seconds
```

**For specific watchers:**
- Gmail: Checks every 5 minutes (300 sec)
- WhatsApp: Checks every 3 minutes (180 sec)
- Filesystem: Checks every 5 seconds

---

## 📊 Monitoring & Logs

### Dashboard
```bash
# Real-time status
cat vault/dashboard.md

# Refresh
watch -n 5 cat vault/dashboard.md
```

### Activity Logs
```bash
# Orchestrator logs
cat vault/Logs/orchestrator_$(date +%Y-%m-%d).log

# PM2 logs
pm2 logs orchestrator --lines 50
pm2 logs gmail-watcher --lines 50

# LinkedIn scheduler logs
cat vault/Logs/linkedin_scheduler_$(date +%Y-%m-%d).log
```

### Health Check
```bash
# PM2 processes
pm2 status

# Check vault folders
du -sh vault/Inbox/ vault/Needs_Action/ vault/Done/ vault/Logs/

# Recent activity
ls -lt vault/Done/ | head -10
ls -lt vault/Pending_Approval/ | head -10
```

---

## 🆘 Quick Troubleshooting

### "ModuleNotFoundError: No module named 'ai_employee'"
```bash
# Reinstall package
uv sync

# Always use uv run
uv run python run_orchestrator.py
```

### "VAULT_PATH not found"
```bash
# Check .env file
cat .env | grep VAULT_PATH

# Should point to vault directory
VAULT_PATH=/mnt/d/piaic/AI_Employee_Vault/vault
```

### "SMTP authentication failed"
```bash
# Use Gmail App Password (not regular password)
# Create at: https://myaccount.google.com/apppasswords
# Update .env: SMTP_PASSWORD=your_app_password
```

### "Gmail token invalid"
```bash
rm token.pickle
uv run python run_gmail_watcher.py  # Re-authenticate
```

### "WhatsApp session expired"
```bash
rm -rf whatsapp_session_data/
uv run python run_whatsapp_watcher.py  # Re-scan QR
```

### "PM2 process crashed"
```bash
pm2 logs [process-name]  # Check error
pm2 restart [process-name]
pm2 describe [process-name]  # Detailed info
```

### "Import errors"
```bash
# Test imports
uv run python -c "from ai_employee.core import Orchestrator; print('OK')"
uv run python -c "from ai_employee.watchers import GmailWatcher; print('OK')"
uv run python -c "from ai_employee.integrations.linkedin import LinkedInPoster; print('OK')"
```

---

## 🎉 Success Checklist

Your Silver Tier is complete when:

- ✅ Orchestrator runs: `uv run python run_orchestrator.py`
- ✅ LinkedIn poster works: `uv run python run_linkedin_poster.py`
- ✅ Gmail watcher detects emails
- ✅ WhatsApp watcher detects messages
- ✅ HITL workflow: vault/Pending → vault/Approved → vault/Done
- ✅ PM2 runs all 4 processes stably
- ✅ All imports work without errors
- ✅ Vault folders properly organized
- ✅ Dashboard updates automatically in `vault/dashboard.md`
- ✅ All logs recording in `vault/Logs/`

---

## 📁 New Directory Structure

```
AI_Employee_Vault/
├── run_orchestrator.py          # Easy entry points
├── run_gmail_watcher.py
├── run_whatsapp_watcher.py
├── run_filesystem_watcher.py
├── run_linkedin_poster.py
│
├── src/ai_employee/             # Professional package
│   ├── core/                    # Orchestrator, base classes
│   ├── watchers/                # Gmail, WhatsApp, Filesystem
│   ├── integrations/            # LinkedIn, MCP servers
│   ├── utils/                   # Utilities
│   └── models/                  # Data models
│
├── vault/                       # All data organized here
│   ├── Inbox/
│   ├── Needs_Action/
│   ├── Pending_Approval/
│   ├── Approved/
│   ├── Done/
│   ├── Plans/
│   ├── Logs/
│   ├── LinkedIn_Drafts/
│   ├── Business_Goals.md
│   ├── Company_Handbook.md
│   └── dashboard.md
│
├── docs/                        # Documentation
│   ├── guides/                  # This file!
│   └── architecture/
│
├── config/                      # Configuration
│   ├── .env.example
│   └── ecosystem.config.js
│
├── scripts/                     # Automation scripts
│   └── setup/
│
└── tests/                       # Test suite (future)
```

---

## 📚 Next Steps

1. **Read NEW_STRUCTURE.md** for complete restructuring details
2. **Customize vault/Business_Goals.md** with your metrics
3. **Add real accomplishments** to vault/Done/ folder
4. **Run for 1 week** and gather data
5. **Generate real LinkedIn content** from your wins
6. **Set up .env** with your credentials

---

## 💡 Pro Tips

1. **Always use `uv run`**: Ensures correct Python environment and imports
2. **Check vault/ first**: All data is now organized in `vault/` directory
3. **Monitor PM2 logs**: `pm2 logs` is your friend for debugging
4. **Dashboard First**: `cat vault/dashboard.md` before diving into logs
5. **Test in Stages**: Don't enable everything at once
6. **Backup Regularly**: Your vault is markdown - commit to git!
7. **Use .env**: All configuration in one place

---

## 🎯 Quick Commands Reference

```bash
# Run components
uv run python run_orchestrator.py
uv run python run_linkedin_poster.py
uv run python run_gmail_watcher.py

# Or using Python module
uv run python -m ai_employee

# PM2 management
pm2 start config/ecosystem.config.js
pm2 status
pm2 logs
pm2 restart all

# Check status
cat vault/dashboard.md
ls vault/Pending_Approval/
ls vault/Done/
tail -f vault/Logs/orchestrator_*.log

# Test imports
uv run python -c "from ai_employee.core import Orchestrator; print('✅ Working!')"
```

---

**Ready to go? Start with the 1-Minute Test above!** 🚀

For detailed testing: See **TESTING_GUIDE.md**
For full documentation: See **../README.md**
For architecture: See **../architecture/**
For help: Check logs in **vault/Logs/** directory
For structure details: See **NEW_STRUCTURE.md** in root

---

*Updated for Professional Structure - January 2026*
*All functionality preserved, now enterprise-grade!* ✨
