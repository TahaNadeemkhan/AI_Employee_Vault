"""Unit tests for file_utils module.

Tests cover:
- read_yaml_frontmatter()
- write_yaml_frontmatter()
- move_file_with_logging()
- update_frontmatter_field()
- atomic_write()
- Error handling scenarios
"""

import pytest
from pathlib import Path
from ai_employee.utils.file_utils import (
    read_yaml_frontmatter,
    write_yaml_frontmatter,
    move_file_with_logging,
    update_frontmatter_field,
    atomic_write
)


class TestReadYAMLFrontmatter:
    """Tests for read_yaml_frontmatter function."""

    def test_read_valid_frontmatter(self, tmp_path):
        """Test reading file with valid YAML frontmatter."""
        test_file = tmp_path / "test.md"
        content = """---
type: email
from: test@example.com
priority: high
---

This is the body content."""

        test_file.write_text(content)

        frontmatter, body = read_yaml_frontmatter(str(test_file))

        assert frontmatter == {
            "type": "email",
            "from": "test@example.com",
            "priority": "high"
        }
        assert body == "This is the body content."

    def test_read_file_without_frontmatter(self, tmp_path):
        """Test reading file without YAML frontmatter."""
        test_file = tmp_path / "test.md"
        content = "Just plain content without frontmatter"
        test_file.write_text(content)

        frontmatter, body = read_yaml_frontmatter(str(test_file))

        assert frontmatter == {}
        assert body == content

    def test_read_nonexistent_file(self, tmp_path):
        """Test reading file that doesn't exist raises FileNotFoundError."""
        with pytest.raises(FileNotFoundError):
            read_yaml_frontmatter(str(tmp_path / "nonexistent.md"))

    def test_read_malformed_yaml(self, tmp_path):
        """Test reading file with malformed YAML raises ValueError."""
        test_file = tmp_path / "test.md"
        content = """---
type: email
  bad: indentation
    very: bad
---

Body content"""
        test_file.write_text(content)

        with pytest.raises(ValueError, match="Malformed YAML frontmatter"):
            read_yaml_frontmatter(str(test_file))


class TestWriteYAMLFrontmatter:
    """Tests for write_yaml_frontmatter function."""

    def test_write_valid_frontmatter(self, tmp_path):
        """Test writing file with YAML frontmatter."""
        test_file = tmp_path / "output.md"
        frontmatter = {
            "type": "task",
            "status": "pending",
            "priority": 1
        }
        body = "Task description here"

        write_yaml_frontmatter(str(test_file), frontmatter, body)

        assert test_file.exists()
        content = test_file.read_text()
        assert "---" in content
        assert "type: task" in content
        assert "Task description here" in content

    def test_write_creates_parent_directory(self, tmp_path):
        """Test that write creates parent directories if needed."""
        test_file = tmp_path / "subdir" / "nested" / "file.md"
        frontmatter = {"test": "value"}
        body = "Content"

        write_yaml_frontmatter(str(test_file), frontmatter, body)

        assert test_file.exists()
        assert test_file.parent.exists()


class TestMoveFileWithLogging:
    """Tests for move_file_with_logging function."""

    def test_move_file_success(self, tmp_path):
        """Test successful file move."""
        source = tmp_path / "source.txt"
        dest = tmp_path / "dest.txt"
        source.write_text("test content")

        result = move_file_with_logging(str(source), str(dest))

        assert result is True
        assert not source.exists()
        assert dest.exists()
        assert dest.read_text() == "test content"

    def test_move_nonexistent_source(self, tmp_path):
        """Test moving nonexistent file returns False."""
        source = tmp_path / "nonexistent.txt"
        dest = tmp_path / "dest.txt"

        result = move_file_with_logging(str(source), str(dest))

        assert result is False

    def test_move_with_backup(self, tmp_path):
        """Test moving file with backup of existing destination."""
        source = tmp_path / "source.txt"
        dest = tmp_path / "dest.txt"
        source.write_text("new content")
        dest.write_text("old content")

        result = move_file_with_logging(str(source), str(dest), create_backup=True)

        assert result is True
        assert dest.read_text() == "new content"
        # Check backup was created
        backups = list(tmp_path.glob("dest.backup.*.txt"))
        assert len(backups) == 1
        assert backups[0].read_text() == "old content"

    def test_move_creates_destination_directory(self, tmp_path):
        """Test that move creates destination directory if needed."""
        source = tmp_path / "source.txt"
        dest = tmp_path / "subdir" / "dest.txt"
        source.write_text("content")

        result = move_file_with_logging(str(source), str(dest))

        assert result is True
        assert dest.exists()


class TestUpdateFrontmatterField:
    """Tests for update_frontmatter_field function."""

    def test_update_existing_field(self, tmp_path):
        """Test updating an existing frontmatter field."""
        test_file = tmp_path / "test.md"
        frontmatter = {"status": "pending", "priority": "low"}
        body = "Content"
        write_yaml_frontmatter(str(test_file), frontmatter, body)

        result = update_frontmatter_field(str(test_file), "status", "completed")

        assert result is True
        updated_fm, _ = read_yaml_frontmatter(str(test_file))
        assert updated_fm["status"] == "completed"
        assert updated_fm["priority"] == "low"

    def test_add_new_field(self, tmp_path):
        """Test adding a new field to frontmatter."""
        test_file = tmp_path / "test.md"
        frontmatter = {"type": "task"}
        body = "Content"
        write_yaml_frontmatter(str(test_file), frontmatter, body)

        result = update_frontmatter_field(str(test_file), "assigned_to", "Alice")

        assert result is True
        updated_fm, _ = read_yaml_frontmatter(str(test_file))
        assert updated_fm["assigned_to"] == "Alice"


class TestAtomicWrite:
    """Tests for atomic_write function."""

    def test_atomic_write_success(self, tmp_path):
        """Test successful atomic write."""
        test_file = tmp_path / "test.txt"
        content = "This is atomic content"

        result = atomic_write(str(test_file), content)

        assert result is True
        assert test_file.exists()
        assert test_file.read_text() == content

    def test_atomic_write_overwrites_existing(self, tmp_path):
        """Test atomic write overwrites existing file."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("old content")

        result = atomic_write(str(test_file), "new content")

        assert result is True
        assert test_file.read_text() == "new content"

    def test_atomic_write_no_temp_file_left(self, tmp_path):
        """Test that no temporary files are left after atomic write."""
        test_file = tmp_path / "test.txt"
        content = "content"

        atomic_write(str(test_file), content)

        # Check no .tmp files exist
        tmp_files = list(tmp_path.glob("*.tmp.*"))
        assert len(tmp_files) == 0
