# Email Approval File Reference

This document provides the standard template for creating email approval requests in the `Pending_Approval` folder. The Orchestrator's `email-mcp` action is designed to parse this specific format.

---

## Template for `EMAIL_APPROVAL_... .md`

Use this exact structure. Replace the bracketed `[...]` placeholders with the actual content.

```markdown
---
type: email_send_request
to: [Recipient Email Address]
subject: [Email Subject]
status: pending
created: [ISO Timestamp, e.g., 2026-01-15T14:30:00Z]
---

# Email Draft

## Recipient
**To:** [Recipient Email Address]
**Subject:** [Email Subject]

---

## Body

[This is the full, multi-line body of the email you are sending.]

[It can contain paragraphs, line breaks, and other standard email formatting.]

---

## Action

To send this email, move this file from `/Pending_Approval` to `/Approved`.

The Orchestrator will automatically detect the approved file and use the `email-mcp` to dispatch the email.
```

### Example

```markdown
---
type: email_send_request
to: client.abc@example.com
subject: Re: Urgent send me money
status: pending
created: 2026-01-15T14:30:00Z
---

# Email Draft

## Recipient
**To:** client.abc@example.com
**Subject:** Re: Urgent send me money

---

## Body

Dear Client,

Thank you for your email.

This is to confirm that the payment has been processed. You should see it reflected in your account shortly.

Please let us know if you require further assistance.

Best regards,
Your AI Employee

---

## Action

To send this email, move this file from `/Pending_Approval` to `/Approved`.

The Orchestrator will automatically detect the approved file and use the `email-mcp` to dispatch the email.
```
