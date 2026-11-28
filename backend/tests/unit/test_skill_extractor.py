"""Unit tests for SkillExtractor's output contract and precision."""
import pytest

from skill_extractor import SkillExtractor

pytestmark = [pytest.mark.unit, pytest.mark.slow]

EXPECTED_KEYS = {
    "skill",
    "category",
    "context",
    "mentions",
    "proficiency",
    "proficiency_score",
    "relevance_score",
    "years_experience",
}


@pytest.fixture(scope="module")
def extractor() -> SkillExtractor:
    """Module-scoped: construction loads the spaCy pipeline."""
    return SkillExtractor()


@pytest.fixture(scope="module")
def extracted(extractor, ) -> list:
    text = (
        "Jane Smith\nSoftware Engineering Intern\n"
        "SKILLS\nPython, FastAPI, React, Docker, PostgreSQL, Machine Learning\n"
        "EXPERIENCE\nBuilt a recommendation service in Python using FastAPI.\n"
    )
    return extractor.extract_skills(text)


class TestOutputContract:
    def test_returns_a_list_of_dicts(self, extracted):
        assert isinstance(extracted, list)
        assert extracted and all(isinstance(d, dict) for d in extracted)

    def test_every_entry_has_the_full_schema(self, extracted):
        for entry in extracted:
            assert EXPECTED_KEYS <= set(entry), f"missing keys in {entry.get('skill')!r}"

    def test_scores_are_within_range(self, extracted):
        for entry in extracted:
            assert 0.0 <= entry["proficiency_score"] <= 1.0
            assert 0.0 <= entry["relevance_score"] <= 1.0
            assert entry["mentions"] >= 1

    def test_proficiency_is_a_known_level(self, extracted):
        allowed = {"beginner", "intermediate", "advanced", "expert"}
        assert {e["proficiency"] for e in extracted} <= allowed

    def test_skill_names_are_normalised_lowercase(self, extracted):
        for entry in extracted:
            assert entry["skill"] == entry["skill"].lower()


class TestRecall:
    @pytest.mark.parametrize("skill", ["python", "fastapi", "react", "docker"])
    def test_finds_skills_listed_verbatim(self, extracted, skill):
        assert skill in {e["skill"] for e in extracted}


class TestPrecision:
    def test_empty_text_yields_no_skills(self, extractor):
        assert extractor.extract_skills("") == []

    def test_does_not_invent_single_letter_skills(self, extracted):
        """'r' must not be reported from text that never mentions R."""
        assert "r" not in {e["skill"] for e in extracted}

    @pytest.mark.parametrize("absent", ["deep learning", "microservices", "react native"])
    def test_does_not_invent_skills_absent_from_the_text(self, extracted, absent):
        """A skill is only reported when its full phrase appears."""
        assert absent not in {e["skill"] for e in extracted}

    def test_does_not_report_sql_from_postgresql(self, extracted):
        """'sql' inside 'postgresql' is a substring, not a separate mention."""
        skills = {e["skill"] for e in extracted}
        assert "postgresql" in skills
        assert "sql" not in skills
