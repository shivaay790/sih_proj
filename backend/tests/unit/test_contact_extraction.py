"""Unit tests for the resume contact-detail extractors in api_main."""
import pytest

from api_main import (
    _extract_email_from_text,
    _extract_name_from_text,
    _extract_phone_from_text,
)

pytestmark = [pytest.mark.unit, pytest.mark.slow]


class TestEmailExtraction:
    def test_finds_a_plain_email(self, sample_resume_text):
        assert _extract_email_from_text(sample_resume_text) == "jane.smith@example.com"

    def test_returns_first_email_when_several(self):
        text = "a@example.com and later b@example.org"
        assert _extract_email_from_text(text) == "a@example.com"

    def test_returns_empty_string_when_absent(self):
        assert _extract_email_from_text("no contact details here") == ""

    def test_handles_plus_addressing(self):
        assert _extract_email_from_text("jane+jobs@example.com") == "jane+jobs@example.com"


class TestNameExtraction:
    def test_takes_the_name_on_the_first_line(self, sample_resume_text):
        assert _extract_name_from_text(sample_resume_text) == "Jane Smith"

    def test_unknown_when_text_is_empty(self):
        assert _extract_name_from_text("") == "Unknown"

    def test_skips_lines_that_are_too_long(self):
        text = "This line has far too many words to plausibly be somebody's name\nJane Smith"
        assert _extract_name_from_text(text) == "Jane Smith"

    @pytest.mark.parametrize("banner", ["CV", "---"])
    def test_short_banner_lines_are_already_skipped(self, banner):
        """Lines of 3 characters or fewer fall through the length guard."""
        assert _extract_name_from_text(f"{banner}\nJane Smith\nEngineer") == "Jane Smith"

    @pytest.mark.parametrize(
        "banner", ["RESUME", "Curriculum Vitae", "PROFILE", "Personal Details", "BIODATA"]
    )
    def test_ignores_document_banner_lines(self, banner):
        assert _extract_name_from_text(f"{banner}\nJane Smith\nEngineer") == "Jane Smith"


class TestPhoneExtraction:
    def test_returns_empty_string_when_absent(self):
        assert _extract_phone_from_text("no digits at all") == ""

    @pytest.mark.parametrize(
        "text,expected_digits",
        [
            ("Contact: +91 9876543210", "9876543210"),
            ("Call 555-123-4567", "5551234567"),
            ("Tel (020) 7946 0958", "02079460958"),
            ("Phone: +91-98765-43210", "9876543210"),
        ],
    )
    def test_extracts_the_full_number(self, text, expected_digits):
        got = _extract_phone_from_text(text)
        digits = "".join(c for c in got if c.isdigit())
        assert expected_digits in digits

    @pytest.mark.parametrize(
        "text", ["Worked there 2022 - 2024", "Scored 95.5 percent in 2021"]
    )
    def test_year_ranges_are_not_mistaken_for_phone_numbers(self, text):
        assert _extract_phone_from_text(text) == ""
