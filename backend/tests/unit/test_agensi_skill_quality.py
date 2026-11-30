"""Quality tests for the analyser's matching and grading behaviour.

Written after running the analyser over resumes from eight domains (data
science, devops, frontend, embedded, civil engineering, a fresher, a messy
shorthand CV and QA). Each class below pins down a defect that corpus found.
"""
import importlib.util
from pathlib import Path

import pytest

pytestmark = pytest.mark.unit

SKILL_DIR = Path(__file__).resolve().parents[3] / "agensi-skill"
SCRIPT = SKILL_DIR / "scripts" / "analyze_resume.py"


@pytest.fixture(scope="module")
def an():
    # Keep the interpreter from writing a .pyc into the shipped package.
    import sys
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


@pytest.fixture(scope="module")
def aliases(tax):
    return tax["aliases"]


def met(an, tax, aliases, text, requirement):
    skills = [s["skill"] for s in an.extract_skills(text, tax)]
    return an.requirement_met(requirement, skills, text.lower(), aliases)


class TestSkillImplication:
    """A specific skill demonstrates the general one it is built on.

    Without this the tool told a PostgreSQL user they did not know SQL, which
    is the false gap it exists to prevent.
    """

    @pytest.mark.parametrize(
        "text,requirement,via",
        [
            ("I use PostgreSQL daily", "SQL", "postgresql"),
            ("MySQL and MongoDB in production", "SQL", "mysql"),
            ("Expert in React", "JavaScript", "react"),
            ("Expert in React", "HTML", "react"),
            ("I write TypeScript", "JavaScript", "typescript"),
            ("Built models in PyTorch", "Deep Learning", "pytorch"),
            ("Deployed with Kubernetes", "Docker", "kubernetes"),
            ("Dashboards in Tableau", "Data Visualization", "tableau"),
            ("Shell scripting in Bash", "Linux", "bash"),
        ],
    )
    def test_specific_skill_satisfies_the_general_requirement(
        self, an, tax, aliases, text, requirement, via
    ):
        is_met, evidence = met(an, tax, aliases, text, requirement)
        assert is_met, f"{requirement} should be met by {text!r}"
        assert evidence == via

    def test_implication_is_transitive(self, an, tax, aliases):
        """PyTorch implies deep learning, which implies machine learning."""
        is_met, evidence = met(an, tax, aliases, "Trained nets in PyTorch", "Machine Learning")
        assert is_met and evidence == "pytorch"

    @pytest.mark.parametrize(
        "text,requirement",
        [
            ("I know SQL", "PostgreSQL"),
            ("I use Docker", "Kubernetes"),
            ("I write Python", "Django"),
            ("I write JavaScript", "React"),
            ("I am an expert in Java", "JavaScript"),
        ],
    )
    def test_implication_does_not_run_backwards(self, an, tax, aliases, text, requirement):
        """Knowing SQL says nothing about PostgreSQL. Direction matters."""
        is_met, _ = met(an, tax, aliases, text, requirement)
        assert is_met is False

    def test_graph_has_no_skill_implying_itself(self, an):
        for skill in an.SKILL_IMPLIES:
            assert skill not in an.implied_by(skill), f"{skill} implies itself"


class TestAspiration:
    """"Planning to learn X" is not the same as knowing X."""

    @pytest.mark.parametrize(
        "text", ["I want to learn Kubernetes", "Currently learning Kubernetes",
                 "Plan to study Kubernetes next year", "Interested in Kubernetes"],
    )
    def test_intent_is_not_a_skill(self, an, tax, text):
        assert "kubernetes" not in {s["skill"] for s in an.extract_skills(text, tax)}

    def test_intent_does_not_satisfy_a_requirement(self, an, tax, aliases):
        """The raw-text matching route has to honour this too."""
        is_met, _ = met(an, tax, aliases, "Plan to study Docker next.", "Docker")
        assert is_met is False

    def test_a_later_sentence_is_judged_on_its_own(self, an, tax):
        """A fixed-width lookback reached back past the full stop and
        discarded Python because an earlier sentence said 'study'."""
        text = "I plan to study Docker next year. I use Python daily and ship with Git."
        found = {s["skill"] for s in an.extract_skills(text, tax)}
        assert {"python", "git"} <= found
        assert "docker" not in found


class TestProficiency:
    RESUME = (
        "SKILLS\nPython, Git, React, Docker, SQL\n\n"
        "EXPERIENCE\n"
        "Architected and led development of a distributed Python service.\n"
        "Briefly used Docker once in a tutorial.\n"
    )

    @pytest.fixture(scope="class")
    def graded(self, an, tax):
        return {s["skill"]: s["proficiency"] for s in an.extract_skills(self.RESUME, tax)}

    def test_grades_actually_differ(self, graded):
        """Every skill previously came back 'expert', so the grade said nothing."""
        assert len(set(graded.values())) > 1

    def test_strong_evidence_grades_high(self, graded):
        assert graded["python"] == "expert"

    def test_weak_evidence_grades_low(self, graded):
        assert graded["docker"] == "beginner"

    def test_a_bare_skills_list_is_only_listed(self, graded):
        """Naming a skill in a comma list is a claim, not evidence."""
        assert graded["react"] == "listed"
        assert graded["git"] == "listed"

    def test_evidence_does_not_leak_across_lines(self, an, tax):
        text = "Architected a Python platform.\nUsed Docker.\n"
        graded = {s["skill"]: s["proficiency"] for s in an.extract_skills(text, tax)}
        assert graded["python"] == "expert"
        assert graded["docker"] != "expert"

    def test_every_grade_is_a_known_level(self, an, tax):
        levels = {s["proficiency"] for s in an.extract_skills(self.RESUME, tax)}
        assert levels <= set(an.LEVEL_ORDER) | {"n/a"}


class TestAliasDetection:
    """Aliases used to work only when comparing two skill names, so a resume
    written in shorthand produced nothing."""

    @pytest.mark.parametrize(
        "text,expected",
        [
            ("python/django/postgres dev", "postgresql"),
            ("ML stuff with sklearn and pandas", "scikit-learn"),
            ("backend in node", "node.js"),
            ("services written in golang", "go"),
        ],
    )
    def test_shorthand_is_recognised(self, an, tax, text, expected):
        assert expected in {s["skill"] for s in an.extract_skills(text, tax)}

    def test_shorthand_reaches_the_gap_analysis(self, an, tax, aliases):
        """postgres -> postgresql -> SQL, end to end."""
        is_met, evidence = met(an, tax, aliases, "python/django/postgres dev", "SQL")
        assert is_met and evidence == "postgresql"


class TestSoftSkillPrecision:
    """Soft skills are ordinary English words, so prose names them by accident."""

    @pytest.mark.parametrize(
        "text,word",
        [
            ("Electronics and Communication Engineering", "communication"),
            ("Experienced in writing SQL assertions", "writing"),
            ("Led the research into caching", "research"),
        ],
    )
    def test_incidental_prose_is_not_a_soft_skill(self, an, tax, text, word):
        assert word not in {s["skill"] for s in an.extract_skills(text, tax)}

    @pytest.mark.parametrize(
        "text", ["SKILLS: communication, teamwork, leadership",
                 "Strong communication skills across teams"],
    )
    def test_a_genuine_claim_still_counts(self, an, tax, text):
        assert "communication" in {s["skill"] for s in an.extract_skills(text, tax)}


class TestMentionCounting:
    def test_counts_are_whole_word(self, an, tax):
        """Counting used a substring search while matching used word
        boundaries, so the two disagreed."""
        found = {s["skill"]: s["mentions"]
                 for s in an.extract_skills("PostgreSQL. PostgreSQL again.", tax)}
        assert found["postgresql"] == 2
        assert "sql" not in found

    def test_no_skill_is_reported_with_zero_mentions(self, an, tax):
        text = "Python, Docker and PostgreSQL experience."
        assert all(s["mentions"] >= 1 for s in an.extract_skills(text, tax))


class TestRoleDataSanity:
    def test_construction_role_requires_no_programming_paradigm(self, an):
        """A site-engineer internship listing OOPS was inherited bad data."""
        reqs = {r.upper() for r in an.ROLES["roles"]["shirke construction"]["requirements"]}
        assert "OOPS" not in reqs

    def test_every_role_has_requirements(self, an):
        for key, role in an.ROLES["roles"].items():
            assert role["requirements"], f"{key} has no requirements"

    def test_matched_and_missing_always_partition_requirements(self, an, tax, aliases):
        text = "Python, SQL, Docker, Git, Linux experience building REST APIs."
        for key, role in an.ROLES["roles"].items():
            skills = [s["skill"] for s in an.extract_skills(text, tax)]
            gap = an.analyse_gap(skills, role["requirements"], aliases, text)
            assert len(gap["matched"]) + len(gap["missing"]) == gap["requirements_total"]
            assert set(gap["matched_via"]) <= set(gap["matched"])
