---
name: whatsapp-watcher
description: "Monitor WhatsApp Web messages with crash-resilient debouncing, automatic burst handling (10s silence window), Write-Ahead Log persistence, and session management. Detects urgent keywords (urgent, invoice, payment, help) and creates combined task files in /Needs_Action."
user-invocable: true
version: "1.0.0"
tags:
  - whatsapp
  - messaging
  - monitoring
  - automation
---

# WhatsApp Watcher

Monitors WhatsApp Web for urgent messages using a crash-resilient Python monitor with intelligent message debouncing.

## Key Features
- **Message Debouncing**: 5 rapid messages → 1 combined file (10-second silence window)
- **Crash Safety**: Write-Ahead Log (WAL) prevents message loss
- **Session Persistence**: No repeated QR scans across restarts
- **Keyword Filtering**: Only processes urgent messages

## Quick Start

### First Run (QR Login Required)
```bash
# 1. Check session status
ai-employee session whatsapp --status

# 2. Start monitor (will prompt for QR code)
python3 scripts/whatsapp_monitor.py

# 3. Scan QR code in browser when prompted
# Session saved to: sessions/whatsapp/
```

### Subsequent Runs
```bash
# Monitor runs with persisted session (no QR needed)
python3 scripts/whatsapp_monitor.py
```

## Instructions

### Step 1: Launch the Monitor
Run the Python script that handles everything:
```bash
cd /mnt/d/piaic/AI_Employee_Vault
python3 scripts/whatsapp_monitor.py --vault-path . --silence-window 10
```

The monitor will:
- Connect to WhatsApp Web via Playwright MCP
- Poll for unread messages every 30 seconds
- Save messages to WAL (crash protection)
- Apply 10-second debouncing per sender
- Filter by keywords from `vault/Company_Handbook.md`

### Step 2: Monitor Creates Task Files
After 10 seconds of silence from a sender, a combined file is created:

```
Needs_Action/WHATSAPP_+1234567890_20260120_100014.md
```

**Example Output**:
```yaml
---
type: whatsapp
from: "+1234567890"
message_count: 5
first_message: "2026-01-20T10:00:00Z"
last_message: "2026-01-20T10:00:04Z"
status: pending
---

# WhatsApp Messages from +1234567890

[2026-01-20T10:00:00Z] Hi
[2026-01-20T10:00:01Z] Urgent issue with invoice
[2026-01-20T10:00:02Z] [image] Check this
[2026-01-20T10:00:03Z] Need payment confirmation ASAP
[2026-01-20T10:00:04Z] Thanks
```

### Step 3: Process Task Files
Use existing AI Employee workflows to process the `/Needs_Action` files.

## Session Management

### Check Session Status
```bash
ai-employee session whatsapp --status
```

### Reset Session (Force QR Re-scan)
```bash
ai-employee session whatsapp --reset
```

### Session Files Location
```
sessions/whatsapp/
├── state.json          # WhatsApp Web auth state
├── cookies.json        # Session cookies
└── wal/               # Write-Ahead Log (crash recovery)
    └── *.json         # Buffered messages (auto-deleted after flush)
```

## Crash Recovery

**If the monitor crashes**:
1. Restart the script
2. `recover_from_wal()` runs automatically
3. Orphaned WAL files are loaded
4. Messages either flushed immediately (if old) or buffer/timer resumed

**Result**: Zero message loss even if script dies mid-burst.

## Configuration

### Adjust Keywords
Edit `vault/Company_Handbook.md`:
```markdown
## WhatsApp Alert Keywords
- urgent
- invoice
- payment
- ASAP
- emergency
- help
```

### Adjust Silence Window
In `scripts/whatsapp_monitor.py`:
```python
debouncer = WhatsAppDebouncer(
    vault_path=vault_path,
    silence_window=10  # Change to 5, 15, 30, etc.
)
```

## Troubleshooting

### "Session expired" Error
Re-scan QR code:
```bash
ai-employee session whatsapp --reset
python3 scripts/whatsapp_monitor.py
```

### Messages Not Detected
Check:
1. Message contains keyword? (from Company_Handbook.md)
2. Message marked as unread?
3. Session still valid? (`ai-employee session whatsapp --status`)

### Multiple Files for One Burst
- **Cause**: Messages from different senders (correct behavior)
- **Check**: WAL directory should be empty after flush
  ```bash
  ls sessions/whatsapp/wal/
  ```

## Architecture & Details

For implementation details, see [REFERENCE.md](REFERENCE.md):
- Message debouncing algorithm
- WAL file format
- Crash recovery logic
- Performance characteristics
- Security considerations

## Utility Scripts

### Main Monitor
```bash
python3 scripts/whatsapp_monitor.py --vault-path . --silence-window 10
```

### Session Validation
```bash
ai-employee session whatsapp --status
```

### Clean Old WAL Files
```bash
find sessions/whatsapp/wal/ -name "*.json" -mtime +7 -delete
```

## Testing

```bash
# Unit tests (debouncing + WAL)
pytest tests/unit/scripts/test_whatsapp_monitor.py -v

# Integration tests (full cycle)
pytest tests/integration/test_whatsapp_skill.py -v
```

## Dependencies

- **Python 3.11+**: Async/await support
- **Playwright MCP**: WhatsApp Web automation (installed via npm)
- **ai_employee.utils**: file_utils, time_utils, validation_utils

## Performance

- **Memory**: ~50MB (Python + asyncio)
- **CPU**: <1% idle, ~5% during polling
- **Disk**: ~1KB per message (WAL files, auto-cleaned)

---

**Generated with Skill Writer** | Version 1.0.0
