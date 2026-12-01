"""Tests for the Agensi skill package.

The script carries no knowledge about skills, roles or curricula, so these
tests never assert that it knows a particular technology. They assert the
rules it enforces on whatever the caller sends, which is the whole product.

The cross-domain corpus in agensi-skill-source/corpus.py runs here too, so
one `pytest` covers both the contract and the breadth.
"""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[3]
PACKAGE = REPO / "agensi-skill"
SCRIPT = PACKAGE / "scripts" / "adjudicate.py"
SKILL_MD = PACKAGE / "SKILL.md"
CORPUS = REPO / "agensi-skill-source" / "corpus.py"


def load_corpus():
    spec = importlib.util.spec_from_file_location("agensi_corpus", CORPUS)
    module = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True
    spec.loader.exec_module(module)
    return module


corpus = load_corpus()


def run(payload, *flags, expect_failure=False):
    """Run the script the way Agensi does: isolated, alone, stdin in."""
    text = payload if isinstance(payload, str) else json.dumps(payload)
    result = subprocess.run(
        [sys.executable, "-I", "-B", str(SCRIPT), *flags],
        input=text, capture_output=True, text=True, encoding="utf-8",
    )
    if expect_failure:
        assert result.returncode != 0, f"expected failure, got:\n{result.stdout}"
        return result.stderr
    assert result.returncode == 0, f"exited {result.returncode}:\n{result.stderr}"
    return result.stdout


def report(payload):
    return json.loads(run(payload))


# ---------------------------------------------------------------------------
# the package itself
# ---------------------------------------------------------------------------

class TestPackage:
    def test_the_package_is_two_text_files(self):
        files = sorted(p.relative_to(PACKAGE).as_posix()
                       for p in PACKAGE.rglob("*") if p.is_file())
        assert files == ["SKILL.md", "scripts/adjudicate.py"]

    def test_no_bytecode_is_ever_shipped(self):
        junk = [p for p in PACKAGE.rglob("*")
                if p.suffix in {".pyc", ".pyo"} or "__pycache__" in p.parts]
        assert junk == [], f"bytecode in the package: {junk}"

    def test_skill_md_declares_a_name(self):
        head = SKILL_MD.read_text(encoding="utf-8").split("---")[1]
        assert "name:" in head and "description:" in head

    def test_the_script_imports_only_the_standard_library(self):
        source = SCRIPT.read_text(encoding="utf-8")
        imports = {line.split()[1].split(".")[0]
                   for line in source.splitlines()
                   if line.startswith(("import ", "from ")) and "__future__" not in line}
        assert imports <= {"argparse", "difflib", "json", "re", "sys"}

    def test_the_script_reaches_no_network_filesystem_or_environment(self):
        source = SCRIPT.read_text(encoding="utf-8")
        for forbidden in ("socket", "urllib", "requests", "subprocess",
                          "os.environ", "getenv", "open(", "eval(", "exec("):
            assert forbidden not in source, f"{forbidden} appears in the script"

    def test_it_carries_no_bundled_knowledge_tables(self):
        """The whole point of the rewrite: no domain data, only mechanism."""
        source = SCRIPT.read_text(encoding="utf-8")
        for table in ("LEARNING_RESOURCES", "SKILL_IMPLIES", "ROLES", "ALIASES",
                      "_demand_rank"):
            assert table not in source, f"{table} is back in the script"
        assert len(source.splitlines()) < 800, "the script is growing a dictionary again"

    def test_it_runs_alone_with_no_sibling_files(self, tmp_path):
        lone = tmp_path / "lone.py"
        lone.write_text(SCRIPT.read_text(encoding="utf-8"), encoding="utf-8")
        result = subprocess.run(
            [sys.executable, "-I", "-B", str(lone)],
            input=json.dumps({"requirements": ["A"], "skills": [{"name": "A", "status": "held"}]}),
            capture_output=True, text=True, encoding="utf-8")
        assert result.returncode == 0, result.stderr
        assert json.loads(result.stdout)["gap"]["match_percentage"] == 100.0


# ---------------------------------------------------------------------------
# the rules
# ---------------------------------------------------------------------------

class TestStatus:
    def test_a_skill_object_without_a_status_is_rejected(self):
        stderr = run({"requirements": ["Python"],
                      "skills": [{"name": "Python", "proficiency": "advanced"}]},
                     expect_failure=True)
        assert "status" in stderr

    @pytest.mark.parametrize("status", ["learning", "denied", "third_party", "unclear"])
    def test_only_held_can_satisfy_a_requirement(self, status):
        got = report({"requirements": ["Python"],
                      "skills": [{"name": "Python", "status": status}]})
        assert got["gap"]["matched"] == []
        assert got["gap"]["missing"] == ["Python"]

    @pytest.mark.parametrize("status", ["learning", "denied", "third_party", "unclear"])
    def test_an_excluded_skill_comes_back_with_a_reason(self, status):
        got = report({"requirements": ["Python"],
                      "skills": [{"name": "Python", "status": status}]})
        excluded = got["skills_excluded"][0]
        assert excluded["name"] == "Python" and excluded["status"] == status
        assert excluded["reason"]

    def test_an_unknown_status_is_rejected(self):
        stderr = run({"requirements": ["Python"],
                      "skills": [{"name": "Python", "status": "maybe"}]},
                     expect_failure=True)
        assert "maybe" in stderr

    def test_a_bare_string_skill_means_held(self):
        got = report({"requirements": ["Python"], "skills": ["Python"]})
        assert got["gap"]["match_percentage"] == 100.0


class TestSpecificity:
    @pytest.mark.parametrize("held,wanted", [
        ("React", "React Native"), ("SQL", "SQL Server"), ("Java", "JavaScript"),
        ("C", "C++"), ("Azure", "Azure DevOps"),
    ])
    def test_a_general_skill_never_satisfies_a_specific_one(self, held, wanted):
        got = report({"requirements": [wanted],
                      "skills": [{"name": held, "status": "held"}]})
        assert got["gap"]["missing"] == [wanted]

    def test_a_specific_skill_does_satisfy_the_general_one(self):
        got = report({"requirements": ["Machine Learning"],
                      "skills": [{"name": "Machine Learning Engineer", "status": "held"}]})
        assert got["gap"]["matched"] == ["Machine Learning"]

    def test_two_unrelated_single_words_never_match(self):
        got = report({"requirements": ["Rust"], "skills": [{"name": "Ruby", "status": "held"}]})
        assert got["gap"]["missing"] == ["Rust"]


class TestImplication:
    def test_a_declared_implication_satisfies_and_is_named(self):
        got = report({"requirements": ["CI/CD"],
                      "skills": [{"name": "Jenkins", "status": "held",
                                  "demonstrates": ["CI/CD"]}]})
        assert got["gap"]["matched"] == ["CI/CD"]
        assert got["gap"]["matched_via"] == {"CI/CD": "Jenkins"}

    def test_implication_runs_one_way_only(self):
        got = report({"requirements": ["PostgreSQL"],
                      "skills": [{"name": "SQL", "status": "held"}],
                      "implications": {"postgresql": ["sql"]}})
        assert got["gap"]["missing"] == ["PostgreSQL"]

    def test_implication_is_transitive(self):
        got = report({"requirements": ["C"],
                      "skills": [{"name": "A", "status": "held"}],
                      "implications": {"a": ["b"], "b": ["c"]}})
        assert got["gap"]["matched"] == ["C"]

    def test_a_cycle_cannot_hang_the_script(self):
        got = report({"requirements": ["C"],
                      "skills": [{"name": "A", "status": "held"}],
                      "implications": {"a": ["b"], "b": ["c"], "c": ["a"]}})
        assert got["gap"]["matched"] == ["C"]

    def test_implications_may_be_declared_on_the_skill_or_at_the_top(self):
        on_skill = report({"requirements": ["SQL"],
                           "skills": [{"name": "Postgres", "status": "held",
                                       "demonstrates": ["SQL"]}]})
        at_top = report({"requirements": ["SQL"],
                         "skills": [{"name": "Postgres", "status": "held"}],
                         "implications": {"postgres": ["SQL"]}})
        assert on_skill["gap"]["matched"] == at_top["gap"]["matched"] == ["SQL"]

    def test_an_implication_from_a_non_held_skill_does_not_count(self):
        got = report({"requirements": ["CI/CD"],
                      "skills": [{"name": "Jenkins", "status": "learning",
                                  "demonstrates": ["CI/CD"]}]})
        assert got["gap"]["missing"] == ["CI/CD"]

    def test_a_direct_match_is_not_reported_as_indirect(self):
        got = report({"requirements": ["CI/CD"],
                      "skills": [{"name": "CI/CD", "status": "held",
                                  "demonstrates": ["CI/CD"]}]})
        assert got["gap"]["matched_via"] == {}


class TestAka:
    def test_an_alternative_name_matches(self):
        got = report({"requirements": ["Postgres"],
                      "skills": [{"name": "PostgreSQL", "status": "held",
                                  "aka": ["Postgres"]}]})
        assert got["gap"]["match_percentage"] == 100.0

    def test_aka_does_not_leak_into_implication(self):
        """Calling a skill by another name must not prove a different skill."""
        got = report({"requirements": ["SQL"],
                      "skills": [{"name": "PostgreSQL", "status": "held",
                                  "aka": ["Postgres"]}]})
        assert got["gap"]["missing"] == ["SQL"]


class TestAdvertWording:
    @pytest.mark.parametrize("wording,skill", [
        ("3+ years of SQL", "SQL"),
        ("5 years experience with Python", "Python"),
        ("Strong knowledge of Docker", "Docker"),
        ("Hands-on experience with Kubernetes", "Kubernetes"),
        ("Familiarity with Terraform", "Terraform"),
        ("Proficiency in Excel", "Excel"),
        ("Machine Learning (ML)", "Machine Learning"),
        ("Exposure to Go", "Go"),
    ])
    def test_advert_scaffolding_resolves_to_the_skill(self, wording, skill):
        got = report({"requirements": [wording],
                      "skills": [{"name": skill, "status": "held"}]})
        assert got["gap"]["matched"] == [wording], got["gap"]

    @pytest.mark.parametrize("requirement,held", [
        ("Expert Systems", "Systems"),
        ("Deep Learning", "Learning"),
        ("Advanced Analytics", "Analytics"),
    ])
    def test_a_grading_word_that_is_part_of_the_name_is_not_stripped(self, requirement, held):
        got = report({"requirements": [requirement],
                      "skills": [{"name": held, "status": "held"}]})
        assert got["gap"]["missing"] == [requirement]

    def test_duplicate_requirements_collapse(self):
        got = report({"requirements": ["SQL", "3+ years of SQL", "Strong knowledge of SQL"],
                      "skills": [{"name": "SQL", "status": "held"}]})
        assert got["gap"]["requirements_total"] == 1
        assert got["gap"]["match_percentage"] == 100.0


class TestNothingIsInvented:
    def test_a_gap_with_no_supplied_plan_reports_no_estimate(self):
        got = report({"requirements": ["Kubernetes"],
                      "skills": [{"name": "Docker", "status": "held"}]})
        step = got["roadmap"][0]
        assert step["estimated_weeks"] is None
        assert step["resources"] == [] and step["why"] is None

    def test_markdown_says_so_out_loud(self):
        text = run({"requirements": ["Kubernetes"],
                    "skills": [{"name": "Docker", "status": "held"}]}, "--format", "markdown")
        assert "No study plan was supplied" in text

    def test_a_supplied_plan_is_passed_through_unchanged(self):
        got = report({"requirements": ["Kubernetes"],
                      "skills": [{"name": "Docker", "status": "held"}],
                      "roadmap": {"Kubernetes": {
                          "weeks": 4, "why": "Because.",
                          "resources": [{"title": "Docs", "url": "https://example.invalid"}],
                          "practice": "Run one."}}})
        step = got["roadmap"][0]
        assert step["estimated_weeks"] == 4
        assert step["why"] == "Because."
        assert step["practice"] == "Run one."
        assert step["resources"][0]["title"] == "Docs"

    def test_a_skill_being_learned_is_marked_already_started(self):
        got = report({"requirements": ["Kubernetes"],
                      "skills": [{"name": "Kubernetes", "status": "learning"}]})
        assert got["roadmap"][0]["already_started"] is True

    def test_rejections_are_echoed_back(self):
        got = report({"requirements": ["R"],
                      "skills": [{"name": "Python", "status": "held"}],
                      "considered_and_rejected": [
                          {"text": "the R&D team", "why": "not the R language"}]})
        assert got["considered_and_rejected"] == [
            {"text": "the R&D team", "why": "not the R language"}]


class TestOrdering:
    def test_priority_decides_the_roadmap_order(self):
        got = report({"requirements": ["AAA", "BBB", "CCC"],
                      "skills": [{"name": "Nothing", "status": "held"}],
                      "roadmap": {"CCC": {"priority": 1}, "AAA": {"priority": 3},
                                  "BBB": {"priority": 2}}})
        assert [s["skill"] for s in got["roadmap"]] == ["CCC", "BBB", "AAA"]

    def test_without_priority_the_requirement_order_is_kept(self):
        got = report({"requirements": ["ZZZ", "AAA"],
                      "skills": [{"name": "Nothing", "status": "held"}]})
        assert [s["skill"] for s in got["roadmap"]] == ["ZZZ", "AAA"]

    def test_prioritised_gaps_come_before_unprioritised_ones(self):
        got = report({"requirements": ["AAA", "BBB"],
                      "skills": [{"name": "Nothing", "status": "held"}],
                      "roadmap": {"BBB": {"priority": 1}}})
        assert [s["skill"] for s in got["roadmap"]] == ["BBB", "AAA"]

    def test_steps_are_numbered_from_one(self):
        got = report({"requirements": ["A", "B", "C"],
                      "skills": [{"name": "Nothing", "status": "held"}]})
        assert [s["step"] for s in got["roadmap"]] == [1, 2, 3]


class TestDeterminism:
    PAYLOAD = {
        "target": "Backend Engineer",
        "requirements": ["SQL", "Python", "Docker", "Kubernetes"],
        "skills": [{"name": "PostgreSQL", "status": "held", "demonstrates": ["SQL"]},
                   {"name": "Python", "status": "held", "proficiency": "advanced"},
                   {"name": "Kubernetes", "status": "learning"}],
        "roadmap": {"Docker": {"weeks": 2}, "Kubernetes": {"weeks": 4}},
    }

    def test_the_same_input_gives_byte_identical_output_across_processes(self):
        runs = {run(self.PAYLOAD) for _ in range(5)}
        assert len(runs) == 1

    def test_markdown_is_byte_identical_too(self):
        runs = {run(self.PAYLOAD, "--format", "markdown") for _ in range(3)}
        assert len(runs) == 1

    def test_reordering_the_skills_does_not_change_the_score(self):
        flipped = dict(self.PAYLOAD, skills=list(reversed(self.PAYLOAD["skills"])))
        assert (report(self.PAYLOAD)["gap"]["match_percentage"]
                == report(flipped)["gap"]["match_percentage"])


class TestBadInput:
    @pytest.mark.parametrize("payload,expected", [
        ({"skills": [{"name": "A", "status": "held"}]}, "requirements"),
        ({"requirements": ["A"]}, "skills"),
        ({"requirements": ["A"], "skills": "nope"}, "must be a list"),
        ({"requirements": ["A"], "skills": [{"status": "held"}]}, "no name"),
        ({"requirements": ["A"], "skills": [{"name": "A", "status": "held",
                                             "proficiency": "wizard"}]}, "wizard"),
        ({"requirements": ["A"], "skills": [{"name": "A", "status": "held"}],
          "implications": "nope"}, "implications"),
    ])
    def test_bad_input_names_the_problem(self, payload, expected):
        stderr = run(payload, expect_failure=True)
        assert expected in stderr
        assert stderr.startswith("ERROR:")

    def test_malformed_json_is_reported_clearly(self):
        stderr = run("{not json", expect_failure=True)
        assert "not valid JSON" in stderr

    def test_empty_stdin_is_reported_clearly(self):
        stderr = run("", expect_failure=True)
        assert "no input" in stderr

    def test_every_problem_is_listed_not_just_the_first(self):
        stderr = run({"requirements": ["A"],
                      "skills": [{"name": "A"}, {"name": "B"}, {"name": "C"}]},
                     expect_failure=True)
        assert stderr.count("ERROR:") >= 3

    def test_the_schema_is_printable_without_input(self):
        result = subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), "--schema"],
                                capture_output=True, text=True, encoding="utf-8")
        assert result.returncode == 0
        assert "requirements" in result.stdout and "demonstrates" in result.stdout


class TestUnicodeAndScale:
    def test_non_english_names_work(self):
        got = report({"requirements": ["Pflegedokumentation", "Französisch"],
                      "skills": [{"name": "Pflegedokumentation", "status": "held"},
                                 {"name": "Französisch", "status": "held"}]})
        assert got["gap"]["match_percentage"] == 100.0

    def test_non_latin_scripts_work(self):
        got = report({"requirements": ["データ分析"],
                      "skills": [{"name": "データ分析", "status": "held"}]})
        assert got["gap"]["match_percentage"] == 100.0

    def test_a_long_requirement_list_is_handled(self):
        names = [f"Skill {n}" for n in range(200)]
        got = report({"requirements": names,
                      "skills": [{"name": n, "status": "held"} for n in names[:100]]})
        assert got["gap"]["requirements_total"] == 200
        assert got["gap"]["match_percentage"] == 50.0

    def test_no_requirements_does_not_divide_by_zero(self):
        stderr = run({"requirements": [], "skills": [{"name": "A", "status": "held"}]},
                     expect_failure=True)
        assert "requirements" in stderr


class TestMarkdown:
    def test_every_section_renders(self):
        text = run({"target": "DevOps Engineer",
                    "requirements": ["Linux", "Kubernetes"],
                    "skills": [{"name": "Linux", "status": "held", "proficiency": "advanced"},
                               {"name": "Kubernetes", "status": "learning"}],
                    "roadmap": {"Kubernetes": {"weeks": 4, "why": "Because."}},
                    "considered_and_rejected": [{"text": "R&D", "why": "not R"}]},
                   "--format", "markdown")
        for heading in ("# Skill gap report: DevOps Engineer",
                        "## Requirements you already meet", "## Gaps to close",
                        "## Learning roadmap", "## Skills counted",
                        "## Not counted, and why", "## Looked at and ruled out"):
            assert heading in text, f"{heading!r} missing from:\n{text}"
        assert "already started" in text

    def test_an_indirect_match_is_named_in_the_markdown(self):
        text = run({"requirements": ["CI/CD"],
                    "skills": [{"name": "Jenkins", "status": "held",
                                "demonstrates": ["CI/CD"]}]}, "--format", "markdown")
        assert "_(via Jenkins)_" in text


class TestNeedsReview:
    """The script asks rather than guesses when a gap sits close to a skill."""

    FORGOT = {
        "requirements": ["CI/CD", "PostgreSQL", "Azure DevOps"],
        "skills": [{"name": "Jenkins", "status": "held"},
                   {"name": "Postgres", "status": "held"},
                   {"name": "Azure", "status": "held"}],
    }

    def test_a_near_name_is_raised_as_a_question(self):
        flagged = report(self.FORGOT)["needs_review"]["unresolved"]
        entry = next(e for e in flagged if e["requirement"] == "PostgreSQL")
        assert entry["candidates"][0]["skill"] == "Postgres"
        assert entry["candidates"][0]["kind"] == "alias"
        assert "aka" in entry["candidates"][0]["question"]

    def test_a_blocked_specificity_match_is_raised(self):
        flagged = report(self.FORGOT)["needs_review"]["unresolved"]
        entry = next(e for e in flagged if e["requirement"] == "Azure DevOps")
        assert entry["candidates"][0]["skill"] == "Azure"
        assert entry["candidates"][0]["kind"] == "narrower"
        assert "demonstrates" in entry["candidates"][0]["question"]

    def test_declaring_nothing_earns_a_note(self):
        notes = report(self.FORGOT)["needs_review"]["notes"]
        assert any("demonstrates" in note for note in notes)

    def test_review_never_moves_the_score(self):
        """Advisory only - a silent guess would be worse than the gap."""
        assert report(self.FORGOT)["gap"]["match_percentage"] == 0.0

    def test_answering_the_questions_corrects_the_score(self):
        corrected = report({
            "requirements": ["CI/CD", "PostgreSQL", "Azure DevOps"],
            "skills": [{"name": "Jenkins", "status": "held", "demonstrates": ["CI/CD"]},
                       {"name": "Postgres", "status": "held", "aka": ["PostgreSQL"]},
                       {"name": "Azure", "status": "held"}]})
        assert corrected["gap"]["match_percentage"] == 66.7
        assert set(corrected["gap"]["matched"]) == {"CI/CD", "PostgreSQL"}

    def test_a_reviewed_requirement_stops_being_raised(self):
        settled = report(dict(self.FORGOT, reviewed=["PostgreSQL", "Azure DevOps"]))
        raised = {e["requirement"] for e in settled["needs_review"]["unresolved"]}
        assert "PostgreSQL" not in raised and "Azure DevOps" not in raised

    def test_the_loop_terminates(self):
        """Everything answered or reviewed leaves nothing to ask."""
        done = report({
            "requirements": ["CI/CD", "PostgreSQL", "Azure DevOps"],
            "skills": [{"name": "Jenkins", "status": "held", "demonstrates": ["CI/CD"]},
                       {"name": "Postgres", "status": "held", "aka": ["PostgreSQL"]},
                       {"name": "Azure", "status": "held"}],
            "reviewed": ["Azure DevOps"]})
        assert done["needs_review"] == {"unresolved": [], "notes": []}

    def test_an_unrelated_gap_is_not_flagged(self):
        flagged = report({"requirements": ["Welding"],
                          "skills": [{"name": "Python", "status": "held"}]})
        assert flagged["needs_review"]["unresolved"] == []

    def test_a_clean_reading_raises_nothing(self):
        clean = report({"requirements": ["SQL"],
                        "skills": [{"name": "PostgreSQL", "status": "held",
                                    "demonstrates": ["SQL"]}]})
        assert clean["needs_review"] == {"unresolved": [], "notes": []}

    def test_candidates_are_capped_and_ordered(self):
        flagged = report({
            "requirements": ["Data Engineering"],
            "skills": [{"name": f"Data {n}", "status": "held"} for n in range(8)]})
        entry = flagged["needs_review"]["unresolved"][0]
        assert len(entry["candidates"]) <= 3
        scores = [c["similarity"] for c in entry["candidates"]]
        assert scores == sorted(scores, reverse=True)

    def test_the_review_block_is_deterministic(self):
        assert len({run(self.FORGOT) for _ in range(4)}) == 1

    def test_markdown_shows_the_questions(self):
        text = run(self.FORGOT, "--format", "markdown")
        assert "## Worth a second look" in text
        assert "another name for" in text

    def test_reviewed_must_be_a_list(self):
        stderr = run(dict(self.FORGOT, reviewed={"a": 1}), expect_failure=True)
        assert "reviewed" in stderr


# ---------------------------------------------------------------------------
# the cross-domain corpus
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("case", corpus.CASES, ids=lambda c: c["name"])
def test_corpus(case):
    got = report(case["payload"])
    problems = corpus.check(got, case["expect"])
    assert not problems, "\n".join(problems)
