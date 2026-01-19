---
name: email-responder
description: Reads an email file from Needs_Action, drafts a reply, and creates a Pending_Approval request to send the email. Use to answer, reply, or respond to emails.
user-invocable: true
---

# Email Responder

This skill drafts and prepares an email for sending in response to an email captured in the `Needs_Action` folder. It follows the Human-in-the-Loop (HITL) pattern by creating an approval request rather than sending the email directly.

## Instructions

### Step 1: Identify the Target Email
The user will specify which email to respond to. The file should be in the `Needs_Action` folder (e.g., `gmail-20260114-190510-Urgent send me money.md`).

### Step 2: Read the Email Content
Use the `Read` tool to extract the `From:`, `Subject:`, and the body of the email from the specified file.

### Step 3: Draft the Reply
Based on the original email's content and any instructions from the user, generate a professional and helpful reply.

**Example User Prompt:** "Reply to the email about the NayaPay transaction and tell them it has been processed."

**Generated Draft Body:**
"Dear [Sender Name],

Thank you for your email.

This is to confirm that the NayaPay transaction you inquired about has been successfully processed on our end.

Let us know if you have any other questions.

Best regards,
AI Employee"

### Step 4: Create the Approval Request
Create a new markdown file in the `Pending_Approval` folder. This file will contain all the information needed for the `email-mcp` (our email server) to send the email once approved.

For the exact format of the approval file, see [REFERENCE.md](REFERENCE.md).

**File Name:** `EMAIL_APPROVAL_[timestamp]_[original_subject].md`

Use the `Write` tool to create this file with the structured content.

### Step 5: Report Completion
Inform the user that the email has been drafted and is awaiting their approval in the `Pending_Approval` folder.

**Example Message:**
"✅ I have drafted a reply to '[Original Subject]'. Please move the file from `Pending_Approval` to `Approved` to send it."
