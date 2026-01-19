# Email Triage: Rules of Engagement

## 1. Urgency Matrix

| Signal | Priority | Action |
| :--- | :--- | :--- |
| Subject contains "URGENT", "ASAP", "Emergency" | **CRITICAL** | SMS Alert (via Twilio/WhatsApp) + Draft Immediate Reply |
| Sender is "Client", "Investor", "Board" | **HIGH** | Draft Reply within 4 hours |
| Subject contains "Invoice", "Payment", "Bill" | **MEDIUM** | Move to `vault/Accounting/` for payment processing |
| Newsletter, LinkedIn Notification, Cold Email | **LOW** | Archive (Move to `vault/Done/`) |

## 2. Tone Guidelines

*   **Clients**: Professional, concise, helpful. Start with "Thanks for reaching out."
*   **Team**: Direct, bullet points.
*   **Cold Sales**: Ignore/Archive (Do not reply).

## 3. Safety Thresholds

*   **Auto-Reply**: Allowed for confirming receipt ("Received, looking into it.") or scheduling.
*   **Requires Approval**: Any email promising dates, money ($100+), or legal commitments.
