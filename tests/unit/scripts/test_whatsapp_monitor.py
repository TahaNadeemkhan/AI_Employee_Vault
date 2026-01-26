"""Unit tests for whatsapp_monitor.py debouncing logic.

Tests the core debouncing algorithm and WAL persistence in isolation.
"""

import pytest
import asyncio
import json
from pathlib import Path
from datetime import datetime, timezone, timedelta
import hashlib
import sys

# Add scripts to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent / "scripts"))

from whatsapp_monitor import WhatsAppDebouncer, MessageBuffer, Message


class TestMessageBuffer:
    """Tests for MessageBuffer class."""

    def test_message_buffer_initialization(self):
        """Test MessageBuffer initializes correctly."""
        buffer = MessageBuffer(sender="+1234567890", silence_window=10)

        assert buffer.sender == "+1234567890"
        assert buffer.silence_window == 10
        assert len(buffer.messages) == 0
        assert buffer.timer_task is None

    def test_add_message_to_buffer(self):
        """Test adding message to buffer."""
        buffer = MessageBuffer(sender="+1234567890")
        message = Message(
            sender="+1234567890",
            text="Test message",
            timestamp=datetime.now(timezone.utc).isoformat()
        )

        buffer.add_message(message)

        assert len(buffer.messages) == 1
        assert buffer.messages[0].text == "Test message"

    def test_get_combined_text(self):
        """Test combining multiple messages into single text."""
        buffer = MessageBuffer(sender="+1234567890")

        messages = [
            Message("+1234567890", "Message 1", "2026-01-20T10:00:00Z"),
            Message("+1234567890", "Message 2", "2026-01-20T10:00:01Z"),
            Message("+1234567890", "Message 3", "2026-01-20T10:00:02Z"),
        ]

        for msg in messages:
            buffer.add_message(msg)

        combined = buffer.get_combined_text()

        assert "[2026-01-20T10:00:00Z] Message 1" in combined
        assert "[2026-01-20T10:00:01Z] Message 2" in combined
        assert "[2026-01-20T10:00:02Z] Message 3" in combined


class TestMessage:
    """Tests for Message dataclass."""

    def test_message_creation(self):
        """Test Message creation."""
        msg = Message(
            sender="+1234567890",
            text="Test",
            timestamp="2026-01-20T10:00:00Z",
            contains_media=True,
            media_type="image"
        )

        assert msg.sender == "+1234567890"
        assert msg.text == "Test"
        assert msg.contains_media is True
        assert msg.media_type == "image"

    def test_message_to_dict(self):
        """Test Message serialization to dict."""
        msg = Message(
            sender="+1234567890",
            text="Test",
            timestamp="2026-01-20T10:00:00Z"
        )

        data = msg.to_dict()

        assert data['sender'] == "+1234567890"
        assert data['text'] == "Test"
        assert data['timestamp'] == "2026-01-20T10:00:00Z"
        assert 'contains_media' in data


class TestWhatsAppDebouncer:
    """Tests for WhatsAppDebouncer class."""

    def test_debouncer_initialization(self, tmp_path):
        """Test WhatsAppDebouncer initializes correctly."""
        vault_path = tmp_path / "vault"
        vault_path.mkdir()

        debouncer = WhatsAppDebouncer(vault_path=vault_path, silence_window=10)

        assert debouncer.vault_path == vault_path
        assert debouncer.silence_window == 10
        assert len(debouncer.buffers) == 0
        assert debouncer.wal_dir.exists()

    @pytest.mark.asyncio
    async def test_single_message_creates_buffer(self, tmp_path):
        """Test that first message from sender creates buffer."""
        vault_path = tmp_path / "vault"
        vault_path.mkdir()
        (vault_path / "Needs_Action").mkdir()

        debouncer = WhatsAppDebouncer(vault_path=vault_path, silence_window=10)

        sender = "+1234567890"
        await debouncer.on_message(
            sender=sender,
            text="Test",
            timestamp=datetime.now(timezone.utc).isoformat()
        )

        # Buffer should exist
        assert sender in debouncer.buffers
        assert len(debouncer.buffers[sender].messages) == 1

    @pytest.mark.asyncio
    async def test_timer_cancellation_on_new_message(self, tmp_path):
        """Test that timer is cancelled when new message arrives."""
        vault_path = tmp_path / "vault"
        vault_path.mkdir()
        (vault_path / "Needs_Action").mkdir()

        debouncer = WhatsAppDebouncer(vault_path=vault_path, silence_window=5)

        sender = "+1234567890"

        # Send first message
        await debouncer.on_message(sender, "Message 1", datetime.now(timezone.utc).isoformat())
        first_timer = debouncer.buffers[sender].timer_task

        await asyncio.sleep(0.1)

        # Send second message
        await debouncer.on_message(sender, "Message 2", datetime.now(timezone.utc).isoformat())
        second_timer = debouncer.buffers[sender].timer_task

        # First timer should be cancelled
        assert first_timer.cancelled()

        # Second timer should be different (new task)
        assert second_timer is not first_timer

    @pytest.mark.asyncio
    async def test_five_messages_one_file(self, tmp_path):
        """Test that 5 rapid messages result in 1 combined file."""
        vault_path = tmp_path / "vault"
        vault_path.mkdir()
        (vault_path / "Needs_Action").mkdir()

        debouncer = WhatsAppDebouncer(vault_path=vault_path, silence_window=2)

        sender = "+1234567890"

        # Send 5 messages rapidly
        for i in range(5):
            await debouncer.on_message(
                sender=sender,
                text=f"Message {i+1}",
                timestamp=datetime.now(timezone.utc).isoformat()
            )
            await asyncio.sleep(0.1)

        # Before timer expires, buffer should have 5 messages
        assert sender in debouncer.buffers
        assert len(debouncer.buffers[sender].messages) == 5

        # Wait for timer
        await asyncio.sleep(2.5)

        # After timer, buffer should be gone (flushed)
        assert sender not in debouncer.buffers

        # One file should exist
        task_files = list((vault_path / "Needs_Action").glob("WHATSAPP_*.md"))
        assert len(task_files) == 1

    @pytest.mark.asyncio
    async def test_separate_senders_independent_buffers(self, tmp_path):
        """Test that different senders have independent buffers."""
        vault_path = tmp_path / "vault"
        vault_path.mkdir()
        (vault_path / "Needs_Action").mkdir()

        debouncer = WhatsAppDebouncer(vault_path=vault_path, silence_window=2)

        sender1 = "+1111111111"
        sender2 = "+2222222222"

        # Send messages from both senders
        await debouncer.on_message(sender1, "From sender 1", datetime.now(timezone.utc).isoformat())
        await debouncer.on_message(sender2, "From sender 2", datetime.now(timezone.utc).isoformat())

        # Both buffers should exist independently
        assert sender1 in debouncer.buffers
        assert sender2 in debouncer.buffers

        # Wait for timers
        await asyncio.sleep(2.5)

        # Two separate files
        task_files = list((vault_path / "Needs_Action").glob("WHATSAPP_*.md"))
        assert len(task_files) == 2


class TestWALPersistence:
    """Tests for Write-Ahead Log functionality."""

    @pytest.mark.asyncio
    async def test_wal_file_created(self, tmp_path):
        """Test that WAL file is created on message."""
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

        sender = "+1234567890"
        await debouncer.on_message(sender, "Test", datetime.now(timezone.utc).isoformat())

        # WAL file should exist
        sender_hash = hashlib.md5(sender.encode()).hexdigest()[:8]
        wal_files = list(wal_dir.glob(f"{sender_hash}_*.json"))

        assert len(wal_files) == 1

    @pytest.mark.asyncio
    async def test_wal_file_format(self, tmp_path):
        """Test that WAL file contains correct JSON format."""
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

        sender = "+1234567890"
        text = "Test message"
        timestamp = datetime.now(timezone.utc).isoformat()

        await debouncer.on_message(sender, text, timestamp)

        # Read WAL file
        sender_hash = hashlib.md5(sender.encode()).hexdigest()[:8]
        wal_files = list(wal_dir.glob(f"{sender_hash}_*.json"))

        with open(wal_files[0], 'r') as f:
            data = json.load(f)

        assert data['sender'] == sender
        assert data['text'] == text
        assert data['timestamp'] == timestamp

    @pytest.mark.asyncio
    async def test_wal_deleted_after_flush(self, tmp_path):
        """Test that WAL files are deleted after successful flush."""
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
        await debouncer.on_message(sender, "Test", datetime.now(timezone.utc).isoformat())

        # WAL exists before flush
        sender_hash = hashlib.md5(sender.encode()).hexdigest()[:8]
        wal_files_before = list(wal_dir.glob(f"{sender_hash}_*.json"))
        assert len(wal_files_before) > 0

        # Wait for flush
        await asyncio.sleep(1.5)

        # WAL deleted after flush
        wal_files_after = list(wal_dir.glob(f"{sender_hash}_*.json"))
        assert len(wal_files_after) == 0


class TestCrashRecovery:
    """Tests for crash recovery from WAL files."""

    @pytest.mark.asyncio
    async def test_recover_old_wal_files(self, tmp_path):
        """Test recovery of old WAL files (>10s) flushes immediately."""
        vault_path = tmp_path / "vault"
        vault_path.mkdir()
        (vault_path / "Needs_Action").mkdir()

        wal_dir = tmp_path / "wal"
        wal_dir.mkdir()

        # Create old WAL file manually
        old_time = datetime.now(timezone.utc) - timedelta(seconds=15)
        sender = "+1234567890"
        sender_hash = hashlib.md5(sender.encode()).hexdigest()[:8]

        wal_file = wal_dir / f"{sender_hash}_{old_time.strftime('%Y%m%d_%H%M%S_%f')}.json"
        message = Message(sender, "Old message", old_time.isoformat())

        with open(wal_file, 'w') as f:
            json.dump(message.to_dict(), f)

        # Create debouncer and recover
        debouncer = WhatsAppDebouncer(
            vault_path=vault_path,
            silence_window=10,
            wal_dir=wal_dir
        )

        await debouncer.recover_from_wal()

        # Should flush immediately
        task_files = list((vault_path / "Needs_Action").glob("WHATSAPP_*.md"))
        assert len(task_files) == 1

        # WAL should be deleted
        assert not wal_file.exists()

    @pytest.mark.asyncio
    async def test_recover_recent_wal_files(self, tmp_path):
        """Test recovery of recent WAL files (<10s) restores buffer."""
        vault_path = tmp_path / "vault"
        vault_path.mkdir()
        (vault_path / "Needs_Action").mkdir()

        wal_dir = tmp_path / "wal"
        wal_dir.mkdir()

        # Create recent WAL file
        recent_time = datetime.now(timezone.utc) - timedelta(seconds=2)
        sender = "+1234567890"
        sender_hash = hashlib.md5(sender.encode()).hexdigest()[:8]

        wal_file = wal_dir / f"{sender_hash}_{recent_time.strftime('%Y%m%d_%H%M%S_%f')}.json"
        message = Message(sender, "Recent message", recent_time.isoformat())

        with open(wal_file, 'w') as f:
            json.dump(message.to_dict(), f)

        # Create debouncer and recover
        debouncer = WhatsAppDebouncer(
            vault_path=vault_path,
            silence_window=10,
            wal_dir=wal_dir
        )

        await debouncer.recover_from_wal()

        # Should NOT flush immediately (buffer restored)
        task_files = list((vault_path / "Needs_Action").glob("WHATSAPP_*.md"))
        assert len(task_files) == 0

        # Buffer should exist
        assert sender in debouncer.buffers
        assert len(debouncer.buffers[sender].messages) == 1

    @pytest.mark.asyncio
    async def test_recover_multiple_wal_files_same_sender(self, tmp_path):
        """Test recovery of multiple WAL files from same sender."""
        vault_path = tmp_path / "vault"
        vault_path.mkdir()
        (vault_path / "Needs_Action").mkdir()

        wal_dir = tmp_path / "wal"
        wal_dir.mkdir()

        # Create 3 WAL files for same sender
        sender = "+1234567890"
        sender_hash = hashlib.md5(sender.encode()).hexdigest()[:8]

        for i in range(3):
            time = datetime.now(timezone.utc) - timedelta(seconds=15 + i)
            wal_file = wal_dir / f"{sender_hash}_{time.strftime('%Y%m%d_%H%M%S_%f')}.json"
            message = Message(sender, f"Message {i+1}", time.isoformat())

            with open(wal_file, 'w') as f:
                json.dump(message.to_dict(), f)

        # Create debouncer and recover
        debouncer = WhatsAppDebouncer(
            vault_path=vault_path,
            silence_window=10,
            wal_dir=wal_dir
        )

        await debouncer.recover_from_wal()

        # Should create ONE combined file
        task_files = list((vault_path / "Needs_Action").glob("WHATSAPP_*.md"))
        assert len(task_files) == 1

        # File should contain all 3 messages
        content = task_files[0].read_text()
        assert "Message 1" in content
        assert "Message 2" in content
        assert "Message 3" in content
        assert "message_count: 3" in content
