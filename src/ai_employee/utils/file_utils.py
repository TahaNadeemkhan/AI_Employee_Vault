"""File utilities for YAML frontmatter handling and file operations.

This module provides functions for reading/writing markdown files with YAML
frontmatter and safe file operations with logging.
"""

import yaml
import logging
import shutil
from pathlib import Path
from typing import Dict, Any, Tuple, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


def read_yaml_frontmatter(file_path: str) -> Tuple[Dict[str, Any], str]:
    """Read markdown file and extract YAML frontmatter and content.

    Args:
        file_path: Path to the markdown file

    Returns:
        Tuple of (frontmatter_dict, content_string)

    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If YAML frontmatter is malformed
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    content = path.read_text(encoding='utf-8')

    # Check for YAML frontmatter (--- delimiters)
    if not content.startswith('---\n'):
        return {}, content

    try:
        # Split on first occurrence of closing ---
        parts = content.split('\n---\n', 1)
        if len(parts) != 2:
            # Try alternative format with ---\n at end
            parts = content.split('---\n', 2)
            if len(parts) < 3:
                return {}, content
            yaml_content = parts[1]
            body_content = parts[2] if len(parts) > 2 else ""
        else:
            yaml_content = parts[0].replace('---\n', '', 1)
            body_content = parts[1]

        # Parse YAML
        frontmatter = yaml.safe_load(yaml_content) or {}
        return frontmatter, body_content.strip()

    except yaml.YAMLError as e:
        logger.error(f"Failed to parse YAML frontmatter in {file_path}: {e}")
        raise ValueError(f"Malformed YAML frontmatter: {e}")


def write_yaml_frontmatter(file_path: str, frontmatter: Dict[str, Any], content: str) -> None:
    """Write markdown file with YAML frontmatter.

    Args:
        file_path: Path to write the file
        frontmatter: Dictionary of frontmatter fields
        content: Body content of the markdown file
    """
    path = Path(file_path)

    # Ensure parent directory exists
    path.parent.mkdir(parents=True, exist_ok=True)

    # Format YAML frontmatter
    yaml_str = yaml.dump(frontmatter, default_flow_style=False, allow_unicode=True)

    # Combine frontmatter and content
    full_content = f"---\n{yaml_str}---\n\n{content}"

    # Write to file
    path.write_text(full_content, encoding='utf-8')
    logger.info(f"Wrote file with frontmatter: {file_path}")


def move_file_with_logging(source: str, destination: str, create_backup: bool = False) -> bool:
    """Move file from source to destination with logging and optional backup.

    Args:
        source: Source file path
        destination: Destination file path
        create_backup: If True, create backup of destination if it exists

    Returns:
        True if successful, False otherwise
    """
    src_path = Path(source)
    dest_path = Path(destination)

    if not src_path.exists():
        logger.error(f"Source file not found: {source}")
        return False

    try:
        # Create destination directory if needed
        dest_path.parent.mkdir(parents=True, exist_ok=True)

        # Handle existing destination file
        if dest_path.exists():
            if create_backup:
                backup_path = dest_path.with_suffix(f'.backup.{datetime.now().strftime("%Y%m%d_%H%M%S")}{dest_path.suffix}')
                shutil.copy2(dest_path, backup_path)
                logger.info(f"Created backup: {backup_path}")
            else:
                logger.warning(f"Destination exists, will be overwritten: {destination}")

        # Move file
        shutil.move(str(src_path), str(dest_path))
        logger.info(f"Moved file: {source} → {destination}")
        return True

    except Exception as e:
        logger.error(f"Failed to move file {source} → {destination}: {e}")
        return False


def update_frontmatter_field(file_path: str, field: str, value: Any) -> bool:
    """Update a single field in file's YAML frontmatter.

    Args:
        file_path: Path to the markdown file
        field: Field name to update
        value: New value for the field

    Returns:
        True if successful, False otherwise
    """
    try:
        frontmatter, content = read_yaml_frontmatter(file_path)
        frontmatter[field] = value
        write_yaml_frontmatter(file_path, frontmatter, content)
        logger.info(f"Updated {field} in {file_path}")
        return True
    except Exception as e:
        logger.error(f"Failed to update frontmatter field in {file_path}: {e}")
        return False


def atomic_write(file_path: str, content: str) -> bool:
    """Write file atomically using temp file + rename pattern.

    Args:
        file_path: Path to write the file
        content: Content to write

    Returns:
        True if successful, False otherwise
    """
    path = Path(file_path)
    temp_path = path.with_suffix(f'.tmp.{datetime.now().strftime("%Y%m%d_%H%M%S")}')

    try:
        # Write to temp file
        temp_path.write_text(content, encoding='utf-8')

        # Atomic rename
        temp_path.replace(path)
        logger.info(f"Atomically wrote file: {file_path}")
        return True

    except Exception as e:
        logger.error(f"Atomic write failed for {file_path}: {e}")
        if temp_path.exists():
            temp_path.unlink()
        return False
