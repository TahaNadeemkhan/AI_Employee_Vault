# Quick Start Guide - Silver Tier

Get your AI Employee running in 10 minutes.

## ⚡ 1-Minute Test (Verify Installation)

```bash
cd /mnt/d/piaic/AI_Employee_Vault

# Test basic workflow
echo "# Test Task\nVerify AI Employee works" > Inbox/quick-test.md
claude --skill process-tasks

# Check result
ls Done/ | grep quick-test
cat dashboard.md
```

**Expected:** File moved from Inbox → Needs_Action → Done, dashboard updated.

---

## 🚀 5-Minute Silver Tier Demo

### 1. Test CEO Briefing

```bash
# Generate your first briefing
claude --skill ceo-briefing

# View output
cat Briefings/CEO-Briefing-*.md | head -50
```

### 2. Test LinkedIn Poster

```bash
# Create sample accomplishment
cat > Done/demo-win.md << 'EOF'
# Completed AI Employee Setup
Successfully built Silver Tier AI Employee with Claude Code.
Features: Gmail monitoring, WhatsApp alerts, CEO briefings, LinkedIn automation.
Impact: Saved 10+ hours/week on routine tasks.
Date: 2026-01-12
EOF

# Generate LinkedIn post
claude --skill linkedin-poster

# Review variations
cat Pending_Approval/LinkedIn-Post-*.md | head -100
```

### 3. Test Email MCP Server

```bash
# Test email sending
cat > Inbox/test-email.md << 'EOF'
# Email Test

Send a test email to tahak6884@gmail.com with subject "AI Employee Works!" and body "Silver Tier is operational."
EOF

# Process (will send via MCP)
claude --skill process-tasks

# Check audit log
tail Logs/email_audit.jsonl
```

### 4. Start Watchers (Background)

```bash
# Start all processes
pm2 start ecosystem.config.js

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
cat > Inbox/client-followup.md << 'EOF'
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
claude --skill process-tasks
```

3. **Generate CEO briefing Monday:**
```bash
# Setup cron (Linux/WSL)
bash setup_cron.sh

# Or Task Scheduler (Windows - Run as Admin)
powershell -ExecutionPolicy Bypass -File setup_task_scheduler.ps1
```

4. **Share on LinkedIn:**
```bash
# Generate post about the completed project
claude --skill linkedin-poster

# Review in Pending_Approval/
# Approve by moving to /Approved/
# Post manually to LinkedIn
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
5. **Download credentials.json** → Save to vault root
6. **First run:**
```bash
python gmail_watcher.py
# Browser opens → Login → Allow access
# token.pickle created for future runs
```

### Test It

1. Send yourself an important email
2. Run watcher: `python gmail_watcher.py`
3. Check: `ls Needs_Action/ | grep gmail`

---

## 💬 WhatsApp Monitoring Setup (3 min)

```bash
# First run - QR code auth
python whatsapp_watcher.py

# Scan QR code with phone
# Session saved to whatsapp_session_data/

# Send yourself: "URGENT: Test message"
# Watcher creates file in Needs_Action/
```

---

## 🔄 PM2 Production Setup

```bash
# Start everything
pm2 start ecosystem.config.js

# Save for auto-restart
pm2 save
pm2 startup  # Follow instructions

# Monitor health
pm2 monit

# View specific logs
pm2 logs gmail-watcher
pm2 logs whatsapp-watcher
pm2 logs orchestrator

# Stop all
pm2 stop ecosystem.config.js

# Restart all
pm2 restart ecosystem.config.js
```

---

## 📅 Weekly CEO Briefing

### Linux/WSL:
```bash
bash setup_cron.sh
```

### Windows:
```powershell
# Run PowerShell as Administrator
powershell -ExecutionPolicy Bypass -File setup_task_scheduler.ps1
```

### Test Manually:
```bash
claude --skill ceo-briefing
cat Briefings/CEO-Briefing-*.md
```

---

## 🎓 Learning Path

### Day 1: Core Features
- ✅ Run process-tasks skill
- ✅ Generate CEO briefing
- ✅ Create LinkedIn post
- ✅ Test email MCP

### Day 2: Watchers
- ✅ Setup Gmail monitoring
- ✅ Setup WhatsApp monitoring
- ✅ Verify files created in Needs_Action/
- ✅ Test end-to-end workflow

### Day 3: Production
- ✅ Deploy with PM2
- ✅ Setup cron/Task Scheduler
- ✅ Monitor for 24 hours
- ✅ Review logs and dashboard

### Week 1: Optimization
- ✅ Customize Gmail query (line 65 in gmail_watcher.py)
- ✅ Add WhatsApp keywords (line 17 in whatsapp_watcher.py)
- ✅ Update Business_Goals.md with real targets
- ✅ Fine-tune check intervals

---

## 🛠️ Customization

### Adjust Check Intervals

**orchestrator.py** (default: 60 sec)
```bash
# In .env
CHECK_INTERVAL=60  # seconds
```

**gmail_watcher.py** (default: 300 sec / 5 min)
```python
# Line 8
super().__init__(vault_path, check_interval=300)
```

**whatsapp_watcher.py** (default: 180 sec / 3 min)
```python
# Line 8
super().__init__(vault_path, check_interval=180)
```

### Customize Gmail Query

```python
# gmail_watcher.py line 65
query = 'is:unread (is:important OR label:urgent OR label:client)'

# Examples:
# query = 'is:unread from:client@example.com'
# query = 'is:unread subject:"invoice"'
# query = 'is:unread (from:boss@company.com OR from:client@corp.com)'
```

### Add WhatsApp Keywords

```python
# whatsapp_watcher.py line 17
URGENT_KEYWORDS = [
    'urgent', 'asap', 'emergency',
    'invoice', 'payment', 'deadline',
    # Add your keywords:
    'meeting', 'call me', 'important'
]
```

---

## 📊 Monitoring & Logs

### Dashboard
```bash
# Real-time status
cat dashboard.md

# Refresh
watch -n 5 cat dashboard.md
```

### Activity Logs
```bash
# Today's log
cat Logs/$(date +%Y-%m-%d).md

# Email audit
cat Logs/email_audit.jsonl | jq '.'

# PM2 logs
pm2 logs orchestrator --lines 50
```

### Health Check
```bash
# PM2 processes
pm2 status

# Disk space
df -h

# Memory
free -h

# Folder sizes
du -sh Inbox/ Needs_Action/ Done/ Logs/
```

---

## 🆘 Quick Troubleshooting

### "Claude command not found"
```bash
which claude
# Add to PATH or use full path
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
python gmail_watcher.py  # Re-authenticate
```

### "WhatsApp session expired"
```bash
rm -rf whatsapp_session_data/
python whatsapp_watcher.py  # Re-scan QR
```

### "PM2 process crashed"
```bash
pm2 logs [process-name]  # Check error
pm2 restart [process-name]
```

---

## 🎉 Success Checklist

Your Silver Tier is complete when:

- ✅ CEO briefing generates successfully
- ✅ LinkedIn poster creates 3 variations
- ✅ Email MCP sends test email
- ✅ Gmail watcher detects important emails
- ✅ WhatsApp watcher detects urgent messages
- ✅ HITL workflow: Pending → Approved → Done
- ✅ PM2 runs all 4 processes stably
- ✅ Cron/Task Scheduler set for Monday briefings
- ✅ Dashboard updates automatically
- ✅ All logs recording properly

---

## 📚 Next Steps

1. **Read TESTING_GUIDE.md** for detailed testing
2. **Customize Business_Goals.md** with your metrics
3. **Add real accomplishments** to Done/ folder
4. **Run for 1 week** and gather data
5. **Review first CEO briefing** on Monday
6. **Generate real LinkedIn content** from your wins

---

## 💡 Pro Tips

1. **Start Small:** Use PM2 for one watcher first, add others gradually
2. **Monitor Logs:** `pm2 logs` is your friend for debugging
3. **Dashboard First:** Check `cat dashboard.md` before diving into logs
4. **Test in Stages:** Don't enable everything at once
5. **Backup Regularly:** Your vault is markdown - commit to git!

---

**Ready to go? Start with the 1-Minute Test above!** 🚀

For detailed testing: See **TESTING_GUIDE.md**
For full documentation: See **README.md**
For help: Check logs in **Logs/** directory
