"""Validation utilities for email, file paths, and cron expressions.

This module provides functions for validating common input types used
throughout the AI Employee system.
"""

import re
import logging
from pathlib import Path
from typing import Optional, Tuple

logger = logging.getLogger(__name__)


def validate_email(email: str) -> Tuple[bool, Optional[str]]:
    """Validate email address format.

    Args:
        email: Email address string to validate

    Returns:
        Tuple of (is_valid: bool, error_message: Optional[str])
    """
    if not email or not isinstance(email, str):
        return False, "Email must be a non-empty string"

    # Basic email regex pattern
    # Matches: user@domain.com, user.name+tag@subdomain.example.com
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'

    if not re.match(pattern, email):
        return False, f"Invalid email format: {email}"

    # Additional checks
    if len(email) > 254:  # RFC 5321
        return False, "Email address too long (max 254 characters)"

    local_part, domain = email.rsplit('@', 1)

    if len(local_part) > 64:  # RFC 5321
        return False, "Local part too long (max 64 characters)"

    if len(domain) > 253:
        return False, "Domain too long (max 253 characters)"

    # Check for consecutive dots
    if '..' in email:
        return False, "Email contains consecutive dots"

    # Check domain has at least one dot
    if '.' not in domain:
        return False, "Domain must contain at least one dot"

    logger.debug(f"Email validated: {email}")
    return True, None


def validate_file_path(file_path: str, must_exist: bool = False, must_be_file: bool = True) -> Tuple[bool, Optional[str]]:
    """Validate file path.

    Args:
        file_path: File path string to validate
        must_exist: If True, path must exist on filesystem
        must_be_file: If True, path must be a file (not directory)

    Returns:
        Tuple of (is_valid: bool, error_message: Optional[str])
    """
    if not file_path or not isinstance(file_path, str):
        return False, "File path must be a non-empty string"

    try:
        path = Path(file_path)

        # Check for null bytes (security)
        if '\0' in file_path:
            return False, "File path contains null bytes"

        # Check absolute vs relative
        if not path.is_absolute():
            logger.warning(f"Relative path provided: {file_path}")

        # Existence checks
        if must_exist and not path.exists():
            return False, f"Path does not exist: {file_path}"

        if must_exist and must_be_file and not path.is_file():
            return False, f"Path is not a file: {file_path}"

        if must_exist and not must_be_file and not path.is_dir():
            return False, f"Path is not a directory: {file_path}"

        logger.debug(f"File path validated: {file_path}")
        return True, None

    except (OSError, ValueError) as e:
        return False, f"Invalid file path: {str(e)}"


def validate_cron_expression(cron_expr: str) -> Tuple[bool, Optional[str]]:
    """Validate cron expression format (5-field format).

    Args:
        cron_expr: Cron expression string (e.g., "0 20 * * 0")

    Returns:
        Tuple of (is_valid: bool, error_message: Optional[str])

    Supports:
        - Minute (0-59)
        - Hour (0-23)
        - Day of month (1-31)
        - Month (1-12)
        - Day of week (0-6, Sunday=0)
        - Wildcards (*), ranges (1-5), steps (*/5), lists (1,3,5)
    """
    if not cron_expr or not isinstance(cron_expr, str):
        return False, "Cron expression must be a non-empty string"

    fields = cron_expr.strip().split()

    if len(fields) != 5:
        return False, f"Cron expression must have exactly 5 fields, got {len(fields)}"

    # Field constraints: (name, min, max)
    field_specs = [
        ("minute", 0, 59),
        ("hour", 0, 23),
        ("day", 1, 31),
        ("month", 1, 12),
        ("weekday", 0, 6)
    ]

    for i, (field_value, (field_name, min_val, max_val)) in enumerate(zip(fields, field_specs)):
        is_valid, error = _validate_cron_field(field_value, field_name, min_val, max_val)
        if not is_valid:
            return False, f"Field {i+1} ({field_name}): {error}"

    logger.debug(f"Cron expression validated: {cron_expr}")
    return True, None


def _validate_cron_field(field: str, name: str, min_val: int, max_val: int) -> Tuple[bool, Optional[str]]:
    """Validate a single cron field.

    Args:
        field: Field value (e.g., "*", "5", "1-5", "*/10", "1,3,5")
        name: Field name for error messages
        min_val: Minimum allowed value
        max_val: Maximum allowed value

    Returns:
        Tuple of (is_valid: bool, error_message: Optional[str])
    """
    # Wildcard
    if field == '*':
        return True, None

    # Step values (*/5)
    if field.startswith('*/'):
        try:
            step = int(field[2:])
            if step < 1:
                return False, "Step value must be positive"
            return True, None
        except ValueError:
            return False, f"Invalid step value: {field}"

    # Ranges (1-5)
    if '-' in field:
        try:
            start, end = field.split('-', 1)
            start_val = int(start)
            end_val = int(end)

            if start_val < min_val or start_val > max_val:
                return False, f"Start value {start_val} out of range [{min_val}-{max_val}]"

            if end_val < min_val or end_val > max_val:
                return False, f"End value {end_val} out of range [{min_val}-{max_val}]"

            if start_val > end_val:
                return False, f"Start value {start_val} greater than end value {end_val}"

            return True, None
        except ValueError:
            return False, f"Invalid range format: {field}"

    # Lists (1,3,5)
    if ',' in field:
        values = field.split(',')
        for val in values:
            try:
                num = int(val)
                if num < min_val or num > max_val:
                    return False, f"Value {num} out of range [{min_val}-{max_val}]"
            except ValueError:
                return False, f"Invalid list value: {val}"
        return True, None

    # Single value
    try:
        num = int(field)
        if num < min_val or num > max_val:
            return False, f"Value {num} out of range [{min_val}-{max_val}]"
        return True, None
    except ValueError:
        return False, f"Invalid value: {field}"


def validate_url(url: str) -> Tuple[bool, Optional[str]]:
    """Validate URL format.

    Args:
        url: URL string to validate

    Returns:
        Tuple of (is_valid: bool, error_message: Optional[str])
    """
    if not url or not isinstance(url, str):
        return False, "URL must be a non-empty string"

    # Basic URL regex (http/https)
    pattern = r'^https?://[a-zA-Z0-9.-]+(:[0-9]+)?(/.*)?$'

    if not re.match(pattern, url):
        return False, f"Invalid URL format: {url}"

    if len(url) > 2048:
        return False, "URL too long (max 2048 characters)"

    logger.debug(f"URL validated: {url}")
    return True, None


def validate_yaml_frontmatter(frontmatter: dict, required_fields: list) -> Tuple[bool, Optional[str]]:
    """Validate YAML frontmatter contains required fields.

    Args:
        frontmatter: Dictionary of frontmatter fields
        required_fields: List of required field names

    Returns:
        Tuple of (is_valid: bool, error_message: Optional[str])
    """
    if not isinstance(frontmatter, dict):
        return False, "Frontmatter must be a dictionary"

    missing_fields = [field for field in required_fields if field not in frontmatter]

    if missing_fields:
        return False, f"Missing required fields: {', '.join(missing_fields)}"

    logger.debug(f"Frontmatter validated with {len(frontmatter)} fields")
    return True, None
