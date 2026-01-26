# Error Handling Guide

Comprehensive guide for handling errors during task execution.

## Error Categories

### 1. File Not Found Errors

**Error:** Source file missing in /Pending_Approval

**Symptoms:**
- `SOURCE_{filename}.md` doesn't exist
- Approval file references non-existent source

**Action:**
1. Log error with `level: "ERROR"`
2. Create error log entry with `status: "failed"`
3. Move approval file to `/errors`
4. Add note to Dashboard: "Source file missing for {filename}"
5. Do NOT attempt execution

**Log Entry:**
```json
{
  "error": {
    "type": "SourceFileNotFound",
    "message": "Source file SOURCE_payment.md not found in Pending_Approval",
    "expected_path": "Pending_Approval/SOURCE_payment.md"
  },
  "status": "failed"
}
```

### 2. Email Send Failures

**Error:** Google Workspace MCP returns error

**Common Causes:**
- Invalid recipient email
- MCP not configured
- Authentication failure
- Network timeout
- Rate limiting

**Action:**
1. **First attempt fails:**
   - Wait 2 seconds
   - Retry once
   - Log retry attempt

2. **Second attempt fails:**
   - Log detailed error with MCP response
   - Move approval file to `/errors`
   - Move source file to `/errors`
   - Create dashboard alert

3. **Log both attempts:**
```json
{
  "error": {
    "type": "EmailSendError",
    "message": "Failed to send email after 2 attempts",
    "mcp_response": "Authentication failed: Invalid credentials",
    "retry_attempted": true,
    "retry_result": "failed",
    "attempts": [
      {
        "attempt": 1,
        "timestamp": "2026-01-25T21:45:00Z",
        "error": "Authentication failed"
      },
      {
        "attempt": 2,
        "timestamp": "2026-01-25T21:45:02Z",
        "error": "Authentication failed"
      }
    ]
  },
  "status": "failed"
}
```

### 3. MCP Not Available

**Error:** Google Workspace MCP tool not found

**Symptoms:**
- ToolSearch returns no gmail tools
- MCP server not running
- .mcp.json not configured

**Action:**
1. Do NOT attempt to send email via bash/subprocess
2. Create new approval request explaining MCP needed
3. Move original files back to /Pending_Approval
4. Add to approval request:
```markdown
## Configuration Required

Google Workspace MCP is not available. Please:

1. Check `.mcp.json` has google-workspace configured
2. Verify MCP server is running
3. Test with: `mcp list-tools google-workspace`
4. Re-approve this task after MCP is ready
```

**Log Entry:**
```json
{
  "error": {
    "type": "MCPNotAvailable",
    "message": "Google Workspace MCP not found. Cannot send email.",
    "tool_search_result": "No tools found matching 'gmail'",
    "action_taken": "Created configuration request"
  },
  "status": "failed"
}
```

### 4. User Instructions Conflict

**Error:** User instructions contradict each other or are unclear

**Examples:**
- "Send to X" but also "Don't send yet"
- "Use template A" and "Use template B"
- Unclear recipient: "Send to the team" (which team?)

**Action:**
1. Do NOT guess or make assumptions
2. STOP execution immediately
3. Create clarification request in /Pending_Approval
4. Move approval file back to /Pending_Approval with note

**Clarification Request Format:**
```markdown
---
type: clarification_needed
source_approval: APPROVAL_20260125-211340_payment.md
created: 2026-01-25T22:00:00Z
---

# Clarification Needed

Your approval for `payment_request.md` has conflicting instructions:

**Conflicting Instructions:**
1. "Send to finance@company.com"
2. "Don't send until tomorrow"

**Please clarify:**
- Should I send now to finance@company.com?
- Should I schedule for tomorrow?
- Should I send to a different recipient?

Add your clarification below, then move this file to /Approved.

---

**Your Clarification:**
[Add your clarification here]
```

### 5. File Move Failures

**Error:** Cannot move file to /Done

**Common Causes:**
- File already moved (duplicate processing)
- Permission denied
- Disk full
- Path doesn't exist

**Action:**
1. **If file already in /Done:**
   - Log warning (not error)
   - Consider this a success
   - Skip move operation

2. **If permission/disk error:**
   - Log error
   - Keep trying to log the action
   - Alert user in Dashboard

3. **Check before moving:**
```python
# Pseudo-code
if file_exists("/Done/{filename}"):
    log("File already in Done, skipping move")
    return success

try:
    move_file(source, dest)
except PermissionError:
    log_error("Cannot move file: Permission denied")
    # Still log the action, just file didn't move
```

### 6. Log Creation Failures

**Error:** Cannot write to /Logs/{date}.json

**Action:**
1. This is critical - execution happened but not logged
2. Try alternative log location: `/errors/UNLOGGED_{timestamp}.json`
3. Alert in Dashboard with red flag
4. Still move files to /Done (action succeeded)

**Emergency Log:**
```json
{
  "timestamp": "2026-01-25T22:00:00Z",
  "level": "ERROR",
  "logger": "TaskExecutor",
  "action": "emergency_log",
  "message": "Normal log creation failed. This is emergency backup.",
  "original_log_path": "/Logs/2026-01-25.json",
  "error": "Permission denied",
  "executed_action": {
    "approval_file": "APPROVAL_20260125-220000_task.md",
    "action_type": "email_sent",
    "status": "success",
    "brief_summary": "Email sent successfully but couldn't log to normal location"
  }
}
```

## Error Recovery Checklist

When any error occurs, ensure:

- [ ] Error logged with full details
- [ ] Files moved to appropriate location (/errors or back to /Pending_Approval)
- [ ] Dashboard updated with error alert
- [ ] User can understand what went wrong
- [ ] User knows what action to take next
- [ ] No orphan files left in wrong folders
- [ ] System state is consistent (no half-completed actions)

## Dashboard Error Alerts

Add to Dashboard.md Recent Activity:

```markdown
- [2026-01-25 22:00] ❌ ERROR: {filename} - {brief error description}
```

**Examples:**
```markdown
- [2026-01-25 22:00] ❌ ERROR: payment_request.md - Email send failed (invalid recipient)
- [2026-01-25 22:05] ❌ ERROR: linkedin_post.md - Source file missing
- [2026-01-25 22:10] ⚠️ WARNING: report_task.md - MCP not available, needs configuration
```

## Prevention Best Practices

1. **Validate before execution:**
   - Check source file exists
   - Check recipient email format
   - Verify MCP available
   - Parse user instructions

2. **Fail early:**
   - Don't start execution if pre-checks fail
   - Better to ask user than to guess

3. **Atomic operations:**
   - Complete action fully or not at all
   - Don't leave system in partial state

4. **Clear error messages:**
   - User should understand what went wrong
   - User should know how to fix it
   - Include relevant details (file paths, error codes)

## Testing Error Scenarios

Before deploying, test these scenarios:

- [ ] Source file missing
- [ ] Invalid email address
- [ ] MCP not configured
- [ ] Conflicting user instructions
- [ ] File already in /Done
- [ ] Log file permission denied
- [ ] Network timeout during email send
- [ ] Disk full during file move
