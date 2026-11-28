"""Unit tests for skill normalisation and the dynamic skill-gap calculation.

These cover api_main's pure helpers: no network, no Gemini, no file uploads.
"""
import pytest

from api_main import (
    SKILL_SYNONYMS,
    _normalize_skill,
    _skills_match,
    perform_dynamic_skill_gap_analysis,
)

pytestmark = [pytest.mark.unit, pytest.mark.slow]


class TestNormalizeSkill:
    def test_lowercases_and_strips(self):
        assert _normalize_skill("  Python  ") == "python"

    @pytest.mark.parametrize(
        "alias,expected",
        [
            ("ML", "machine learning"),
            ("js", "javascript"),
            ("K8s", "kubernetes"),
            ("NLP", "natural language processing"),
            ("oops", "object oriented programming"),
        ],
    )
    def test_expands_known_aliases(self, alias, expected):
        assert _normalize_skill(alias) == expected

    def test_unknown_skill_passes_through_lowercased(self):
        assert _normalize_skill("Rust") == "rust"

    def test_synonym_table_values_are_already_normalised(self):
        """Every expansion must itself be lower-case, or matching breaks."""
        for alias, expansion in SKILL_SYNONYMS.items():
            assert alias == alias.lower(), f"alias {alias!r} is not lower-case"
            assert expansion == expansion.lower()


class TestSkillsMatch:
    def test_identical_skills_match(self):
        assert _skills_match("Python", "python") is True

    def test_alias_matches_expansion(self):
        assert _skills_match("ML", "Machine Learning") is True

    def test_unrelated_skills_do_not_match(self):
        assert _skills_match("Python", "Django") is False

    @pytest.mark.parametrize(
        "a,b",
        [("Java", "JavaScript"), ("R", "React"), ("C", "C++"), ("Go", "MongoDB")],
    )
    def test_substring_skills_must_not_match(self, a, b):
        """One single-word skill is never a substring match for another."""
        assert _skills_match(a, b) is False

    @pytest.mark.parametrize(
        "a,b",
        [
            ("machine learning", "machine learning engineer"),
            ("deep learning", "advanced deep learning"),
            ("ML", "machine learning engineer"),
        ],
    )
    def test_multiword_skills_still_match_as_phrases(self, a, b):
        """Phrase containment stays available for multi-word skills."""
        assert _skills_match(a, b) is True

    def test_multiword_skills_need_a_contiguous_phrase(self):
        assert _skills_match("machine learning", "learning machine") is False


class TestDynamicSkillGapAnalysis:
    def test_partial_overlap_splits_found_and_missing(self):
        result = perform_dynamic_skill_gap_analysis(
            user_skills=["Python", "React", "SQL"],
            company_requirements=["Python", "Django", "React"],
        )
        assert result.found_skills == ["Python", "React"]
        assert result.missing_skills == ["Django"]
        assert result.total_user_skills == 3
        assert result.skill_match_percentage == pytest.approx(66.7)

    def test_full_match_gives_100_percent_and_praise(self):
        result = perform_dynamic_skill_gap_analysis(
            user_skills=["Python", "Docker"],
            company_requirements=["Python", "Docker"],
        )
        assert result.missing_skills == []
        assert result.skill_match_percentage == 100.0
        assert len(result.recommendations) == 1

    def test_no_requirements_does_not_divide_by_zero(self):
        result = perform_dynamic_skill_gap_analysis(["Python"], [])
        assert result.skill_match_percentage == 0.0
        assert result.found_skills == []

    def test_empty_user_skills_marks_everything_missing(self):
        result = perform_dynamic_skill_gap_analysis([], ["Python", "SQL"])
        assert result.missing_skills == ["Python", "SQL"]
        assert result.skill_match_percentage == 0.0

    def test_recommendations_are_capped_at_five(self):
        result = perform_dynamic_skill_gap_analysis(
            user_skills=[],
            company_requirements=[f"Skill{i}" for i in range(12)],
        )
        assert len(result.recommendations) == 5

    def test_recommendations_name_the_missing_skill(self):
        result = perform_dynamic_skill_gap_analysis(["Python"], ["Python", "Kubernetes"])
        assert any("Kubernetes" in r for r in result.recommendations)
