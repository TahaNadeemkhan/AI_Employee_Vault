"""
Mock MCP Server for testing Google Workspace tools without real credentials.
"""

from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from datetime import datetime
import uuid


@dataclass
class MockMCPTool:
    """Mock MCP tool definition."""
    name: str
    description: str
    input_schema: Dict[str, Any]


class MockMCPServer:
    """Mock MCP server for Google Workspace."""

    def __init__(self):
        self.tools = self._register_tools()
        self.call_history: List[Dict[str, Any]] = []
        self._gmail_drafts: List[Dict[str, Any]] = []
        self._gmail_sent: List[Dict[str, Any]] = []
        self._calendar_events: List[Dict[str, Any]] = []
        self._oauth_token = "mock_token_12345"
        self._token_expires_at = datetime.now()

    def _register_tools(self) -> Dict[str, MockMCPTool]:
        """Register available tools."""
        return {
            "gmail.create_draft": MockMCPTool(
                name="gmail.create_draft",
                description="Create a Gmail draft",
                input_schema={
                    "type": "object",
                    "properties": {
                        "subject": {"type": "string"},
                        "body": {"type": "string"},
                        "to": {"type": "array", "items": {"type": "string"}},
                        "attachments": {"type": "array", "items": {"type": "string"}}
                    },
                    "required": ["subject", "body", "to"]
                }
            ),
            "gmail.send": MockMCPTool(
                name="gmail.send",
                description="Send a Gmail draft",
                input_schema={
                    "type": "object",
                    "properties": {
                        "draft_id": {"type": "string"}
                    },
                    "required": ["draft_id"]
                }
            ),
            "gmail.send_direct": MockMCPTool(
                name="gmail.send_direct",
                description="Send email directly without draft",
                input_schema={
                    "type": "object",
                    "properties": {
                        "subject": {"type": "string"},
                        "body": {"type": "string"},
                        "to": {"type": "array", "items": {"type": "string"}},
                        "attachments": {"type": "array", "items": {"type": "string"}}
                    },
                    "required": ["subject", "body", "to"]
                }
            ),
            "gmail.list_messages": MockMCPTool(
                name="gmail.list_messages",
                description="List Gmail messages",
                input_schema={
                    "type": "object",
                    "properties": {
                        "query": {"type": "string"},
                        "max_results": {"type": "integer", "default": 10}
                    }
                }
            ),
            "calendar.create_event": MockMCPTool(
                name="calendar.create_event",
                description="Create a calendar event",
                input_schema={
                    "type": "object",
                    "properties": {
                        "summary": {"type": "string"},
                        "start": {"type": "string", "format": "date-time"},
                        "end": {"type": "string", "format": "date-time"},
                        "attendees": {"type": "array", "items": {"type": "string"}}
                    },
                    "required": ["summary", "start", "end"]
                }
            ),
            "calendar.list_events": MockMCPTool(
                name="calendar.list_events",
                description="List calendar events",
                input_schema={
                    "type": "object",
                    "properties": {
                        "time_min": {"type": "string", "format": "date-time"},
                        "time_max": {"type": "string", "format": "date-time"}
                    },
                    "required": ["time_min", "time_max"]
                }
            )
        }

    def _log_call(self, tool_name: str, params: Dict[str, Any], status: str, error: Optional[str] = None) -> str:
        """Log MCP call."""
        request_id = str(uuid.uuid4())
        self.call_history.append({
            "request_id": request_id,
            "tool": tool_name,
            "params": params,
            "status": status,
            "error": error,
            "timestamp": datetime.now().isoformat()
        })
        return request_id

    def _check_auth(self) -> None:
        """Check OAuth token validity."""
        if datetime.now() > self._token_expires_at:
            raise Exception("OAuth token expired (401)")

    def call_tool(self, tool_name: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Call MCP tool."""
        if tool_name not in self.tools:
            request_id = self._log_call(tool_name, params, "error", f"Tool not found: {tool_name}")
            return {
                "request_id": request_id,
                "status": "error",
                "error": f"Tool not found: {tool_name}"
            }

        try:
            self._check_auth()

            if tool_name == "gmail.create_draft":
                return self._create_gmail_draft(params)
            elif tool_name == "gmail.send":
                return self._send_gmail_draft(params)
            elif tool_name == "gmail.send_direct":
                return self._send_gmail_direct(params)
            elif tool_name == "gmail.list_messages":
                return self._list_gmail_messages(params)
            elif tool_name == "calendar.create_event":
                return self._create_calendar_event(params)
            elif tool_name == "calendar.list_events":
                return self._list_calendar_events(params)
            else:
                # Tool name matched but not implemented
                request_id = self._log_call(tool_name, params, "error", f"Tool not implemented: {tool_name}")
                return {
                    "request_id": request_id,
                    "status": "error",
                    "error": f"Tool not implemented: {tool_name}"
                }

        except Exception as e:
            request_id = self._log_call(tool_name, params, "error", str(e))
            return {
                "request_id": request_id,
                "status": "error",
                "error": str(e)
            }

    def _create_gmail_draft(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create Gmail draft."""
        draft_id = f"draft_{uuid.uuid4().hex[:8]}"
        draft = {
            "id": draft_id,
            "subject": params["subject"],
            "body": params["body"],
            "to": params["to"],
            "attachments": params.get("attachments", []),
            "created_at": datetime.now().isoformat()
        }
        self._gmail_drafts.append(draft)

        request_id = self._log_call("gmail.create_draft", params, "success")
        return {
            "request_id": request_id,
            "status": "success",
            "draft_id": draft_id
        }

    def _send_gmail_draft(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Send Gmail draft."""
        draft_id = params["draft_id"]
        draft = next((d for d in self._gmail_drafts if d["id"] == draft_id), None)

        if not draft:
            raise Exception(f"Draft not found: {draft_id}")

        # Move to sent
        sent_msg = {**draft, "sent_at": datetime.now().isoformat()}
        self._gmail_sent.append(sent_msg)
        self._gmail_drafts.remove(draft)

        request_id = self._log_call("gmail.send", params, "success")
        return {
            "request_id": request_id,
            "status": "success",
            "message_id": f"msg_{uuid.uuid4().hex[:8]}"
        }

    def _send_gmail_direct(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Send Gmail directly."""
        sent_msg = {
            "id": f"msg_{uuid.uuid4().hex[:8]}",
            "subject": params["subject"],
            "body": params["body"],
            "to": params["to"],
            "attachments": params.get("attachments", []),
            "sent_at": datetime.now().isoformat()
        }
        self._gmail_sent.append(sent_msg)

        request_id = self._log_call("gmail.send_direct", params, "success")
        return {
            "request_id": request_id,
            "status": "success",
            "message_id": sent_msg["id"]
        }

    def _list_gmail_messages(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """List Gmail messages."""
        request_id = self._log_call("gmail.list_messages", params, "success")
        return {
            "request_id": request_id,
            "status": "success",
            "messages": []  # Empty for mock
        }

    def _create_calendar_event(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create calendar event."""
        event_id = f"event_{uuid.uuid4().hex[:8]}"
        event = {
            "id": event_id,
            "summary": params["summary"],
            "start": params["start"],
            "end": params["end"],
            "attendees": params.get("attendees", []),
            "created_at": datetime.now().isoformat()
        }
        self._calendar_events.append(event)

        request_id = self._log_call("calendar.create_event", params, "success")
        return {
            "request_id": request_id,
            "status": "success",
            "event_id": event_id,
            "event_url": f"https://calendar.google.com/event?eid={event_id}"
        }

    def _list_calendar_events(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """List calendar events."""
        request_id = self._log_call("calendar.list_events", params, "success")
        return {
            "request_id": request_id,
            "status": "success",
            "events": self._calendar_events
        }

    def list_tools(self) -> List[Dict[str, Any]]:
        """List available tools."""
        return [
            {
                "name": tool.name,
                "description": tool.description,
                "input_schema": tool.input_schema
            }
            for tool in self.tools.values()
        ]

    def health_check(self) -> Dict[str, Any]:
        """Health check endpoint."""
        return {
            "status": "ok",
            "tools": len(self.tools),
            "uptime": "mock",
            "version": "1.0.0-mock"
        }

    def refresh_token(self) -> None:
        """Simulate OAuth token refresh."""
        from datetime import timedelta
        self._token_expires_at = datetime.now() + timedelta(hours=1)

    def get_call_history(self) -> List[Dict[str, Any]]:
        """Get all MCP calls (for testing)."""
        return self.call_history

    def reset(self) -> None:
        """Reset all data."""
        self._gmail_drafts.clear()
        self._gmail_sent.clear()
        self._calendar_events.clear()
        self.call_history.clear()


def build_mock_mcp_server() -> MockMCPServer:
    """Build mock MCP server."""
    return MockMCPServer()
