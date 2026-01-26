---
name: task-executor
description: Execute approved tasks from /Approved folder with mandatory email confirmation before completion. Send emails via Google Workspace MCP, create detailed action logs, and handle user instructions. Use this skill when processing approved actions that require email sending or complex execution workflows.
user-invocable: true
---

# Task Executor - Approved Action Execution

Execute approved tasks with comprehensive logging and mandatory confirmation checks before marking complete.

## Purpose

Process approved tasks from /Approved folder by executing actions (primarily email sending), verifying successful completion, creating detailed logs, and moving files to /Done only after confirmation.

## When to Use

Invoke this skill when:
- User has moved approval request to /Approved folder
- Task requires email sending via Google Workspace MCP
- Execution needs detailed audit trail
- User has provided custom instructions that need interpretation

## Core Workflow

1. **Discover** approved tasks in /Approved folder
2. **Read** approval request and check for user instructions (highest priority)
3. **Locate** source file in /Pending_Approval
4. **Execute** action using appropriate tools (Google Workspace MCP for emails)
5. **Verify** successful execution with confirmation (email ID required)
6. **Log** detailed action entry in /Logs/{date}.json
7. **Update** Dashboard.md with activity entry
8. **Move** files to /Done ONLY after confirmed success

## Key Instructions

### Step 1: Find Approved Tasks

Use Glob to discover tasks ready for execution:

```
pattern: "Approved/APPROVAL_*.md"
```

Exit gracefully if no tasks found.

### Step 2: Parse Approval Request

Read approval file to extract:
- `source_file` from YAML frontmatter
- User instructions from "## User Instructions (Optional)" section
- Original task content

**Critical:** If user instructions exist, they take highest priority. See `references/approval-format.md` for complete format specification.

### Step 3: Check User Instructions

Look for "## User Instructions (Optional)" section in approval file.

If present and non-empty:
- Read instructions carefully
- Adjust execution plan accordingly
- If conflicting or unclear: STOP and request clarification (see `references/error-handling.md`)
- Document in log: `user_instructions_applied: true`

If absent or empty:
- Proceed with standard workflow
- Document in log: `user_instructions_applied: false`

### Step 4: Execute Email Tasks

**For email tasks (detected by email address or keywords):**

1. **Verify MCP availability** using ToolSearch for "gmail" or "google workspace"
   - If unavailable: Create configuration request, do not proceed

2. **Extract email components:**
   - Recipient (required)
   - Subject (extract or use template from `assets/email-templates/`)
   - Body (task content + template)

3. **Select appropriate template** (optional):
   - `assets/email-templates/invoice-email.txt` for invoices
   - `assets/email-templates/confirmation-email.txt` for confirmations
   - `assets/email-templates/payment-receipt.txt` for payments

4. **Send via Google Workspace MCP** (actual MCP tool, not bash)

5. **Capture confirmation:**
   - Email ID from MCP response (MANDATORY)
   - Timestamp of send
   - Success status

6. **Verify before proceeding:**
   - Check MCP returned success
   - Verify email ID received
   - If failed: Retry once, then move to /errors (see `references/error-handling.md`)

**Only proceed to logging if email confirmed sent.**

### Step 5: Execute Non-Email Tasks

For document creation, LinkedIn posts, data processing:
- Use appropriate tools (Write, Edit, linkedin-poster, etc.)
- Verify output created
- Document all files created/modified

### Step 6: Create Action Log

**Mandatory:** Create comprehensive log entry in `/Logs/{YYYY-MM-DD}.json`

See `references/log-schema.md` for complete schema with examples.

**Required log fields:**
- `timestamp` - ISO 8601 format
- `action_type` - "email_sent", "document_created", etc.
- `details` - Action-specific (for emails: must include `email_id`, `mcp_confirmation`)
- `tools_used` - Array of tools invoked
- `files_created` - Array of files created/modified
- `status` - "success" or "failed"
- `brief_summary` - 1-2 sentence human-readable summary

**For email actions, `details` must include:**
```json
{
  "email_to": "recipient@example.com",
  "email_subject": "Subject line",
  "email_id": "msg_abc123xyz",
  "mcp_confirmation": true,
  "sent_at": "2026-01-25T21:45:28Z"
}
```

### Step 7: Update Dashboard

Add entry to Dashboard.md Recent Activity:

```markdown
- [YYYY-MM-DD HH:MM] Executed approved: {filename} - {brief_summary}
```

Update counters (Pending Approvals, Completed Today, Last Updated).

### Step 8: Move Files to Done

**Critical order:**
1. Verify execution success (email sent with ID OR file created)
2. Verify log entry created
3. Move source file: `Pending_Approval/SOURCE_{filename}.md` → `Done/`
4. Move approval file: `Approved/APPROVAL_*.md` → `Done/`

Use bash `mv` commands for file moves.

### Step 9: Output Confirmation

Provide success message with:
- Action type
- Email confirmation ID (if applicable)
- Files moved
- Log entry location

## Bundled Resources

### References (Load as needed)

- **`references/approval-format.md`** - Complete approval request format specification
- **`references/log-schema.md`** - Required JSON log format with examples for all action types
- **`references/error-handling.md`** - Comprehensive error handling guide for all failure scenarios

### Assets (Use in output)

- **`assets/email-templates/invoice-email.txt`** - Template for invoice emails
- **`assets/email-templates/confirmation-email.txt`** - Template for confirmation emails
- **`assets/email-templates/payment-receipt.txt`** - Template for payment receipts

Replace placeholders (e.g., `{{AMOUNT}}`, `{{RECIPIENT_NAME}}`) with actual values when using templates.

## Error Handling

For all error scenarios, consult `references/error-handling.md`.

**Quick reference:**
- Source file missing → Move approval to /errors, log error
- Email send fails → Retry once, then /errors with MCP error details
- MCP not available → Create configuration request, do not execute
- User instructions unclear → Request clarification, move back to /Pending_Approval
- File move fails → Log warning (file may already be moved)

## Anti-Patterns

Do NOT:
- Move to /Done before email sent and confirmed
- Use bash/subprocess for email (must use MCP)
- Ignore user instructions (highest priority)
- Create vague log entries ("Task completed")
- Process same file twice (check /Done first)
- Proceed without email confirmation ID

## Success Criteria

Task execution is successful when:
- ✅ Email sent with confirmation ID (for email tasks)
- ✅ Log entry created with all required fields
- ✅ Dashboard updated
- ✅ Both files moved to /Done
- ✅ No orphan files in /Approved or /Pending_Approval
- ✅ Brief summary is clear and human-readable

---

**Version:** 1.0.0
**Created:** 2026-01-25
**Replaces:** process-tasks (buggy)
