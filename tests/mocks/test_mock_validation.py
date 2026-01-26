"""
Validation tests for mock infrastructure.

These tests verify that all mocks return expected structures
and work correctly without external API calls.
"""

import pytest
from pathlib import Path

from mocks.mock_playwright import (
    MockPlaywright,
    MockBrowserContext,
    create_mock_whatsapp_session,
    add_mock_messages,
    WHATSAPP_SELECTORS
)
from mocks.mock_gmail_api import (
    MockGmailAPI,
    build_mock_gmail_service,
    create_test_message
)
from mocks.mock_linkedin_api import (
    MockLinkedInAPI,
    build_mock_linkedin_client
)
from mocks.mock_mcp_server import (
    MockMCPServer,
    build_mock_mcp_server
)


class TestMockPlaywright:
    """Validate mock Playwright infrastructure."""

    def test_mock_playwright_creates_browser(self):
        """Test browser creation."""
        playwright = MockPlaywright(session_valid=True)
        browser = playwright.launch(headless=True)
        assert browser is not None
        assert len(browser.contexts) == 0

    def test_mock_persistent_context(self, tmp_path):
        """Test persistent context creation."""
        playwright = MockPlaywright(session_valid=True)
        user_data_dir = str(tmp_path / "session")

        context = playwright.launch_persistent_context(
            user_data_dir=user_data_dir,
            headless=True
        )

        assert context is not None
        assert context.user_data_dir == Path(user_data_dir)
        assert context.session_valid is True

    def test_valid_whatsapp_session(self):
        """Test valid WhatsApp session has chat list."""
        context = create_mock_whatsapp_session(valid=True)
        page = context.new_page()

        # Should have chat list (no QR code)
        chat_list = page.query_selector(WHATSAPP_SELECTORS["chat_list"])
        assert chat_list is not None
        assert chat_list.is_visible()

        # Should NOT have QR code
        qr_code = page.query_selector(WHATSAPP_SELECTORS["qr_code"])
        assert qr_code is None

    def test_expired_whatsapp_session(self):
        """Test expired session shows QR code."""
        context = create_mock_whatsapp_session(valid=False)
        page = context.new_page()

        # Should have QR code
        qr_code = page.query_selector(WHATSAPP_SELECTORS["qr_code"])
        assert qr_code is not None
        assert qr_code.is_visible()

    def test_mock_messages_added_to_page(self):
        """Test adding messages to page."""
        context = create_mock_whatsapp_session(valid=True)
        page = context.new_page()

        messages = [
            {
                "id": "msg_001",
                "sender": "+1-555-0100",
                "text": "Test message",
                "timestamp": "2026-01-19T10:00:00Z",
                "chat_id": "chat_001",
                "read": False
            }
        ]

        add_mock_messages(page, messages)

        assert len(page.messages) == 1
        assert page.messages[0].id == "msg_001"
        assert page.messages[0].text == "Test message"

    def test_storage_state_saved(self, tmp_path):
        """Test storage state can be saved."""
        context = MockBrowserContext(user_data_dir=tmp_path)

        state_path = str(tmp_path / "state.json")
        state = context.storage_state(path=state_path)

        assert Path(state_path).exists()
        assert "cookies" in state
        assert "origins" in state


class TestMockGmailAPI:
    """Validate mock Gmail API infrastructure."""

    def test_build_gmail_service(self):
        """Test Gmail service creation."""
        service = build_mock_gmail_service()
        assert isinstance(service, MockGmailAPI)
        assert len(service.messages) == 0
        assert len(service.drafts) == 0

    def test_list_messages_empty(self):
        """Test listing messages when inbox is empty."""
        service = build_mock_gmail_service()
        result = service.list_messages(max_results=10)

        assert "messages" in result
        assert len(result["messages"]) == 0
        assert result["resultSizeEstimate"] == 0

    def test_create_and_get_message(self):
        """Test creating and retrieving a message."""
        service = build_mock_gmail_service()

        # Create test message
        message = create_test_message(
            subject="Test Subject",
            body="Test body",
            sender="test@example.com",
            urgent=True
        )
        service.add_test_message(message)

        # List messages
        result = service.list_messages()
        assert len(result["messages"]) == 1

        # Get message
        msg_data = service.get_message(message.id)
        assert msg_data["id"] == message.id
        assert "payload" in msg_data
        assert "headers" in msg_data["payload"]

    def test_create_draft(self):
        """Test draft creation."""
        service = build_mock_gmail_service()

        draft = service.create_draft(
            subject="Test Draft",
            body="Draft body",
            to=["recipient@example.com"]
        )

        assert "id" in draft
        assert "message" in draft
        assert len(service.drafts) == 1

    def test_send_draft(self):
        """Test sending a draft."""
        service = build_mock_gmail_service()

        # Create draft
        draft = service.create_draft(
            subject="Test",
            body="Body",
            to=["test@example.com"]
        )

        # Send draft
        result = service.send_draft(draft["id"])

        assert "id" in result
        assert len(service.drafts) == 0
        assert len(service.sent_messages) == 1

    def test_send_direct(self):
        """Test sending email directly."""
        service = build_mock_gmail_service()

        result = service.send_direct(
            subject="Direct Email",
            body="Body",
            to=["test@example.com"]
        )

        assert "id" in result
        assert len(service.sent_messages) == 1

    def test_rate_limiting(self):
        """Test rate limiting (100 requests/minute)."""
        service = build_mock_gmail_service()

        # Should work for first 100 calls
        for i in range(100):
            service.list_messages()

        # 101st call should raise exception
        with pytest.raises(Exception, match="Rate limit exceeded"):
            service.list_messages()

    def test_api_call_logging(self):
        """Test API calls are logged."""
        service = build_mock_gmail_service()

        service.list_messages(query="test")
        service.create_draft("Subject", "Body", ["to@example.com"])

        calls = service.get_api_calls()
        assert len(calls) == 2
        assert calls[0]["method"] == "list_messages"
        assert calls[1]["method"] == "create_draft"


class TestMockLinkedInAPI:
    """Validate mock LinkedIn API infrastructure."""

    def test_build_linkedin_client(self):
        """Test LinkedIn client creation."""
        client = build_mock_linkedin_client()
        assert isinstance(client, MockLinkedInAPI)
        assert len(client.posts) == 0

    def test_create_post(self):
        """Test post creation."""
        client = build_mock_linkedin_client()

        result = client.create_post(
            text="Test LinkedIn post about AI automation!",
            author="me",
            visibility="PUBLIC"
        )

        assert "id" in result
        assert "created" in result
        assert result["status"] == "SUCCESS"
        assert len(client.posts) == 1

    def test_get_post(self):
        """Test retrieving a post."""
        client = build_mock_linkedin_client()

        # Create post
        result = client.create_post(text="Test post", author="me")
        post_id = result["id"]

        # Get post
        post = client.get_post(post_id)
        assert post["id"] == post_id
        assert "specificContent" in post
        assert "engagement" in post

    def test_list_posts(self):
        """Test listing posts."""
        client = build_mock_linkedin_client()

        # Create multiple posts
        client.create_post(text="Post 1", author="me")
        client.create_post(text="Post 2", author="me")
        client.create_post(text="Post 3", author="other")

        # List my posts
        result = client.list_posts(author="me", limit=10)
        assert len(result["elements"]) == 2
        assert result["paging"]["total"] == 2

    def test_delete_post(self):
        """Test deleting a post."""
        client = build_mock_linkedin_client()

        result = client.create_post(text="To be deleted")
        post_id = result["id"]

        delete_result = client.delete_post(post_id)
        assert delete_result["status"] == "SUCCESS"
        assert len(client.posts) == 0

    def test_rate_limiting(self):
        """Test rate limiting (100 posts per day)."""
        client = build_mock_linkedin_client()

        # Should work for first 100 posts
        for i in range(100):
            client.create_post(text=f"Post {i}")

        # 101st post should raise exception
        with pytest.raises(Exception, match="Rate limit exceeded"):
            client.create_post(text="Post 101")

    def test_engagement_simulation(self):
        """Test simulating engagement on posts."""
        client = build_mock_linkedin_client()

        result = client.create_post(text="Popular post")
        post_id = result["id"]

        client.simulate_engagement(post_id, likes=50, comments=10, shares=5)

        post = client.get_post(post_id)
        assert post["engagement"]["likes"] == 50
        assert post["engagement"]["comments"] == 10
        assert post["engagement"]["shares"] == 5


class TestMockMCPServer:
    """Validate mock MCP server infrastructure."""

    def test_build_mcp_server(self):
        """Test MCP server creation."""
        server = build_mock_mcp_server()
        assert isinstance(server, MockMCPServer)
        assert len(server.tools) == 6  # gmail x3, calendar x2, list

    def test_list_tools(self):
        """Test listing available tools."""
        server = build_mock_mcp_server()
        tools = server.list_tools()

        assert len(tools) == 6
        tool_names = [t["name"] for t in tools]
        assert "gmail.create_draft" in tool_names
        assert "gmail.send" in tool_names
        assert "calendar.create_event" in tool_names

    def test_health_check(self):
        """Test health check endpoint."""
        server = build_mock_mcp_server()
        health = server.health_check()

        assert health["status"] == "ok"
        assert health["tools"] == 6

    def test_gmail_create_draft(self):
        """Test Gmail draft creation via MCP."""
        server = build_mock_mcp_server()

        result = server.call_tool("gmail.create_draft", {
            "subject": "Test Subject",
            "body": "Test body",
            "to": ["recipient@example.com"]
        })

        assert result["status"] == "success"
        assert "draft_id" in result
        assert len(server._gmail_drafts) == 1

    def test_gmail_send_draft(self):
        """Test sending Gmail draft via MCP."""
        server = build_mock_mcp_server()

        # Create draft first
        draft_result = server.call_tool("gmail.create_draft", {
            "subject": "Test",
            "body": "Body",
            "to": ["test@example.com"]
        })
        draft_id = draft_result["draft_id"]

        # Send draft
        send_result = server.call_tool("gmail.send", {"draft_id": draft_id})

        assert send_result["status"] == "success"
        assert "message_id" in send_result
        assert len(server._gmail_drafts) == 0
        assert len(server._gmail_sent) == 1

    def test_gmail_send_direct(self):
        """Test sending Gmail directly via MCP."""
        server = build_mock_mcp_server()

        result = server.call_tool("gmail.send_direct", {
            "subject": "Direct Email",
            "body": "Body",
            "to": ["test@example.com"]
        })

        assert result["status"] == "success"
        assert "message_id" in result
        assert len(server._gmail_sent) == 1

    def test_calendar_create_event(self):
        """Test calendar event creation via MCP."""
        server = build_mock_mcp_server()

        result = server.call_tool("calendar.create_event", {
            "summary": "Team Meeting",
            "start": "2026-01-20T10:00:00Z",
            "end": "2026-01-20T11:00:00Z",
            "attendees": ["team@example.com"]
        })

        assert result["status"] == "success"
        assert "event_id" in result
        assert "event_url" in result
        assert len(server._calendar_events) == 1

    def test_calendar_list_events(self):
        """Test listing calendar events via MCP."""
        server = build_mock_mcp_server()

        # Create event first
        server.call_tool("calendar.create_event", {
            "summary": "Meeting",
            "start": "2026-01-20T10:00:00Z",
            "end": "2026-01-20T11:00:00Z"
        })

        # List events
        result = server.call_tool("calendar.list_events", {
            "time_min": "2026-01-20T00:00:00Z",
            "time_max": "2026-01-21T00:00:00Z"
        })

        assert result["status"] == "success"
        assert len(result["events"]) == 1

    def test_tool_not_found(self):
        """Test calling non-existent tool."""
        server = build_mock_mcp_server()

        result = server.call_tool("nonexistent.tool", {})

        assert result["status"] == "error"
        assert "Tool not found" in result["error"]

    def test_oauth_token_expiry(self):
        """Test OAuth token expiry handling."""
        from datetime import timedelta
        server = build_mock_mcp_server()

        # Expire token
        server._token_expires_at = server._token_expires_at - timedelta(hours=2)

        result = server.call_tool("gmail.create_draft", {
            "subject": "Test",
            "body": "Body",
            "to": ["test@example.com"]
        })

        assert result["status"] == "error"
        assert "401" in result["error"]

    def test_call_history_logging(self):
        """Test MCP calls are logged."""
        server = build_mock_mcp_server()

        server.call_tool("gmail.create_draft", {
            "subject": "Test",
            "body": "Body",
            "to": ["test@example.com"]
        })

        history = server.get_call_history()
        assert len(history) == 1
        assert history[0]["tool"] == "gmail.create_draft"
        assert history[0]["status"] == "success"
        assert "request_id" in history[0]


class TestMockInfrastructureIntegration:
    """Integration tests for mock infrastructure."""

    def test_all_mocks_can_be_reset(self):
        """Test all mocks have reset functionality."""
        gmail = build_mock_gmail_service()
        linkedin = build_mock_linkedin_client()
        mcp = build_mock_mcp_server()

        # Use mocks
        gmail.create_draft("Subject", "Body", ["test@example.com"])
        linkedin.create_post("Test post")
        mcp.call_tool("gmail.create_draft", {
            "subject": "Test",
            "body": "Body",
            "to": ["test@example.com"]
        })

        # Reset
        gmail.reset()
        linkedin.reset()
        mcp.reset()

        # Verify reset
        assert len(gmail.drafts) == 0
        assert len(gmail.get_api_calls()) == 0
        assert len(linkedin.posts) == 0
        assert len(mcp.get_call_history()) == 0

    def test_no_external_api_calls(self):
        """Verify mocks don't make external API calls."""
        # This is implicit in the design, but we verify by checking
        # that all operations complete without network access

        gmail = build_mock_gmail_service()
        linkedin = build_mock_linkedin_client()
        mcp = build_mock_mcp_server()
        playwright = MockPlaywright()

        # All operations should complete instantly (no network delay)
        import time
        start = time.time()

        gmail.list_messages()
        gmail.create_draft("Test", "Body", ["test@example.com"])
        linkedin.create_post("Test post")
        mcp.call_tool("gmail.send_direct", {
            "subject": "Test",
            "body": "Body",
            "to": ["test@example.com"]
        })
        browser = playwright.launch()

        elapsed = time.time() - start

        # Should complete in <100ms (no network calls)
        assert elapsed < 0.1, f"Operations took {elapsed}s, suggesting external calls"
