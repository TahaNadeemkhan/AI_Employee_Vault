"""
Mock Playwright for WhatsApp Watcher testing.

Provides DOM simulation, state storage, and QR code detection without real browser.
"""

from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field
from pathlib import Path
import json


@dataclass
class MockElement:
    """Mock DOM element."""
    selector: str
    text: str = ""
    attributes: Dict[str, str] = field(default_factory=dict)
    visible: bool = True

    def text_content(self) -> str:
        """Get text content."""
        return self.text

    def get_attribute(self, name: str) -> Optional[str]:
        """Get attribute value."""
        return self.attributes.get(name)

    def is_visible(self) -> bool:
        """Check if element is visible."""
        return self.visible


@dataclass
class MockMessage:
    """Mock WhatsApp message."""
    id: str
    sender: str
    text: str
    timestamp: str
    chat_id: str
    read: bool = False


class MockPage:
    """Mock Playwright page."""

    def __init__(self, session_valid: bool = True):
        self.session_valid = session_valid
        self.messages: List[MockMessage] = []
        self.navigations: List[str] = []
        self._elements: Dict[str, MockElement] = {}

    def goto(self, url: str) -> None:
        """Navigate to URL."""
        self.navigations.append(url)

    def query_selector(self, selector: str) -> Optional[MockElement]:
        """Find single element."""
        return self._elements.get(selector)

    def query_selector_all(self, selector: str) -> List[MockElement]:
        """Find all matching elements."""
        return [el for sel, el in self._elements.items() if sel.startswith(selector)]

    def wait_for_selector(self, selector: str, timeout: int = 30000) -> Optional[MockElement]:
        """Wait for element to appear."""
        return self.query_selector(selector)

    def add_element(self, selector: str, element: MockElement) -> None:
        """Add mock element to page."""
        self._elements[selector] = element

    def add_message(self, message: MockMessage) -> None:
        """Add mock message to page."""
        self.messages.append(message)
        # Add message element to DOM
        msg_selector = f'div[data-id="{message.id}"]'
        self.add_element(msg_selector, MockElement(
            selector=msg_selector,
            text=message.text,
            attributes={"data-id": message.id, "data-sender": message.sender}
        ))


class MockBrowserContext:
    """Mock browser context with session storage."""

    def __init__(self, user_data_dir: Optional[Path] = None, session_valid: bool = True):
        self.user_data_dir = user_data_dir
        self.session_valid = session_valid
        self.pages: List[MockPage] = []
        self._storage_state: Dict[str, Any] = {}
        self._setup_template: Optional[callable] = None

    def new_page(self) -> MockPage:
        """Create new page with session state."""
        page = MockPage(session_valid=self.session_valid)
        self.pages.append(page)

        # Apply session-based element setup
        if self._setup_template:
            self._setup_template(page)

        return page

    def set_page_setup(self, setup_func: callable) -> None:
        """Set function to setup new pages with elements."""
        self._setup_template = setup_func

    def storage_state(self, path: Optional[str] = None) -> Dict[str, Any]:
        """Get or save storage state."""
        state = {
            "cookies": [],
            "origins": [{"origin": "https://web.whatsapp.com", "localStorage": []}]
        }

        if path and self.user_data_dir:
            # Save state to file
            state_path = Path(path)
            state_path.parent.mkdir(parents=True, exist_ok=True)
            with open(state_path, 'w') as f:
                json.dump(state, f)

        return state

    async def close(self) -> None:
        """Close context."""
        self.pages.clear()


class MockBrowser:
    """Mock Playwright browser."""

    def __init__(self):
        self.contexts: List[MockBrowserContext] = []

    def new_context(self, storage_state: Optional[str] = None) -> MockBrowserContext:
        """Create new context."""
        context = MockBrowserContext()

        if storage_state and Path(storage_state).exists():
            # Load state from file
            with open(storage_state, 'r') as f:
                context._storage_state = json.load(f)

        self.contexts.append(context)
        return context

    async def close(self) -> None:
        """Close browser."""
        for context in self.contexts:
            await context.close()
        self.contexts.clear()


class MockPlaywright:
    """Mock Playwright instance."""

    def __init__(self, session_valid: bool = True):
        self.session_valid = session_valid
        self.chromium = self

    def launch(self, headless: bool = True, **kwargs) -> MockBrowser:
        """Launch browser."""
        return MockBrowser()

    def launch_persistent_context(
        self,
        user_data_dir: str,
        headless: bool = True,
        **kwargs
    ) -> MockBrowserContext:
        """Launch persistent context."""
        return MockBrowserContext(
            user_data_dir=Path(user_data_dir),
            session_valid=self.session_valid
        )


# Simulated WhatsApp DOM selectors
WHATSAPP_SELECTORS = {
    "qr_code": 'canvas[aria-label="Scan me!"]',  # QR code indicates session expired
    "chat_list": 'div[data-testid="chat-list"]',
    "message_list": 'div[data-testid="conversation-panel-messages"]',
    "unread_messages": 'span[data-testid="unread-count"]',
    "message_text": 'span[data-testid="message-text"]',
}


def create_mock_whatsapp_session(valid: bool = True) -> MockBrowserContext:
    """
    Create mock WhatsApp session.

    Args:
        valid: If True, simulates valid session. If False, shows QR code.

    Returns:
        MockBrowserContext with WhatsApp page setup
    """
    context = MockBrowserContext(session_valid=valid)

    # Define setup function that will be applied to all new pages
    def setup_page(page: MockPage):
        if not valid:
            # Add QR code element (session expired)
            qr_element = MockElement(
                selector=WHATSAPP_SELECTORS["qr_code"],
                attributes={"aria-label": "Scan me!"},
                visible=True
            )
            page.add_element(WHATSAPP_SELECTORS["qr_code"], qr_element)
        else:
            # Add chat list element (session valid)
            chat_list = MockElement(
                selector=WHATSAPP_SELECTORS["chat_list"],
                visible=True
            )
            page.add_element(WHATSAPP_SELECTORS["chat_list"], chat_list)

    # Set page setup template
    context.set_page_setup(setup_page)

    return context


def add_mock_messages(page: MockPage, messages: List[Dict[str, Any]]) -> None:
    """
    Add mock messages to page.

    Args:
        page: MockPage instance
        messages: List of message dictionaries
    """
    for msg_data in messages:
        message = MockMessage(
            id=msg_data["id"],
            sender=msg_data["sender"],
            text=msg_data["text"],
            timestamp=msg_data["timestamp"],
            chat_id=msg_data["chat_id"],
            read=msg_data.get("read", False)
        )
        page.add_message(message)
