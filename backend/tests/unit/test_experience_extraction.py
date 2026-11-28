"""Unit tests for resume experience-block parsing.

The old extractor ran a date-anchored regex over the whole section with \\s
between tokens, so a date could absorb the previous line's last word and every
entry came back with an empty title and company. These pin the replacement.
"""
import pytest

from resume_parser import ResumeParser

pytestmark = [pytest.mark.unit, pytest.mark.slow]

ONE_JOB = (
    "WORK EXPERIENCE\n"
    "Software Developer - Tech Corp\n"
    "2022-2024\n"
)

WITH_BULLETS = (
    "WORK EXPERIENCE\n"
    "Software Developer - Tech Corp\n"
    "2022-2024\n"
    "• Developed web applications using React, improving speed\n"
    "and efficiency.\n"
    "• Collaborated with cross-functional teams to ship features\n"
    "within deadlines.\n"
)


@pytest.fixture(scope="module")
def parser() -> ResumeParser:
    """Module-scoped: constructing it loads the spaCy pipeline."""
    return ResumeParser()


class TestRegressionDateBleed:
    @pytest.mark.regression
    def test_start_date_never_contains_a_newline(self, parser):
        """The reported symptom was start_date='Corp\\n2022'."""
        job = parser.extract_experience(ONE_JOB)[0]
        assert "\n" not in job["start_date"]
        assert job["start_date"] == "2022"
        assert job["end_date"] == "2024"

    @pytest.mark.regression
    def test_a_bare_word_is_never_read_as_a_date(self, parser):
        jobs = parser.extract_experience(
            "WORK EXPERIENCE\nAnalyst - Globex\nCorp\n2019-2021\n"
        )
        assert all("Corp" not in j["start_date"] for j in jobs)


class TestPositionSplitting:
    def test_title_and_company_split_on_the_dash(self, parser):
        job = parser.extract_experience(ONE_JOB)[0]
        assert job["title"] == "Software Developer"
        assert job["company"] == "Tech Corp"

    @pytest.mark.parametrize(
        "line,title,company",
        [
            ("Data Analyst | Globex", "Data Analyst", "Globex"),
            ("Data Analyst at Globex", "Data Analyst", "Globex"),
            ("Data Analyst – Globex", "Data Analyst", "Globex"),
            ("Data Analyst, Globex", "Data Analyst", "Globex"),
        ],
    )
    def test_each_supported_separator(self, parser, line, title, company):
        job = parser.extract_experience(f"WORK EXPERIENCE\n{line}\n2019-2021\n")[0]
        assert (job["title"], job["company"]) == (title, company)

    def test_dates_on_the_same_line_as_the_position(self, parser):
        job = parser.extract_experience(
            "WORK EXPERIENCE\nData Analyst - Globex   2019 - 2021\n"
        )[0]
        assert job["title"] == "Data Analyst"
        assert job["start_date"] == "2019"


class TestEntryCount:
    def test_one_job_yields_exactly_one_entry(self, parser):
        """Two patterns both appended, so every entry used to be duplicated."""
        assert len(parser.extract_experience(ONE_JOB)) == 1

    def test_two_jobs_yield_two_entries(self, parser):
        text = (
            "WORK EXPERIENCE\n"
            "Software Developer - Tech Corp\n2022-2024\n"
            "Frontend Intern - Innovation Labs\n2021-2022\n"
        )
        jobs = parser.extract_experience(text)
        assert [j["company"] for j in jobs] == ["Tech Corp", "Innovation Labs"]

    def test_no_experience_section_returns_empty(self, parser):
        assert parser.extract_experience("SKILLS\nPython, SQL\n") == []


class TestDescriptions:
    def test_bullets_become_the_description(self, parser):
        job = parser.extract_experience(WITH_BULLETS)[0]
        assert "Developed web applications" in job["description"]
        assert "Collaborated with cross-functional" in job["description"]

    def test_wrapped_bullet_tails_rejoin_their_bullet(self, parser):
        """PyPDF2 hard-wraps; the tail must not become its own entry."""
        job = parser.extract_experience(WITH_BULLETS)[0]
        assert "improving speed and efficiency." in job["description"]
        assert len(parser.extract_experience(WITH_BULLETS)) == 1

    def test_bullet_markers_are_stripped(self, parser):
        job = parser.extract_experience(WITH_BULLETS)[0]
        assert not job["description"].lstrip().startswith("•")


class TestSectionBoundaries:
    def test_a_bullet_mentioning_user_experience_does_not_end_the_section(self, parser):
        """'experience' as a substring used to truncate the section."""
        text = (
            "WORK EXPERIENCE\n"
            "UX Dev - Foo Ltd\n2020-2021\n"
            "• Improved user experience across the app\n"
            "PROJECTS\nSomething else\n"
        )
        jobs = parser.extract_experience(text)
        assert len(jobs) == 1
        assert "user experience" in jobs[0]["description"]

    def test_a_following_heading_ends_the_section(self, parser):
        text = (
            "WORK EXPERIENCE\n"
            "UX Dev - Foo Ltd\n2020-2021\n"
            "EDUCATION\n"
            "Analyst - Not A Job\n2015-2019\n"
        )
        assert len(parser.extract_experience(text)) == 1

    @pytest.mark.parametrize(
        "heading",
        ["WORK EXPERIENCE", "Work Experience", "Professional Experience:", "EMPLOYMENT HISTORY"],
    )
    def test_common_headings_are_recognised(self, parser, heading):
        job = parser.extract_experience(f"{heading}\nDev - Foo Ltd\n2020-2021\n")
        assert len(job) == 1

    @pytest.mark.parametrize("job_title", ["Technical Skills Trainer", "Portfolio Manager"])
    def test_a_job_title_containing_a_keyword_is_not_a_heading(self, parser, job_title):
        assert parser._is_section_header(job_title) is False

    def test_an_all_caps_line_is_treated_as_a_heading(self, parser):
        assert parser._is_section_header("ACHIEVEMENTS") is True

    def test_a_sentence_is_never_a_heading(self, parser):
        assert parser._is_section_header("Improved user experience across the app.") is False


class TestOpenEndedRanges:
    @pytest.mark.parametrize("ending", ["Present", "current", "now", "ongoing"])
    def test_open_ended_ranges_parse(self, parser, ending):
        """Assert the date strings, never the duration: it depends on today."""
        job = parser.extract_experience(
            f"WORK EXPERIENCE\nDev - Foo Ltd\nJan 2021 - {ending}\n"
        )[0]
        assert job["start_date"].lower().startswith("jan")
        assert job["end_date"].lower() == ending.lower()

    def test_month_and_year_ranges_parse(self, parser):
        job = parser.extract_experience(
            "WORK EXPERIENCE\nDev - Foo Ltd\nMarch 2018 — December 2020\n"
        )[0]
        assert "2018" in job["start_date"]
        assert "2020" in job["end_date"]

    def test_numeric_ranges_parse(self, parser):
        job = parser.extract_experience(
            "WORK EXPERIENCE\nDev - Foo Ltd\n06/2022 - 09/2022\n"
        )[0]
        assert job["start_date"] == "06/2022"
