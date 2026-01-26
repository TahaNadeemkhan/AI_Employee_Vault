#!/usr/bin/env python3
"""
Gmail Watcher - Enterprise Edition (Bronze Tier Complete)

PHILOSOPHY: Intelligent Ingestion Engine with Pure Perception
- Fetches ALL unread emails (or filtered by importance)
- Assigns 0-10 priority scores based on sender + keywords
- Pre-loads historical context to minimize Claude tool calls
- Implements Daily Digest for low-priority emails (token efficiency)
- Adds Shadow Drafting hints for transactional patterns
- PM2-ready with graceful shutdown
- Exponential backoff for API resilience

Refactored: 2026-01-19
Test Coverage: specs/004-bronze-tier/test-plan.md
"""

import logging
import os
import base64
import signal
import sys
import time
import json
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Set
from ai_employee.core.base_watcher import BaseWatcher
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import pickle

# Gmail API scopes
SCOPES = ['https://www.googleapis.com/auth/gmail.modify']

# Priority scoring keywords (0-10 scale)
URGENCY_KEYWORDS = {
    'urgent': 8,
    'asap': 8,
    'critical': 9,
    'emergency': 10,
    'immediate': 9,
    'deadline': 7,
    'today': 6,
    'tomorrow': 5,
    'action required': 7,
    'needs attention': 6,
    'overdue': 8,
    'important': 6,
}

# Transactional patterns for shadow drafting
TRANSACTIONAL_PATTERNS = {
    'confirmation': ['confirm', 'acknowledged', 'received', 'noted'],
    'status_update': ['update', 'progress', 'status', 'completed'],
    'scheduling': ['meeting', 'schedule', 'calendar', 'appointment'],
    'approval': ['approve', 'approved', 'authorization', 'permission'],
}


class GmailWatcher(BaseWatcher):
    """
    Enterprise-Grade Gmail Watcher with Intelligent Ingestion

    Features:
    - 0-10 priority scoring (sender category + keyword analysis)
    - Historical context pre-loading from /Done and /Logs
    - Daily Digest aggregation for low-priority emails
    - Shadow drafting hints metadata
    - PM2 graceful shutdown handling
    - Exponential backoff for API resilience
    """

    def __init__(
        self,
        vault_path: str,
        credentials_path: str = 'credentials.json',
        filter_important: bool = True,
        enable_daily_digest: bool = True,
        digest_threshold: int = 3,
    ):
        """
        Initialize Enterprise Gmail Watcher

        Args:
            vault_path: Path to Obsidian vault
            credentials_path: Path to Gmail credentials.json
            filter_important: If True, only fetch important/urgent emails (default).
                            If False, fetch ALL unread (pure perception).
            enable_daily_digest: If True, aggregate low-priority emails into daily digest
            digest_threshold: Priority score threshold for daily digest (0-3 default)
        """
        super().__init__(vault_path, check_interval=300)  # Check every 5 minutes
        self.credentials_path = credentials_path
        self.token_path = 'token.pickle'
        self.service = None
        self.filter_important = filter_important
        self.enable_daily_digest = enable_daily_digest
        self.digest_threshold = digest_threshold
        self.processed_label_id = None

        # Persistence files
        self.sender_db_file = Path(vault_path) / '.gmail_sender_categories.json'
        self.digest_file = Path(vault_path) / 'Needs_Action' / 'DAILY_DIGEST.md'

        # State management
        self.sender_categories = self._load_sender_db()
        self.shutdown_requested = False

        # Historical context cache (for pre-loading)
        self.historical_context: Dict[str, List[str]] = {}

        # Setup signal handlers for PM2 graceful shutdown
        self._setup_signal_handlers()

        # Authenticate and setup labels
        self._authenticate()
        self._ensure_label_exists()

    def _setup_signal_handlers(self):
        """Setup PM2-compatible signal handlers for graceful shutdown"""
        def signal_handler(signum, frame):
            sig_name = 'SIGTERM' if signum == signal.SIGTERM else 'SIGINT'
            self.logger.info(f'🛑 Received {sig_name} - initiating graceful shutdown...')
            self.shutdown_requested = True

        signal.signal(signal.SIGTERM, signal_handler)  # PM2 sends SIGTERM
        signal.signal(signal.SIGINT, signal_handler)   # Ctrl+C sends SIGINT

    def _authenticate(self):
        """Authenticate with Gmail API using OAuth2 (with exponential backoff)"""
        creds = None
        max_retries = 3
        retry_delay = 1  # Start with 1 second

        for attempt in range(max_retries):
            try:
                # Load existing token if available
                if os.path.exists(self.token_path):
                    with open(self.token_path, 'rb') as token:
                        creds = pickle.load(token)

                # If no valid credentials, authenticate
                if not creds or not creds.valid:
                    if creds and creds.expired and creds.refresh_token:
                        creds.refresh(Request())
                    else:
                        if not os.path.exists(self.credentials_path):
                            self.logger.error(
                                f'Credentials file not found: {self.credentials_path}\n'
                                'Download from Google Cloud Console:\n'
                                '1. Go to https://console.cloud.google.com/\n'
                                '2. Enable Gmail API\n'
                                '3. Create OAuth 2.0 credentials\n'
                                '4. Download and save as credentials.json'
                            )
                            raise FileNotFoundError(f'Missing {self.credentials_path}')

                        flow = InstalledAppFlow.from_client_secrets_file(
                            self.credentials_path, SCOPES
                        )
                        creds = flow.run_local_server(port=0)

                    # Save credentials for next run
                    with open(self.token_path, 'wb') as token:
                        pickle.dump(creds, token)

                self.service = build('gmail', 'v1', credentials=creds)
                self.logger.info('✅ Gmail authentication successful')
                return

            except HttpError as e:
                if e.resp.status in [429, 500, 503]:  # Rate limit or server errors
                    if attempt < max_retries - 1:
                        self.logger.warning(
                            f'⚠️  API error {e.resp.status}, retrying in {retry_delay}s...'
                        )
                        time.sleep(retry_delay)
                        retry_delay *= 2  # Exponential backoff
                    else:
                        raise
                else:
                    raise

    def _ensure_label_exists(self):
        """Ensure AI_PROCESSED label exists on Gmail server"""
        try:
            results = self.service.users().labels().list(userId='me').execute()
            labels = results.get('labels', [])
            
            for label in labels:
                if label['name'] == 'AI_PROCESSED':
                    self.processed_label_id = label['id']
                    self.logger.info(f'✅ Found AI_PROCESSED label (ID: {self.processed_label_id})')
                    return

            # Create if not exists
            self.logger.info('⚠️  AI_PROCESSED label not found, creating...')
            label_object = {
                'name': 'AI_PROCESSED',
                'labelListVisibility': 'labelShow',
                'messageListVisibility': 'show'
            }
            created = self.service.users().labels().create(
                userId='me', body=label_object
            ).execute()
            self.processed_label_id = created['id']
            self.logger.info(f'✅ Created AI_PROCESSED label (ID: {self.processed_label_id})')

        except Exception as e:
            self.logger.error(f'❌ Failed to ensure label exists: {e}')
            # We continue, but state tracking will fail (or fallback)
            
    def _mark_as_processed(self, message_id: str):
        """Add AI_PROCESSED label to message"""
        if not self.processed_label_id:
            return
            
        try:
            self.service.users().messages().modify(
                userId='me',
                id=message_id,
                body={'addLabelIds': [self.processed_label_id]}
            ).execute()
            self.logger.info(f'🏷️  Marked {message_id} as AI_PROCESSED')
        except Exception as e:
            self.logger.error(f'❌ Failed to mark message as processed: {e}')

    def _load_sender_db(self) -> Dict[str, Dict[str, Any]]:
        """Load sender classification database (for priority scoring)"""
        if self.sender_db_file.exists():
            try:
                data = json.loads(self.sender_db_file.read_text())
                self.logger.info(f'📊 Loaded {len(data)} sender classifications')
                return data
            except Exception as e:
                self.logger.warning(f'⚠️  Could not load sender DB: {e}')
        return {}

    def _save_sender_db(self):
        """Save sender classification database"""
        try:
            self.sender_db_file.write_text(
                json.dumps(self.sender_categories, indent=2)
            )
        except Exception as e:
            self.logger.error(f'❌ Could not save sender DB: {e}')

    def _classify_sender(self, sender_email: str) -> Dict[str, Any]:
        """
        Classify sender and return category info

        Returns:
            Dict with 'category', 'base_priority', and 'notes'
        """
        # Check if sender already classified
        if sender_email in self.sender_categories:
            return self.sender_categories[sender_email]

        # Auto-classify based on email patterns
        sender_lower = sender_email.lower()

        if any(domain in sender_lower for domain in ['noreply', 'no-reply', 'notifications']):
            category = {
                'category': 'automated',
                'base_priority': 2,
                'notes': 'Auto-classified: automated notification'
            }
        elif any(domain in sender_lower for domain in ['@client.', '@customer.']):
            category = {
                'category': 'client',
                'base_priority': 7,
                'notes': 'Auto-classified: client domain'
            }
        elif 'urgent' in sender_lower or 'alert' in sender_lower:
            category = {
                'category': 'system_alert',
                'base_priority': 8,
                'notes': 'Auto-classified: system alert'
            }
        else:
            category = {
                'category': 'unknown',
                'base_priority': 5,
                'notes': 'Auto-classified: unknown sender'
            }

        # Save classification
        self.sender_categories[sender_email] = category
        self._save_sender_db()

        return category

    def _calculate_priority(self, message: Dict[str, Any]) -> int:
        """
        Calculate 0-10 priority score based on sender + keywords

        Scoring logic:
        - Base priority from sender category (0-10)
        - Keyword boost from subject/body (+0 to +5)
        - Gmail labels consideration (IMPORTANT = +2)
        - Final score capped at 10
        """
        # Get sender classification
        sender_email = message.get('from', '').split('<')[-1].strip('>')
        sender_info = self._classify_sender(sender_email)
        base_priority = sender_info.get('base_priority', 5)

        # Keyword analysis
        subject = message.get('subject', '').lower()
        body = message.get('snippet', '').lower()
        text = f"{subject} {body}"

        keyword_boost = 0
        matched_keywords = []
        for keyword, boost in URGENCY_KEYWORDS.items():
            if keyword in text:
                keyword_boost = max(keyword_boost, boost - base_priority)
                matched_keywords.append(keyword)

        # Label boost
        labels = message.get('labels', [])
        label_boost = 2 if 'IMPORTANT' in labels else 0

        # Calculate final score (capped at 10)
        priority = min(10, base_priority + keyword_boost + label_boost)

        self.logger.debug(
            f'Priority calculation: base={base_priority}, '
            f'keywords={keyword_boost} ({matched_keywords}), '
            f'labels={label_boost}, final={priority}'
        )

        return priority

    def _detect_shadow_draft_pattern(self, message: Dict[str, Any]) -> Optional[str]:
        """
        Detect if email matches transactional pattern (for shadow drafting hints)

        Returns:
            Pattern name if detected, None otherwise
        """
        subject = message.get('subject', '').lower()
        body = message.get('snippet', '').lower()
        text = f"{subject} {body}"

        for pattern_name, keywords in TRANSACTIONAL_PATTERNS.items():
            if any(keyword in text for keyword in keywords):
                return pattern_name

        return None

    def _load_historical_context(self, sender_email: str) -> List[str]:
        """
        Pre-load historical context from /Done and /Logs folders

        This reduces Claude tool calls by embedding previous interactions
        directly in the markdown file.
        """
        if sender_email in self.historical_context:
            return self.historical_context[sender_email]

        context_entries = []

        # Search /Done folder
        done_folder = Path(self.vault_path) / 'Done'
        if done_folder.exists():
            for file in done_folder.glob('*.md'):
                try:
                    content = file.read_text(encoding='utf-8')
                    if sender_email in content:
                        # Extract first 200 chars as context
                        context_entries.append(
                            f"- Previous interaction ({file.name}): "
                            f"{content[:200]}..."
                        )
                        if len(context_entries) >= 3:  # Limit to 3 most recent
                            break
                except Exception:
                    pass

        # Cache result
        self.historical_context[sender_email] = context_entries
        return context_entries

    def check_for_updates(self) -> List[Dict[str, Any]]:
        """
        Fetch unread emails with intelligent priority scoring

        Returns:
            List of structured email dictionaries with priority scores
        """
        if not self.service:
            self.logger.error('Gmail service not initialized')
            return []

        try:
            # Build query: Unread AND Not Processed AND Recent (last 2 days)
            base_query = 'is:unread -label:AI_PROCESSED newer_than:2d'
            
            if self.filter_important:
                query = f'{base_query} (is:important OR label:urgent OR label:client)'
                self.logger.debug('📧 Fetching IMPORTANT unread emails only')
            else:
                query = base_query
                self.logger.debug('📧 Fetching ALL unread emails (pure perception)')

            results = self.service.users().messages().list(
                userId='me',
                q=query,
                maxResults=10
            ).execute()

            messages = results.get('messages', [])
            structured_messages = []

            for msg in messages:
                msg_id = msg['id']
                
                # Get full message details
                message = self.service.users().messages().get(
                    userId='me',
                    id=msg_id,
                    format='full'
                ).execute()

                # Extract and structure metadata
                structured_msg = self._extract_message_data(message)

                # Calculate priority score
                priority = self._calculate_priority(structured_msg)
                structured_msg['priority_score'] = priority

                # Detect shadow draft pattern
                shadow_pattern = self._detect_shadow_draft_pattern(structured_msg)
                if shadow_pattern:
                    structured_msg['shadow_draft_hint'] = shadow_pattern

                structured_messages.append(structured_msg)

            if structured_messages:
                self.logger.info(f'📧 Found {len(structured_messages)} new unread emails')

            return structured_messages

        except HttpError as e:
            if e.resp.status == 429:
                self.logger.warning('⚠️  Rate limit hit, applying exponential backoff')
                time.sleep(60)  # Wait 1 minute on rate limit
            else:
                self.logger.error(f'Gmail API error: {e}')
            return []
        except Exception as e:
            self.logger.error(f'Error checking Gmail: {e}')
            return []

    def _extract_message_data(self, message: Dict) -> Dict[str, Any]:
        """
        Extract all metadata from Gmail message (pure perception)

        Returns structured dict with ALL available information.
        """
        payload = message.get('payload', {})
        headers = payload.get('headers', [])

        def get_header(name: str) -> str:
            for header in headers:
                if header['name'].lower() == name.lower():
                    return header['value']
            return ''

        # Extract body
        body = self._extract_body(message)

        # Build structured message
        structured = {
            'id': message['id'],
            'threadId': message.get('threadId', ''),
            'subject': get_header('Subject') or 'No subject',
            'from': get_header('From') or 'Unknown',
            'to': get_header('To') or '',
            'date': get_header('Date') or '',
            'message_id_header': get_header('Message-ID') or '',
            'labels': message.get('labelIds', []),
            'body': body,
            'snippet': message.get('snippet', ''),
        }

        return structured

    def _extract_body(self, message: Dict) -> str:
        """Extract email body text"""
        payload = message.get('payload', {})

        # Try to get plain text body from parts
        if 'parts' in payload:
            for part in payload['parts']:
                if part.get('mimeType') == 'text/plain':
                    body_data = part.get('body', {}).get('data', '')
                    if body_data:
                        try:
                            return base64.urlsafe_b64decode(body_data).decode('utf-8')
                        except Exception:
                            pass

        # Try direct body data
        body_data = payload.get('body', {}).get('data', '')
        if body_data:
            try:
                return base64.urlsafe_b64decode(body_data).decode('utf-8')
            except Exception:
                pass

        # Fallback to snippet
        return message.get('snippet', '')

    def create_action_file(self, item: Dict[str, Any]) -> Path:
        """
        Create markdown file with YAML frontmatter and intelligent metadata

        Features:
        - YAML frontmatter with ALL metadata
        - Priority score (0-10)
        - Historical context pre-loaded
        - Shadow drafting hints
        - Daily Digest aggregation for low-priority
        """
        try:
            # Extract data
            msg_id = item['id']
            subject = item.get('subject', 'No subject')
            from_email = item.get('from', 'Unknown')
            sender_email = from_email.split('<')[-1].strip('>')
            date_str = item.get('date', datetime.now().isoformat())
            body = item.get('body', '')
            labels = item.get('labels', [])
            thread_id = item.get('threadId', '')
            priority = item.get('priority_score', 5)
            shadow_hint = item.get('shadow_draft_hint')

            # Check if should go to Daily Digest
            if self.enable_daily_digest and priority <= self.digest_threshold:
                self._append_to_daily_digest(item)
                self.logger.info(
                    f'📋 Added to Daily Digest (priority={priority}): {subject[:50]}'
                )
                return self.digest_file

            # Create safe filename
            safe_subject = "".join(c for c in subject if c.isalnum() or c in (' ', '-', '_'))
            safe_subject = safe_subject.replace(' ', '_')[:50]
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

            filename = f"EMAIL_{timestamp}_{msg_id[:8]}.md"
            dest = self.needs_action / filename

            # Load historical context
            historical_context = self._load_historical_context(sender_email)

            # Create markdown with enterprise YAML frontmatter
            content = f"""---
type: email
message_id: {msg_id}
thread_id: {thread_id}
from: {from_email}
subject: {subject}
date: {date_str}
labels: {labels}
priority_score: {priority}
processed_at: {datetime.now().isoformat()}"""

            if shadow_hint:
                content += f"\nshadow_draft_hint: {shadow_hint}"

            content += "\n---\n\n"

            # Historical Context Section
            if historical_context:
                content += "## Historical Context\n\n"
                content += "Previous interactions with this sender:\n\n"
                for ctx in historical_context:
                    content += f"{ctx}\n"
                content += "\n"

            # Email Body
            content += f"""## Email Body

{body}

## Metadata for Skill Processing

- **Priority Score**: {priority}/10
- **Thread ID**: {thread_id}
- **Labels**: {', '.join(labels)}
- **Message ID**: {msg_id}"""

            if shadow_hint:
                content += f"\n- **Shadow Draft Hint**: {shadow_hint} (consider automated reply pattern)"

            content += """

---

*Note: This file was created by Gmail Watcher (enterprise perception layer).*
*Priority scoring, historical context, and shadow hints pre-loaded for efficiency.*
"""

            # Write to file
            dest.write_text(content, encoding='utf-8')

            self.logger.info(f'✅ Created action file: {filename}')
            self.logger.info(f'   Priority: {priority}/10')
            self.logger.info(f'   From: {from_email}')
            self.logger.info(f'   Subject: {subject}')

            return dest

        except Exception as e:
            self.logger.error(f'❌ Failed to create action file: {e}')
            raise

    def _append_to_daily_digest(self, item: Dict[str, Any]):
        """Append low-priority email to daily digest file"""
        try:
            # Create or load digest
            if self.digest_file.exists():
                content = self.digest_file.read_text(encoding='utf-8')
            else:
                today = datetime.now().strftime('%Y-%m-%d')
                content = f"""---
type: daily_digest
date: {today}
priority_threshold: {self.digest_threshold}
created_at: {datetime.now().isoformat()}
---

# Daily Email Digest - {today}

Low-priority emails aggregated for efficient batch processing.

## Emails

"""

            # Append email summary
            subject = item.get('subject', 'No subject')
            from_email = item.get('from', 'Unknown')
            snippet = item.get('snippet', '')[:150]
            priority = item.get('priority_score', 0)

            content += f"""
### {subject}

- **From**: {from_email}
- **Priority**: {priority}/10
- **Snippet**: {snippet}...
- **Message ID**: {item['id']}

---

"""

            self.digest_file.write_text(content, encoding='utf-8')

        except Exception as e:
            self.logger.error(f'❌ Failed to update daily digest: {e}')

    def run(self):
        """
        Main loop with PM2 graceful shutdown support

        Overrides BaseWatcher.run() to add shutdown signal handling
        """
        self.logger.info('🚀 Starting Gmail Watcher (Enterprise Edition)')
        self.logger.info(f'   Vault: {self.vault_path}')
        self.logger.info(f'   Filter Important: {self.filter_important}')
        self.logger.info(f'   Daily Digest: {self.enable_daily_digest}')

        iteration = 0
        while not self.shutdown_requested:
            iteration += 1
            self.logger.info(f'🔄 Check iteration {iteration}')

            try:
                # Check for updates
                updates = self.check_for_updates()

                # Create action files
                for item in updates:
                    self.create_action_file(item)
                    self._mark_as_processed(item['id'])

                if updates:
                    self.logger.info(f'📝 Processed {len(updates)} new emails')

            except Exception as e:
                self.logger.error(f'Error in main loop: {e}', exc_info=True)

            # Sleep with shutdown check
            for _ in range(self.check_interval):
                if self.shutdown_requested:
                    break
                time.sleep(1)

        self.logger.info('✅ Graceful shutdown complete')


def main():
    """Main entry point for Gmail watcher"""
    from dotenv import load_dotenv

    # Load environment variables
    load_dotenv()

    vault_path = os.getenv('VAULT_PATH', 'vault')
    credentials_path = os.getenv('GMAIL_CREDENTIALS_PATH', 'credentials.json')
    filter_important = os.getenv('GMAIL_FILTER_IMPORTANT', 'true').lower() == 'true'
    enable_digest = os.getenv('GMAIL_ENABLE_DIGEST', 'true').lower() == 'true'

    logger = logging.getLogger('GmailWatcher')
    logger.setLevel(logging.INFO)
    logger.info('🚀 Starting Gmail Watcher (Enterprise Edition)')
    logger.info(f'   Vault: {vault_path}')
    logger.info(f'   Credentials: {credentials_path}')
    logger.info(f'   Filter Important: {filter_important}')
    logger.info(f'   Daily Digest: {enable_digest}')

    try:
        watcher = GmailWatcher(
            vault_path,
            credentials_path,
            filter_important=filter_important,
            enable_daily_digest=enable_digest
        )
        watcher.run()
    except KeyboardInterrupt:
        logger.info('⏹️  Gmail Watcher stopped by user')
        sys.exit(0)
    except Exception as e:
        logger.error(f'❌ Fatal error: {e}')
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
