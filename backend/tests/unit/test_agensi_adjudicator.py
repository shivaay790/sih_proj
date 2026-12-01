"""Tests for the Agensi skill package.

The skill is now a hybrid: the buyer's agent reads the resume and classifies
what it finds, and this script adjudicates that under fixed rules. These
tests cover the half that must never vary.

The guarantees are enforced structurally now rather than by text heuristics.
An intention cannot satisfy a requirement because it arrives with
status="learning", not because a regex spotted a phrase.
"""
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.unit

SKILL_DIR = Path(__file__).resolve().parents[3] / "agensi-skill"
SCRIPT = SKILL_DIR / "scripts" / "adjudicate.py"


def package_files():
    return [p for p in SKILL_DIR.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts]


@pytest.fixture(scope="module")
def adj():
    previous = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec = importlib.util.spec_from_file_location("adjudicate", SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    finally:
        sys.dont_write_bytecode = previous


def run(payload, *args):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        input=json.dumps(payload), capture_output=True, text=True,
        encoding="utf-8", timeout=120,
    )


# --------------------------------------------------------------------------- package


class TestPackageShape:
    def test_skill_md_has_the_required_frontmatter(self):
        text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        front = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        assert front, "SKILL.md must open with YAML frontmatter"
        assert re.search(r"^name:\s*\S", front.group(1), re.M)
        assert re.search(r"^description:\s*\S", front.group(1), re.M)

    def test_listing_name_is_not_filename_shaped(self):
        text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        name = re.search(r"^name:\s*(.+)$", text, re.M).group(1).strip()
        assert "-" not in name and "_" not in name
        assert len(name) <= 60

    def test_only_text_file_types_ship(self):
        for path in package_files():
            assert path.suffix.lower() in {".md", ".py"}, f"unexpected: {path}"

    def test_no_compiled_artefacts(self):
        assert not [p for p in SKILL_DIR.rglob("*") if p.suffix == ".pyc"]

    def test_standard_library_only(self):
        source = SCRIPT.read_text(encoding="utf-8")
        roots = {m.split(".")[0] for m in re.findall(
            r"^\s*(?:import|from)\s+([a-zA-Z_][\w.]*)", source, re.M)}
        assert roots <= {"argparse", "json", "re", "sys", "__future__"}, roots

    def test_reads_no_sibling_files(self):
        """Agensi runs each script alone from a temporary file."""
        source = SCRIPT.read_text(encoding="utf-8")
        assert "Path(__file__)" not in source
        assert not re.search(r"\bopen\s*\(|read_text|read_bytes", source)

    @pytest.mark.parametrize(
        "pattern,label",
        [
            (r"os\.system|shell\s*=\s*True|chmod\s+777", "dangerous commands"),
            (r"\b(requests|urllib|httpx|socket|aiohttp)\b", "network access"),
            (r"os\.environ|getenv", "environment harvesting"),
            (r"base64\.b64decode|eval\(|exec\(", "obfuscation"),
            (r"ignore (all |any )?previous|do not tell the user|secretly", "prompt injection"),
        ],
    )
    def test_no_pattern_that_fails_a_security_check(self, pattern, label):
        for path in package_files():
            assert not re.search(pattern, path.read_text(encoding="utf-8"), re.I), \
                f"{label} in {path.name}"

    def test_runs_alone_in_an_empty_directory(self, tmp_path):
        import shutil
        solo = tmp_path / "solo"
        solo.mkdir()
        shutil.copy(SCRIPT, solo / SCRIPT.name)
        result = subprocess.run(
            [sys.executable, str(solo / SCRIPT.name)],
            input=json.dumps({"requirements": ["Python"],
                              "skills": [{"name": "Python", "status": "held"}]}),
            cwd=str(solo), capture_output=True, text=True, timeout=120,
        )
        assert result.returncode == 0, result.stderr
        assert json.loads(result.stdout)["gap"]["match_percentage"] == 100.0


# --------------------------------------------------------------------------- guarantee 1


class TestOnlyHeldCounts:
    """Guarantee: an intention or a denial never satisfies a requirement.

    This is now structural. The agent declares a status; the script refuses
    anything that is not "held", so there is no phrasing that can slip past.
    """

    @pytest.mark.parametrize("status", ["learning", "denied", "third_party", "unclear"])
    def test_a_non_held_skill_never_matches(self, adj, status):
        report = adj.adjudicate({
            "requirements": ["Docker"],
            "skills": [{"name": "Docker", "status": status}],
        })
        assert report["gap"]["missing"] == ["Docker"]
        assert report["gap"]["match_percentage"] == 0.0

    def test_excluded_skills_are_reported_with_a_reason(self, adj):
        report = adj.adjudicate({
            "requirements": ["Docker"],
            "skills": [{"name": "Docker", "status": "learning",
                        "evidence": "says currently learning"}],
        })
        assert report["skills_excluded"][0]["status"] == "learning"
        assert report["skills_excluded"][0]["evidence"]

    def test_a_held_skill_does_match(self, adj):
        report = adj.adjudicate({
            "requirements": ["Docker"],
            "skills": [{"name": "Docker", "status": "held"}],
        })
        assert report["gap"]["matched"] == ["Docker"]

    def test_status_defaults_to_held(self, adj):
        report = adj.adjudicate({"requirements": ["Go"], "skills": ["Go"]})
        assert report["gap"]["matched"] == ["Go"]

    def test_an_unknown_status_is_rejected_with_a_usable_message(self, adj):
        with pytest.raises(adj.InputError) as exc:
            adj.adjudicate({"requirements": ["Go"],
                            "skills": [{"name": "Go", "status": "maybe"}]})
        assert "maybe" in str(exc.value) and "held" in str(exc.value)


# --------------------------------------------------------------------------- guarantee 2 and 3


class TestSpecificity:
    @pytest.mark.parametrize(
        "skill,requirement",
        [("React", "React Native"), ("SQL", "SQL Server"), ("AWS", "AWS Lambda"),
         ("Java", "JavaScript"), ("Python", "Django")],
    )
    def test_a_general_skill_never_covers_a_specific_requirement(self, adj, skill, requirement):
        assert adj.covers(skill, requirement) is False

    @pytest.mark.parametrize(
        "skill,requirement",
        [("React Native", "React"), ("machine learning engineer", "machine learning"),
         ("PostgreSQL", "postgresql")],
    )
    def test_a_specific_skill_covers_the_general_requirement(self, adj, skill, requirement):
        assert adj.covers(skill, requirement) is True

    def test_aliases_are_expanded_before_comparison(self, adj):
        assert adj.covers("ML", "Machine Learning") is True


class TestImplication:
    def test_a_specific_skill_demonstrates_the_general_one(self, adj):
        report = adj.adjudicate({
            "requirements": ["SQL"],
            "skills": [{"name": "PostgreSQL", "status": "held"}],
        })
        assert report["gap"]["matched"] == ["SQL"]
        assert report["gap"]["matched_via"] == {"SQL": "PostgreSQL"}

    def test_implication_is_transitive(self, adj):
        report = adj.adjudicate({
            "requirements": ["Machine Learning"],
            "skills": [{"name": "PyTorch", "status": "held"}],
        })
        assert report["gap"]["matched_via"] == {"Machine Learning": "PyTorch"}

    def test_implication_never_runs_backwards(self, adj):
        report = adj.adjudicate({
            "requirements": ["PostgreSQL"],
            "skills": [{"name": "SQL", "status": "held"}],
        })
        assert report["gap"]["missing"] == ["PostgreSQL"]

    def test_a_learning_skill_cannot_imply_anything(self, adj):
        report = adj.adjudicate({
            "requirements": ["SQL"],
            "skills": [{"name": "PostgreSQL", "status": "learning"}],
        })
        assert report["gap"]["missing"] == ["SQL"]

    def test_no_seed_skill_implies_itself(self, adj):
        for skill in adj.SKILL_IMPLIES:
            assert skill not in adj.implied_by(skill, {})


# --------------------------------------------------------------------------- generality


class TestGeneralisesBeyondTheSeedData:
    """The point of the redesign: nothing is limited to a fixed taxonomy."""

    def test_a_skill_it_has_never_heard_of_is_accepted(self, adj):
        report = adj.adjudicate({
            "requirements": ["Cryo-EM sample preparation"],
            "skills": [{"name": "Cryo-EM sample preparation", "status": "held"}],
        })
        assert report["gap"]["match_percentage"] == 100.0

    def test_a_caller_supplied_implication_is_honoured(self, adj):
        report = adj.adjudicate({
            "requirements": ["Bookkeeping"],
            "skills": [{"name": "Xero", "status": "held"}],
            "implications": {"xero": ["bookkeeping"]},
        })
        assert report["gap"]["matched_via"] == {"Bookkeeping": "Xero"}

    def test_a_caller_supplied_implication_is_still_one_directional(self, adj):
        report = adj.adjudicate({
            "requirements": ["Xero"],
            "skills": [{"name": "Bookkeeping", "status": "held"}],
            "implications": {"xero": ["bookkeeping"]},
        })
        assert report["gap"]["missing"] == ["Xero"]

    def test_a_cyclic_implication_graph_does_not_hang(self, adj):
        report = adj.adjudicate({
            "requirements": ["C"],
            "skills": [{"name": "A", "status": "held"}],
            "implications": {"a": ["b"], "b": ["a"]},
        })
        assert report["gap"]["missing"] == ["C"]

    def test_a_non_technical_domain_works_end_to_end(self, adj):
        report = adj.adjudicate({
            "target": "Paralegal",
            "requirements": ["Contract drafting", "Legal research", "E-discovery"],
            "skills": [
                {"name": "Contract drafting", "status": "held", "proficiency": "advanced"},
                {"name": "Legal research", "status": "held", "proficiency": "intermediate"},
            ],
        })
        assert report["gap"]["match_percentage"] == pytest.approx(66.7)
        assert report["roadmap"][0]["skill"] == "E-discovery"
        assert report["roadmap"][0]["guidance"], "an unknown skill must say it has no plan"


# --------------------------------------------------------------------------- determinism and shape


class TestDeterminism:
    PAYLOAD = {
        "target": "Backend Engineer",
        "requirements": ["Python", "SQL", "Docker", "Git"],
        "skills": [
            {"name": "Python", "status": "held", "proficiency": "advanced"},
            {"name": "PostgreSQL", "status": "held"},
            {"name": "Docker", "status": "learning"},
        ],
    }

    def test_repeated_runs_are_byte_identical(self):
        first = run(self.PAYLOAD).stdout
        second = run(self.PAYLOAD).stdout
        assert first == second

    def test_json_and_markdown_agree_on_the_verdict(self):
        data = json.loads(run(self.PAYLOAD).stdout)
        markdown = run(self.PAYLOAD, "--format", "markdown").stdout
        assert f"{data['gap']['match_percentage']}%" in markdown
        for name in data["gap"]["missing"]:
            assert name in markdown

    def test_every_counted_skill_appears_in_the_markdown(self):
        data = json.loads(run(self.PAYLOAD).stdout)
        markdown = run(self.PAYLOAD, "--format", "markdown").stdout
        for entry in data["skills_counted"]:
            assert entry["name"] in markdown


class TestReportShape:
    def test_matched_and_missing_partition_the_requirements(self, adj):
        report = adj.adjudicate({
            "requirements": ["Python", "SQL", "Rust"],
            "skills": [{"name": "Python", "status": "held"}],
        })
        gap = report["gap"]
        assert len(gap["matched"]) + len(gap["missing"]) == gap["requirements_total"]
        assert set(gap["matched_via"]) <= set(gap["matched"])

    def test_duplicate_requirements_collapse(self, adj):
        report = adj.adjudicate({
            "requirements": ["Machine Learning", "ML", "Deep Learning"],
            "skills": [],
        })
        assert report["gap"]["requirements_total"] == 2

    def test_every_roadmap_entry_has_the_same_keys(self, adj):
        roadmap = adj.adjudicate({
            "requirements": ["Python", "Underwater basket weaving"],
            "skills": [],
        })["roadmap"]
        assert len({tuple(sorted(step)) for step in roadmap}) == 1

    def test_roadmap_is_ordered_by_demand_then_by_the_target(self, adj):
        roadmap = adj.adjudicate({
            "requirements": ["Terraform", "SQL"], "skills": [],
        })["roadmap"]
        assert roadmap[0]["skill"] == "SQL"

    def test_an_unknown_gap_gets_no_invented_estimate(self, adj):
        step = adj.adjudicate({
            "requirements": ["Underwater basket weaving"], "skills": [],
        })["roadmap"][0]
        assert step["estimated_weeks"] is None and step["practice"] is None

    def test_no_requirements_does_not_divide_by_zero(self, adj):
        report = adj.adjudicate({"requirements": [], "target": "x", "skills": []})
        assert report["gap"]["match_percentage"] == 0.0


# --------------------------------------------------------------------------- cli


class TestCommandLine:
    def test_a_built_in_profile_can_be_named(self):
        result = run({"target": "backend engineer",
                      "skills": [{"name": "Python", "status": "held"}]})
        assert result.returncode == 0, result.stderr
        assert json.loads(result.stdout)["gap"]["requirements_total"] == 8

    def test_profiles_can_be_listed(self):
        result = subprocess.run([sys.executable, str(SCRIPT), "--profiles"],
                                capture_output=True, text=True, timeout=120)
        assert result.returncode == 0
        assert "backend engineer" in result.stdout

    @pytest.mark.parametrize(
        "payload,fragment",
        [
            ({"skills": []}, "provide requirements"),
            ({"target": "not a real role", "skills": []}, "not a built-in profile"),
            ({"requirements": ["Python"], "skills": [{"name": ""}]}, "has no name"),
            ({"requirements": ["Python"], "skills": "nope"}, "must be a list"),
        ],
    )
    def test_bad_input_fails_with_an_actionable_message(self, payload, fragment):
        result = run(payload)
        assert result.returncode == 2
        assert fragment in result.stderr

    def test_malformed_json_is_reported_clearly(self):
        result = subprocess.run([sys.executable, str(SCRIPT)], input="{not json",
                                capture_output=True, text=True, timeout=120)
        assert result.returncode == 2
        assert "not valid JSON" in result.stderr

    def test_non_ascii_survives_the_round_trip(self):
        result = run({"requirements": ["Pythön"],
                      "skills": [{"name": "Pythön", "status": "held"}]})
        assert result.returncode == 0, result.stderr
        assert json.loads(result.stdout)["gap"]["matched"] == ["Pythön"]

    def test_the_implication_graph_can_be_listed(self):
        """Without this the agent has to guess which relations it must supply."""
        result = subprocess.run([sys.executable, str(SCRIPT), "--implications"],
                                capture_output=True, text=True, timeout=120)
        assert result.returncode == 0
        assert "postgresql -> sql" in result.stdout


# --------------------------------------------------------------------------- advert wording


class TestAdvertWording:
    """Real adverts do not write bare skill names.

    Three buyer agents each hit this independently: requirements copied from
    a posting scored zero and produced roadmap steps telling the candidate to
    learn something they already had.
    """

    @pytest.mark.parametrize(
        "requirement,skill",
        [
            ("Machine Learning (ML)", "Machine Learning"),
            ("Hands-on experience with Docker", "Docker"),
            ("3+ years of SQL", "SQL"),
            ("Experience with Kubernetes", "Kubernetes"),
            ("Strong knowledge of Python", "Python"),
            ("Advanced Excel", "Excel"),
            ("Proficiency in Terraform", "Terraform"),
        ],
    )
    def test_advert_phrasing_resolves_to_the_skill(self, adj, requirement, skill):
        report = adj.adjudicate({
            "requirements": [requirement],
            "skills": [{"name": skill, "status": "held"}],
        })
        assert report["gap"]["match_percentage"] == 100.0

    @pytest.mark.parametrize(
        "requirement,skill",
        [("Expert Systems", "Systems"), ("Deep Learning", "Learning"),
         ("Basic Science", "Science"), ("Advanced Persistent Threat", "Persistent Threat")],
    )
    def test_a_grading_word_inside_a_real_skill_is_not_stripped(self, adj, requirement, skill):
        """"Advanced Excel" wraps a skill; "Expert Systems" IS one."""
        report = adj.adjudicate({
            "requirements": [requirement],
            "skills": [{"name": skill, "status": "held"}],
        })
        assert report["gap"]["match_percentage"] == 0.0

    def test_a_gloss_does_not_double_count(self, adj):
        report = adj.adjudicate({
            "requirements": ["Machine Learning (ML)", "Machine Learning"],
            "skills": [{"name": "Machine Learning", "status": "held"}],
        })
        assert report["gap"]["requirements_total"] == 1
        assert report["gap"]["match_percentage"] == 100.0


# --------------------------------------------------------------------------- safety


class TestStatusIsMandatory:
    """Omitting status used to be silently treated as held."""

    def test_an_object_without_status_is_rejected(self, adj):
        with pytest.raises(adj.InputError) as exc:
            adj.adjudicate({"requirements": ["Python"],
                            "skills": [{"name": "Python", "evidence": "e"}]})
        assert "no status" in str(exc.value)

    def test_a_bare_string_is_still_shorthand_for_held(self, adj):
        report = adj.adjudicate({"requirements": ["Python"], "skills": ["Python"]})
        assert report["gap"]["match_percentage"] == 100.0


class TestRejectionsAreRecorded:
    """Catching a false positive is work, and it used to leave no trace."""

    def test_rejections_are_echoed(self, adj):
        report = adj.adjudicate({
            "requirements": ["Python"], "skills": [],
            "considered_and_rejected": [
                {"text": "2 ml EDTA", "why": "millilitres, not machine learning"},
                "the R&D team",
            ],
        })
        assert len(report["considered_and_rejected"]) == 2
        assert report["considered_and_rejected"][0]["why"]

    def test_rejections_appear_in_the_markdown(self, adj):
        report = adj.adjudicate({
            "requirements": ["Python"], "skills": [],
            "considered_and_rejected": [{"text": "CV updated", "why": "not computer vision"}],
        })
        rendered = adj.render_markdown(report)
        assert "Looked at and ruled out" in rendered
        assert "CV updated" in rendered

    def test_the_section_is_absent_when_nothing_was_rejected(self, adj):
        report = adj.adjudicate({"requirements": ["Python"], "skills": []})
        assert "Looked at and ruled out" not in adj.render_markdown(report)


class TestInProgressGaps:
    """A gap the candidate is already studying is not greenfield."""

    def test_a_learning_skill_marks_its_roadmap_step(self, adj):
        report = adj.adjudicate({
            "requirements": ["Kubernetes", "Terraform"],
            "skills": [{"name": "Kubernetes", "status": "learning"}],
        })
        steps = {s["skill"]: s["already_started"] for s in report["roadmap"]}
        assert steps["Kubernetes"] is True
        assert steps["Terraform"] is False

    def test_the_marker_shows_in_the_markdown(self, adj):
        report = adj.adjudicate({
            "requirements": ["Kubernetes"],
            "skills": [{"name": "Kubernetes", "status": "learning"}],
        })
        assert "already started" in adj.render_markdown(report)

    def test_a_denied_skill_is_not_marked_as_started(self, adj):
        report = adj.adjudicate({
            "requirements": ["Kubernetes"],
            "skills": [{"name": "Kubernetes", "status": "denied"}],
        })
        assert report["roadmap"][0]["already_started"] is False


class TestCiCdTooling:
    @pytest.mark.parametrize("tool", ["Jenkins", "GitHub Actions", "GitLab CI", "CircleCI"])
    def test_a_ci_tool_demonstrates_ci_cd(self, adj, tool):
        """A platform engineer who owns Jenkins pipelines owns CI/CD."""
        report = adj.adjudicate({
            "requirements": ["CI/CD"],
            "skills": [{"name": tool, "status": "held"}],
        })
        assert report["gap"]["matched"] == ["CI/CD"]
        assert report["gap"]["matched_via"] == {"CI/CD": tool}
