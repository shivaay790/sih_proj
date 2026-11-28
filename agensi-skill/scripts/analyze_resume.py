#!/usr/bin/env python3
"""Deterministic resume skill-gap analyser.

Reads resume text, extracts known skills by whole-word match, compares them
against a target role's requirements and emits a gap report with a prioritised
learning roadmap.

Standard library only, so it runs wherever Python 3.8+ runs with nothing
installed. PDF input is supported only when the caller already has a PDF text
extractor available; otherwise pass plain text.

Usage:
    python analyze_resume.py --resume resume.txt --role "backend engineer"
    python analyze_resume.py --resume resume.txt --requirements "Python,Django,SQL"
    cat resume.txt | python analyze_resume.py --role "data analyst" --format markdown
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REFERENCE_DIR = Path(__file__).resolve().parent.parent / "reference"


# --------------------------------------------------------------------------
# reference data
# --------------------------------------------------------------------------

def load_json(name: str) -> dict:
    path = REFERENCE_DIR / name
    if not path.exists():
        raise SystemExit(f"missing reference file: {path}")
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


# --------------------------------------------------------------------------
# matching primitives
# --------------------------------------------------------------------------

def mentions(text_lower: str, term: str) -> bool:
    """Whole-word test for a skill term inside text.

    Lookarounds are used rather than \\b so that terms ending in punctuation,
    such as 'c++' and 'c#', still match. A plain substring test would report
    'r' from 'docker' and 'sql' from 'postgresql'.
    """
    if not term:
        return False
    prefix = r"(?<!\w)" if term[0].isalnum() else ""
    suffix = r"(?!\w)" if term[-1].isalnum() else ""
    return re.search(prefix + re.escape(term) + suffix, text_lower) is not None


def normalise(skill: str, aliases: dict) -> str:
    s = " ".join(skill.strip().lower().split())
    return aliases.get(s, s)


def phrase_contains(outer: list, inner: list) -> bool:
    if not inner or len(inner) > len(outer):
        return False
    span = len(inner)
    return any(outer[i:i + span] == inner for i in range(len(outer) - span + 1))


def skills_match(a: str, b: str, aliases: dict) -> bool:
    """Token-aware equivalence between two skill names.

    Single-word skills must be equal, so 'java' never matches 'javascript'
    and 'c' never matches 'c++'. Multi-word skills may contain one another as
    a contiguous phrase, so 'machine learning' still matches
    'machine learning engineer'.
    """
    na, nb = normalise(a, aliases), normalise(b, aliases)
    if na == nb:
        return True
    ta, tb = na.split(), nb.split()
    if len(ta) == 1 and len(tb) == 1:
        return False
    return phrase_contains(ta, tb) or phrase_contains(tb, ta)


# --------------------------------------------------------------------------
# extraction
# --------------------------------------------------------------------------

PROFICIENCY_CUES = {
    "expert": ("expert", "expertise", "architected", "led development", "mastery"),
    "advanced": ("advanced", "extensive", "designed", "optimised", "optimized", "scaled"),
    "intermediate": ("proficient", "experienced", "built", "developed", "implemented"),
}


def infer_proficiency(text_lower: str, skill: str) -> str:
    """Grade a skill from the words used near each mention."""
    best = "beginner"
    order = ["beginner", "intermediate", "advanced", "expert"]
    for match in re.finditer(re.escape(skill), text_lower):
        window = text_lower[max(0, match.start() - 120): match.end() + 120]
        for level, cues in PROFICIENCY_CUES.items():
            if any(cue in window for cue in cues) and order.index(level) > order.index(best):
                best = level
    return best


def extract_skills(text: str, taxonomy: dict) -> list:
    """Return the known skills the resume actually mentions."""
    text_lower = text.lower()
    results = []
    for category in ("technical", "soft", "languages"):
        for skill in taxonomy.get(category, []):
            if not mentions(text_lower, skill):
                continue
            results.append({
                "skill": skill,
                "category": category,
                "mentions": len(re.findall(re.escape(skill), text_lower)),
                "proficiency": infer_proficiency(text_lower, skill) if category == "technical" else "n/a",
            })
    results.sort(key=lambda r: (-r["mentions"], r["skill"]))
    return results


# --------------------------------------------------------------------------
# gap analysis
# --------------------------------------------------------------------------

def number_variants(term: str):
    """The term plus a naive singular/plural counterpart.

    Adverts say 'REST APIs' while resumes say 'REST API'. Applied only when
    matching a requirement against resume prose, never when extracting skills,
    so taxonomy precision is unaffected.
    """
    yield term
    if len(term) < 4 or not term[-1].isalpha():
        return
    if term.endswith("ies"):
        yield term[:-3] + "y"
    elif term.endswith("ses") or term.endswith("xes") or term.endswith("hes"):
        yield term[:-2]
    elif term.endswith("s"):
        yield term[:-1]
    else:
        yield term + "s"
        if term.endswith("y"):
            yield term[:-1] + "ies"


def requirement_met(requirement: str, candidate_skills: list, text_lower: str, aliases: dict) -> bool:
    """A requirement counts as met two ways.

    Either a skill recognised by the taxonomy matches it, or the requirement
    itself appears in the resume. The second path matters because a role may
    list something the taxonomy does not know ('REST APIs', 'Data
    Structures'); without it those could never be matched and every candidate
    would be told to learn them.
    """
    if any(skills_match(c, requirement, aliases) for c in candidate_skills):
        return True
    raw = " ".join(requirement.strip().lower().split())
    for base in {raw, normalise(requirement, aliases)}:
        if any(mentions(text_lower, variant) for variant in number_variants(base)):
            return True
    return False


def analyse_gap(candidate_skills: list, requirements: list, aliases: dict, resume_text: str = "") -> dict:
    text_lower = resume_text.lower()
    found, missing = [], []
    for requirement in requirements:
        if requirement_met(requirement, candidate_skills, text_lower, aliases):
            found.append(requirement)
        else:
            missing.append(requirement)
    total = len(requirements)
    return {
        "requirements_total": total,
        "matched": found,
        "missing": missing,
        "match_percentage": round(len(found) / total * 100, 1) if total else 0.0,
    }


def build_roadmap(missing: list, resources: dict, aliases: dict) -> list:
    """Order the missing skills by how often they are asked for, then attach resources."""
    demand = resources.get("_demand_rank", {})
    ordered = sorted(missing, key=lambda s: (-demand.get(normalise(s, aliases), 0), s.lower()))
    roadmap = []
    for index, skill in enumerate(ordered, start=1):
        key = normalise(skill, aliases)
        entry = resources.get("skills", {}).get(key, {})
        roadmap.append({
            "step": index,
            "skill": skill,
            "estimated_weeks": entry.get("weeks", 3),
            "why": entry.get("why", f"{skill} is listed in the target role's requirements."),
            "resources": entry.get("resources", []),
            "practice": entry.get("practice", f"Build and ship one small project that uses {skill} end to end."),
        })
    return roadmap


# --------------------------------------------------------------------------
# rendering
# --------------------------------------------------------------------------

def render_markdown(report: dict) -> str:
    gap = report["gap"]
    lines = [
        f"# Skill gap report: {report['target']}",
        "",
        f"**Match: {gap['match_percentage']}%** "
        f"({len(gap['matched'])} of {gap['requirements_total']} requirements)",
        "",
        "## Requirements you already meet",
    ]
    lines += [f"- {s}" for s in gap["matched"]] or ["- _none yet_"]
    lines += ["", "## Gaps to close"]
    lines += [f"- {s}" for s in gap["missing"]] or ["- _none, you meet every listed requirement_"]

    if report["roadmap"]:
        lines += ["", "## Learning roadmap", ""]
        for step in report["roadmap"]:
            lines.append(f"### {step['step']}. {step['skill']} ({step['estimated_weeks']} weeks)")
            lines.append(f"{step['why']}")
            lines.append("")
            for res in step["resources"]:
                lines.append(f"- [{res['title']}]({res['url']}) - {res['provider']}")
            lines.append(f"- **Practice:** {step['practice']}")
            lines.append("")

    lines += ["", "## Skills detected in your resume", ""]
    for s in report["detected_skills"][:30]:
        suffix = f" ({s['proficiency']})" if s["proficiency"] != "n/a" else ""
        lines.append(f"- {s['skill']}{suffix}")
    return "\n".join(lines)


# --------------------------------------------------------------------------
# cli
# --------------------------------------------------------------------------

def resolve_requirements(args, roles: dict) -> tuple:
    if args.requirements:
        return [r.strip() for r in args.requirements.split(",") if r.strip()], args.requirements_label or "custom target"
    if args.role:
        key = " ".join(args.role.strip().lower().split())
        if key not in roles["roles"]:
            available = ", ".join(sorted(roles["roles"]))
            raise SystemExit(f"unknown role {args.role!r}. Available: {available}")
        return roles["roles"][key]["requirements"], roles["roles"][key].get("label", args.role)
    raise SystemExit("provide --role or --requirements")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Deterministic resume skill-gap analyser")
    parser.add_argument("--resume", help="path to a .txt or .md resume; omit to read stdin")
    parser.add_argument("--role", help="target role key from reference/roles.json")
    parser.add_argument("--requirements", help="comma-separated requirements, overrides --role")
    parser.add_argument("--requirements-label", help="display name when using --requirements")
    parser.add_argument("--format", choices=("json", "markdown"), default="json")
    args = parser.parse_args(argv)

    if args.resume:
        path = Path(args.resume)
        if path.suffix.lower() in {".pdf", ".docx", ".doc"}:
            raise SystemExit(
                f"This script takes plain text, not {path.suffix}. Extract the document's "
                "text first, then pass the .txt file or pipe the text in on stdin."
            )
        if not path.exists():
            raise SystemExit(f"resume not found: {path}")
        text = path.read_text(encoding="utf-8", errors="replace")
    else:
        text = sys.stdin.read()

    if not text.strip():
        raise SystemExit("empty resume text")

    taxonomy = load_json("skills.json")
    roles = load_json("roles.json")
    resources = load_json("learning-resources.json")
    aliases = taxonomy.get("aliases", {})

    requirements, target_label = resolve_requirements(args, roles)
    detected = extract_skills(text, taxonomy)
    gap = analyse_gap([d["skill"] for d in detected], requirements, aliases, text)

    report = {
        "target": target_label,
        "gap": gap,
        "roadmap": build_roadmap(gap["missing"], resources, aliases),
        "detected_skills": detected,
    }

    if args.format == "markdown":
        print(render_markdown(report))
    else:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
