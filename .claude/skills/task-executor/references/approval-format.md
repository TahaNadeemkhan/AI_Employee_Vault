# Approval Request Format Reference

This document describes the format of approval request files that task-executor will process.

## File Naming Convention

```
APPROVAL_{timestamp}_{original_filename}.md
```

Example: `APPROVAL_20260125-211340_payment_request.md`

## YAML Frontmatter

Required fields:

```yaml
---
type: approval_request
source_file: original_filename.md
created: 2026-01-25T21:13:40.682743
expires: 2026-01-25T23:59:40.688584
status: pending
approval_reason: High risk: financial
---
```

## Document Structure

### Section 1: Header
```markdown
# Approval Required: {task_name}
```

### Section 2: Action Type
Risk classification that triggered approval:
- High Risk: Financial
- High Risk: Communication
- Medium Risk: External Contact
- etc.

### Section 3: Details
Extracted task-specific details:
- Amounts for payments
- Recipients for emails
- Content for posts

### Section 4: Original Request
Full or truncated original task content in code block.

### Section 5: User Instructions (Optional)

**This is the CRITICAL section for task-executor:**

```markdown
## User Instructions (Optional)

**Add your specific instructions here before approving:**

Example instructions:
- [ ] Send copy to another recipient (specify email)
- [ ] Use specific tone or template
- [ ] Attach additional files
- [ ] Schedule for later (specify date/time)

**Your Instructions:**
<!--
Leave this section blank if no special instructions needed.
Claude will check this section and follow your guidance exactly.
-->




---
```

**How task-executor uses this:**
1. Check if section exists
2. Read content between "Your Instructions:" and "---"
3. If non-empty: Parse instructions and apply them
4. If empty: Use standard workflow
5. Log whether user instructions were applied

### Section 6: Approval/Rejection Instructions

Bash commands to move file:
```bash
mv "APPROVAL_*.md" ../Approved/  # to approve
mv "APPROVAL_*.md" ../Rejected/  # to reject
```

### Section 7: Notes
Additional context about expiration, source file location.

## Parsing Guidelines for task-executor

1. **Extract source_file from YAML** - Required to find original task
2. **Check for User Instructions section** - Highest priority
3. **Read Original Request** - Extract task content from code block
4. **Parse Details section** - Get structured data (amounts, emails)

## Example Complete Approval Request

```markdown
---
type: approval_request
source_file: payment_request.md
created: 2026-01-25T21:13:40.682743
expires: 2026-01-25T23:59:40.688584
status: pending
approval_reason: High risk: financial
---

# Approval Required: payment_request

## Action Type
High Risk: Financial

## Details
- **Amount**: $50,000
- **Recipient**: tk949059@gmail.com

## Original Request
\```markdown
---
created: 2026-01-25
status: pending
---

# Payment Request

Give me $50,000 money and send invoice to tk949059@gmail.com
\```

---

## User Instructions (Optional)

**Add your specific instructions here before approving:**

**Your Instructions:**
- Use formal invoice template
- CC: finance@company.com
- Include payment terms: Net 30


---

## To Approve This Action

**Move this file to `/Approved` folder**

\```bash
mv "APPROVAL_20260125-211340_payment_request.md" ../Approved/
\```

## To Reject This Action

**Move this file to `/Rejected` folder**

\```bash
mv "APPROVAL_20260125-211340_payment_request.md" ../Rejected/
\```

## Notes
- This request will expire at end of day
- Original file is now in Pending_Approval as SOURCE_payment_request.md
```
