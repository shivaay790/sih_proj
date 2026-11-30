"""Tests for the standalone Agensi skill package in agensi-skill/.

The package ships to buyers as plain text and runs inside their agent with
nothing installed, so these tests enforce two things: that the analyser is
correct, and that the package would survive Agensi's upload checks.

The analyser is imported by path because agensi-skill/ is deliberately outside
the backend package - it must not depend on FastAPI, spaCy or anything else in
this repo.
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
SCRIPT = SKILL_DIR / "scripts" / "analyze_resume.py"


def package_files():
    """Every file that would actually ship, ignoring interpreter droppings."""
    return [
        path for path in SKILL_DIR.rglob("*")
        if path.is_file() and "__pycache__" not in path.parts
    ]


@pytest.fixture(scope="module")
def analyser():
    # Importing by path otherwise writes a .pyc into the shipped package
    # directory, which is exactly the kind of non-text file that fails
    # Agensi's File types check.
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
def taxonomy(analyser):
    return analyser.load_json("skills.json")


@pytest.fixture(scope="module")
def roles(analyser):
    return analyser.load_json("roles.json")


@pytest.fixture(scope="module")
def resources(analyser):
    return analyser.load_json("learning-resources.json")


RESUME = (
    "Jane Smith\nSoftware Engineering Intern\n"
    "SKILLS\nPython, SQL, Docker, Git, Linux, React\n"
    "EXPERIENCE\nBuilt and deployed a REST API in Python. Proficient in SQL.\n"
)


# ---------------------------------------------------------------- packaging

class TestPackageShape:
    def test_skill_md_exists_with_frontmatter(self):
        text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        assert re.match(r"^---\n.*?\n---\n", text, re.S), "SKILL.md must open with YAML frontmatter"

    def test_frontmatter_has_the_two_required_keys(self):
        text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        front = re.match(r"^---\n(.*?)\n---\n", text, re.S).group(1)
        assert re.search(r"^name:\s*\S", front, re.M), "missing required 'name'"
        assert re.search(r"^description:\s*\S", front, re.M), "missing required 'description'"

    def test_ships_only_text_file_types(self):
        """Executables fail Agensi's 'File types' check."""
        allowed = {".md", ".py", ".json"}
        for path in package_files():
            assert path.suffix.lower() in allowed, f"unexpected file type: {path}"

    def test_no_compiled_artefacts_in_the_package(self):
        """A stray .pyc would be packaged as a binary and fail review."""
        strays = [p for p in SKILL_DIR.rglob("*") if p.suffix == ".pyc"]
        assert not strays, f"compiled files in the package: {strays}"

    def test_listing_name_is_not_filename_shaped(self):
        """Agensi rejects a listing Name written like a file name."""
        text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        name = re.search(r"^name:\s*(.+)$", text, re.M).group(1).strip()
        assert "-" not in name and "_" not in name, f"{name!r} looks like a slug"
        assert len(name) <= 60, f"listing Name limit is 60 characters, got {len(name)}"

    def test_analyser_reads_no_sibling_files(self):
        """Agensi runs each script alone from a temp file.

        Anything it tries to load from beside itself will not be there, so the
        only permitted read is the resume the caller names.
        """
        source = SCRIPT.read_text(encoding="utf-8")
        assert "Path(__file__)" not in source, "script locates itself to find data"
        reads = re.findall(r"\b(?:open|read_text|read_bytes)\s*\(", source)
        assert len(reads) == 1, f"expected only the resume read, found {len(reads)}"

    def test_analyser_runs_alone_in_an_empty_directory(self, tmp_path):
        """The decisive test: copy only the script, run it, expect a report."""
        import shutil
        solo = tmp_path / "solo"
        solo.mkdir()
        shutil.copy(SCRIPT, solo / SCRIPT.name)
        result = subprocess.run(
            [sys.executable, str(solo / SCRIPT.name), "--role", "backend engineer"],
            input=RESUME, cwd=str(solo), capture_output=True, text=True, timeout=120,
        )
        assert result.returncode == 0, result.stderr[-500:]
        assert "gap" in json.loads(result.stdout)

    def test_embedded_datasets_are_present(self, analyser):
        for key in ("SKILLS", "ROLES", "LEARNING_RESOURCES"):
            assert hasattr(analyser, key), f"missing embedded dataset {key}"

    def test_analyser_imports_only_the_standard_library(self):
        """Buyers' agents install nothing, so third-party imports would break it."""
        source = SCRIPT.read_text(encoding="utf-8")
        imported = set(re.findall(r"^\s*(?:import|from)\s+([a-zA-Z_][\w.]*)", source, re.M))
        roots = {m.split(".")[0] for m in imported}
        assert roots <= {
            "argparse", "json", "re", "sys", "pathlib", "unicodedata", "__future__"
        }, roots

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
            text = path.read_text(encoding="utf-8")
            assert not re.search(pattern, text, re.I), f"{label} pattern in {path.name}"


# ---------------------------------------------------------------- matching

class TestMatching:
    @pytest.mark.parametrize("a,b", [("Java", "JavaScript"), ("R", "React"), ("C", "C++")])
    def test_single_word_skills_do_not_match_by_substring(self, analyser, a, b):
        assert analyser.skills_match(a, b, {}) is False

    def test_alias_expands_before_comparison(self, analyser, taxonomy):
        assert analyser.skills_match("ML", "Machine Learning", taxonomy["aliases"]) is True

    def test_a_broader_skill_satisfies_a_narrower_requirement(self, analyser):
        """The candidate's skill must contain the requirement, not the reverse."""
        assert analyser.skills_match("machine learning engineer", "machine learning", {}) is True

    @pytest.mark.parametrize(
        "candidate,requirement",
        [("react", "React Native"), ("sql", "SQL Server"), ("aws", "AWS Lambda")],
    )
    def test_a_general_skill_never_satisfies_a_specific_requirement(
        self, analyser, candidate, requirement
    ):
        """Knowing React is not knowing React Native. Accepting it inflated
        the match percentage with technologies the candidate never touched."""
        assert analyser.skills_match(candidate, requirement, {}) is False

    def test_mentions_requires_word_boundaries(self, analyser):
        assert analyser.mentions("i use docker daily", "r") is False
        assert analyser.mentions("postgresql only", "sql") is False
        assert analyser.mentions("we use sql here", "sql") is True

    def test_mentions_handles_punctuated_skill_names(self, analyser):
        assert analyser.mentions("written in c++ mostly", "c++") is True


# ---------------------------------------------------------------- extraction

class TestExtraction:
    def test_finds_the_skills_listed_in_the_resume(self, analyser, taxonomy):
        found = {s["skill"] for s in analyser.extract_skills(RESUME, taxonomy)}
        assert {"python", "sql", "docker", "git", "linux", "react"} <= found

    def test_invents_no_single_letter_skills(self, analyser, taxonomy):
        found = {s["skill"] for s in analyser.extract_skills(RESUME, taxonomy)}
        assert "r" not in found

    def test_empty_text_yields_nothing(self, analyser, taxonomy):
        assert analyser.extract_skills("", taxonomy) == []

    def test_proficiency_rises_with_supporting_language(self, analyser, taxonomy):
        entries = {s["skill"]: s for s in analyser.extract_skills(RESUME, taxonomy)}
        assert entries["sql"]["proficiency"] in {"intermediate", "advanced", "expert"}


# ---------------------------------------------------------------- gap

class TestGapAnalysis:
    def test_splits_matched_and_missing(self, analyser, taxonomy):
        detected = [s["skill"] for s in analyser.extract_skills(RESUME, taxonomy)]
        gap = analyser.analyse_gap(detected, ["Python", "Kubernetes"], taxonomy["aliases"], RESUME)
        assert gap["matched"] == ["Python"]
        assert gap["missing"] == ["Kubernetes"]
        assert gap["match_percentage"] == 50.0

    def test_requirement_outside_the_taxonomy_can_still_be_met(self, analyser, taxonomy):
        """'REST APIs' is not in skills.json but is written in the resume."""
        gap = analyser.analyse_gap([], ["REST APIs"], taxonomy["aliases"], RESUME)
        assert gap["missing"] == []

    def test_no_requirements_does_not_divide_by_zero(self, analyser, taxonomy):
        assert analyser.analyse_gap([], [], taxonomy["aliases"], RESUME)["match_percentage"] == 0.0

    def test_roadmap_covers_exactly_the_missing_skills(self, analyser, taxonomy, resources):
        gap = analyser.analyse_gap([], ["Kubernetes", "Terraform"], taxonomy["aliases"], "")
        roadmap = analyser.build_roadmap(gap["missing"], resources, taxonomy["aliases"])
        assert [s["skill"] for s in roadmap] == ["Kubernetes", "Terraform"]
        assert [s["step"] for s in roadmap] == [1, 2]

    def test_roadmap_puts_higher_demand_skills_first(self, analyser, taxonomy, resources):
        roadmap = analyser.build_roadmap(["Terraform", "SQL"], resources, taxonomy["aliases"])
        assert roadmap[0]["skill"] == "SQL"


# ---------------------------------------------------------------- data files

class TestReferenceData:
    def test_every_role_requirement_has_a_resource_entry(self, roles, resources, analyser, taxonomy):
        """A missing skill with no resources produces an empty, useless roadmap step."""
        aliases = taxonomy["aliases"]
        known = set(resources["skills"])
        gaps = set()
        for role in roles["roles"].values():
            for requirement in role["requirements"]:
                if analyser.normalise(requirement, aliases) not in known:
                    gaps.add(requirement)
        assert not gaps, f"requirements with no learning resources: {sorted(gaps)}"

    def test_resource_urls_are_absolute(self, resources):
        for skill, entry in resources["skills"].items():
            for res in entry["resources"]:
                assert res["url"].startswith("https://"), f"{skill}: {res['url']}"

    def test_demand_ranks_are_positive_integers(self, resources):
        for skill, rank in resources["_demand_rank"].items():
            assert isinstance(rank, int) and rank > 0, skill

    def test_taxonomy_entries_are_lowercase_and_unique(self, taxonomy):
        for category in ("technical", "soft", "languages"):
            values = taxonomy[category]
            assert values == [v.lower() for v in values]
            assert len(values) == len(set(values)), f"duplicates in {category}"


# ---------------------------------------------------------------- cli

class TestCommandLine:
    def _run(self, *args, stdin=""):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            input=stdin, capture_output=True, text=True, timeout=120,
        )

    def test_json_output_is_parseable(self):
        result = self._run("--role", "backend engineer", stdin=RESUME)
        assert result.returncode == 0, result.stderr
        payload = json.loads(result.stdout)
        assert {"target", "gap", "roadmap", "detected_skills"} <= set(payload)

    def test_markdown_output_has_a_heading(self):
        result = self._run("--role", "backend engineer", "--format", "markdown", stdin=RESUME)
        assert result.returncode == 0
        assert result.stdout.startswith("# Skill gap report:")

    def test_custom_requirements_override_role(self):
        result = self._run("--requirements", "Python,Kubernetes", stdin=RESUME)
        gap = json.loads(result.stdout)["gap"]
        assert gap["requirements_total"] == 2

    @pytest.mark.parametrize(
        "args,stdin,fragment",
        [
            (("--role", "backend engineer"), "", "empty resume"),
            (("--role", "not-a-real-role"), RESUME, "unknown role"),
            ((), RESUME, "provide --role or --requirements"),
            (("--resume", "nope.pdf", "--role", "backend engineer"), "", "plain text"),
        ],
    )
    def test_errors_are_actionable(self, args, stdin, fragment):
        result = self._run(*args, stdin=stdin)
        assert result.returncode != 0
        assert fragment in result.stderr

    def test_output_is_deterministic(self):
        first = self._run("--role", "data scientist", stdin=RESUME).stdout
        second = self._run("--role", "data scientist", stdin=RESUME).stdout
        assert first == second
