import pytest
from unittest.mock import MagicMock, patch
from ai_employee.watchers.whatsapp_watcher import WhatsAppWatcher

@pytest.fixture
def mock_playwright():
    with patch('ai_employee.watchers.whatsapp_watcher.sync_playwright') as mock:
        yield mock

def test_whatsapp_initialization(tmp_path):
    """Test WhatsApp watcher initialization with session path."""
    vault_path = tmp_path / "vault"
    session_path = tmp_path / "session"
    
    watcher = WhatsAppWatcher(str(vault_path), str(session_path))
    
    assert watcher.vault_path == vault_path
    assert watcher.session_path == session_path
    assert "urgent" in watcher.keywords

@patch('ai_employee.watchers.whatsapp_watcher.WhatsAppWatcher.create_action_file')
def test_check_for_updates_mock(mock_create_action, mock_playwright, tmp_path):
    """
    Mock test for check_for_updates logic.
    Since we can't spin up a real browser in unit tests easily, we mock the page interactions.
    """
    watcher = WhatsAppWatcher(str(tmp_path), str(tmp_path / "session"))
    
    # Mock Playwright start()
    mock_p = MagicMock()
    mock_playwright.return_value.start.return_value = mock_p
    
    # Mock browser and page
    mock_context = MagicMock()
    mock_p.chromium.launch_persistent_context.return_value = mock_context
    mock_page = MagicMock()
    mock_context.pages = [mock_page]
    
    # Mock unread chat element
    mock_chat = MagicMock()
    mock_chat.inner_text.return_value = "Client A"
    
    # Mock message element
    mock_msg = MagicMock()
    mock_msg.inner_text.return_value = "Hey, this is urgent invoice request"
    # Mock query_selector for text extraction inside message
    mock_text_elem = MagicMock()
    mock_text_elem.inner_text.return_value = "Hey, this is urgent invoice request"
    mock_msg.query_selector.return_value = mock_text_elem
    
    # Setup selector side_effect
    # 1. Unread chats
    # 2. Messages in chat (multiple selector tries, so we need enough returns)
    def selector_side_effect(selector):
        if 'unread' in selector:
            return [mock_chat]
        if 'msg-container' in selector or 'message-' in selector or 'role="row"' in selector:
            return [mock_msg]
        return []

    mock_page.query_selector_all.side_effect = selector_side_effect
    
    # Run the check
    messages = watcher.check_for_updates()
    
    # Assertions
    mock_p.chromium.launch_persistent_context.assert_called_once()
    mock_page.goto.assert_called_with('https://web.whatsapp.com/', timeout=60000)
    assert len(messages) == 1
    assert messages[0]['text'] == "hey, this is urgent invoice request"
