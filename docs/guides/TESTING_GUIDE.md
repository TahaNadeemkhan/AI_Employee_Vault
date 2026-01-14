# Silver Tier Testing Guide

Complete testing guide for all Silver Tier features of the AI Employee system.

## 🧪 Pre-Testing Setup

### 1. Install Dependencies

```bash
cd /mnt/d/piaic/AI_Employee_Vault

# Install Python packages
uv sync

# Install Playwright for WhatsApp
playwright install chromium

# Verify installations
python --version  # Should be 3.13+
claude --version  # Verify Claude Code installed
pm2 --version     # Verify PM2 installed
```

### 2. Configure Environment

```bash
# Edit .env file
nano .env

# Verify these are set:
# - VAULT_PATH
# - SMTP_USER and SMTP_PASSWORD (for email MCP)
# - GMAIL_CREDENTIALS_PATH (for Gmail watcher)
# - WHATSAPP_SESSION_PATH (for WhatsApp watcher)
```

### 3. Ensure Folder Structure

```bash
# Create all required folders
mkdir -p Inbox Needs_Action Done Pending_Approval Approved Rejected Logs Briefings
```

---

## 📧 Test 1: Email MCP Server

**Purpose:** Verify email sending capability via MCP

### Setup

```bash
# Configure SMTP in .env (already done)
# SMTP_USER=tahak6884@gmail.com
# SMTP_PASSWORD=bfzr xrhe nosf xzbq

# Test MCP server standalone
python mcp_servers/email_server.py
```

### Test Steps

1. **Test Basic Email:**
```bash
# Create test file in Inbox
cat > Inbox/test-email.md << 'EOF'
# Test Email Request

Please send a test email to tahak6884@gmail.com with subject "AI Employee Test" and body "This is a test from AI Employee MCP server."
EOF

# Process manually
claude --skill process-tasks
```

2. **Verify Email Sent:**
```bash
# Check audit log
cat Logs/email_audit.jsonl | jq '.'

# Should see entry with:
# - success: true
# - to: tahak6884@gmail.com
# - subject: "AI Employee Test"
```

3. **Check Your Email:**
- Open Gmail
- Look for email from tahak6884@gmail.com
- Subject: "AI Employee Test"

### Expected Result
✅ Email received in inbox
✅ Audit log shows successful send
✅ No errors in Logs/

---

## 📊 Test 2: CEO Briefing Skill

**Purpose:** Verify weekly executive briefing generation

### Setup

```bash
# Add some test tasks to Done/ folder
cat > Done/test-task-1.md << 'EOF'
# Client Project Completed
Successfully delivered website redesign for Client ABC.
Revenue: $2,500
Date: 2026-01-10
EOF

cat > Done/test-task-2.md << 'EOF'
# Automation Script Created
Built invoice automation that saves 3 hours/week.
Date: 2026-01-11
EOF
```

### Test Steps

1. **Generate Briefing:**
```bash
claude --skill ceo-briefing
```

2. **Verify Output:**
```bash
# Check briefing was created
ls -l Briefings/

# Read briefing
cat Briefings/CEO-Briefing-*.md
```

3. **Check Content Includes:**
- ✅ Executive Summary
- ✅ Financial Status (revenue vs $5,000 target from Business_Goals.md)
- ✅ Accomplishments (lists the 2 test tasks)
- ✅ Key Metrics Performance
- ✅ 3-5 Proactive Recommendations
- ✅ Week Ahead section

### Expected Result
✅ Briefing file created in `Briefings/`
✅ All 11 sections present
✅ Data pulled from Business_Goals.md
✅ Tasks analyzed from Done/ folder
✅ Dashboard updated with briefing entry

---

## 📱 Test 3: LinkedIn Poster Skill

**Purpose:** Verify LinkedIn content generation with HITL workflow

### Setup

```bash
# Ensure we have accomplishments in Done/
# (Use tasks from Test 2 or add more)
```

### Test Steps

1. **Generate LinkedIn Post:**
```bash
claude --skill linkedin-poster
```

2. **Verify HITL File Created:**
```bash
# Check Pending_Approval folder
ls -l Pending_Approval/

# Should see: LinkedIn-Post-YYYY-MM-DD-HHMM.md
```

3. **Review Post Variations:**
```bash
cat Pending_Approval/LinkedIn-Post-*.md
```

4. **Check File Contains:**
- ✅ 3 variations (Professional, Casual, Technical)
- ✅ Each 1,300-2,000 characters
- ✅ Posting guidance (timing, hashtags)
- ✅ Based on accomplishment from Done/

5. **Test Approval Workflow:**
```bash
# Move to Approved (simulating human approval)
mv Pending_Approval/LinkedIn-Post-*.md Approved/

# Wait for orchestrator cycle or trigger manually
# Orchestrator should detect and process
```

6. **Verify Processing:**
```bash
# Check Done folder
ls -l Done/ | grep POSTED

# Should see: POSTED-TIMESTAMP-LinkedIn-Post-*.md
```

### Expected Result
✅ 3 post variations generated
✅ File created in Pending_Approval/
✅ After approval, moved to Done/
✅ Dashboard shows LinkedIn post drafted
✅ Log entry created

---

## 📧 Test 4: Gmail Watcher

**Purpose:** Verify Gmail monitoring for important emails

### Setup

1. **Configure Gmail API:**
```bash
# 1. Go to https://console.cloud.google.com/
# 2. Create project "AI Employee"
# 3. Enable Gmail API
# 4. Create OAuth 2.0 credentials
# 5. Download credentials.json to vault root

# Verify credentials file exists
ls -l credentials.json
```

2. **First Run (Authentication):**
```bash
# Run watcher - will open browser for auth
python gmail_watcher.py

# Scan QR code or login
# token.pickle will be created for future runs
```

### Test Steps

1. **Send Test Email to Yourself:**
- Open Gmail
- Send email to tahak6884@gmail.com
- Subject: "URGENT: Test from AI Employee"
- Body: "This is a test email to verify Gmail watcher"
- Mark as Important (star it)

2. **Run Watcher:**
```bash
# Run for one cycle
python gmail_watcher.py
# Press Ctrl+C after ~30 seconds
```

3. **Check Needs_Action:**
```bash
ls -l Needs_Action/ | grep gmail

# Should see: gmail-TIMESTAMP-URGENT-Test-from-AI-Employee.md
```

4. **Verify File Content:**
```bash
cat Needs_Action/gmail-*.md

# Should contain:
# - Email subject
# - From address
# - Date
# - Email body
# - Suggested actions checklist
```

### Expected Result
✅ Gmail watcher authenticates successfully
✅ Detects important email
✅ Creates action file in Needs_Action/
✅ File contains email content and metadata
✅ Logs show "Found X new important emails"

### Troubleshooting
- **Error: credentials.json not found** → Download from Google Cloud Console
- **Error: Authentication failed** → Delete token.pickle and re-authenticate
- **No emails detected** → Check email is marked Important or has urgent label

---

## 💬 Test 5: WhatsApp Watcher

**Purpose:** Verify WhatsApp monitoring for urgent keywords

### Setup

```bash
# First run will require QR code scan
python whatsapp_watcher.py

# WhatsApp Web will open in browser
# Scan QR code with your phone
# Session saved to whatsapp_session_data/
```

### Test Steps

1. **Send Test Message:**
- Open WhatsApp on phone
- Send yourself a message: "URGENT: Need invoice ASAP"
- Or have someone send you a message with keyword

2. **Run Watcher:**
```bash
# Run for one cycle
python whatsapp_watcher.py
# Wait ~1 minute, then Ctrl+C
```

3. **Check Needs_Action:**
```bash
ls -l Needs_Action/ | grep whatsapp

# Should see: whatsapp-TIMESTAMP-ContactName.md
```

4. **Verify File Content:**
```bash
cat Needs_Action/whatsapp-*.md

# Should contain:
# - Chat name
# - Message time
# - Message content
# - Detected keywords (urgent, asap, invoice)
# - Priority: URGENT marker
# - Suggested actions
```

### Expected Result
✅ WhatsApp watcher opens browser
✅ QR code scanned successfully
✅ Detects message with urgent keywords
✅ Creates action file in Needs_Action/
✅ Keywords highlighted in file
✅ Priority marked as URGENT

### Troubleshooting
- **Browser doesn't open** → Install Chromium: `playwright install chromium`
- **QR code expired** → Delete whatsapp_session_data/ and re-scan
- **No messages detected** → Ensure message contains urgent keywords
- **Session lost** → Re-scan QR code (session should persist)

---

## 🔄 Test 6: HITL Approval Workflow

**Purpose:** Verify Human-in-the-Loop approval integration in orchestrator

### Test Steps

1. **Create Approval Request:**
```bash
# Manually create a test approval request
cat > Pending_Approval/test-approval-$(date +%Y%m%d-%H%M%S).md << 'EOF'
# Test Approval Request

**Type:** Test Action
**Requested:** $(date)

## Action Details

This is a test to verify HITL workflow.

## Approval Instructions

1. Review this action
2. Move to /Approved/ to approve
3. Move to /Rejected/ to reject

EOF
```

2. **Check Orchestrator Detects It:**
```bash
# Run orchestrator once
python orchestrator.py
# Press Ctrl+C after one cycle

# Should see: "X item(s) awaiting approval in Pending_Approval/"
```

3. **Approve the Action:**
```bash
# Move to Approved
mv Pending_Approval/test-approval-*.md Approved/
```

4. **Run Orchestrator Again:**
```bash
python orchestrator.py
# Press Ctrl+C after one cycle

# Should see:
# - "Found 1 approved action(s) to process"
# - "Action approved: test-approval-*.md"
# - "Moved to Done: APPROVED-TIMESTAMP-test-approval-*.md"
```

5. **Verify File Moved to Done:**
```bash
ls -l Done/ | grep APPROVED

# Should see: APPROVED-TIMESTAMP-test-approval-*.md
```

### Expected Result
✅ Orchestrator detects pending approvals
✅ Logs "X item(s) awaiting approval"
✅ Processes approved actions
✅ Moves approved files to Done/ with prefix
✅ HITL workflow complete

---

## 🔄 Test 7: PM2 Deployment

**Purpose:** Verify all processes run correctly under PM2

### Test Steps

1. **Start All Processes:**
```bash
pm2 start ecosystem.config.js

# Should start 4 processes:
# - orchestrator
# - filesystem-watcher
# - gmail-watcher
# - whatsapp-watcher
```

2. **Monitor Status:**
```bash
pm2 status

# All should show: online, 0 restarts
```

3. **View Logs:**
```bash
# Real-time monitoring
pm2 monit

# Or view specific logs
pm2 logs orchestrator
pm2 logs gmail-watcher
pm2 logs whatsapp-watcher
```

4. **Test File Processing (End-to-End):**
```bash
# Add test file to Inbox
echo "# Test Task\nThis is processed by orchestrator" > Inbox/pm2-test.md

# Wait 1-2 minutes
# Check Needs_Action, then Done
ls Needs_Action/
ls Done/

# Should be processed automatically
```

5. **Check Process Health:**
```bash
# Memory usage
pm2 status

# Should be under limits:
# - orchestrator: < 200M
# - filesystem-watcher: < 150M
# - gmail-watcher: < 200M
# - whatsapp-watcher: < 300M
```

6. **Stop All:**
```bash
pm2 stop ecosystem.config.js

# Or stop individual
pm2 stop orchestrator
```

### Expected Result
✅ All 4 processes start successfully
✅ No errors in logs
✅ Files processed automatically
✅ Memory usage within limits
✅ Graceful shutdown works

---

## 📅 Test 8: Cron Scheduling (CEO Briefing)

**Purpose:** Verify scheduled CEO briefing

### Option A: Linux/WSL (cron)

```bash
# Run setup script
bash setup_cron.sh

# Verify cron job created
crontab -l | grep ceo-briefing

# Should see:
# 0 8 * * 1 cd /mnt/d/piaic/AI_Employee_Vault && claude --skill ceo-briefing

# Test manually (don't wait for Monday)
cd /mnt/d/piaic/AI_Employee_Vault && claude --skill ceo-briefing

# Check cron log
cat Logs/cron-ceo-briefing.log
```

### Option B: Windows (Task Scheduler)

```powershell
# Run as Administrator
powershell -ExecutionPolicy Bypass -File setup_task_scheduler.ps1

# Verify task created
# Open Task Scheduler (taskschd.msc)
# Find: AI-Employee-CEO-Briefing

# Test manually
# Right-click task > Run

# Check output
dir Briefings\
```

### Expected Result
✅ Cron job/task created successfully
✅ Schedule set for Monday 8 AM
✅ Manual test generates briefing
✅ Logs show no errors

---

## 🎯 Test 9: End-to-End Workflow

**Purpose:** Complete workflow from email → processing → HITL → completion

### Scenario: Client Email Request

1. **Send Email to Yourself:**
   - Subject: "IMPORTANT: Invoice Request"
   - Body: "Please send invoice for December services - $2,500"
   - Mark as Important

2. **Start All Services:**
```bash
pm2 start ecosystem.config.js
```

3. **Wait for Detection:**
   - Gmail watcher should detect email (~5 min)
   - Creates file in Needs_Action/
   - Orchestrator processes with Claude Code
   - Claude generates response
   - Response moves to Done/

4. **Verify Steps:**
```bash
# Check each stage
ls Needs_Action/gmail-*
ls Done/gmail-*

# Check dashboard updated
cat dashboard.md

# Check logs
cat Logs/$(date +%Y-%m-%d).md
```

5. **Test HITL with LinkedIn:**
```bash
# Generate LinkedIn post about this accomplishment
claude --skill linkedin-poster

# Approve it
mv Pending_Approval/LinkedIn-Post-*.md Approved/

# Wait for orchestrator cycle
# Check moved to Done
ls Done/ | grep POSTED
```

### Expected Result
✅ Email detected by Gmail watcher
✅ Action file created in Needs_Action/
✅ Orchestrator triggers Claude Code
✅ Task processed and moved to Done/
✅ Dashboard updated
✅ LinkedIn post generated
✅ HITL approval workflow works
✅ All steps logged

---

## 📊 Success Criteria

### Silver Tier Complete When:

- ✅ **Email MCP Server:** Sends emails successfully
- ✅ **CEO Briefing:** Generates comprehensive briefings
- ✅ **LinkedIn Poster:** Creates 3 variations with HITL
- ✅ **Gmail Watcher:** Monitors and detects important emails
- ✅ **WhatsApp Watcher:** Monitors urgent keywords
- ✅ **HITL Workflow:** Approval process integrated in orchestrator
- ✅ **PM2 Deployment:** All 4 processes run stably
- ✅ **Cron Scheduling:** CEO briefing scheduled for Mondays
- ✅ **End-to-End:** Complete workflow from input to output

### Quality Checks:

- No errors in logs
- Memory usage within limits
- All files moved correctly between folders
- Dashboard updates accurately
- Audit logs complete
- Documentation matches implementation

---

## 🐛 Common Issues & Solutions

### Issue: Claude Code not found
**Solution:**
```bash
which claude
# If not found, install or add to PATH
export PATH=$PATH:/path/to/claude
```

### Issue: Gmail authentication fails
**Solution:**
```bash
# Delete token and re-authenticate
rm token.pickle
python gmail_watcher.py
```

### Issue: WhatsApp session expired
**Solution:**
```bash
# Delete session and re-scan QR
rm -rf whatsapp_session_data/
python whatsapp_watcher.py
```

### Issue: PM2 processes crashing
**Solution:**
```bash
# Check logs
pm2 logs [process-name]

# Restart
pm2 restart ecosystem.config.js

# Check Python environment
which python3
python3 --version
```

### Issue: Email MCP server not sending
**Solution:**
```bash
# Verify SMTP credentials in .env
cat .env | grep SMTP

# Test standalone
python mcp_servers/email_server.py

# Check Gmail App Password (not regular password)
# Generate at: https://myaccount.google.com/apppasswords
```

---

## 📝 Test Results Template

Copy and fill this out after testing:

```
# Silver Tier Test Results
Date: 2026-01-12

## Test 1: Email MCP Server
- Status: [ ] Pass / [ ] Fail
- Notes:

## Test 2: CEO Briefing
- Status: [ ] Pass / [ ] Fail
- Notes:

## Test 3: LinkedIn Poster
- Status: [ ] Pass / [ ] Fail
- Notes:

## Test 4: Gmail Watcher
- Status: [ ] Pass / [ ] Fail
- Notes:

## Test 5: WhatsApp Watcher
- Status: [ ] Pass / [ ] Fail
- Notes:

## Test 6: HITL Workflow
- Status: [ ] Pass / [ ] Fail
- Notes:

## Test 7: PM2 Deployment
- Status: [ ] Pass / [ ] Fail
- Notes:

## Test 8: Cron Scheduling
- Status: [ ] Pass / [ ] Fail
- Notes:

## Test 9: End-to-End
- Status: [ ] Pass / [ ] Fail
- Notes:

## Overall Status
- Silver Tier: [ ] Complete / [ ] In Progress
- Issues Found:
- Next Steps:
```

---

Good luck with testing! 🚀
