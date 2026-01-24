"""Integration tests for whatsapp-watcher skill.

These tests verify the complete message processing pipeline:
- Message detection and debouncing
- Keyword filtering
- Task file creation
- Crash recovery

Expected to FAIL initially (TDD RED cycle).
"""

import pytest
import asyncio
import json
from pathlib import Path
from datetime import datetime, timezone, timedelta
import sys

# Add scripts to path for importing whatsapp_monitor
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "scripts"))

from whatsapp_monitor import WhatsAppDebouncer, Message


class TestMessageDebouncing:
    """Tests for message debouncing and burst handling."""

    @pytest.mark.asyncio
    async def test_skill_detects_urgent_message(self, tmp_path):
        """Test that urgent message triggers task file creation."""
        vault_path = tmp_path / "vault"
        vault_path.mkdir()
        (vault_path / "Needs_Action").mkdir()

        debouncer = WhatsAppDebouncer(
            vault_path=vault_path,
            silence_window=1  # Short window for testing
        )

        # Send urgent message
        await debouncer.on_message(
            sender="+1234567890",
            text="URGENT: Payment required immediately",
            timestamp=datetime.now(timezone.utc).isoformat()
        )

        # Wait for silence window
        await asyncio.sleep(1.5)

        # Verify task file created
        task_files = list((vault_path / "Needs_Action").glob("WHATSAPP_*.md"))
        assert len(task_files) == 1, f"Expected 1 task file, found {len(task_files)}"

        # Verify file contains message
        content = task_files[0].read_text()
        assert "URGENT" in content
        assert "Payment required" in content

    @pytest.mark.asyncio
    async def test_burst_handling_five_messages_one_file(self, tmp_path):
        """Test that 5 rapid messages create only 1 combined file."""
        vault_path = tmp_path / "vault"
        vault_path.mkdir()
        (vault_path / "Needs_Action").mkdir()

        debouncer = WhatsAppDebouncer(
            vault_path=vault_path,
            silence_window=2  # 2-second window
        )

        sender = "+1234567890"
        base_time = datetime.now(timezone.utc)

        # Send 5 messages rapidly (1 second apart)
        messages = [
            ("Hi", 0),
            ("Urgent issue", 1),
            ("Check this", 2),
            ("Need help", 3),
            ("Thanks", 4)
        ]

        for text, offset in messages:
            timestamp = (base_time + timedelta(seconds=offset)).isoformat()
            await debouncer.on_message(sender, text, timestamp)
            await asyncio.sleep(0.1)  # Small delay for processing

        # Wait for silence window to expire
        await asyncio.sleep(2.5)

        # Should have exactly 1 task file
        task_files = list((vault_path / "Needs_Action").glob("WHATSAPP_*.md"))
        assert len(task_files) == 1, \
            f"Expected 1 combined file, found {len(task_files)}"

        # Verify combined content
        content = task_files[0].read_text()

        # All 5 messages should be in single file
        assert "Hi" in content
        assert "Urgent issue" in content
        assert "Check this" in content
        assert "Need help" in content
        assert "Thanks" in content

        # Check frontmatter has message_count=5
        assert "message_count: 5" in content

    @pytest.mark.asyncio
    async def test_multiple_senders_separate_files(self, tmp_path):
        """Test that messages from different senders create separate files."""
        vault_path = tmp_path / "vault"
        vault_path.mkdir()
        (vault_path / "Needs_Action").mkdir()

        debouncer = WhatsAppDebouncer(
            vault_path=vault_path,
            silence_window=1
        )

        # Send messages from two different senders
        await debouncer.on_message(
            sender="+1111111111",
            text="Message from sender 1",
            timestamp=datetime.now(timezone.utc).isoformat()
        )

        await debouncer.on_message(
            sender="+2222222222",
            text="Message from sender 2",
            timestamp=datetime.now(timezone.utc).isoformat()
        )

        # Wait for silence windows
        await asyncio.sleep(1.5)

        # Should have 2 separate task files
        task_files = list((vault_path / "Needs_Action").glob("WHATSAPP_*.md"))
        assert len(task_files) == 2, \
            f"Expected 2 files (one per sender), found {len(task_files)}"


class TestKeywordFiltering:
    """Tests for keyword-based message filtering."""

    @pytest.mark.asyncio
    async def test_skill_filters_non_urgent_messages(self, tmp_path):
        """Test that non-urgent messages are filtered out (not yet implemented)."""
        # This test will FAIL until keyword filtering is implemented
        vault_path = tmp_path / "vault"
        vault_path.mkdir()
        (vault_path / "Needs_Action").mkdir()

        # Create Company_Handbook with keywords
        (vault_path / "Company_Handbook.md").write_text("""
# WhatsApp Alert Keywords
- urgent
- invoice
- payment
- help
        """)

        debouncer = WhatsAppDebouncer(
            vault_path=vault_path,
            silence_window=1
        )

        # Send non-urgent message (should be filtered)
        await debouncer.on_message(
            sender="+1234567890",
            text="Hey, how are you?",  # No keywords
            timestamp=datetime.now(timezone.utc).isoformat()
        )

        await asyncio.sleep(1.5)

        # No task file should be created
        task_files = list((vault_path / "Needs_Action").glob("WHATSAPP_*.md"))
        assert len(task_files) == 0, \
            f"Non-urgent message should be filtered, found {len(task_files)} files"

    @pytest.mark.asyncio
    async def test_skill_detects_invoice_keyword(self, tmp_path):
        """Test that 'invoice' keyword triggers task creation."""
        vault_path = tmp_path / "vault"
        vault_path.mkdir()
        (vault_path / "Needs_Action").mkdir()

        debouncer = WhatsAppDebouncer(
            vault_path=vault_path,
            silence_window=1
        )

        # Send message with 'invoice' keyword
        await debouncer.on_message(
            sender="+1234567890",
            text="Please send invoice #12345",
            timestamp=datetime.now(timezone.utc).isoformat()
        )

        await asyncio.sleep(1.5)

        # Task file should be created
        task_files = list((vault_path / "Needs_Action").glob("WHATSAPP_*.md"))
        assert len(task_files) == 1

        content = task_files[0].read_text()
        assert "invoice" in content.lower()


class TestTaskFileCreation:
    """Tests for task file format and frontmatter."""

    @pytest.mark.asyncio
    async def test_skill_creates_needs_action_file(self, tmp_path):
        """Test that task file is created with correct frontmatter."""
        vault_path = tmp_path / "vault"
        vault_path.mkdir()
        (vault_path / "Needs_Action").mkdir()

        debouncer = WhatsAppDebouncer(
            vault_path=vault_path,
            silence_window=1
        )

        sender = "+1234567890"
        timestamp = datetime.now(timezone.utc).isoformat()

        await debouncer.on_message(sender, "Test message", timestamp)
        await asyncio.sleep(1.5)

        task_files = list((vault_path / "Needs_Action").glob("WHATSAPP_*.md"))
        assert len(task_files) == 1

        content = task_files[0].read_text()

        # Verify YAML frontmatter
        assert "---" in content
        assert "type: whatsapp" in content
        assert f"from: {sender}" in content
        assert "message_count:" in content
        assert "first_message:" in content
        assert "last_message:" in content
        assert "status: pending" in content

    @pytest.mark.asyncio
    async def test_filename_format(self, tmp_path):
        """Test that filename follows WHATSAPP_{sender}_{timestamp}.md format."""
        vault_path = tmp_path / "vault"
        vault_path.mkdir()
        (vault_path / "Needs_Action").mkdir()

        debouncer = WhatsAppDebouncer(
            vault_path=vault_path,
            silence_window=1
        )

        await debouncer.on_message(
            sender="+1234567890",
            text="Test",
            timestamp=datetime.now(timezone.utc).isoformat()
        )

        await asyncio.sleep(1.5)

        task_files = list((vault_path / "Needs_Action").glob("WHATSAPP_*.md"))
        assert len(task_files) == 1

        filename = task_files[0].name
        # Format: WHATSAPP_1234567890_20260120_103045.md
        assert filename.startswith("WHATSAPP_")
        assert filename.endswith(".md")


class TestCrashRecovery:
    """Tests for crash recovery from WAL files."""

    @pytest.mark.asyncio
    async def test_crash_recovery_old_messages(self, tmp_path):
        """Test that old WAL files are flushed immediately on recovery."""
        vault_path = tmp_path / "vault"
        vault_path.mkdir()
        (vault_path / "Needs_Action").mkdir()

        wal_dir = tmp_path / "wal"
        wal_dir.mkdir()

        # Create old WAL file (15 seconds ago)
        old_time = datetime.now(timezone.utc) - timedelta(seconds=15)
        sender = "+1234567890"

        message = Message(
            sender=sender,
            text="Old message",
            timestamp=old_time.isoformat()
        )

        # Manually create WAL file
        import hashlib
        sender_hash = hashlib.md5(sender.encode()).hexdigest()[:8]
        wal_file = wal_dir / f"{sender_hash}_{old_time.strftime('%Y%m%d_%H%M%S_%f')}.json"

        with open(wal_file, 'w') as f:
            json.dump(message.to_dict(), f)

        # Create debouncer and recover
        debouncer = WhatsAppDebouncer(
            vault_path=vault_path,
            silence_window=10,
            wal_dir=wal_dir
        )

        await debouncer.recover_from_wal()

        # Should flush immediately (age > silence_window)
        task_files = list((vault_path / "Needs_Action").glob("WHATSAPP_*.md"))
        assert len(task_files) == 1, "Old WAL file should be flushed immediately"

        # WAL file should be deleted
        assert not wal_file.exists(), "WAL file should be deleted after flush"

    @pytest.mark.asyncio
    async def test_crash_recovery_recent_messages(self, tmp_path):
        """Test that recent WAL files resume with timer."""
        vault_path = tmp_path / "vault"
        vault_path.mkdir()
        (vault_path / "Needs_Action").mkdir()

        wal_dir = tmp_path / "wal"
        wal_dir.mkdir()

        # Create recent WAL file (2 seconds ago)
        recent_time = datetime.now(timezone.utc) - timedelta(seconds=2)
        sender = "+1234567890"

        message = Message(
            sender=sender,
            text="Recent message",
            timestamp=recent_time.isoformat()
        )

        # Manually create WAL file
        import hashlib
        sender_hash = hashlib.md5(sender.encode()).hexdigest()[:8]
        wal_file = wal_dir / f"{sender_hash}_{recent_time.strftime('%Y%m%d_%H%M%S_%f')}.json"

        with open(wal_file, 'w') as f:
            json.dump(message.to_dict(), f)

        # Create debouncer with 10s window
        debouncer = WhatsAppDebouncer(
            vault_path=vault_path,
            silence_window=10,
            wal_dir=wal_dir
        )

        await debouncer.recover_from_wal()

        # Should NOT flush immediately (buffer restored)
        task_files = list((vault_path / "Needs_Action").glob("WHATSAPP_*.md"))
        assert len(task_files) == 0, "Recent messages should not flush immediately"

        # Buffer should exist
        assert sender in debouncer.buffers, "Buffer should be restored"

        # Wait for remaining timer (10s - 2s = 8s remaining + margin)
        await asyncio.sleep(9)

        # Now should be flushed
        task_files = list((vault_path / "Needs_Action").glob("WHATSAPP_*.md"))
        assert len(task_files) == 1, "Should flush after remaining timer"


class TestWALPersistence:
    """Tests for Write-Ahead Log persistence."""

    @pytest.mark.asyncio
    async def test_wal_created_before_buffer(self, tmp_path):
        """Test that WAL file is created BEFORE message added to buffer."""
        vault_path = tmp_path / "vault"
        vault_path.mkdir()
        (vault_path / "Needs_Action").mkdir()

        wal_dir = tmp_path / "wal"
        wal_dir.mkdir()

        debouncer = WhatsAppDebouncer(
            vault_path=vault_path,
            silence_window=10,
            wal_dir=wal_dir
        )

        # Send message
        sender = "+1234567890"
        await debouncer.on_message(
            sender=sender,
            text="Test message",
            timestamp=datetime.now(timezone.utc).isoformat()
        )

        # WAL file should exist immediately
        import hashlib
        sender_hash = hashlib.md5(sender.encode()).hexdigest()[:8]
        wal_files = list(wal_dir.glob(f"{sender_hash}_*.json"))

        assert len(wal_files) == 1, "WAL file should be created"

        # Verify WAL file content
        with open(wal_files[0], 'r') as f:
            data = json.load(f)
            assert data['sender'] == sender
            assert data['text'] == "Test message"

    @pytest.mark.asyncio
    async def test_wal_deleted_only_after_success(self, tmp_path):
        """Test that WAL files are deleted only after successful task file write."""
        vault_path = tmp_path / "vault"
        vault_path.mkdir()
        (vault_path / "Needs_Action").mkdir()

        wal_dir = tmp_path / "wal"
        wal_dir.mkdir()

        debouncer = WhatsAppDebouncer(
            vault_path=vault_path,
            silence_window=1,
            wal_dir=wal_dir
        )

        sender = "+1234567890"
        await debouncer.on_message(
            sender=sender,
            text="Test",
            timestamp=datetime.now(timezone.utc).isoformat()
        )

        # WAL should exist before flush
        import hashlib
        sender_hash = hashlib.md5(sender.encode()).hexdigest()[:8]
        wal_files_before = list(wal_dir.glob(f"{sender_hash}_*.json"))
        assert len(wal_files_before) > 0, "WAL file should exist before flush"

        # Wait for flush
        await asyncio.sleep(1.5)

        # WAL should be deleted after successful task write
        wal_files_after = list(wal_dir.glob(f"{sender_hash}_*.json"))
        assert len(wal_files_after) == 0, "WAL files should be deleted after flush"

        # Task file should exist
        task_files = list((vault_path / "Needs_Action").glob("WHATSAPP_*.md"))
        assert len(task_files) == 1, "Task file should be created"
