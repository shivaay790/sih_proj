"""Robustness tests from the multi-domain resume sweep.

Twelve agents wrote and ran realistic resumes across PDF-extraction
artefacts, non-software domains, seniority extremes, adversarial CVs, Indian
and ESL conventions, and the CLI surface. Each claimed defect was then
reproduced by a second agent instructed to refute it. 38 survived. These
tests pin the fixes.
"""
import importlib.util
import json
import subprocess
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
    return an.requirement_met(requirement, skills, text.lower(), tax["aliases"])


class TestLearningCueNoLongerEatsSkills:
    """The worst defect found. Five of six probe agents hit it independently.

    ASPIRATION_CUES contained the bare substring "learning", and a comma is
    not a clause boundary, so on the most ordinary line in a data CV every
    skill after "Machine Learning" was silently discarded and the candidate
    was told to go and learn the SQL she had just listed.
    """

    ROW = ("Machine Learning, Deep Learning, Python, Pandas, NumPy, "
           "Scikit-learn, SQL, Statistics, Tableau")

    @pytest.mark.parametrize(
        "skill",
        ["machine learning", "deep learning", "python", "pandas",
         "numpy", "scikit-learn", "sql", "statistics", "tableau"],
    )
    def test_every_entry_on_the_row_survives(self, an, tax, skill):
        assert skill in found(an, tax, self.ROW)

    def test_a_project_named_learning_keeps_its_stack(self, an, tax):
        text = "Learning Management Platform - built with Django, PostgreSQL and Redis"
        assert {"django", "postgresql", "redis"} <= found(an, tax, text)

    def test_an_l_and_d_resume_keeps_its_skills(self, an, tax):
        text = "Designed blended learning programmes. Built dashboards in Power BI and SQL."
        assert {"power bi", "sql"} <= found(an, tax, text)


class TestIntentStillNeverCounts:
    """The guarantee the fix above must not break."""

    @pytest.mark.parametrize(
        "text,skill",
        [
            ("Currently learning Go and Rust", "go"),
            ("I want to learn Kubernetes", "kubernetes"),
            ("I plan to learn Docker, Kubernetes and Terraform next year", "kubernetes"),
            ("Interested in Kubernetes", "kubernetes"),
            ("Started learning Rust this year", "rust"),
            ("Hoping to learn Scala", "scala"),
        ],
    )
    def test_intention_is_not_a_skill(self, an, tax, text, skill):
        assert skill not in found(an, tax, text)

    def test_intention_cannot_satisfy_a_requirement(self, an, tax):
        is_met, _ = met(an, tax, "Plan to study Docker next.", "Docker")
        assert is_met is False


class TestExtractionArtefacts:
    """PDF and DOCX text extraction mangles whitespace and dashes."""

    def test_non_breaking_space_does_not_hide_a_skill(self, an, tax):
        assert "data visualization" in found(an, tax, "Skills: Data Visualization, Excel, SQL")

    def test_unicode_hyphen_does_not_hide_a_skill(self, an, tax):
        assert "scikit-learn" in found(an, tax, "Modelling with scikit‑learn and pandas")

    @pytest.mark.parametrize("dash", ["‐", "‑", "‒", "–", "−"])
    def test_every_dash_variant_normalises(self, an, dash):
        assert "scikit-learn" in an.normalise_text(f"scikit{dash}learn")

    def test_newlines_and_tabs_are_preserved(self, an):
        assert an.normalise_text("a\nb\tc") == "a\nb\tc"

    @pytest.mark.parametrize("gutter", ["\x7f", "\t", "    ", "•", "|"])
    def test_a_column_gutter_ends_a_clause(self, an, gutter):
        """A flattened two-column layout put 'Currently learning' in one
        column and real work in the other, on the same physical line."""
        line = f"currently learning go and rust{gutter}wrote the terraform modules"
        assert an.is_aspirational(line, "terraform") is False

    def test_a_connector_wrap_is_repaired(self, an, tax):
        """A row cut after "the" is rejoined, so the skill keeps its evidence."""
        text = "Architected and scaled the\nTerraform platform across three regions"
        graded = {s["skill"]: s["proficiency"]
                  for s in an.extract_skills(an.normalise_text(text), tax)}
        assert graded["terraform"] == "expert"

    def test_a_skill_name_split_by_a_wrap_is_a_known_limitation(self, an, tax):
        """Deliberately not repaired, and the trade-off is the point.

        Rejoining rows that end on an ordinary word is what let a resume
        reading "...rebuilt the dashboard in React" / "Native app work was
        owned by another team" report React Native, and let a "Currently
        learning" row delete the skills below it. A missed skill is a false
        gap; inventing one breaks a guarantee the listing sells.
        """
        is_met, _ = met(an, tax, "Designed and shipped REST\nAPIs for billing.", "REST APIs")
        assert is_met is False

    def test_an_invented_adjacency_is_never_matched(self, an, tax):
        text = ("EXPERIENCE\nFrontend Intern, Zeta Labs\n"
                "Rebuilt the customer dashboard in React\n"
                "Native app work was owned by another team")
        assert "react native" not in {
            s["skill"] for s in an.extract_skills(an.normalise_text(text), tax)
        }


class TestNegationAndAttribution:
    @pytest.mark.parametrize(
        "text,skill",
        [
            ("Not familiar with Go", "go"),
            ("No experience with Kubernetes", "kubernetes"),
            ("Never used Terraform", "terraform"),
            ("Unfamiliar with Scala", "scala"),
        ],
    )
    def test_denial_is_not_possession(self, an, tax, text, skill):
        assert skill not in found(an, tax, text)

    @pytest.mark.parametrize(
        "text,skill",
        [
            ("Worked alongside the Java team on releases", "java"),
            ("Coordinated with the React developers", "react"),
            ("Briefed the Terraform vendor", "terraform"),
        ],
    )
    def test_somebody_elses_stack_is_not_yours(self, an, tax, text, skill):
        assert skill not in found(an, tax, text)

    def test_your_own_work_on_the_same_line_still_counts(self, an, tax):
        text = "Worked alongside the Java team while building the Python services"
        assert "python" in found(an, tax, text)


class TestAmbiguousTerms:
    """Single letters and short abbreviations are ordinary English."""

    @pytest.mark.parametrize(
        "text,skill",
        [
            ("Supported the R&D team on reporting", "r"),
            ("M.C.A. from Pune University", "c"),
            ("Firmware written in C++ only", "c"),
            ("B.Com graduate, 2024", "c"),
            ("CV updated on request", "computer vision"),
            ("Pipetted 5 ml buffer into each well", "machine learning"),
            ("Go to market strategy for two launches", "go"),
        ],
    )
    def test_incidental_text_is_not_a_technology(self, an, tax, text, skill):
        assert skill not in found(an, tax, text)

    @pytest.mark.parametrize(
        "text,skill",
        [
            ("Programming languages: C, Python, Java", "c"),
            ("Skills: ML, Python, SQL, Pandas", "machine learning"),
            ("Backend services written in Go", "go"),
            ("Statistical work in R and Python", "r"),
        ],
    )
    def test_a_genuine_technical_claim_still_counts(self, an, tax, text, skill):
        assert skill in found(an, tax, text)


class TestRequirementSpecificity:
    @pytest.mark.parametrize(
        "candidate,requirement",
        [("react", "React Native"), ("sql", "SQL Server"), ("aws", "AWS Lambda")],
    )
    def test_general_skill_never_satisfies_specific_requirement(
        self, an, tax, candidate, requirement
    ):
        assert an.skills_match(candidate, requirement, tax["aliases"]) is False

    def test_specific_skill_satisfies_general_requirement(self, an, tax):
        assert an.skills_match("react native", "react", tax["aliases"]) is True


class TestImplicationAdditions:
    @pytest.mark.parametrize(
        "text,requirement,via",
        [
            ("Profile at github.com with 40 merged patches", "Git", "github"),
            ("Maintained schedules in Primavera P6", "Project Management", "primavera p6"),
        ],
    )
    def test_new_relations(self, an, tax, text, requirement, via):
        is_met, evidence = met(an, tax, text, requirement)
        assert is_met and evidence == via


class TestSkillsListRecognition:
    @pytest.mark.parametrize(
        "line",
        [
            "Python, Git, React, Docker",
            "Python; Git; React; Docker",
            "Python | Git | React | Docker",
            "Python (Expert), Git (Advanced), React (Intermediate)",
            "Skills:\tPython\tGit\tReact",
        ],
    )
    def test_delimiters_and_annotations_are_recognised(self, an, line):
        assert an.is_skill_list_line(line) is True

    def test_a_real_bullet_is_not_a_skills_list(self, an):
        assert an.is_skill_list_line("Led development of the billing service in Python") is False

    def test_self_rating_does_not_grade_the_row(self, an, tax):
        line = "Python (Expert), Git (Expert), React (Expert), Docker (Expert)"
        grades = {s["skill"]: s["proficiency"] for s in an.extract_skills(line, tax)}
        assert set(grades.values()) == {"listed"}


class TestProficiencyCues:
    def test_a_school_principal_is_not_a_technology_expert(self, an, tax):
        text = "School principal for six years. Built Power BI dashboards."
        grades = {s["skill"]: s["proficiency"] for s in an.extract_skills(text, tax)}
        assert grades.get("power bi") != "expert"

    @pytest.mark.parametrize(
        "verb,expected",
        [("Migrated", "advanced"), ("Rewrote", "advanced"), ("Authored", "advanced"),
         ("Wrote", "intermediate"), ("Automated", "intermediate")],
    )
    def test_senior_achievement_verbs_are_recognised(self, an, tax, verb, expected):
        text = f"{verb} the Terraform modules for all environments"
        grades = {s["skill"]: s["proficiency"] for s in an.extract_skills(text, tax)}
        assert grades["terraform"] == expected


class TestRoadmapHonesty:
    def test_an_unknown_skill_gets_no_invented_estimate(self, an, tax):
        roadmap = an.build_roadmap(["Underwater Basket Weaving"],
                                   an.LEARNING_RESOURCES, tax["aliases"])
        step = roadmap[0]
        assert step["estimated_weeks"] is None
        assert step["practice"] is None
        assert "guidance" in step

    def test_a_known_skill_still_gets_its_plan(self, an, tax):
        step = an.build_roadmap(["SQL"], an.LEARNING_RESOURCES, tax["aliases"])[0]
        assert step["estimated_weeks"] and step["practice"] and step["resources"]

    def test_ties_follow_the_advert_order_not_the_alphabet(self, an, tax):
        """Two skills the table has never heard of keep the order given."""
        order = [s["skill"] for s in an.build_roadmap(
            ["Zebra Handling", "Aardvark Wrangling"], an.LEARNING_RESOURCES, tax["aliases"])]
        assert order == ["Zebra Handling", "Aardvark Wrangling"]

    def test_demand_still_outranks_order(self, an, tax):
        order = [s["skill"] for s in an.build_roadmap(
            ["Terraform", "SQL"], an.LEARNING_RESOURCES, tax["aliases"])]
        assert order[0] == "SQL"


class TestTaxonomyHygiene:
    def test_no_duplicate_skill_surfaces_twice(self, an, tax):
        """'rest api' and 'rest apis' both existed and graded differently."""
        skills = found(an, tax, "Built REST APIs and did NLP work")
        assert not ({"rest apis", "nlp"} & skills)
        assert "rest api" in skills

    def test_every_alias_points_at_a_real_skill(self, an, tax):
        known = set(tax["technical"]) | set(tax["soft"]) | set(tax["languages"])
        for short, full in tax["aliases"].items():
            assert full in known, f"alias {short!r} -> unknown skill {full!r}"

    def test_every_implication_target_is_a_real_skill(self, an, tax):
        known = set(tax["technical"]) | set(tax["soft"]) | set(tax["languages"])
        for skill, parents in an.SKILL_IMPLIES.items():
            for parent in parents:
                assert parent in known, f"{skill} implies unknown {parent!r}"


class TestCommandLineRobustness:
    def _run(self, *args, stdin=""):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            input=stdin, capture_output=True, text=True, encoding="utf-8", timeout=120,
        )

    def test_non_ascii_requirements_do_not_crash(self, ):
        result = self._run("--requirements", "Pythön,Café Management",
                           stdin="Skills: Python, SQL")
        assert result.returncode == 0, result.stderr[-400:]
        json.loads(result.stdout)

    def test_json_output_is_always_valid_json(self):
        result = self._run("--role", "backend engineer", stdin="Skills: Python, SQL, Docker")
        assert json.loads(result.stdout)["gap"]["requirements_total"] == 8

    def test_whitespace_only_resume_is_rejected_cleanly(self):
        result = self._run("--role", "backend engineer", stdin="   \n\t\n  ")
        assert result.returncode != 0
        assert "empty resume" in result.stderr

    def test_duplicate_and_padded_requirements_are_handled(self):
        result = self._run("--requirements", " Python , Python ,SQL,",
                           stdin="Skills: Python")
        assert result.returncode == 0
        json.loads(result.stdout)

    def test_a_single_very_long_line_does_not_break_parsing(self):
        line = "Skills: " + ", ".join(["Python", "SQL", "Docker"] * 200)
        result = self._run("--role", "backend engineer", stdin=line)
        assert result.returncode == 0
        assert json.loads(result.stdout)["gap"]["match_percentage"] > 0
