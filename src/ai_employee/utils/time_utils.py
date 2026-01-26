"""Time utilities for timestamp parsing, expiration checking, and time calculations.

This module provides functions for working with ISO timestamps, checking
expiration times, and calculating time-based values.
"""

import logging
from datetime import datetime, timedelta, timezone
from typing import Optional

logger = logging.getLogger(__name__)


def parse_timestamp(timestamp_str: str) -> Optional[datetime]:
    """Parse ISO 8601 timestamp string to datetime object.

    Args:
        timestamp_str: ISO 8601 formatted timestamp (e.g., "2026-01-15T10:30:00Z")

    Returns:
        datetime object in UTC, or None if parsing fails
    """
    try:
        # Handle various ISO formats
        # Try with Z suffix first
        if timestamp_str.endswith('Z'):
            dt = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
        else:
            dt = datetime.fromisoformat(timestamp_str)

        # Ensure timezone-aware (convert to UTC if naive)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
            logger.warning(f"Naive datetime converted to UTC: {timestamp_str}")
        else:
            # Convert to UTC
            dt = dt.astimezone(timezone.utc)

        return dt

    except (ValueError, AttributeError) as e:
        logger.error(f"Failed to parse timestamp '{timestamp_str}': {e}")
        return None


def is_expired(timestamp: datetime, grace_period_seconds: int = 0) -> bool:
    """Check if a timestamp has expired (is in the past).

    Args:
        timestamp: datetime object to check
        grace_period_seconds: Optional grace period to add before considering expired

    Returns:
        True if timestamp is in the past (accounting for grace period)
    """
    now = datetime.now(timezone.utc)

    # Ensure timestamp is timezone-aware
    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)
        logger.warning("Naive timestamp converted to UTC for expiration check")

    # Add grace period
    expiration_time = timestamp + timedelta(seconds=grace_period_seconds)

    return now > expiration_time


def calculate_expiration(base_time: Optional[datetime] = None, hours: int = 24) -> datetime:
    """Calculate expiration timestamp from base time + hours offset.

    Args:
        base_time: Starting time (defaults to now if None)
        hours: Number of hours until expiration (default 24)

    Returns:
        datetime object representing expiration time in UTC
    """
    if base_time is None:
        base_time = datetime.now(timezone.utc)

    # Ensure timezone-aware
    if base_time.tzinfo is None:
        base_time = base_time.replace(tzinfo=timezone.utc)

    expiration = base_time + timedelta(hours=hours)
    logger.debug(f"Calculated expiration: {expiration.isoformat()} ({hours}h from {base_time.isoformat()})")

    return expiration


def format_relative_time(timestamp: datetime) -> str:
    """Format timestamp as relative time string (e.g., '2 hours ago', '3 days ago').

    Args:
        timestamp: datetime object to format

    Returns:
        Human-readable relative time string
    """
    now = datetime.now(timezone.utc)

    # Ensure timezone-aware
    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)

    delta = now - timestamp
    seconds = int(delta.total_seconds())

    if seconds < 0:
        return "in the future"
    elif seconds < 60:
        return f"{seconds}s ago"
    elif seconds < 3600:
        minutes = seconds // 60
        return f"{minutes}m ago"
    elif seconds < 86400:
        hours = seconds // 3600
        return f"{hours}h ago"
    elif seconds < 604800:  # 7 days
        days = seconds // 86400
        return f"{days}d ago"
    elif seconds < 2592000:  # 30 days
        weeks = seconds // 604800
        return f"{weeks}w ago"
    else:
        months = seconds // 2592000
        return f"{months}mo ago"


def calculate_age_seconds(timestamp: datetime) -> int:
    """Calculate age in seconds from timestamp to now.

    Args:
        timestamp: datetime object to calculate age from

    Returns:
        Age in seconds (positive number)
    """
    now = datetime.now(timezone.utc)

    # Ensure timezone-aware
    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)

    delta = now - timestamp
    return max(0, int(delta.total_seconds()))


def time_until_expiration(expiration_time: datetime) -> Optional[timedelta]:
    """Calculate time remaining until expiration.

    Args:
        expiration_time: datetime object representing expiration

    Returns:
        timedelta until expiration, or None if already expired
    """
    now = datetime.now(timezone.utc)

    # Ensure timezone-aware
    if expiration_time.tzinfo is None:
        expiration_time = expiration_time.replace(tzinfo=timezone.utc)

    delta = expiration_time - now

    if delta.total_seconds() <= 0:
        return None

    return delta


def get_current_timestamp() -> datetime:
    """Get current UTC timestamp.

    Returns:
        datetime object in UTC
    """
    return datetime.now(timezone.utc)


def format_iso_timestamp(dt: Optional[datetime] = None) -> str:
    """Format datetime as ISO 8601 string with Z suffix.

    Args:
        dt: datetime object (defaults to now if None)

    Returns:
        ISO 8601 formatted string with Z suffix
    """
    if dt is None:
        dt = datetime.now(timezone.utc)

    # Ensure timezone-aware and in UTC
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    else:
        dt = dt.astimezone(timezone.utc)

    return dt.strftime('%Y-%m-%dT%H:%M:%SZ')
