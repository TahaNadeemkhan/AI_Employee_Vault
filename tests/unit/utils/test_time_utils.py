"""Unit tests for time_utils module.

Tests cover:
- parse_timestamp()
- is_expired()
- calculate_expiration()
- format_relative_time()
- calculate_age_seconds()
- time_until_expiration()
- format_iso_timestamp()
"""

import pytest
from datetime import datetime, timedelta, timezone
from ai_employee.utils.time_utils import (
    parse_timestamp,
    is_expired,
    calculate_expiration,
    format_relative_time,
    calculate_age_seconds,
    time_until_expiration,
    format_iso_timestamp
)


class TestParseTimestamp:
    """Tests for parse_timestamp function."""

    def test_parse_iso_with_z_suffix(self):
        """Test parsing ISO 8601 timestamp with Z suffix."""
        timestamp_str = "2026-01-15T10:30:00Z"
        result = parse_timestamp(timestamp_str)

        assert result is not None
        assert result.year == 2026
        assert result.month == 1
        assert result.day == 15
        assert result.hour == 10
        assert result.minute == 30
        assert result.second == 0
        assert result.tzinfo == timezone.utc

    def test_parse_iso_with_offset(self):
        """Test parsing ISO 8601 timestamp with timezone offset."""
        timestamp_str = "2026-01-15T10:30:00+05:00"
        result = parse_timestamp(timestamp_str)

        assert result is not None
        # Should be converted to UTC
        assert result.tzinfo == timezone.utc

    def test_parse_naive_timestamp(self):
        """Test parsing naive timestamp (no timezone info)."""
        timestamp_str = "2026-01-15T10:30:00"
        result = parse_timestamp(timestamp_str)

        assert result is not None
        # Should be converted to UTC
        assert result.tzinfo == timezone.utc

    def test_parse_invalid_timestamp(self):
        """Test parsing invalid timestamp returns None."""
        result = parse_timestamp("not-a-timestamp")
        assert result is None

    def test_parse_empty_string(self):
        """Test parsing empty string returns None."""
        result = parse_timestamp("")
        assert result is None


class TestIsExpired:
    """Tests for is_expired function."""

    def test_expired_timestamp(self):
        """Test that past timestamp is expired."""
        past_time = datetime.now(timezone.utc) - timedelta(hours=1)
        assert is_expired(past_time) is True

    def test_future_timestamp(self):
        """Test that future timestamp is not expired."""
        future_time = datetime.now(timezone.utc) + timedelta(hours=1)
        assert is_expired(future_time) is False

    def test_expired_with_grace_period(self):
        """Test expiration check with grace period."""
        # 30 seconds ago
        past_time = datetime.now(timezone.utc) - timedelta(seconds=30)

        # Without grace period, should be expired
        assert is_expired(past_time, grace_period_seconds=0) is True

        # With 60 second grace period, should not be expired
        assert is_expired(past_time, grace_period_seconds=60) is False

    def test_expired_naive_timestamp(self):
        """Test that naive timestamp is handled correctly."""
        # Create naive datetime (no timezone)
        past_time = datetime.now() - timedelta(hours=1)
        # Remove timezone info to make it naive
        past_time = past_time.replace(tzinfo=None)

        # Should still work (converts to UTC)
        result = is_expired(past_time)
        assert isinstance(result, bool)

    def test_expired_exactly_now(self):
        """Test timestamp exactly at current time."""
        now = datetime.now(timezone.utc)
        # Should be considered expired (now > now is False)
        assert is_expired(now) is False


class TestCalculateExpiration:
    """Tests for calculate_expiration function."""

    def test_calculate_default_24h_expiration(self):
        """Test default 24-hour expiration calculation."""
        result = calculate_expiration()

        now = datetime.now(timezone.utc)
        # Should be ~24 hours from now
        delta = result - now
        assert 23.9 < delta.total_seconds() / 3600 < 24.1

    def test_calculate_custom_hours_expiration(self):
        """Test custom hours expiration calculation."""
        base_time = datetime(2026, 1, 15, 10, 0, 0, tzinfo=timezone.utc)
        result = calculate_expiration(base_time, hours=48)

        expected = datetime(2026, 1, 17, 10, 0, 0, tzinfo=timezone.utc)
        assert result == expected

    def test_calculate_expiration_from_naive_time(self):
        """Test expiration calculation from naive datetime."""
        base_time = datetime(2026, 1, 15, 10, 0, 0)  # Naive
        result = calculate_expiration(base_time, hours=12)

        # Should convert to UTC and add 12 hours
        assert result.tzinfo == timezone.utc
        assert result.hour == 22  # 10 + 12

    def test_calculate_expiration_zero_hours(self):
        """Test expiration with zero hours (same time)."""
        base_time = datetime(2026, 1, 15, 10, 0, 0, tzinfo=timezone.utc)
        result = calculate_expiration(base_time, hours=0)

        assert result == base_time


class TestFormatRelativeTime:
    """Tests for format_relative_time function."""

    def test_format_seconds_ago(self):
        """Test formatting time less than 1 minute ago."""
        timestamp = datetime.now(timezone.utc) - timedelta(seconds=30)
        result = format_relative_time(timestamp)
        assert result == "30s ago"

    def test_format_minutes_ago(self):
        """Test formatting time in minutes."""
        timestamp = datetime.now(timezone.utc) - timedelta(minutes=15)
        result = format_relative_time(timestamp)
        assert result == "15m ago"

    def test_format_hours_ago(self):
        """Test formatting time in hours."""
        timestamp = datetime.now(timezone.utc) - timedelta(hours=5)
        result = format_relative_time(timestamp)
        assert result == "5h ago"

    def test_format_days_ago(self):
        """Test formatting time in days."""
        timestamp = datetime.now(timezone.utc) - timedelta(days=3)
        result = format_relative_time(timestamp)
        assert result == "3d ago"

    def test_format_weeks_ago(self):
        """Test formatting time in weeks."""
        timestamp = datetime.now(timezone.utc) - timedelta(weeks=2)
        result = format_relative_time(timestamp)
        assert result == "2w ago"

    def test_format_months_ago(self):
        """Test formatting time in months."""
        timestamp = datetime.now(timezone.utc) - timedelta(days=60)
        result = format_relative_time(timestamp)
        assert result == "2mo ago"

    def test_format_future_time(self):
        """Test formatting future timestamp."""
        timestamp = datetime.now(timezone.utc) + timedelta(hours=1)
        result = format_relative_time(timestamp)
        assert result == "in the future"

    def test_format_naive_timestamp(self):
        """Test formatting naive timestamp."""
        timestamp = datetime.now() - timedelta(hours=2)
        timestamp = timestamp.replace(tzinfo=None)
        result = format_relative_time(timestamp)
        # Should handle gracefully
        assert "h ago" in result or "m ago" in result


class TestCalculateAgeSeconds:
    """Tests for calculate_age_seconds function."""

    def test_calculate_age_positive(self):
        """Test calculating age for past timestamp."""
        timestamp = datetime.now(timezone.utc) - timedelta(seconds=120)
        age = calculate_age_seconds(timestamp)

        assert 119 <= age <= 121  # Allow 1 second variance

    def test_calculate_age_recent(self):
        """Test calculating age for very recent timestamp."""
        timestamp = datetime.now(timezone.utc) - timedelta(seconds=5)
        age = calculate_age_seconds(timestamp)

        assert 4 <= age <= 6

    def test_calculate_age_future_timestamp(self):
        """Test that future timestamp returns 0."""
        timestamp = datetime.now(timezone.utc) + timedelta(seconds=60)
        age = calculate_age_seconds(timestamp)

        assert age == 0

    def test_calculate_age_naive_timestamp(self):
        """Test calculating age from naive timestamp."""
        timestamp = datetime.now() - timedelta(hours=1)
        timestamp = timestamp.replace(tzinfo=None)
        age = calculate_age_seconds(timestamp)

        # Should be approximately 3600 seconds
        assert 3590 <= age <= 3610


class TestTimeUntilExpiration:
    """Tests for time_until_expiration function."""

    def test_time_until_future_expiration(self):
        """Test calculating time until future expiration."""
        expiration = datetime.now(timezone.utc) + timedelta(hours=2)
        result = time_until_expiration(expiration)

        assert result is not None
        # Should be ~2 hours
        assert 7100 <= result.total_seconds() <= 7300

    def test_time_until_already_expired(self):
        """Test that expired timestamp returns None."""
        expiration = datetime.now(timezone.utc) - timedelta(hours=1)
        result = time_until_expiration(expiration)

        assert result is None

    def test_time_until_expiration_naive(self):
        """Test time until expiration with naive timestamp."""
        expiration = datetime.now() + timedelta(minutes=30)
        expiration = expiration.replace(tzinfo=None)
        result = time_until_expiration(expiration)

        assert result is not None
        # Should be ~30 minutes
        assert 1700 <= result.total_seconds() <= 1900

    def test_time_until_expiration_exactly_now(self):
        """Test expiration exactly at current time."""
        expiration = datetime.now(timezone.utc)
        result = time_until_expiration(expiration)

        # Should return None (already expired)
        assert result is None


class TestFormatISOTimestamp:
    """Tests for format_iso_timestamp function."""

    def test_format_current_time(self):
        """Test formatting current time as ISO string."""
        result = format_iso_timestamp()

        # Should end with Z
        assert result.endswith('Z')
        # Should be parseable
        parsed = datetime.fromisoformat(result.replace('Z', '+00:00'))
        assert parsed.tzinfo == timezone.utc

    def test_format_specific_datetime(self):
        """Test formatting specific datetime."""
        dt = datetime(2026, 1, 15, 10, 30, 45, tzinfo=timezone.utc)
        result = format_iso_timestamp(dt)

        assert result == "2026-01-15T10:30:45Z"

    def test_format_naive_datetime(self):
        """Test formatting naive datetime."""
        dt = datetime(2026, 1, 15, 10, 30, 45)
        result = format_iso_timestamp(dt)

        assert result == "2026-01-15T10:30:45Z"

    def test_format_datetime_with_offset(self):
        """Test formatting datetime with timezone offset."""
        # Create datetime with +05:00 offset
        from datetime import timezone as tz, timedelta as td
        offset = tz(td(hours=5))
        dt = datetime(2026, 1, 15, 15, 30, 45, tzinfo=offset)

        result = format_iso_timestamp(dt)

        # Should convert to UTC (15:30 +05:00 = 10:30 UTC)
        assert result == "2026-01-15T10:30:45Z"
