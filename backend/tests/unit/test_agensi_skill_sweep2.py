"""Tests from the second adversarial sweep.

Four probe agents attacked the newly changed code paths, fresh resume
archetypes, output integrity, and the four guarantees directly. Several of
the worst findings were regressions introduced by the previous round of
fixes, which is the reason this file exists: the fixes needed fixing.
"""
import importlib.util
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.unit

SKILL_DIR = Path(__file__).resolve().parents[3] / "agensi-skill"
SCRIPT = SKILL_DIR / "scripts" / "analyze_resume.py"


@pytest.fixture(scope="module")
def an():
    previous = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec = importlib.util.spec_from_file_location("analyze_resume", SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    finally:
        sys.dont_write_bytecode = previous


@pytest.fixture(scope="module")
def tax(an):
    return an.SKILLS


def found(an, tax, text):
    return {s["skill"] for s in an.extract_skills(an.normalise_text(text), tax)}


def met(an, tax, text, requirement):
    text = an.normalise_text(text)
    skills = [s["skill"] for s in an.extract_skills(text, tax)]
    return an.requirement_met(requirement, skills, text.lower(), tax["aliases"])[0]


class TestLineFoldingIsConservative:
    """Folding on "previous row lacks a full stop" was a regression.

    That is the normal style of a student CV, and it dragged cues across rows
    and invented skills by gluing unrelated text together.
    """

    def test_a_cue_row_never_absorbs_the_row_below(self, an, tax):
        text = ("SUMMARY\nCurrently learning Rust in my spare time\n"
                "Delivered three production services in Python with PostgreSQL and Docker")
        assert {"python", "postgresql", "docker"} <= found(an, tax, text)

    def test_adjacency_is_never_invented(self, an, tax):
        text = ("Rebuilt the customer dashboard in React\n"
                "Native app work was owned by another team")
        assert "react native" not in found(an, tax, text)

    def test_a_bullet_less_resume_still_scores(self, an, tax):
        text = ("Final year B.Tech student\n"
                "Built a chat server in Python using asyncio\n"
                "Wrote SQL queries against PostgreSQL\n"
                "Deployed the service with Docker on Linux")
        assert {"python", "postgresql", "docker", "linux"} <= found(an, tax, text)

    def test_a_connector_wrap_is_still_repaired(self, an, tax):
        graded = {s["skill"]: s["proficiency"] for s in an.extract_skills(
            an.normalise_text("Architected and scaled the\nTerraform platform"), tax)}
        assert graded["terraform"] == "expert"

    def test_an_achievement_row_does_not_inflate_the_rows_below(self, an, tax):
        text = ("Architected the billing module\n"
                "Wrote Java services on Spring Boot and queried MySQL")
        graded = {s["skill"]: s["proficiency"]
                  for s in an.extract_skills(an.normalise_text(text), tax)}
        assert graded.get("java") != "expert"


class TestAspirationScope:
    def test_a_currently_learning_heading_governs_its_section(self, an, tax):
        text = ("TECHNICAL SKILLS\nPython, SQL, Git, Linux\n\n"
                "CURRENTLY LEARNING\nKubernetes, Terraform, AWS, Docker")
        detected = found(an, tax, text)
        assert {"python", "sql", "git", "linux"} <= detected
        assert not detected & {"kubernetes", "terraform", "aws", "docker"}

    @pytest.mark.parametrize("sep", [":\t", ": ", ":   ", ":|"])
    def test_a_cue_label_governs_its_row(self, an, tax, sep):
        text = f"TECHNICAL SKILLS\nPython, SQL, Git\nCurrently learning{sep}Docker, Kubernetes"
        assert not found(an, tax, text) & {"docker", "kubernetes"}

    def test_a_second_sentence_is_still_judged_on_its_own(self, an, tax):
        text = "I plan to study Docker next year. I use Python daily and ship with Git."
        detected = found(an, tax, text)
        assert {"python", "git"} <= detected
        assert "docker" not in detected

    def test_a_weak_cue_only_binds_what_follows_it(self, an, tax):
        """'Interested in Kubernetes' is intent; an objective line is not."""
        assert "kubernetes" not in found(an, tax, "Interested in Kubernetes")
        assert "linux" in found(
            an, tax, "OBJECTIVE\nInterested in infrastructure roles applying Linux and bash.")


class TestNegationPhrasing:
    @pytest.mark.parametrize(
        "line",
        ["No prior experience with Docker", "No production experience with Docker",
         "No hands-on experience with Docker", "Limited exposure to Docker"],
    )
    def test_a_qualifier_does_not_defeat_the_denial(self, an, tax, line):
        text = f"TECHNICAL SKILLS\nPython, SQL, Git\n{line}"
        assert "docker" not in found(an, tax, text)


class TestSelfDescription:
    @pytest.mark.parametrize(
        "text,skill",
        [
            ("Worked as a Python developer at Acme Corp", "python"),
            ("Hired as a Java engineer in 2021", "java"),
            ("I am a React developer", "react"),
        ],
    )
    def test_your_own_job_title_is_yours(self, an, tax, text, skill):
        assert skill in found(an, tax, text)

    @pytest.mark.parametrize(
        "text,skill",
        [
            ("Worked alongside the Java team", "java"),
            ("Coordinated with their React developers", "react"),
            ("Briefed the Terraform vendor", "terraform"),
        ],
    )
    def test_somebody_elses_stack_is_still_theirs(self, an, tax, text, skill):
        assert skill not in found(an, tax, text)


class TestFalseMatchesFromOrdinaryWords:
    @pytest.mark.parametrize(
        "text,requirement",
        [
            ("WORK\nLead Designer, Pixel Forge, 2021 - present", "Presentation"),
            ("SUMMARY\nI excel at turning spreadsheets into answers", "Excel"),
            ("R. K. Sharma\nTools: SQL, Tableau", "R"),
            ("EDUCATION\nB.Des, Communication Design, 2018", "Communication"),
            ("EDUCATION\nB.Tech, Electronics and Communication Engineering", "Communication"),
        ],
    )
    def test_incidental_words_do_not_satisfy_requirements(self, an, tax, text, requirement):
        assert met(an, tax, text, requirement) is False

    @pytest.mark.parametrize(
        "text,skill",
        [
            ("METHODS\nLysis buffer: 50 mM Tris, 2 ml EDTA, 10 ml glycerol", "machine learning"),
            ("PUBLICATIONS\nA note on bootstrap confidence intervals", "bootstrap"),
        ],
    )
    def test_laboratory_and_statistical_vocabulary_is_not_a_technology(self, an, tax, text, skill):
        assert skill not in found(an, tax, text)

    def test_a_genuine_soft_skill_claim_still_counts(self, an, tax):
        assert "communication" in found(an, tax, "SKILLS\nCommunication, Teamwork, Leadership")


class TestReportIntegrity:
    def test_a_longer_skill_name_absorbs_the_shorter_one(self, an, tax):
        detected = found(an, tax, "Skills: Java, Spring Boot, Microservices, SQL")
        assert "spring boot" in detected and "spring" not in detected

    def test_a_standalone_short_skill_is_kept(self, an, tax):
        assert {"react", "react native"} <= found(an, tax, "Skills: React, React Native, Redux")

    @pytest.mark.parametrize(
        "requirements,expected_total",
        [
            (["Machine Learning", "ML", "Deep Learning"], 2),
            (["Python", "SQL", "Python", "Kubernetes", "Kubernetes"], 3),
        ],
    )
    def test_duplicate_requirements_collapse(self, an, tax, requirements, expected_total):
        gap = an.analyse_gap([], requirements, tax["aliases"], "")
        assert gap["requirements_total"] == expected_total

    def test_every_roadmap_entry_has_the_same_keys(self, an, tax):
        roadmap = an.build_roadmap(["Python", "Figma", "Git"],
                                   an.LEARNING_RESOURCES, tax["aliases"])
        assert len({tuple(sorted(step)) for step in roadmap}) == 1

    def test_one_week_is_singular(self, an, tax):
        report = {
            "target": "x",
            "gap": {"match_percentage": 0.0, "matched": [], "missing": ["Git"],
                    "requirements_total": 1, "matched_via": {}},
            "roadmap": an.build_roadmap(["Git"], an.LEARNING_RESOURCES, tax["aliases"]),
            "detected_skills": [],
        }
        assert "(1 week)" in an.render_markdown(report)

    def test_an_empty_detected_section_says_so(self, an):
        report = {
            "target": "x",
            "gap": {"match_percentage": 0.0, "matched": [], "missing": [],
                    "requirements_total": 0, "matched_via": {}},
            "roadmap": [], "detected_skills": [],
        }
        assert "_no recognised skills detected_" in an.render_markdown(report)

    def test_markdown_lists_every_detected_skill(self, an, tax):
        """The markdown used to stop at 30 while the JSON kept going."""
        text = "Skills: " + ", ".join(sorted(tax["technical"])[:40])
        detected = an.extract_skills(an.normalise_text(text), tax)
        report = {
            "target": "x",
            "gap": {"match_percentage": 0.0, "matched": [], "missing": [],
                    "requirements_total": 0, "matched_via": {}},
            "roadmap": [], "detected_skills": detected,
        }
        rendered = an.render_markdown(report)
        for entry in detected:
            assert entry["skill"] in rendered
