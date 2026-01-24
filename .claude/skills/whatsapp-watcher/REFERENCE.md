# WhatsApp Watcher - Technical Reference

Detailed architecture, algorithms, and implementation guide for the whatsapp-watcher skill.

## Table of Contents
1. [Architecture Overview](#architecture-overview)
2. [Message Debouncing Algorithm](#message-debouncing-algorithm)
3. [Write-Ahead Log (WAL)](#write-ahead-log-wal)
4. [Crash Recovery](#crash-recovery)
5. [Session Persistence](#session-persistence)
6. [WhatsApp Web Selectors](#whatsapp-web-selectors)
7. [Performance & Scaling](#performance--scaling)
8. [Security Considerations](#security-considerations)

---

## Architecture Overview

### Component Diagram

```
┌─────────────────────────────────────────┐
│ WhatsApp Web (Browser)                  │
│ https://web.whatsapp.com                │
└──────────────┬──────────────────────────┘
               │ Playwright automation
               ▼
┌─────────────────────────────────────────┐
│ Playwright MCP Server                   │
│ - Session: sessions/whatsapp/           │
│ - --user-data-dir flag                  │
└──────────────┬──────────────────────────┘
               │ JSON-RPC calls
               ▼
┌─────────────────────────────────────────┐
│ whatsapp_monitor.py                     │
│                                         │
│ ┌─────────────────────────────────┐   │
│ │ WhatsAppDebouncer               │   │
│ │ - buffers: Dict[str, Buffer]    │   │
│ │ - silence_window: 10s           │   │
│ └─────────────────────────────────┘   │
│                                         │
│ ┌─────────────────────────────────┐   │
│ │ MessageBuffer (per sender)      │   │
│ │ - messages: List[Message]       │   │
│ │ - timer_task: asyncio.Task      │   │
│ │ - last_update: datetime         │   │
│ └─────────────────────────────────┘   │
└──────────────┬──────────────────────────┘
               │ After 10s silence
               ▼
┌─────────────────────────────────────────┐
│ WAL: sessions/whatsapp/wal/*.json       │
│ - Persisted BEFORE RAM buffer           │
│ - Deleted AFTER successful task write   │
└─────────────────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│ /Needs_Action/WHATSAPP_*.md             │
│ - Combined messages                     │
│ - YAML frontmatter                      │
└─────────────────────────────────────────┘
```

### Data Flow

```
Message Arrives
     │
     ▼
[1] Save to WAL                    ← CRASH SAFE
     │
     ▼
[2] Add to RAM Buffer
     │
     ▼
[3] Cancel existing timer
     │
     ▼
[4] Start new 10s timer
     │
     │ (wait 10 seconds)
     │
     ▼
[5] Flush buffer to /Needs_Action
     │
     ▼
[6] Delete WAL files              ← Only after success
     │
     ▼
[7] Remove buffer from RAM
```

---

## Message Debouncing Algorithm

### Problem Statement
**Naive approach**: 5 messages in 5 seconds → 5 separate files (clutter)

**Solution**: Buffer messages with silence window

### Algorithm

```python
class WhatsAppDebouncer:
    def __init__(self, silence_window=10):
        self.silence_window = 10  # seconds
        self.buffers = {}         # sender -> MessageBuffer

    async def on_message(self, sender, text, timestamp):
        # 1. Save to WAL (crash safety)
        wal_file = self._save_to_wal(Message(sender, text, timestamp))

        # 2. Get or create buffer
        if sender not in self.buffers:
            self.buffers[sender] = MessageBuffer(sender)

        buffer = self.buffers[sender]
        buffer.add_message(message)

        # 3. Cancel existing timer (reset countdown)
        if buffer.timer_task and not buffer.timer_task.done():
            buffer.timer_task.cancel()

        # 4. Start fresh 10-second timer
        buffer.timer_task = asyncio.create_task(
            self._wait_and_flush(sender)
        )

    async def _wait_and_flush(self, sender):
        await asyncio.sleep(self.silence_window)

        buffer = self.buffers[sender]

        # Silence achieved - create combined file
        self._create_task_file(sender, buffer)
        self._delete_wal_files(sender)

        del self.buffers[sender]
```

### Example Timeline

```
Time   Event                      Buffer State         Timer State
────────────────────────────────────────────────────────────────────
00:00  Message 1 arrives         [msg1]               Timer: 10s
00:01  Message 2 arrives         [msg1, msg2]         Timer: RESET → 10s
00:02  Message 3 arrives         [msg1, msg2, msg3]   Timer: RESET → 10s
00:03  Message 4 arrives         [msg1, msg2, msg3,   Timer: RESET → 10s
                                   msg4]
00:04  Message 5 arrives         [msg1, ..., msg5]    Timer: RESET → 10s
00:14  Timer expires             []                   Flush! → Create 1 file
                                                       Delete WAL files
```

**Result**: 5 messages → 1 combined task file with message_count=5

### Edge Cases

| Scenario | Behavior |
|----------|----------|
| 2 senders send simultaneously | 2 independent buffers, 2 files |
| Message → 15s gap → Message | 2 separate files (burst timeout) |
| Sender A sends, then Sender A again | Same buffer, timer resets |
| Script crashes at 00:03 | WAL files persist, recovery on restart |

---

## Write-Ahead Log (WAL)

### Purpose
**Guarantee**: No message loss even if script crashes mid-burst.

### WAL File Format

**Location**: `sessions/whatsapp/wal/{sender_hash}_{timestamp_ms}.json`

**Example**: `a1b2c3d4_20260120_100000_123456.json`

```json
{
  "sender": "+1234567890",
  "text": "Urgent: Invoice #12345 payment needed",
  "timestamp": "2026-01-20T10:00:00Z",
  "contains_media": false,
  "media_type": null
}
```

### Naming Convention

```python
sender_hash = hashlib.md5(sender.encode()).hexdigest()[:8]
timestamp_ms = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
filename = f"{sender_hash}_{timestamp_ms}.json"
```

**Why hash sender?**
- Filesystem-safe (no special chars)
- Groups files by sender (easy glob: `a1b2c3d4_*.json`)
- Privacy (phone numbers not in filename)

### Lifecycle

```
Message arrives
     │
     ▼
[1] Create WAL file              ← Disk write (durable)
     │
     ▼
[2] Add to RAM buffer            ← Fast (in-memory)
     │
     ▼
[... wait 10s ...]
     │
     ▼
[3] Create /Needs_Action file    ← Final output
     │
     ▼
[4] Delete WAL files             ← Cleanup (ONLY after success)
```

**Critical**: WAL deletion happens ONLY after successful task file write. If write fails, WAL files remain for recovery.

---

## Crash Recovery

### Recovery Algorithm

```python
async def recover_from_wal(self):
    """Load orphaned WAL files on startup."""

    # 1. Find all WAL files
    wal_files = sorted(self.wal_dir.glob("*.json"))

    if not wal_files:
        return  # Clean start

    # 2. Group by sender hash
    sender_files = {}  # hash -> [file1, file2, ...]

    for wal_file in wal_files:
        sender_hash = wal_file.stem.split('_')[0]
        sender_files.setdefault(sender_hash, []).append(wal_file)

    # 3. For each sender, restore buffer
    for sender_hash, files in sender_files.items():
        await self._restore_sender_buffer(sender_hash, files)
```

### Age-Based Decision

```python
async def _restore_sender_buffer(self, sender_hash, wal_files):
    # Load all messages from WAL
    messages = [load_json(f) for f in sorted(wal_files)]

    last_msg_time = datetime.fromisoformat(messages[-1].timestamp)
    age_seconds = (now() - last_msg_time).total_seconds()

    if age_seconds > self.silence_window:
        # Old messages - flush immediately
        self._create_task_file(sender, messages)
        self._delete_wal_files(sender)
    else:
        # Recent messages - resume timer
        remaining_time = self.silence_window - age_seconds
        buffer = MessageBuffer(sender)
        buffer.messages = messages
        self.buffers[sender] = buffer

        # Resume timer for remaining duration
        buffer.timer_task = asyncio.create_task(
            self._wait_remaining_time(sender, remaining_time)
        )
```

### Recovery Scenarios

#### Scenario 1: Old Messages (>10s)
```
Crash at: 00:03 (3 messages buffered)
Restart:  00:20 (17 seconds later)

Action: Flush immediately (age=17s > window=10s)
Result: 1 task file created, 3 WAL files deleted
```

#### Scenario 2: Recent Messages (<10s)
```
Crash at: 00:03 (3 messages buffered)
Restart:  00:08 (5 seconds later)

Action: Resume timer (5s already passed, 5s remaining)
Result: Buffer restored, timer set for 5s
```

#### Scenario 3: New Message After Recovery
```
Crash at: 00:03 (3 messages buffered)
Restart:  00:08 (buffer restored, 5s timer)
00:09:    New message arrives

Action: Add to buffer, reset timer to 10s
Result: All 4 messages combined after 10s from 00:09
```

---

## Session Persistence

### Session Directory Structure

```
sessions/whatsapp/
├── state.json              # WhatsApp Web auth state
├── cookies.json            # Browser cookies
├── localStorage.json       # Web Storage API data
└── wal/                   # Write-Ahead Log directory
    ├── a1b2c3d4_*.json    # WAL files for sender 1
    └── e5f6g7h8_*.json    # WAL files for sender 2
```

### Playwright --user-data-dir Flag

```bash
playwright launch --user-data-dir ./sessions/whatsapp chromium
```

**Effect**: Browser state persists across restarts
- No repeated QR scans
- Session cookies saved
- localStorage preserved

### First Run vs. Subsequent Runs

| Run | Session Files Exist? | Behavior |
|-----|---------------------|----------|
| First | ❌ No | Prompt QR code login |
| Second | ✅ Yes | Auto-login (no QR) |
| After 30 days | ✅ Yes (expired) | Prompt QR re-scan |

### Session Expiration

WhatsApp Web sessions expire after ~30 days of inactivity.

**Detection**:
```python
# Check for QR code element
qr_code = await page.query_selector('canvas[aria-label="Scan me!"]')

if qr_code:
    raise SessionExpiredError("QR code detected - session expired")
```

**Recovery**:
```bash
ai-employee session whatsapp --reset
# Clears sessions/whatsapp/ directory
# Next run will prompt for QR
```

---

## WhatsApp Web Selectors

### DOM Structure (as of 2026-01)

```html
<div id="pane-side">
  <!-- Unread chats list -->
  <div class="_2EXPL" data-testid="cell-frame-container">
    <div class="_21S-L">
      <!-- Sender name -->
      <span title="+1234567890">Contact Name</span>
    </div>
    <div class="_1-FMR copyable-text" data-pre-plain-text="...">
      <!-- Message text -->
      <span>Urgent: Need help</span>
    </div>
    <div class="_3Jvyb">
      <!-- Timestamp -->
      <span>10:30 AM</span>
    </div>
  </div>
</div>
```

### Selector Strategy

**Use data-testid when available** (most stable):
```python
chat_list = await page.query_selector_all('[data-testid="cell-frame-container"]')
```

**Fallback to class names**:
```python
sender_name = await chat.query_selector('._21S-L span[title]')
message_text = await chat.query_selector('.copyable-text span')
timestamp = await chat.query_selector('._3Jvyb span')
```

**⚠️ Warning**: WhatsApp Web updates selectors frequently. Use defensive code:

```python
try:
    sender = await chat.query_selector('._21S-L span[title]')
    if not sender:
        # Fallback selector
        sender = await chat.query_selector('.sender-name')
except Exception as e:
    logger.error(f"Selector failed: {e}")
```

---

## Performance & Scaling

### Resource Usage

| Metric | Idle | Active (Polling) | Peak (Burst) |
|--------|------|------------------|--------------|
| CPU | <1% | ~5% | ~10% |
| Memory | 30MB | 50MB | 70MB |
| Disk I/O | 0 KB/s | ~10 KB/s | ~50 KB/s |
| Network | 0 KB/s | ~20 KB/s | ~100 KB/s |

### Scaling Considerations

**Single Sender, Many Messages**:
- Buffer size: O(n) messages in RAM
- WAL files: O(n) files on disk
- **Limit**: ~1000 messages/burst recommended

**Many Senders, Simultaneous Bursts**:
- Buffers: O(s) where s = number of senders
- Timers: O(s) asyncio tasks
- **Limit**: ~100 concurrent senders recommended

**Optimizations**:
1. **Batch WAL writes**: Write multiple messages in single I/O
2. **Compress old WAL**: Use gzip for messages >1 day old
3. **Memory limits**: Set max buffer size, flush early if exceeded

### Asyncio Event Loop

```python
# Single event loop handles:
- 100 timers (one per sender buffer)
- Periodic polling (every 30s)
- Crash recovery on startup
- WAL file I/O (async)

# Performance: ~1ms per timer check
```

---

## Security Considerations

### Threat Model

| Threat | Risk | Mitigation |
|--------|------|------------|
| WAL files contain sensitive data | Medium | Encrypt WAL files at rest |
| Session hijacking | High | Store sessions in secure location |
| Credentials in logs | Low | Never log message contents |
| Unauthorized access to vault | High | File permissions (chmod 600) |

### Recommended Security Practices

#### 1. Encrypt WAL Files
```python
import cryptography.fernet

key = Fernet.generate_key()
fernet = Fernet(key)

# Encrypt before write
encrypted_data = fernet.encrypt(json.dumps(message).encode())
wal_file.write_bytes(encrypted_data)
```

#### 2. Secure Session Directory
```bash
chmod 700 sessions/whatsapp/
# Owner: read+write+execute
# Group: no access
# Others: no access
```

#### 3. Rotate Sessions
```bash
# Auto-rotate sessions every 30 days
find sessions/whatsapp/ -mtime +30 -delete
```

#### 4. Audit Logging
```python
logger.info(f"Message from {sender[:3]}*** (redacted)")
# Log sender prefix only, not full number
```

### Compliance

**GDPR**: WhatsApp messages are personal data
- **Lawful basis**: Legitimate interest (business operations)
- **Retention**: Delete WAL files after processing
- **Right to erasure**: Support `session whatsapp --reset`

**CCPA**: Similar considerations
- **Right to know**: Log what data is collected
- **Right to delete**: Implement deletion commands

---

## Appendix: File Formats

### Task File Output

```yaml
---
type: whatsapp
from: "+1234567890"
message_count: 5
first_message: "2026-01-20T10:00:00Z"
last_message: "2026-01-20T10:00:04Z"
status: pending
created: "2026-01-20T10:00:14Z"
---

# WhatsApp Messages from +1234567890

**Total messages**: 5
**Time range**: 2026-01-20T10:00:00Z → 2026-01-20T10:00:04Z

---

[2026-01-20T10:00:00Z] Hi

[2026-01-20T10:00:01Z] Urgent issue

[2026-01-20T10:00:02Z] [image] Check this

[2026-01-20T10:00:03Z] Need payment

[2026-01-20T10:00:04Z] Thanks
```

### WAL File Format

```json
{
  "sender": "+1234567890",
  "text": "Urgent: Invoice #12345 payment needed",
  "timestamp": "2026-01-20T10:00:00Z",
  "contains_media": false,
  "media_type": null
}
```

### Session State Format

```json
{
  "last_validated": "2026-01-20T10:00:00Z",
  "qr_scanned_at": "2026-01-01T12:00:00Z",
  "expires_at": "2026-02-01T12:00:00Z",
  "device_id": "abc123..."
}
```

---

**Last Updated**: 2026-01-20
**Version**: 1.0.0
