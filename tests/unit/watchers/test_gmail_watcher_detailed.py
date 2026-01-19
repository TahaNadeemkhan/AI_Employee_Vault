#!/usr/bin/env python3
"""
Unit Tests for Gmail Watcher (Bronze Tier)
Testing Strategy: Mock Gmail API responses, test logic in isolation

Test Plan Reference: specs/004-bronze-tier/test-plan.md Phase 1
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path
import tempfile
import shutil
from datetime import datetime

from src.ai_employee.watchers.gmail_watcher import GmailWatcher


class TestGmailWatcherAuthentication:
    """Test Suite T-U001: Authentication Tests"""

    @patch('src.ai_employee.watchers.gmail_watcher.os.path.exists')
    @patch('src.ai_employee.watchers.gmail_watcher.pickle.load')
    @patch('src.ai_employee.watchers.gmail_watcher.build')
    def test_loads_existing_valid_token(self, mock_build, mock_pickle_load, mock_exists):
        """
        T-U001.1: GIVEN existing valid token.pickle
        WHEN initializing GmailWatcher
        THEN no OAuth flow, service initialized
        """
        # Given: token.pickle exists and is valid
        mock_exists.side_effect = lambda path: path == 'token.pickle'

        mock_creds = Mock()
        mock_creds.valid = True
        mock_pickle_load.return_value = mock_creds

        mock_service = Mock()
        mock_build.return_value = mock_service

        # When: Initialize watcher
        with tempfile.TemporaryDirectory() as tmpdir:
            watcher = GmailWatcher(vault_path=tmpdir, credentials_path='credentials.json')

            # Then: Service initialized without OAuth
            assert watcher.service == mock_service
            mock_build.assert_called_once_with('gmail', 'v1', credentials=mock_creds)


class TestGmailWatcherEmailFetching:
    """Test Suite T-U002: Email Fetching Tests (Pure Perception)"""

    def setup_method(self):
        """Setup test environment"""
        self.tmpdir = tempfile.mkdtemp()
        self.vault_path = Path(self.tmpdir)
        (self.vault_path / "Needs_Action").mkdir(parents=True)

    def teardown_method(self):
        """Cleanup test environment"""
        shutil.rmtree(self.tmpdir)

    @patch('src.ai_employee.watchers.gmail_watcher.build')
    @patch('src.ai_employee.watchers.gmail_watcher.os.path.exists')
    @patch('src.ai_employee.watchers.gmail_watcher.pickle.load')
    def test_check_for_updates_returns_all_unread(self, mock_pickle, mock_exists, mock_build):
        """
        T-U002.1: GIVEN 5 unread emails
        WHEN check_for_updates()
        THEN returns all 5 (NO filtering)

        ⚠️ CURRENT BUG: This test will expose the subject/from extraction issue
        """
        # Setup mocks
        mock_exists.return_value = True
        mock_creds = Mock()
        mock_creds.valid = True
        mock_pickle.return_value = mock_creds

        # Mock Gmail API service
        mock_service = Mock()
        mock_build.return_value = mock_service

        # Mock 5 unread messages
        mock_list_response = {
            'messages': [
                {'id': 'msg1', 'threadId': 't1'},
                {'id': 'msg2', 'threadId': 't2'},
                {'id': 'msg3', 'threadId': 't3'},
                {'id': 'msg4', 'threadId': 't4'},
                {'id': 'msg5', 'threadId': 't5'},
            ]
        }

        # Mock message details for each email
        def mock_get_message(userId, id, format='full'):
            """Return properly formatted Gmail message"""
            mock_response = Mock()
            mock_response.execute.return_value = {
                'id': id,
                'threadId': f't{id[-1]}',
                'labelIds': ['UNREAD', 'IMPORTANT'],
                'payload': {
                    'headers': [
                        {'name': 'From', 'value': f'sender{id[-1]}@example.com'},
                        {'name': 'Subject', 'value': f'Test Email {id[-1]}'},
                        {'name': 'Date', 'value': 'Mon, 19 Jan 2026 10:00:00 +0000'},
                        {'name': 'Message-ID', 'value': f'<{id}@mail.gmail.com>'},
                    ],
                    'parts': [
                        {
                            'mimeType': 'text/plain',
                            'body': {'data': 'VGVzdCBlbWFpbCBib2R5'}  # Base64: "Test email body"
                        }
                    ]
                }
            }
            return mock_response

        # Configure mock service
        mock_service.users().messages().list().execute.return_value = mock_list_response
        mock_service.users().messages().get.side_effect = mock_get_message

        # When: Initialize watcher and fetch updates
        watcher = GmailWatcher(vault_path=str(self.vault_path), credentials_path='creds.json')
        messages = watcher.check_for_updates()

        # Then: Should return all 5 messages (pure perception, no filtering)
        assert len(messages) == 5, f"Expected 5 messages, got {len(messages)}"

        # Then: Each message should have proper details extracted
        for msg in messages:
            assert 'id' in msg, "Message missing 'id' field"
            assert 'subject' in msg, "Message missing 'subject' field"
            assert 'from' in msg, "Message missing 'from' field"
            assert msg['subject'] != 'No subject', f"❌ BUG: Subject not extracted for {msg['id']}"
            assert msg['from'] != 'Unknown', f"❌ BUG: From not extracted for {msg['id']}"

    @patch('src.ai_employee.watchers.gmail_watcher.build')
    @patch('src.ai_employee.watchers.gmail_watcher.os.path.exists')
    @patch('src.ai_employee.watchers.gmail_watcher.pickle.load')
    def test_check_for_updates_handles_empty_inbox(self, mock_pickle, mock_exists, mock_build):
        """
        T-U002.2: GIVEN no unread emails
        WHEN check_for_updates()
        THEN returns empty list
        """
        # Setup mocks
        mock_exists.return_value = True
        mock_creds = Mock()
        mock_creds.valid = True
        mock_pickle.return_value = mock_creds

        mock_service = Mock()
        mock_build.return_value = mock_service

        # Mock empty response
        mock_service.users().messages().list().execute.return_value = {'messages': []}

        # When
        watcher = GmailWatcher(vault_path=str(self.vault_path), credentials_path='creds.json')
        messages = watcher.check_for_updates()

        # Then
        assert len(messages) == 0


class TestGmailWatcherFileCreation:
    """Test Suite T-U003: File Creation Tests"""

    def setup_method(self):
        """Setup test environment"""
        self.tmpdir = tempfile.mkdtemp()
        self.vault_path = Path(self.tmpdir)
        (self.vault_path / "Needs_Action").mkdir(parents=True)

    def teardown_method(self):
        """Cleanup test environment"""
        shutil.rmtree(self.tmpdir)

    @patch('src.ai_employee.watchers.gmail_watcher.build')
    @patch('src.ai_employee.watchers.gmail_watcher.os.path.exists')
    @patch('src.ai_employee.watchers.gmail_watcher.pickle.load')
    def test_create_action_file_writes_correct_format(self, mock_pickle, mock_exists, mock_build):
        """
        T-U003.1: GIVEN email message
        WHEN create_action_file()
        THEN writes markdown with ALL metadata (no business logic)
        """
        # Setup mocks
        mock_exists.return_value = True
        mock_creds = Mock()
        mock_creds.valid = True
        mock_pickle.return_value = mock_creds
        mock_service = Mock()
        mock_build.return_value = mock_service

        # Create watcher
        watcher = GmailWatcher(vault_path=str(self.vault_path), credentials_path='creds.json')

        # Given: A properly formatted email message
        test_message = {
            'id': 'test_msg_123',
            'threadId': 'thread_456',
            'subject': 'Test Invoice Request',
            'from': 'client@example.com',
            'body': 'Please send invoice for January.',
            'date': '2026-01-19T10:30:00Z',
            'labels': ['UNREAD', 'IMPORTANT', 'CATEGORY_PERSONAL']
        }

        # When: Create action file
        file_path = watcher.create_action_file(test_message)

        # Then: File exists
        assert file_path.exists(), "Action file was not created"

        # Then: File contains required YAML frontmatter
        content = file_path.read_text()
        assert 'type: email' in content, "Missing 'type: email' in frontmatter"
        assert 'message_id: test_msg_123' in content, "Missing message_id"
        assert 'from: client@example.com' in content, "Missing from field"
        assert 'subject: Test Invoice Request' in content, "Missing subject"

        # Then: File contains labels (for SKILL to interpret, not watcher)
        assert 'IMPORTANT' in content, "Labels not included - Skills need this to decide urgency"
        assert 'CATEGORY_PERSONAL' in content, "All labels should be preserved"

        # Then: File contains email body
        assert 'Please send invoice' in content, "Email body missing"

        # Then: NO business logic decisions (no "urgent: true" flags)
        assert 'urgent:' not in content.lower(), "❌ Business logic in watcher! Should be in Skill"
        assert 'priority:' not in content.lower(), "❌ Business logic in watcher! Should be in Skill"

    @patch('src.ai_employee.watchers.gmail_watcher.build')
    @patch('src.ai_employee.watchers.gmail_watcher.os.path.exists')
    @patch('src.ai_employee.watchers.gmail_watcher.pickle.load')
    def test_watcher_idempotency_no_duplicate_files(self, mock_pickle, mock_exists, mock_build):
        """
        T-U003.2: GIVEN email already processed
        WHEN running watcher again
        THEN no duplicate file created
        """
        # Setup mocks
        mock_exists.return_value = True
        mock_creds = Mock()
        mock_creds.valid = True
        mock_pickle.return_value = mock_creds
        mock_service = Mock()
        mock_build.return_value = mock_service

        # Mock same message returned twice
        mock_list_response = {'messages': [{'id': 'msg_duplicate', 'threadId': 't1'}]}

        mock_service.users().messages().list().execute.return_value = mock_list_response

        def mock_get_message(userId, id, format='full'):
            mock_response = Mock()
            mock_response.execute.return_value = {
                'id': id,
                'threadId': 't1',
                'payload': {
                    'headers': [
                        {'name': 'From', 'value': 'test@example.com'},
                        {'name': 'Subject', 'value': 'Test'},
                    ]
                }
            }
            return mock_response

        mock_service.users().messages().get.side_effect = mock_get_message

        # When: Run watcher twice
        watcher = GmailWatcher(vault_path=str(self.vault_path), credentials_path='creds.json')

        messages_first = watcher.check_for_updates()
        messages_second = watcher.check_for_updates()

        # Then: Second run returns 0 (already processed)
        assert len(messages_first) == 1, "First run should find 1 message"
        assert len(messages_second) == 0, "Second run should find 0 (already processed)"


# Test execution configuration
if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
