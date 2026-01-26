# Action Log Schema

All task executions MUST create a log entry in `/Logs/{YYYY-MM-DD}.json`

## Required Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `timestamp` | ISO 8601 string | Yes | Exact time of action completion |
| `level` | String | Yes | "INFO", "WARNING", "ERROR" |
| `logger` | String | Yes | Always "TaskExecutor" |
| `action` | String | Yes | Always "approved_execution" |
| `approval_file` | String | Yes | Filename of approval request |
| `source_file` | String | Yes | Original task filename |
| `action_type` | String | Yes | Type of action executed |
| `details` | Object | Yes | Action-specific details |
| `tools_used` | Array | Yes | Tools invoked during execution |
| `files_created` | Array | Yes | Files created/modified (empty array if none) |
| `user_instructions_applied` | Boolean | Yes | Were user instructions provided? |
| `status` | String | Yes | "success" or "failed" |
| `brief_summary` | String | Yes | 1-2 sentence human-readable summary |

## Action Types

### email_sent

Required `details` fields:
- `email_to` - Recipient email
- `email_subject` - Email subject line
- `email_id` - MCP confirmation ID (MANDATORY)
- `mcp_confirmation` - Boolean, always true for successful sends
- `sent_at` - ISO timestamp when email was sent

**Example:**
```json
{
  "timestamp": "2026-01-25T21:45:30Z",
  "level": "INFO",
  "logger": "TaskExecutor",
  "action": "approved_execution",
  "approval_file": "APPROVAL_20260125-211340_payment_request.md",
  "source_file": "payment_request.md",
  "action_type": "email_sent",
  "details": {
    "email_to": "tk949059@gmail.com",
    "email_subject": "Payment Invoice - $50,000",
    "email_id": "msg_abc123xyz456",
    "mcp_confirmation": true,
    "sent_at": "2026-01-25T21:45:28Z",
    "cc": ["finance@company.com"],
    "template_used": "invoice-email"
  },
  "tools_used": ["google-workspace-mcp", "Write", "Read"],
  "files_created": ["Accounting/INV-20260125-001.md"],
  "user_instructions_applied": true,
  "status": "success",
  "brief_summary": "Sent payment invoice email to tk949059@gmail.com with confirmation ID msg_abc123xyz456. Created invoice file INV-20260125-001.md. Applied user instruction: CC'd finance@company.com."
}
```

### document_created

Required `details` fields:
- `document_path` - Full path to created document
- `document_type` - Type of document (invoice, report, draft, etc.)
- `size_bytes` - File size

**Example:**
```json
{
  "timestamp": "2026-01-25T22:10:15Z",
  "level": "INFO",
  "logger": "TaskExecutor",
  "action": "approved_execution",
  "approval_file": "APPROVAL_20260125-220500_create_report.md",
  "source_file": "create_report.md",
  "action_type": "document_created",
  "details": {
    "document_path": "Reports/Monthly_Sales_Jan2026.md",
    "document_type": "sales_report",
    "size_bytes": 4523,
    "sections": ["Summary", "Details", "Charts"]
  },
  "tools_used": ["Write", "Read"],
  "files_created": ["Reports/Monthly_Sales_Jan2026.md"],
  "user_instructions_applied": false,
  "status": "success",
  "brief_summary": "Created monthly sales report for January 2026 with summary, details, and charts sections."
}
```

### linkedin_post

Required `details` fields:
- `post_draft_path` - Path to draft file
- `post_scheduled` - Boolean or timestamp
- `character_count` - Length of post

**Example:**
```json
{
  "timestamp": "2026-01-25T22:30:45Z",
  "level": "INFO",
  "logger": "TaskExecutor",
  "action": "approved_execution",
  "approval_file": "APPROVAL_20260125-223000_linkedin_post.md",
  "source_file": "linkedin_post.md",
  "action_type": "linkedin_post",
  "details": {
    "post_draft_path": "LinkedIn_Drafts/DRAFT_20260125_revenue.md",
    "post_scheduled": false,
    "character_count": 245,
    "hashtags": ["#SaaS", "#Growth"]
  },
  "tools_used": ["Write", "linkedin-poster"],
  "files_created": ["LinkedIn_Drafts/DRAFT_20260125_revenue.md"],
  "user_instructions_applied": true,
  "status": "success",
  "brief_summary": "Created LinkedIn post draft about Q1 revenue growth. Scheduled for manual posting as per user instructions."
}
```

### payment_processed

Required `details` fields:
- `amount` - Payment amount with currency
- `recipient` - Who received payment
- `invoice_number` - Invoice reference
- `payment_method` - How payment was made

**Example:**
```json
{
  "timestamp": "2026-01-25T23:00:00Z",
  "level": "INFO",
  "logger": "TaskExecutor",
  "action": "approved_execution",
  "approval_file": "APPROVAL_20260125-225500_vendor_payment.md",
  "source_file": "vendor_payment.md",
  "action_type": "payment_processed",
  "details": {
    "amount": "$1,200.00 USD",
    "recipient": "CloudTools Inc",
    "invoice_number": "INV-2026-125",
    "payment_method": "Bank Transfer",
    "confirmation_code": "PAY-ABC-12345"
  },
  "tools_used": ["Write", "google-workspace-mcp"],
  "files_created": ["Accounting/PAYMENT_2026-125.md"],
  "user_instructions_applied": false,
  "status": "success",
  "brief_summary": "Processed $1,200 payment to CloudTools Inc for invoice INV-2026-125. Confirmation code: PAY-ABC-12345."
}
```

## Error Log Format

When execution fails, use same schema but with:
- `level: "ERROR"`
- `status: "failed"`
- Add `error` field with details

**Example:**
```json
{
  "timestamp": "2026-01-25T21:50:00Z",
  "level": "ERROR",
  "logger": "TaskExecutor",
  "action": "approved_execution",
  "approval_file": "APPROVAL_20260125-214500_email_task.md",
  "source_file": "email_task.md",
  "action_type": "email_sent",
  "details": {
    "email_to": "invalid@example.com",
    "email_subject": "Test Email",
    "error_code": "MCP_SEND_FAILED"
  },
  "tools_used": ["google-workspace-mcp"],
  "files_created": [],
  "user_instructions_applied": false,
  "status": "failed",
  "error": {
    "type": "EmailSendError",
    "message": "Google Workspace MCP returned error: Invalid recipient",
    "mcp_response": "User not found: invalid@example.com",
    "retry_attempted": true,
    "retry_result": "failed"
  },
  "brief_summary": "Failed to send email to invalid@example.com. MCP error: User not found. Retried once, still failed. Moved to /errors."
}
```

## Log File Management

### File Location
```
/Logs/{YYYY-MM-DD}.json
```

Example: `/Logs/2026-01-25.json`

### File Format

Each log file is a JSON array of log entries:

```json
[
  {
    "timestamp": "2026-01-25T10:30:00Z",
    "level": "INFO",
    ...
  },
  {
    "timestamp": "2026-01-25T11:45:00Z",
    "level": "INFO",
    ...
  }
]
```

### Appending to Log

1. Read existing log file (if exists)
2. Parse as JSON array
3. Append new entry to array
4. Write back to file

**Important:** If file doesn't exist, create with array containing single entry.

## Brief Summary Guidelines

The `brief_summary` field is for human consumption. Make it:

✅ **Good Examples:**
- "Sent payment invoice email to tk949059@gmail.com with confirmation ID msg_abc123. Created invoice file INV-2026-125.md."
- "Created monthly sales report with 3 sections. Applied user instruction: included comparative charts."
- "Failed to send email to invalid@example.com due to MCP error. Moved to /errors for review."

❌ **Bad Examples:**
- "Task completed" (too vague)
- "Executed approved action" (no details)
- "Success" (not helpful)

**Template:**
```
{Action verb} {what} {to/for whom} with {key details}. {Additional actions}. {User instructions note if applicable}.
```
