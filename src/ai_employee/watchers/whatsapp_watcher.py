#!/usr/bin/env python3
# whatsapp_watcher.py - WhatsApp Watcher using BaseWatcher pattern
"""
WhatsApp Watcher - Monitors WhatsApp Web for messages with urgent keywords
Inherits from BaseWatcher ABC pattern (Silver Tier requirement)
Uses Playwright for browser automation
"""

import logging
import os
from pathlib import Path
from datetime import datetime
from ai_employee.core.base_watcher import BaseWatcher
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
import json

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Urgent keywords to monitor
URGENT_KEYWORDS = [
    # General urgency
    'urgent', 'asap', 'emergency', 'critical', 'important', 'immediately',
    'deadline', 'today', 'now', 'hurry', 'fast', 'quick', 'priority',

    # Banking & Payments
    'payment', 'pay', 'paid', 'money', 'cash', 'fund', 'transfer',
    'transaction', 'debit', 'credit', 'bank', 'account', 'balance',
    'invoice', 'bill', 'receipt', 'fee', 'charge', 'cost', 'amount',
    'send money', 'receive money', 'bank transfer', 'wallet', 'transaction',
    'atm', 'cheque', 'check', 'deposit', 'withdrawal', 'loan',

    # Issues & Help
    'help', 'issue', 'problem', 'error', 'failed', 'failure',
    'blocked', 'suspended', 'rejected', 'declined', 'pending',

    # Work & Business
    'meeting', 'deadline', 'due', 'urgent meeting', 'emergency',
    'approval', 'client', 'customer', 'urgent message',

    # Alerts
    'alert', 'notification', 'warning', 'attention', 'notice',
    'verify', 'confirm', 'authentication'
]


class WhatsAppWatcher(BaseWatcher):
    """Watches WhatsApp Web for messages with urgent keywords"""

    def __init__(self, vault_path: str, session_path: str = './whatsapp_session'):
        super().__init__(vault_path, check_interval=180)  # Check every 3 minutes
        self.session_path = Path(session_path)
        self.session_path.mkdir(parents=True, exist_ok=True)
        self.processed_messages = set()
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None

    def _init_browser(self):
        """Initialize Playwright browser with persistent session"""
        if not self.playwright:
            self.playwright = sync_playwright().start()
            self.logger.info('🌐 Initializing Playwright browser...')

            # More realistic User-Agent for WhatsApp detection bypass
            realistic_user_agent = (
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                'AppleWebKit/537.36 (KHTML, like Gecko) '
                'Chrome/131.0.0.0 Safari/537.36'
            )

            # Launch browser with anti-detection arguments
            self.browser = self.playwright.chromium.launch(
                headless=False,  # Set to True for production
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--disable-dev-shm-usage',
                    '--no-sandbox',
                    '--disable-setuid-sandbox',
                    '--disable-infobars',
                    '--window-size=1920,1080',
                    '--disable-extensions',
                    '--disable-gpu',
                    '--disable-web-security',
                    '--disable-features=IsolateOrigins,site-per-process'
                ]
            )

            state_file = self.session_path / 'state.json'
            if state_file.exists():
                self.logger.info(f'📂 Loading session from {state_file}')
                storage_state = str(state_file)
            else:
                self.logger.info('📂 No existing session file found')
                storage_state = None

            self.context = self.browser.new_context(
                storage_state=storage_state,
                user_agent=realistic_user_agent,
                viewport={'width': 1920, 'height': 1080},
                locale='en-US',
                timezone_id='America/New_York',
                permissions=['geolocation'],
                ignore_https_errors=True
            )

            self.page = self.context.new_page()

            # Remove webdriver property to avoid detection
            self.page.add_init_script("""
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined
                });
            """)

            self.logger.info('✅ Browser initialized')

    def _login_whatsapp(self):
        """Navigate to WhatsApp Web and handle login"""
        try:
            self.logger.info('📱 Navigating to WhatsApp Web...')
            self.page.goto('https://web.whatsapp.com/', timeout=60000)
            self.logger.info('✅ Page loaded')

            # Wait for page to stabilize
            self.page.wait_for_timeout(2000)

            # Check if already logged in
            try:
                self.logger.info('🔍 Checking if already logged in...')
                self.page.wait_for_selector('[data-testid="chat-list"]', timeout=10000)
                self.logger.info('✅ Already logged in to WhatsApp')
                return True
            except PlaywrightTimeout:
                self.logger.info('⏳ Not logged in yet, waiting for QR code scan...')

            # Wait for QR code scan
            self.logger.info('📷 Please scan QR code to login...')
            self.logger.info('⏱️  Waiting up to 2 minutes for login...')

            # Wait for chat list to appear (login successful)
            try:
                # Try multiple selectors for better detection
                self.page.wait_for_selector('[data-testid="chat-list"], [data-testid="intro"]', timeout=120000, state='visible')
                self.logger.info('✅ WhatsApp login successful')

                # Wait a bit more for page to fully load
                self.page.wait_for_timeout(3000)

                # Save session state
                self.context.storage_state(path=str(self.session_path / 'state.json'))
                self.logger.info('💾 Session saved')
                return True
            except PlaywrightTimeout:
                # Check if we're already logged in but selector is different
                current_url = self.page.url
                self.logger.info(f'🔍 Current URL: {current_url}')
                if 'web.whatsapp.com' in current_url:
                    self.logger.info('✅ WhatsApp appears to be logged in (URL check)')
                    self.page.wait_for_timeout(2000)
                    self.context.storage_state(path=str(self.session_path / 'state.json'))
                    self.logger.info('💾 Session saved')
                    return True
                else:
                    self.logger.error(f'❌ Unexpected URL: {current_url}')
                    raise

        except PlaywrightTimeout:
            self.logger.error('❌ Login timeout - QR code not scanned in time')
            return False
        except Exception as e:
            self.logger.error(f'❌ Login error: {e}')
            import traceback
            self.logger.error(f'Traceback: {traceback.format_exc()}')
            return False

    def check_for_updates(self) -> list:
        """Return list of new messages with urgent keywords"""
        try:
            self.logger.info('🔍 Starting check for updates...')

            # Initialize browser if needed
            if not self.page:
                self.logger.info('🌐 Browser not initialized, initializing now...')
                self._init_browser()
                self.logger.info('🔐 Logging into WhatsApp...')
                if not self._login_whatsapp():
                    self.logger.error('❌ Login failed')
                    return []
            else:
                self.logger.info('✅ Browser already initialized')

            self.logger.info('🔄 Reloading page to get latest messages...')
            # Refresh page to get latest messages
            self.page.reload(timeout=30000)

            # Wait for page to settle after reload
            self.logger.info('⏳ Waiting for page to settle...')
            self.page.wait_for_timeout(5000)

            # Wait for chats to load - try multiple selectors
            self.logger.info('⏳ Waiting for chat list to load...')
            chat_list_loaded = False
            for attempt in range(3):  # Try 3 times
                try:
                    # Try multiple possible selectors
                    selectors_to_try = [
                        '[data-testid="chat-list"]',
                        '[data-testid="conversation-panel-header"]',
                        'div[role="main"]',
                        '#side'
                    ]

                    for selector in selectors_to_try:
                        try:
                            self.logger.info(f'   Trying selector: {selector}')
                            self.page.wait_for_selector(selector, timeout=5000, state='visible')
                            self.logger.info(f'✅ Found element with selector: {selector}')
                            chat_list_loaded = True
                            break
                        except PlaywrightTimeout:
                            continue

                    if chat_list_loaded:
                        break

                    # If no selector found, wait and retry
                    self.logger.warning(f'Attempt {attempt + 1} failed, waiting and retrying...')
                    self.page.wait_for_timeout(3000)
                    # Navigate again if needed
                    self.page.goto('https://web.whatsapp.com/', timeout=30000)
                    self.page.wait_for_timeout(3000)

                except Exception as e:
                    self.logger.warning(f'Attempt {attempt + 1} error: {e}')
                    self.page.wait_for_timeout(2000)

            if not chat_list_loaded:
                self.logger.warning('⚠️  Could not find chat list selector, but continuing anyway...')
                # Try to proceed anyway - maybe we can still find elements

            self.logger.info('✅ Page ready for scanning')

            # Get all unread chat elements
            self.logger.info('📬 Looking for unread messages...')
            unread_chats = self.page.query_selector_all('[data-testid="cell-frame-container"] [aria-label*="unread"]')
            self.logger.info(f'📊 Found {len(unread_chats)} unread chats')

            # Also try alternative selectors for unread
            if not unread_chats:
                self.logger.info('Trying alternative unread selectors...')
                unread_chats = self.page.query_selector_all('[aria-label*="unread"], [data-testid="unread-badge"]')
                self.logger.info(f'📊 Found {len(unread_chats)} unread with alternative selectors')

            new_messages = []

            for i, chat_elem in enumerate(unread_chats[:10], 1):  # Limit to 10 most recent
                try:
                    self.logger.info(f'📋 Checking chat {i}/{min(10, len(unread_chats))}...')

                    # Click on chat to open
                    chat_elem.click()
                    self.page.wait_for_timeout(1000)  # Wait for messages to load

                    # Get chat title (contact/group name) - Multiple selectors
                    chat_title = 'Unknown'
                    title_selectors = [
                        '[data-testid="conversation-info-header-chat-title"]',
                        'header span[title]',
                        'header div[role="button"] span',
                        'div[data-testid="conversation-panel-wrapper"] header span'
                    ]
                    for selector in title_selectors:
                        try:
                            title_elem = self.page.query_selector(selector)
                            if title_elem:
                                chat_title = title_elem.inner_text() or title_elem.get_attribute('title')
                                if chat_title and chat_title != 'Unknown':
                                    break
                        except:
                            continue

                    # Get all messages in current chat - Try multiple selectors
                    message_elems = []
                    message_selectors = [
                        'div[data-testid="msg-container"]',  # Original selector
                        'div[class*="message-"]',             # Class-based
                        '.message-in, .message-out',          # Old classes
                        'div[role="row"]',                    # Role-based
                        'div.focusable-list-item'             # New structure
                    ]

                    for selector in message_selectors:
                        try:
                            message_elems = self.page.query_selector_all(selector)
                            if message_elems and len(message_elems) > 0:
                                self.logger.info(f'   ✅ Found {len(message_elems)} messages using selector: {selector}')
                                break
                        except:
                            continue

                    self.logger.info(f'   💬 Total messages in chat "{chat_title}": {len(message_elems)}')

                    # Check last 5 messages for urgent keywords
                    for msg_elem in message_elems[-5:]:
                        try:
                            # Try multiple ways to extract text
                            msg_text = ''
                            text_selectors = [
                                'span[class*="copyable-text"]',
                                'div[class*="_11JPr"]',
                                'span.selectable-text',
                                'div.copyable-text'
                            ]

                            for text_selector in text_selectors:
                                try:
                                    text_elem = msg_elem.query_selector(text_selector)
                                    if text_elem:
                                        msg_text = text_elem.inner_text()
                                        if msg_text:
                                            break
                                except:
                                    continue

                            # Fallback to whole element text
                            if not msg_text:
                                msg_text = msg_elem.inner_text()

                            msg_text = msg_text.lower()

                            # Skip if no text found
                            if not msg_text or len(msg_text) < 3:
                                continue

                            msg_id = f"{chat_title}-{hash(msg_text)}"

                            # Skip if already processed
                            if msg_id in self.processed_messages:
                                continue

                            # Check for urgent keywords
                            if any(keyword in msg_text for keyword in URGENT_KEYWORDS):
                                # Get timestamp if available
                                time_elem = msg_elem.query_selector('[data-testid="msg-meta"]')
                                msg_time = time_elem.inner_text() if time_elem else 'Unknown time'

                                new_messages.append({
                                    'id': msg_id,
                                    'chat': chat_title,
                                    'text': msg_text,  # Use extracted text, not raw element
                                    'time': msg_time,
                                    'matched_keywords': [kw for kw in URGENT_KEYWORDS if kw in msg_text]
                                })

                                self.processed_messages.add(msg_id)
                                self.logger.info(f'🚨 Urgent message detected from: {chat_title}')
                                self.logger.info(f'   Message preview: {msg_text[:50]}...')

                        except Exception as msg_error:
                            self.logger.debug(f'   Skipping message due to error: {msg_error}')
                            continue

                except Exception as e:
                    self.logger.error(f'❌ Error processing chat: {e}')
                    import traceback
                    self.logger.error(f'Traceback: {traceback.format_exc()}')
                    continue

            self.logger.info(f'✅ Check complete. Found {len(new_messages)} urgent messages')
            return new_messages

        except Exception as e:
            self.logger.error(f'❌ Error checking WhatsApp: {e}')
            import traceback
            self.logger.error(f'Full error: {traceback.format_exc()}')
            return []

    def create_action_file(self, item) -> Path:
        """Create markdown file in Needs_Action from WhatsApp message"""
        try:
            chat_name = item['chat']
            msg_text = item['text']
            msg_time = item['time']
            keywords = item['matched_keywords']

            # Create safe filename
            safe_chat = "".join(c for c in chat_name if c.isalnum() or c in (' ', '-', '_'))
            safe_chat = safe_chat[:30]
            timestamp = datetime.now().strftime('%Y%m%d-%H%M%S')
            filename = f"whatsapp-{timestamp}-{safe_chat}.md"

            dest = self.needs_action / filename

            # Create markdown content
            content = f"""# WhatsApp Message: {chat_name}

**From:** {chat_name}
**Time:** {msg_time}
**Received:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Priority:** 🚨 URGENT

---

## Message Content

{msg_text}

---

## Urgency Indicators

Detected urgent keywords: {', '.join(f'**{kw}**' for kw in keywords)}

---

## Suggested Actions

- [ ] Read message immediately
- [ ] Assess urgency level (critical/high/medium)
- [ ] Respond within 1 hour if critical
- [ ] Escalate if needed
- [ ] Mark as processed when complete

## Response Draft

[Draft your response here]

---

## Notes

[Add context or follow-up notes here]

---

*Captured by WhatsApp Watcher*
*Processed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
*Source: WhatsApp Web*
"""

            # Write to file
            dest.write_text(content, encoding='utf-8')

            self.logger.info(f'✅ Created action file: {filename}')
            self.logger.info(f'   From: {chat_name}')
            self.logger.info(f'   Keywords: {", ".join(keywords)}')

            return dest

        except Exception as e:
            self.logger.error(f'❌ Failed to create action file: {e}')
            raise

    def cleanup(self):
        """Clean up browser resources"""
        if self.page:
            self.page.close()
        if self.context:
            self.context.close()
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
        self.logger.info('🧹 Browser cleanup complete')

    def run(self):
        """Override base run method with better logging"""
        import time

        self.logger.info(f'🚀 Starting {self.__class__.__name__}')
        self.logger.info('⏳ Waiting for WhatsApp to fully load before starting checks...')

        # Initial wait after login to let WhatsApp fully load
        time.sleep(5)  # Wait 5 seconds after login

        iteration = 0
        while True:
            try:
                iteration += 1
                self.logger.info(f'🔄 =====================================')
                self.logger.info(f'🔄 Check #{iteration} starting...')
                items = self.check_for_updates()
                if items:
                    self.logger.info(f'📨 Found {len(items)} new urgent messages')
                    for item in items:
                        self.create_action_file(item)
                else:
                    self.logger.info('✓ No new urgent messages found')

                self.logger.info(f'⏰ Next check in {self.check_interval} seconds ({self.check_interval//60} minutes)')
                self.logger.info(f'🔄 =====================================')
            except KeyboardInterrupt:
                self.logger.info('⏹️  Received interrupt signal')
                raise
            except Exception as e:
                self.logger.error(f'❌ Error in main loop: {e}')
                import traceback
                self.logger.error(f'Full traceback: {traceback.format_exc()}')

            time.sleep(self.check_interval)


def main():
    """Main entry point for WhatsApp watcher"""
    import sys
    from dotenv import load_dotenv

    # Load environment variables
    load_dotenv()

    vault_path = os.getenv('VAULT_PATH', Path(__file__).parent)
    session_path = os.getenv('WHATSAPP_SESSION_PATH', './whatsapp_session')

    logger = logging.getLogger('WhatsAppWatcher')
    logger.info('🚀 Starting WhatsApp Watcher (Silver Tier)')
    logger.info(f'   Vault: {vault_path}')
    logger.info(f'   Session: {session_path}')
    logger.info(f'   Monitoring keywords: {", ".join(URGENT_KEYWORDS)}')

    watcher = None
    try:
        watcher = WhatsAppWatcher(vault_path, session_path)
        watcher.run()
    except KeyboardInterrupt:
        logger.info('⏹️  WhatsApp Watcher stopped by user')
        if watcher:
            watcher.cleanup()
        sys.exit(0)
    except Exception as e:
        logger.error(f'❌ Fatal error: {e}')
        if watcher:
            watcher.cleanup()
        sys.exit(1)


if __name__ == '__main__':
    main()
