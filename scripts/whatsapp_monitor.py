#!/usr/bin/env python3
"""
WhatsApp Monitor with Message Debouncing and Write-Ahead Log (WAL).

Architecture:
- MessageBuffer: Per-sender buffer with 10-second silence window
- WhatsAppDebouncer: Manages all buffers, handles debouncing logic
- WAL Persistence: Saves messages to disk BEFORE adding to RAM buffer
- Crash Recovery: Restores buffers from orphaned WAL files on startup

Flow:
1. Message arrives → Save to WAL file (sessions/whatsapp/wal/{sender}_{timestamp}.json)
2. Add to RAM buffer → Reset 10-second timer
3. After 10s silence → Create combined /Needs_Action file
4. Delete WAL files only after successful write

Safety:
- If script crashes, WAL files persist
- On restart, orphaned WAL files are loaded and processed
- No message loss even if script dies mid-burst
"""

import asyncio
import json
import logging
import hashlib
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict

# Import from ai_employee utils
import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
from ai_employee.utils.file_utils import write_yaml_frontmatter

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)8s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)


@dataclass
class Message:
    """Represents a single WhatsApp message."""
    sender: str
    text: str
    timestamp: str
    contains_media: bool = False
    media_type: Optional[str] = None

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)


class MessageBuffer:
    """Buffer for messages from a single sender with debouncing timer."""

    def __init__(self, sender: str, silence_window: int = 10):
        """
        Initialize message buffer for a sender.

        Args:
            sender: WhatsApp sender identifier (phone number or name)
            silence_window: Seconds to wait for more messages (default 10)
        """
        self.sender = sender
        self.messages: List[Message] = []
        self.silence_window = silence_window
        self.last_update = datetime.now(timezone.utc)
        self.timer_task: Optional[asyncio.Task] = None

    def add_message(self, message: Message):
        """Add message to buffer and update timestamp."""
        self.messages.append(message)
        self.last_update = datetime.now(timezone.utc)
        logger.debug(f"Added message to buffer for {self.sender} (total: {len(self.messages)})")

    def get_combined_text(self) -> str:
        """Combine all buffered messages into single text block."""
        lines = []
        for msg in self.messages:
            media_note = f" [{msg.media_type}]" if msg.contains_media else ""
            lines.append(f"[{msg.timestamp}]{media_note} {msg.text}")
        return "\n\n".join(lines)


class WhatsAppDebouncer:
    """
    Manages message debouncing with Write-Ahead Log for crash recovery.

    Features:
    - 10-second silence window per sender
    - WAL persistence before RAM buffer
    - Crash recovery on startup
    - Combined output generation
    """

    def __init__(
        self,
        vault_path: Path,
        silence_window: int = 10,
        wal_dir: Optional[Path] = None
    ):
        """
        Initialize debouncer with WAL persistence.

        Args:
            vault_path: Path to Obsidian vault root
            silence_window: Seconds to wait for silence (default 10)
            wal_dir: Directory for Write-Ahead Log files
        """
        self.vault_path = Path(vault_path)
        self.needs_action_dir = self.vault_path / "Needs_Action"
        self.silence_window = silence_window

        # WAL directory setup
        if wal_dir is None:
            wal_dir = self.vault_path.parent / "sessions" / "whatsapp" / "wal"
        self.wal_dir = Path(wal_dir)
        self.wal_dir.mkdir(parents=True, exist_ok=True)

        # In-memory buffers
        self.buffers: Dict[str, MessageBuffer] = {}

        logger.info(f"WhatsAppDebouncer initialized (silence_window={silence_window}s)")
        logger.info(f"Vault: {self.vault_path}")
        logger.info(f"WAL: {self.wal_dir}")

    async def on_message(self, sender: str, text: str, timestamp: str,
                        contains_media: bool = False, media_type: Optional[str] = None):
        """
        Handle incoming message with WAL persistence and debouncing.

        Flow:
        1. Create Message object
        2. Save to WAL file FIRST (crash safety)
        3. Add to RAM buffer
        4. Reset/create timer

        Args:
            sender: Sender identifier
            text: Message text content
            timestamp: ISO 8601 timestamp
            contains_media: Whether message has media attachment
            media_type: Type of media (image, video, document, etc.)
        """
        message = Message(
            sender=sender,
            text=text,
            timestamp=timestamp,
            contains_media=contains_media,
            media_type=media_type
        )

        # STEP 1: Save to WAL BEFORE adding to buffer (crash safety)
        wal_file = self._save_to_wal(message)
        logger.info(f"Message from {sender} saved to WAL: {wal_file.name}")

        # STEP 2: Add to RAM buffer
        if sender not in self.buffers:
            self.buffers[sender] = MessageBuffer(sender, self.silence_window)

        buffer = self.buffers[sender]
        buffer.add_message(message)

        # STEP 3: Cancel existing timer and start new one
        if buffer.timer_task and not buffer.timer_task.done():
            buffer.timer_task.cancel()
            logger.debug(f"Reset timer for {sender}")

        buffer.timer_task = asyncio.create_task(
            self._wait_and_flush(sender)
        )
        logger.info(
            f"Started {self.silence_window}s timer for {sender} "
            f"(buffer size: {len(buffer.messages)})"
        )

    async def _wait_and_flush(self, sender: str):
        """
        Wait for silence window, then flush buffer to /Needs_Action.

        This is called after each message. If another message arrives,
        the timer is cancelled and restarted, implementing the debouncing.

        Args:
            sender: Sender identifier
        """
        try:
            await asyncio.sleep(self.silence_window)

            # Silence achieved - flush buffer
            buffer = self.buffers[sender]
            logger.info(
                f"Silence window complete for {sender} - "
                f"flushing {len(buffer.messages)} messages"
            )

            self._create_task_file(sender, buffer)
            self._delete_wal_files(sender)

            # Clean up buffer
            del self.buffers[sender]

        except asyncio.CancelledError:
            logger.debug(f"Timer cancelled for {sender} (new message arrived)")

    def _save_to_wal(self, message: Message) -> Path:
        """
        Save message to Write-Ahead Log for crash recovery.

        WAL filename format: {sender_hash}_{timestamp_ms}.json

        Args:
            message: Message to persist

        Returns:
            Path to created WAL file
        """
        sender_hash = hashlib.md5(message.sender.encode()).hexdigest()[:8]
        timestamp_ms = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
        filename = f"{sender_hash}_{timestamp_ms}.json"

        wal_file = self.wal_dir / filename

        with open(wal_file, 'w', encoding='utf-8') as f:
            json.dump(message.to_dict(), f, indent=2, ensure_ascii=False)

        return wal_file

    def _delete_wal_files(self, sender: str):
        """
        Delete all WAL files for sender after successful task file creation.

        This is only called AFTER the /Needs_Action file is successfully written.

        Args:
            sender: Sender identifier
        """
        sender_hash = hashlib.md5(sender.encode()).hexdigest()[:8]
        deleted_count = 0

        for wal_file in self.wal_dir.glob(f"{sender_hash}_*.json"):
            try:
                wal_file.unlink()
                deleted_count += 1
            except Exception as e:
                logger.error(f"Failed to delete WAL file {wal_file}: {e}")

        logger.info(f"Deleted {deleted_count} WAL files for {sender}")

    def _create_task_file(self, sender: str, buffer: MessageBuffer):
        """
        Create combined task file in /Needs_Action with all buffered messages.

        Frontmatter:
        - type: whatsapp
        - from: {sender}
        - message_count: {n}
        - first_message: {timestamp}
        - last_message: {timestamp}
        - status: pending

        Args:
            sender: Sender identifier
            buffer: MessageBuffer with accumulated messages
        """
        # Generate filename with sanitized sender name
        safe_sender = "".join(c if c.isalnum() else "_" for c in sender)
        timestamp_str = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        filename = f"WHATSAPP_{safe_sender}_{timestamp_str}.md"

        filepath = self.needs_action_dir / filename

        # Create frontmatter
        frontmatter = {
            "type": "whatsapp",
            "from": sender,
            "message_count": len(buffer.messages),
            "first_message": buffer.messages[0].timestamp,
            "last_message": buffer.messages[-1].timestamp,
            "status": "pending",
            "created": datetime.now(timezone.utc).isoformat()
        }

        # Create body with combined messages
        body = f"# WhatsApp Messages from {sender}\n\n"
        body += f"**Total messages**: {len(buffer.messages)}\n"
        body += f"**Time range**: {buffer.messages[0].timestamp} → {buffer.messages[-1].timestamp}\n\n"
        body += "---\n\n"
        body += buffer.get_combined_text()

        # Write file using utility
        try:
            write_yaml_frontmatter(str(filepath), frontmatter, body)
            logger.info(f"Created task file: {filename}")
        except Exception as e:
            logger.error(f"Failed to create task file {filename}: {e}")
            raise

    async def recover_from_wal(self):
        """
        Recover from crash by loading orphaned WAL files.

        On startup, check for existing WAL files:
        1. Group by sender (using hash in filename)
        2. Sort by timestamp
        3. Load messages into buffers
        4. Start timers

        This ensures no messages are lost even if script crashes.
        """
        wal_files = sorted(self.wal_dir.glob("*.json"))

        if not wal_files:
            logger.info("No orphaned WAL files found - clean start")
            return

        logger.warning(f"Found {len(wal_files)} orphaned WAL files - recovering...")

        # Group WAL files by sender hash
        sender_files: Dict[str, List[Path]] = {}

        for wal_file in wal_files:
            try:
                sender_hash = wal_file.stem.split('_')[0]

                if sender_hash not in sender_files:
                    sender_files[sender_hash] = []

                sender_files[sender_hash].append(wal_file)

            except Exception as e:
                logger.error(f"Failed to parse WAL filename {wal_file.name}: {e}")

        # Restore each sender's buffer
        for sender_hash, files in sender_files.items():
            try:
                await self._restore_sender_buffer(sender_hash, files)
            except Exception as e:
                logger.error(f"Failed to restore buffer for sender {sender_hash}: {e}")

    async def _restore_sender_buffer(self, sender_hash: str, wal_files: List[Path]):
        """
        Restore a sender's buffer from WAL files.

        Args:
            sender_hash: MD5 hash of sender
            wal_files: List of WAL files for this sender
        """
        messages = []

        # Load all messages
        for wal_file in sorted(wal_files):
            try:
                with open(wal_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    message = Message(**data)
                    messages.append(message)
            except Exception as e:
                logger.error(f"Failed to load WAL file {wal_file.name}: {e}")

        if not messages:
            logger.warning(f"No valid messages found for sender {sender_hash}")
            return

        sender = messages[0].sender
        logger.info(f"Recovered {len(messages)} messages for {sender}")

        # Check how old the last message is
        last_msg_time = datetime.fromisoformat(messages[-1].timestamp.replace('Z', '+00:00'))
        age_seconds = (datetime.now(timezone.utc) - last_msg_time).total_seconds()

        if age_seconds > self.silence_window:
            # Messages are old - flush immediately
            logger.info(
                f"Messages from {sender} are {age_seconds:.0f}s old - "
                f"flushing immediately"
            )
            buffer = MessageBuffer(sender, self.silence_window)
            for msg in messages:
                buffer.add_message(msg)

            self._create_task_file(sender, buffer)
            self._delete_wal_files(sender)

        else:
            # Messages are recent - restore buffer with timer
            remaining_time = self.silence_window - age_seconds
            logger.info(
                f"Messages from {sender} are recent - "
                f"restarting timer ({remaining_time:.0f}s remaining)"
            )

            buffer = MessageBuffer(sender, self.silence_window)
            for msg in messages:
                buffer.add_message(msg)

            self.buffers[sender] = buffer

            # Start timer for remaining time
            buffer.timer_task = asyncio.create_task(
                self._wait_remaining_time(sender, remaining_time)
            )

    async def _wait_remaining_time(self, sender: str, remaining_seconds: float):
        """
        Wait for remaining time after crash recovery, then flush.

        Args:
            sender: Sender identifier
            remaining_seconds: Seconds remaining in silence window
        """
        try:
            await asyncio.sleep(remaining_seconds)

            buffer = self.buffers[sender]
            logger.info(f"Recovered buffer for {sender} - flushing after timer")

            self._create_task_file(sender, buffer)
            self._delete_wal_files(sender)
            del self.buffers[sender]

        except asyncio.CancelledError:
            logger.debug(f"Recovered timer cancelled for {sender} (new message)")


async def main():
    """
    Main entry point for WhatsApp monitor.

    In production, this would:
    1. Initialize debouncer
    2. Recover from WAL
    3. Connect to Playwright MCP
    4. Poll for messages
    5. Feed messages to debouncer
    """
    vault_path = Path(__file__).parent.parent  # AI_Employee_Vault root

    debouncer = WhatsAppDebouncer(
        vault_path=vault_path,
        silence_window=10
    )

    # Recover from any crash
    await debouncer.recover_from_wal()

    logger.info("WhatsApp monitor started - waiting for messages...")

    # TODO: Connect to Playwright MCP and poll for messages
    # For now, simulate with test messages

    try:
        # Keep running
        while True:
            await asyncio.sleep(1)

    except KeyboardInterrupt:
        logger.info("Shutting down gracefully...")


if __name__ == "__main__":
    asyncio.run(main())
