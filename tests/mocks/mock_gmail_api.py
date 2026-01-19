"""
Mock Gmail API for testing without real credentials.

Provides message list, get, create draft, and send functionality.
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
import base64


@dataclass
class MockGmailMessage:
    """Mock Gmail message."""
    id: str
    thread_id: str
    subject: str
    sender: str
    to: List[str]
    body: str
    date: str
    labels: List[str] = field(default_factory=lambda: ["INBOX"])
    attachments: List[Dict[str, Any]] = field(default_factory=list)
    read: bool = False

    def to_api_format(self) -> Dict[str, Any]:
        """Convert to Gmail API format."""
        headers = [
            {"name": "From", "value": self.sender},
            {"name": "To", "value": ", ".join(self.to)},
            {"name": "Subject", "value": self.subject},
            {"name": "Date", "value": self.date},
        ]

        # Encode body
        encoded_body = base64.urlsafe_b64encode(self.body.encode()).decode()

        return {
            "id": self.id,
            "threadId": self.thread_id,
            "labelIds": self.labels,
            "snippet": self.body[:100],
            "payload": {
                "headers": headers,
                "body": {
                    "data": encoded_body
                },
                "parts": [
                    {
                        "mimeType": "text/plain",
                        "body": {"data": encoded_body}
                    }
                ] if self.attachments else []
            }
        }


@dataclass
class MockGmailDraft:
    """Mock Gmail draft."""
    id: str
    message: MockGmailMessage

    def to_api_format(self) -> Dict[str, Any]:
        """Convert to Gmail API format."""
        return {
            "id": self.id,
            "message": self.message.to_api_format()
        }


class MockGmailAPI:
    """Mock Gmail API client."""

    def __init__(self):
        self.messages: List[MockGmailMessage] = []
        self.drafts: List[MockGmailDraft] = []
        self.sent_messages: List[MockGmailMessage] = []
        self._next_id = 1
        self._api_calls: List[Dict[str, Any]] = []
        self._rate_limit_count = 0
        self._rate_limit_window_start = datetime.now()

    def _generate_id(self) -> str:
        """Generate unique ID."""
        msg_id = f"msg_{self._next_id:06d}"
        self._next_id += 1
        return msg_id

    def _log_api_call(self, method: str, **kwargs) -> None:
        """Log API call for testing."""
        self._api_calls.append({
            "method": method,
            "timestamp": datetime.now().isoformat(),
            **kwargs
        })

    def _check_rate_limit(self) -> None:
        """Check rate limiting (100 requests/minute)."""
        now = datetime.now()
        window_duration = (now - self._rate_limit_window_start).total_seconds()

        if window_duration > 60:
            # Reset window
            self._rate_limit_count = 0
            self._rate_limit_window_start = now

        self._rate_limit_count += 1

        if self._rate_limit_count > 100:
            raise Exception("Rate limit exceeded: 100 requests per minute")

    def list_messages(
        self,
        query: Optional[str] = None,
        max_results: int = 10,
        label_ids: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """List messages."""
        self._check_rate_limit()
        self._log_api_call("list_messages", query=query, max_results=max_results)

        # Filter messages
        filtered = self.messages

        if label_ids:
            filtered = [m for m in filtered if any(l in m.labels for l in label_ids)]

        if query:
            # Simple query parsing
            query_lower = query.lower()
            filtered = [
                m for m in filtered
                if query_lower in m.subject.lower() or query_lower in m.body.lower()
            ]

        # Limit results
        filtered = filtered[:max_results]

        return {
            "messages": [{"id": m.id, "threadId": m.thread_id} for m in filtered],
            "resultSizeEstimate": len(filtered)
        }

    def get_message(self, message_id: str, format: str = "full") -> Dict[str, Any]:
        """Get message by ID."""
        self._check_rate_limit()
        self._log_api_call("get_message", message_id=message_id, format=format)

        for message in self.messages:
            if message.id == message_id:
                return message.to_api_format()

        raise Exception(f"Message not found: {message_id}")

    def create_draft(
        self,
        subject: str,
        body: str,
        to: List[str],
        attachments: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """Create draft."""
        self._check_rate_limit()
        self._log_api_call("create_draft", subject=subject, to=to)

        draft_id = self._generate_id()
        message = MockGmailMessage(
            id=self._generate_id(),
            thread_id=self._generate_id(),
            subject=subject,
            sender="me@company.com",
            to=to,
            body=body,
            date=datetime.now().isoformat(),
            labels=["DRAFT"],
            attachments=attachments or []
        )

        draft = MockGmailDraft(id=draft_id, message=message)
        self.drafts.append(draft)

        return draft.to_api_format()

    def send_draft(self, draft_id: str) -> Dict[str, Any]:
        """Send draft."""
        self._check_rate_limit()
        self._log_api_call("send_draft", draft_id=draft_id)

        for draft in self.drafts:
            if draft.id == draft_id:
                # Move to sent
                draft.message.labels = ["SENT"]
                self.sent_messages.append(draft.message)
                self.drafts.remove(draft)

                return {
                    "id": draft.message.id,
                    "threadId": draft.message.thread_id,
                    "labelIds": ["SENT"]
                }

        raise Exception(f"Draft not found: {draft_id}")

    def send_direct(
        self,
        subject: str,
        body: str,
        to: List[str],
        attachments: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """Send email directly."""
        self._check_rate_limit()
        self._log_api_call("send_direct", subject=subject, to=to)

        message = MockGmailMessage(
            id=self._generate_id(),
            thread_id=self._generate_id(),
            subject=subject,
            sender="me@company.com",
            to=to,
            body=body,
            date=datetime.now().isoformat(),
            labels=["SENT"],
            attachments=attachments or []
        )

        self.sent_messages.append(message)

        return {
            "id": message.id,
            "threadId": message.thread_id,
            "labelIds": ["SENT"]
        }

    def add_test_message(self, message: MockGmailMessage) -> None:
        """Add test message to inbox."""
        self.messages.append(message)

    def get_api_calls(self) -> List[Dict[str, Any]]:
        """Get all API calls (for testing)."""
        return self._api_calls

    def reset(self) -> None:
        """Reset all data."""
        self.messages.clear()
        self.drafts.clear()
        self.sent_messages.clear()
        self._api_calls.clear()
        self._next_id = 1
        self._rate_limit_count = 0


def create_test_message(
    subject: str,
    body: str,
    sender: str = "test@example.com",
    urgent: bool = False
) -> MockGmailMessage:
    """Create test message."""
    labels = ["INBOX"]
    if urgent:
        labels.append("IMPORTANT")

    return MockGmailMessage(
        id=f"msg_{datetime.now().timestamp()}",
        thread_id=f"thread_{datetime.now().timestamp()}",
        subject=subject,
        sender=sender,
        to=["me@company.com"],
        body=body,
        date=datetime.now().isoformat(),
        labels=labels
    )


# Mock Gmail service builder
def build_mock_gmail_service() -> MockGmailAPI:
    """Build mock Gmail service."""
    return MockGmailAPI()
