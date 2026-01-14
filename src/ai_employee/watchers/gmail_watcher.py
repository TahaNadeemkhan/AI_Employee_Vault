#!/usr/bin/env python3
# gmail_watcher.py - Gmail Watcher using BaseWatcher pattern
"""
Gmail Watcher - Monitors Gmail for important unread emails
Inherits from BaseWatcher ABC pattern (Silver Tier requirement)
"""

import logging
import os
from pathlib import Path
from datetime import datetime
from ai_employee.core.base_watcher import BaseWatcher
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
import pickle

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Gmail API scopes
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']


class GmailWatcher(BaseWatcher):
    """Watches Gmail for unread important emails and creates action files"""

    def __init__(self, vault_path: str, credentials_path: str = 'credentials.json'):
        super().__init__(vault_path, check_interval=300)  # Check every 5 minutes
        self.credentials_path = credentials_path
        self.token_path = 'token.pickle'
        self.service = None
        self.processed_message_ids = set()
        self._authenticate()

    def _authenticate(self):
        """Authenticate with Gmail API using OAuth2"""
        creds = None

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

    def check_for_updates(self) -> list:
        """Return list of new unread important emails"""
        if not self.service:
            self.logger.error('Gmail service not initialized')
            return []

        try:
            # Query for unread important emails
            # Customize this query based on your needs
            query = 'is:unread (is:important OR label:urgent OR label:client)'

            results = self.service.users().messages().list(
                userId='me',
                q=query,
                maxResults=10
            ).execute()

            messages = results.get('messages', [])
            new_messages = []

            for msg in messages:
                msg_id = msg['id']
                if msg_id not in self.processed_message_ids:
                    # Get full message details
                    message = self.service.users().messages().get(
                        userId='me',
                        id=msg_id,
                        format='full'
                    ).execute()
                    new_messages.append(message)
                    self.processed_message_ids.add(msg_id)

            if new_messages:
                self.logger.info(f'📧 Found {len(new_messages)} new important emails')

            return new_messages

        except Exception as e:
            self.logger.error(f'Error checking Gmail: {e}')
            return []

    def _extract_header(self, message, header_name: str) -> str:
        """Extract specific header from email message"""
        headers = message.get('payload', {}).get('headers', [])
        for header in headers:
            if header['name'].lower() == header_name.lower():
                return header['value']
        return 'Unknown'

    def _extract_body(self, message) -> str:
        """Extract email body text"""
        payload = message.get('payload', {})

        # Try to get plain text body
        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    import base64
                    body_data = part['body'].get('data', '')
                    if body_data:
                        return base64.urlsafe_b64decode(body_data).decode('utf-8')

        # Fallback to snippet
        return message.get('snippet', 'No preview available')

    def create_action_file(self, item) -> Path:
        """Create markdown file in Needs_Action from email"""
        try:
            # Extract email metadata
            msg_id = item['id']
            subject = self._extract_header(item, 'Subject')
            from_email = self._extract_header(item, 'From')
            date_str = self._extract_header(item, 'Date')
            body = self._extract_body(item)

            # Create safe filename from subject
            safe_subject = "".join(c for c in subject if c.isalnum() or c in (' ', '-', '_'))
            safe_subject = safe_subject[:50]  # Limit length
            timestamp = datetime.now().strftime('%Y%m%d-%H%M%S')
            filename = f"gmail-{timestamp}-{safe_subject}.md"

            dest = self.needs_action / filename

            # Create markdown content
            content = f"""# Email: {subject}

**From:** {from_email}
**Date:** {date_str}
**Gmail ID:** {msg_id}

---

## Email Content

{body}

---

## Suggested Actions

- [ ] Read and understand the request
- [ ] Determine priority (urgent/normal/low)
- [ ] Draft response or take appropriate action
- [ ] Mark as processed when complete

## Notes

[Add your notes here after reviewing]

---

*Captured by Gmail Watcher*
*Processed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""

            # Write to file
            dest.write_text(content, encoding='utf-8')

            self.logger.info(f'✅ Created action file: {filename}')
            self.logger.info(f'   From: {from_email}')
            self.logger.info(f'   Subject: {subject}')

            return dest

        except Exception as e:
            self.logger.error(f'❌ Failed to create action file: {e}')
            raise


def main():
    """Main entry point for Gmail watcher"""
    import sys
    from dotenv import load_dotenv

    # Load environment variables
    load_dotenv()

    vault_path = os.getenv('VAULT_PATH', Path(__file__).parent)
    credentials_path = os.getenv('GMAIL_CREDENTIALS_PATH', 'credentials.json')

    logger = logging.getLogger('GmailWatcher')
    logger.info('🚀 Starting Gmail Watcher (Silver Tier)')
    logger.info(f'   Vault: {vault_path}')
    logger.info(f'   Credentials: {credentials_path}')

    try:
        watcher = GmailWatcher(vault_path, credentials_path)
        watcher.run()
    except KeyboardInterrupt:
        logger.info('⏹️  Gmail Watcher stopped by user')
        sys.exit(0)
    except Exception as e:
        logger.error(f'❌ Fatal error: {e}')
        sys.exit(1)


if __name__ == '__main__':
    main()
