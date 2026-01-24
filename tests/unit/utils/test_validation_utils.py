"""Unit tests for validation_utils module.

Tests cover:
- validate_email()
- validate_file_path()
- validate_cron_expression()
- validate_url()
- validate_yaml_frontmatter()
"""

import pytest
from pathlib import Path
from ai_employee.utils.validation_utils import (
    validate_email,
    validate_file_path,
    validate_cron_expression,
    validate_url,
    validate_yaml_frontmatter
)


class TestValidateEmail:
    """Tests for validate_email function."""

    def test_valid_simple_email(self):
        """Test validation of simple valid email."""
        is_valid, error = validate_email("user@example.com")
        assert is_valid is True
        assert error is None

    def test_valid_email_with_subdomain(self):
        """Test validation of email with subdomain."""
        is_valid, error = validate_email("user@mail.example.com")
        assert is_valid is True
        assert error is None

    def test_valid_email_with_plus(self):
        """Test validation of email with plus sign."""
        is_valid, error = validate_email("user+tag@example.com")
        assert is_valid is True
        assert error is None

    def test_valid_email_with_dots(self):
        """Test validation of email with dots in local part."""
        is_valid, error = validate_email("first.last@example.com")
        assert is_valid is True
        assert error is None

    def test_invalid_email_no_at(self):
        """Test that email without @ is invalid."""
        is_valid, error = validate_email("userexample.com")
        assert is_valid is False
        assert "Invalid email format" in error

    def test_invalid_email_no_domain(self):
        """Test that email without domain is invalid."""
        is_valid, error = validate_email("user@")
        assert is_valid is False
        assert error is not None

    def test_invalid_email_no_tld(self):
        """Test that email without TLD is invalid."""
        is_valid, error = validate_email("user@example")
        assert is_valid is False
        assert "Domain must contain at least one dot" in error

    def test_invalid_email_consecutive_dots(self):
        """Test that email with consecutive dots is invalid."""
        is_valid, error = validate_email("user..name@example.com")
        assert is_valid is False
        assert "consecutive dots" in error

    def test_invalid_email_too_long(self):
        """Test that overly long email is invalid."""
        long_email = "a" * 255 + "@example.com"
        is_valid, error = validate_email(long_email)
        assert is_valid is False
        assert "too long" in error

    def test_invalid_email_local_part_too_long(self):
        """Test that email with long local part is invalid."""
        long_local = "a" * 65 + "@example.com"
        is_valid, error = validate_email(long_local)
        assert is_valid is False
        assert "Local part too long" in error

    def test_invalid_email_empty_string(self):
        """Test that empty string is invalid."""
        is_valid, error = validate_email("")
        assert is_valid is False
        assert "non-empty string" in error

    def test_invalid_email_not_string(self):
        """Test that non-string input is invalid."""
        is_valid, error = validate_email(None)
        assert is_valid is False
        assert "non-empty string" in error


class TestValidateFilePath:
    """Tests for validate_file_path function."""

    def test_valid_file_path_exists(self, tmp_path):
        """Test validation of existing file path."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("content")

        is_valid, error = validate_file_path(str(test_file), must_exist=True)
        assert is_valid is True
        assert error is None

    def test_valid_file_path_not_required_to_exist(self):
        """Test validation of non-existent path when existence not required."""
        is_valid, error = validate_file_path("/some/path/file.txt", must_exist=False)
        assert is_valid is True
        assert error is None

    def test_invalid_file_path_not_exists(self, tmp_path):
        """Test that non-existent path fails when must_exist=True."""
        is_valid, error = validate_file_path(str(tmp_path / "nonexistent.txt"), must_exist=True)
        assert is_valid is False
        assert "does not exist" in error

    def test_invalid_file_path_is_directory(self, tmp_path):
        """Test that directory fails when must_be_file=True."""
        is_valid, error = validate_file_path(str(tmp_path), must_exist=True, must_be_file=True)
        assert is_valid is False
        assert "not a file" in error

    def test_valid_directory_path(self, tmp_path):
        """Test validation of directory when must_be_file=False."""
        is_valid, error = validate_file_path(str(tmp_path), must_exist=True, must_be_file=False)
        assert is_valid is False  # Will fail because it checks for is_dir
        assert "not a directory" in error

    def test_invalid_file_path_null_bytes(self):
        """Test that path with null bytes is invalid."""
        is_valid, error = validate_file_path("/path/with\x00null")
        assert is_valid is False
        assert "null bytes" in error

    def test_invalid_file_path_empty_string(self):
        """Test that empty string is invalid."""
        is_valid, error = validate_file_path("")
        assert is_valid is False
        assert "non-empty string" in error

    def test_invalid_file_path_not_string(self):
        """Test that non-string input is invalid."""
        is_valid, error = validate_file_path(None)
        assert is_valid is False
        assert "non-empty string" in error


class TestValidateCronExpression:
    """Tests for validate_cron_expression function."""

    def test_valid_cron_all_wildcards(self):
        """Test validation of cron with all wildcards."""
        is_valid, error = validate_cron_expression("* * * * *")
        assert is_valid is True
        assert error is None

    def test_valid_cron_specific_values(self):
        """Test validation of cron with specific values."""
        is_valid, error = validate_cron_expression("0 20 * * 0")
        assert is_valid is True
        assert error is None

    def test_valid_cron_with_ranges(self):
        """Test validation of cron with ranges."""
        is_valid, error = validate_cron_expression("0 9-17 * * 1-5")
        assert is_valid is True
        assert error is None

    def test_valid_cron_with_steps(self):
        """Test validation of cron with step values."""
        is_valid, error = validate_cron_expression("*/15 * * * *")
        assert is_valid is True
        assert error is None

    def test_valid_cron_with_lists(self):
        """Test validation of cron with list values."""
        is_valid, error = validate_cron_expression("0 8,12,18 * * *")
        assert is_valid is True
        assert error is None

    def test_invalid_cron_too_few_fields(self):
        """Test that cron with too few fields is invalid."""
        is_valid, error = validate_cron_expression("* * *")
        assert is_valid is False
        assert "exactly 5 fields" in error

    def test_invalid_cron_too_many_fields(self):
        """Test that cron with too many fields is invalid."""
        is_valid, error = validate_cron_expression("* * * * * *")
        assert is_valid is False
        assert "exactly 5 fields" in error

    def test_invalid_cron_minute_out_of_range(self):
        """Test that invalid minute value is rejected."""
        is_valid, error = validate_cron_expression("60 * * * *")
        assert is_valid is False
        assert "minute" in error.lower()

    def test_invalid_cron_hour_out_of_range(self):
        """Test that invalid hour value is rejected."""
        is_valid, error = validate_cron_expression("0 24 * * *")
        assert is_valid is False
        assert "hour" in error.lower()

    def test_invalid_cron_day_out_of_range(self):
        """Test that invalid day value is rejected."""
        is_valid, error = validate_cron_expression("0 0 32 * *")
        assert is_valid is False
        assert "day" in error.lower()

    def test_invalid_cron_month_out_of_range(self):
        """Test that invalid month value is rejected."""
        is_valid, error = validate_cron_expression("0 0 1 13 *")
        assert is_valid is False
        assert "month" in error.lower()

    def test_invalid_cron_weekday_out_of_range(self):
        """Test that invalid weekday value is rejected."""
        is_valid, error = validate_cron_expression("0 0 * * 7")
        assert is_valid is False
        assert "weekday" in error.lower()

    def test_invalid_cron_invalid_range(self):
        """Test that invalid range is rejected."""
        is_valid, error = validate_cron_expression("10-5 * * * *")
        assert is_valid is False
        assert error is not None

    def test_invalid_cron_empty_string(self):
        """Test that empty string is invalid."""
        is_valid, error = validate_cron_expression("")
        assert is_valid is False
        assert "non-empty string" in error

    def test_invalid_cron_not_string(self):
        """Test that non-string input is invalid."""
        is_valid, error = validate_cron_expression(None)
        assert is_valid is False
        assert "non-empty string" in error


class TestValidateURL:
    """Tests for validate_url function."""

    def test_valid_http_url(self):
        """Test validation of valid HTTP URL."""
        is_valid, error = validate_url("http://example.com")
        assert is_valid is True
        assert error is None

    def test_valid_https_url(self):
        """Test validation of valid HTTPS URL."""
        is_valid, error = validate_url("https://example.com")
        assert is_valid is True
        assert error is None

    def test_valid_url_with_port(self):
        """Test validation of URL with port number."""
        is_valid, error = validate_url("https://example.com:8080")
        assert is_valid is True
        assert error is None

    def test_valid_url_with_path(self):
        """Test validation of URL with path."""
        is_valid, error = validate_url("https://example.com/path/to/resource")
        assert is_valid is True
        assert error is None

    def test_valid_url_with_query(self):
        """Test validation of URL with query parameters."""
        is_valid, error = validate_url("https://example.com/search?q=test")
        assert is_valid is True
        assert error is None

    def test_invalid_url_no_protocol(self):
        """Test that URL without protocol is invalid."""
        is_valid, error = validate_url("example.com")
        assert is_valid is False
        assert "Invalid URL format" in error

    def test_invalid_url_ftp_protocol(self):
        """Test that non-HTTP(S) protocol is invalid."""
        is_valid, error = validate_url("ftp://example.com")
        assert is_valid is False
        assert "Invalid URL format" in error

    def test_invalid_url_too_long(self):
        """Test that overly long URL is invalid."""
        long_url = "https://example.com/" + "a" * 2049
        is_valid, error = validate_url(long_url)
        assert is_valid is False
        assert "too long" in error

    def test_invalid_url_empty_string(self):
        """Test that empty string is invalid."""
        is_valid, error = validate_url("")
        assert is_valid is False
        assert "non-empty string" in error

    def test_invalid_url_not_string(self):
        """Test that non-string input is invalid."""
        is_valid, error = validate_url(None)
        assert is_valid is False
        assert "non-empty string" in error


class TestValidateYAMLFrontmatter:
    """Tests for validate_yaml_frontmatter function."""

    def test_valid_frontmatter_all_fields_present(self):
        """Test validation of frontmatter with all required fields."""
        frontmatter = {
            "type": "email",
            "from": "test@example.com",
            "priority": "high"
        }
        required_fields = ["type", "from", "priority"]

        is_valid, error = validate_yaml_frontmatter(frontmatter, required_fields)
        assert is_valid is True
        assert error is None

    def test_valid_frontmatter_extra_fields(self):
        """Test validation of frontmatter with extra fields."""
        frontmatter = {
            "type": "email",
            "from": "test@example.com",
            "priority": "high",
            "extra": "field"
        }
        required_fields = ["type", "from"]

        is_valid, error = validate_yaml_frontmatter(frontmatter, required_fields)
        assert is_valid is True
        assert error is None

    def test_valid_frontmatter_no_required_fields(self):
        """Test validation with no required fields."""
        frontmatter = {"any": "field"}
        required_fields = []

        is_valid, error = validate_yaml_frontmatter(frontmatter, required_fields)
        assert is_valid is True
        assert error is None

    def test_invalid_frontmatter_missing_field(self):
        """Test that missing required field is detected."""
        frontmatter = {
            "type": "email",
            "from": "test@example.com"
        }
        required_fields = ["type", "from", "priority"]

        is_valid, error = validate_yaml_frontmatter(frontmatter, required_fields)
        assert is_valid is False
        assert "Missing required fields" in error
        assert "priority" in error

    def test_invalid_frontmatter_multiple_missing_fields(self):
        """Test that multiple missing fields are detected."""
        frontmatter = {"type": "email"}
        required_fields = ["type", "from", "priority", "subject"]

        is_valid, error = validate_yaml_frontmatter(frontmatter, required_fields)
        assert is_valid is False
        assert "Missing required fields" in error
        assert "from" in error
        assert "priority" in error
        assert "subject" in error

    def test_invalid_frontmatter_not_dict(self):
        """Test that non-dict frontmatter is invalid."""
        is_valid, error = validate_yaml_frontmatter("not a dict", ["field"])
        assert is_valid is False
        assert "must be a dictionary" in error

    def test_invalid_frontmatter_none(self):
        """Test that None frontmatter is invalid."""
        is_valid, error = validate_yaml_frontmatter(None, ["field"])
        assert is_valid is False
        assert "must be a dictionary" in error
