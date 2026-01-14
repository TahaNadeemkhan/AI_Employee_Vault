#!/usr/bin/env python3
"""
Email MCP Server - Stateless FastMCP Server for Sending Emails
Follows official MCP Python SDK patterns (Silver Tier requirement)
"""

from mcp.server.fastmcp import FastMCP
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os
from datetime import datetime
from pathlib import Path
import json
from typing import Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Stateless MCP Server
mcp = FastMCP("Email MCP Server", stateless_http=True)

# Email configuration from environment
SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
SMTP_PORT = int(os.getenv('SMTP_PORT', '587'))
SMTP_USER = os.getenv('SMTP_USER', '')
SMTP_PASSWORD = os.getenv('SMTP_PASSWORD', '')
FROM_EMAIL = os.getenv('FROM_EMAIL', SMTP_USER)

# Audit log path
VAULT_PATH = Path(os.getenv('VAULT_PATH', Path(__file__).parent.parent))
AUDIT_LOG_PATH = VAULT_PATH / 'Logs' / 'email_audit.jsonl'


def _log_email_sent(to: str, subject: str, success: bool, error: Optional[str] = None):
    """Log sent email to audit trail (simple file-based for now)"""
    try:
        AUDIT_LOG_PATH.parent.mkdir(exist_ok=True)

        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'to': to,
            'subject': subject,
            'success': success,
            'error': error,
            'from': FROM_EMAIL
        }

        with open(AUDIT_LOG_PATH, 'a', encoding='utf-8') as f:
            f.write(json.dumps(log_entry) + '\n')
    except Exception as e:
        print(f"Warning: Failed to log email audit: {e}")


@mcp.tool(
    name="send_email",
    description="Send an email to specified recipient. Use when user wants to send, email, or message someone via email."
)
def send_email(
    to: str,
    subject: str,
    body: str,
    cc: Optional[str] = None,
    bcc: Optional[str] = None,
    html: bool = False
) -> dict:
    """
    Send an email via SMTP.

    Args:
        to: Recipient email address
        subject: Email subject line
        body: Email body content
        cc: Optional CC recipients (comma-separated)
        bcc: Optional BCC recipients (comma-separated)
        html: If True, send as HTML email; otherwise plain text

    Returns:
        dict with status and message
    """

    # Validate configuration
    if not SMTP_USER or not SMTP_PASSWORD:
        error_msg = "SMTP credentials not configured. Set SMTP_USER and SMTP_PASSWORD in .env"
        _log_email_sent(to, subject, False, error_msg)
        return {
            "success": False,
            "error": error_msg,
            "message": "Email not sent - missing SMTP configuration"
        }

    try:
        # Create message
        msg = MIMEMultipart('alternative' if html else 'mixed')
        msg['From'] = FROM_EMAIL
        msg['To'] = to
        msg['Subject'] = subject

        if cc:
            msg['Cc'] = cc
        if bcc:
            msg['Bcc'] = bcc

        # Attach body
        mime_type = 'html' if html else 'plain'
        msg.attach(MIMEText(body, mime_type, 'utf-8'))

        # Send via SMTP
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASSWORD)

            # Build recipient list
            recipients = [to]
            if cc:
                recipients.extend([email.strip() for email in cc.split(',')])
            if bcc:
                recipients.extend([email.strip() for email in bcc.split(',')])

            server.sendmail(FROM_EMAIL, recipients, msg.as_string())

        # Log success
        _log_email_sent(to, subject, True)

        return {
            "success": True,
            "message": f"Email sent successfully to {to}",
            "subject": subject,
            "timestamp": datetime.now().isoformat()
        }

    except smtplib.SMTPAuthenticationError:
        error_msg = "SMTP authentication failed. Check SMTP_USER and SMTP_PASSWORD"
        _log_email_sent(to, subject, False, error_msg)
        return {
            "success": False,
            "error": error_msg,
            "message": "Email not sent - authentication failed"
        }
    except Exception as e:
        error_msg = str(e)
        _log_email_sent(to, subject, False, error_msg)
        return {
            "success": False,
            "error": error_msg,
            "message": f"Email not sent - {error_msg}"
        }


@mcp.tool(
    name="send_email_with_attachment",
    description="Send an email with file attachment. Use when user wants to email a file, document, or attachment."
)
def send_email_with_attachment(
    to: str,
    subject: str,
    body: str,
    attachment_path: str,
    cc: Optional[str] = None,
    html: bool = False
) -> dict:
    """
    Send an email with file attachment.

    Args:
        to: Recipient email address
        subject: Email subject line
        body: Email body content
        attachment_path: Path to file to attach
        cc: Optional CC recipients (comma-separated)
        html: If True, send as HTML email; otherwise plain text

    Returns:
        dict with status and message
    """

    # Validate configuration
    if not SMTP_USER or not SMTP_PASSWORD:
        error_msg = "SMTP credentials not configured"
        _log_email_sent(to, f"{subject} (with attachment)", False, error_msg)
        return {
            "success": False,
            "error": error_msg,
            "message": "Email not sent - missing SMTP configuration"
        }

    # Validate attachment
    attachment_file = Path(attachment_path)
    if not attachment_file.exists():
        error_msg = f"Attachment not found: {attachment_path}"
        _log_email_sent(to, subject, False, error_msg)
        return {
            "success": False,
            "error": error_msg,
            "message": "Email not sent - attachment not found"
        }

    try:
        # Create message
        msg = MIMEMultipart()
        msg['From'] = FROM_EMAIL
        msg['To'] = to
        msg['Subject'] = subject

        if cc:
            msg['Cc'] = cc

        # Attach body
        mime_type = 'html' if html else 'plain'
        msg.attach(MIMEText(body, mime_type, 'utf-8'))

        # Attach file
        with open(attachment_file, 'rb') as f:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(f.read())
            encoders.encode_base64(part)
            part.add_header(
                'Content-Disposition',
                f'attachment; filename= {attachment_file.name}'
            )
            msg.attach(part)

        # Send via SMTP
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASSWORD)

            recipients = [to]
            if cc:
                recipients.extend([email.strip() for email in cc.split(',')])

            server.sendmail(FROM_EMAIL, recipients, msg.as_string())

        # Log success
        _log_email_sent(to, f"{subject} (with {attachment_file.name})", True)

        return {
            "success": True,
            "message": f"Email with attachment sent successfully to {to}",
            "subject": subject,
            "attachment": attachment_file.name,
            "timestamp": datetime.now().isoformat()
        }

    except Exception as e:
        error_msg = str(e)
        _log_email_sent(to, subject, False, error_msg)
        return {
            "success": False,
            "error": error_msg,
            "message": f"Email not sent - {error_msg}"
        }


@mcp.tool(
    name="get_email_audit_log",
    description="Retrieve email sending audit log. Use when user wants to see email history or check if emails were sent."
)
def get_email_audit_log(limit: int = 10) -> dict:
    """
    Get recent email sending audit log entries.

    Args:
        limit: Maximum number of recent entries to return (default: 10)

    Returns:
        dict with audit log entries
    """
    try:
        if not AUDIT_LOG_PATH.exists():
            return {
                "success": True,
                "count": 0,
                "entries": [],
                "message": "No emails sent yet"
            }

        # Read last N lines from audit log
        with open(AUDIT_LOG_PATH, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        # Parse JSON entries
        entries = []
        for line in lines[-limit:]:
            try:
                entries.append(json.loads(line.strip()))
            except json.JSONDecodeError:
                continue

        return {
            "success": True,
            "count": len(entries),
            "entries": entries,
            "message": f"Retrieved {len(entries)} audit log entries"
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": f"Failed to retrieve audit log: {e}"
        }


# Export for ASGI/HTTP (FastMCP streamable pattern)
mcp_app = mcp.streamable_http_app()


if __name__ == "__main__":
    print("✅ Email MCP Server initialized")
    print(f"   SMTP Server: {SMTP_SERVER}:{SMTP_PORT}")
    print(f"   From Email: {FROM_EMAIL}")
    print(f"   Audit Log: {AUDIT_LOG_PATH}")
    print("\nAvailable Tools:")
    print("  - send_email: Send basic email")
    print("  - send_email_with_attachment: Send email with file")
    print("  - get_email_audit_log: View email history")
    print("\nServer ready for HTTP requests")
