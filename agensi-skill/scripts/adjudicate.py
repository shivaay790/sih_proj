#!/usr/bin/env python3
"""Adjudicate a resume reading against a set of requirements.

This script holds no knowledge about skills, roles, employers or curricula,
and it never will. You know those things for every field; a lookup table
would only know them for the handful somebody thought to type in.

What it does instead is judge what you send it the same way every time:
only a demonstrated skill can satisfy a requirement, implication runs one
way, nothing is counted twice, and a missing estimate is reported as missing
rather than invented.

    python adjudicate.py --schema                 # the input contract
    python adjudicate.py < reading.json           # JSON report on stdout
    python adjudicate.py --format markdown < reading.json

Invalid input is rejected with ERROR lines on stderr and a non-zero exit, so
you can correct the reading and run it again.
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import sys

HELD = "held"
STATUSES = ("held", "learning", "denied", "third_party", "unclear")
LEVELS = ("listed", "beginner", "intermediate", "advanced", "expert")

EXCLUSION_REASON = {
    "learning": "still being learned",
    "denied": "the resume says they do not have it",
    "third_party": "it belongs to someone else",
    "unclear": "could not tell whose skill it is",
}

SCHEMA = """\
Input is one JSON object on stdin.

{
  "target": "DevOps Engineer",            // optional, for the heading only

  "requirements": [                       // required, in priority order
    "Linux",                              // a bare string, or
    {"name": "CI/CD", "priority": 1}      // priority: lower runs first
  ],

  "skills": [                             // required
    {
      "name": "Jenkins",                  // required
      "status": "held",                   // required: held | learning |
                                          //   denied | third_party | unclear
      "proficiency": "intermediate",      // optional: listed | beginner |
                                          //   intermediate | advanced | expert
      "evidence": "Maintained the build pipelines",
      "aka": ["Jenkins CI"],              // other names for this same skill
      "demonstrates": ["CI/CD"]           // what holding it proves
    }
  ],

  "implications": {                       // optional, same as "demonstrates"
    "jenkins": ["ci/cd"]                  //   but gathered in one place
  },

  "roadmap": {                            // optional, per missing skill
    "AWS": {
      "weeks": 4,                         // omit if you do not know
      "why": "Most requested cloud provider in this field.",
      "resources": [{"title": "...", "provider": "...", "url": "..."}],
      "practice": "Deploy a small service and tear it down.",
      "priority": 1
    }
  },

  "reviewed": ["Azure DevOps"],           // optional: requirements you have
                                          //   checked and confirmed are real
                                          //   gaps, so they stop being queried

  "considered_and_rejected": [            // optional
    {"text": "the R&D team", "why": "not the R language"}
  ]
}

The report comes back with a "needs_review" block listing gaps that sit close
to something already held, each with a question. Answer them, correct the
reading, and run this again. Nothing in that block changes the score on its
own, because a silent guess is worse than the gap it would paper over.

Only "held" can satisfy a requirement. Implication is one-directional:
listing "jenkins": ["ci/cd"] means Jenkins proves CI/CD, never the reverse.
Anything you leave out is reported as absent, never guessed at.
"""


class InputError(Exception):
    """Raised with one or more human-readable problems in the input."""

    def __init__(self, problems):
        self.problems = problems if isinstance(problems, list) else [problems]
        super().__init__("; ".join(self.problems))


# ---------------------------------------------------------------------------
# name handling - mechanical only, no vocabulary
# ---------------------------------------------------------------------------

_PUNCT = re.compile(r"[^\w+#.\s-]+")
_SPACE = re.compile(r"\s+")
_TRAILING_PARENTHETICAL = re.compile(r"\s*\([^)]*\)\s*$")

_GRADE = (r"strong|solid|proven|demonstrable|excellent|good|basic|advanced|"
          r"expert|deep|working|practical|hands[- ]?on|extensive|sound")

_CONNECTOR = re.compile(
    rf"^(?:(?:{_GRADE})\s+)?"
    r"(?:knowledge\s+of|experience\s+(?:with|in|of)|understanding\s+of|"
    r"familiarity\s+with|proficiency\s+(?:in|with)|exposure\s+to|"
    r"ability\s+to\s+use|competency\s+in|skilled\s+(?:in|with))\s+"
    r"|^\d+\+?\s*(?:years?|yrs?)\s*(?:of\s+)?(?:experience\s+(?:with|in)\s+)?")

def normalise(name: str) -> str:
    """Casefold and strip punctuation so two spellings of one name agree."""
    text = _PUNCT.sub(" ", str(name).strip().lower())
    return _SPACE.sub(" ", text).strip()


def loosen(name: str):
    """Progressively plainer readings of a requirement, most literal first.

    Job adverts wrap skills in scaffolding: "3+ years of SQL", "Strong
    knowledge of Docker", "Machine Learning (ML)". Each form is tried in
    turn, most literal first, so a looser reading can never beat a real one.

    A bare grading word is deliberately NOT stripped. "Expert Systems" is a
    field of its own, and taking "Expert" off it would match a candidate who
    merely listed "Systems". Removing an adjective needs to know what the
    phrase means, which is your job, not this script's: send the skill the
    advert is asking for and the scaffolding will not matter.
    """
    seen = []

    def add(value):
        value = _SPACE.sub(" ", value).strip()
        if value and value not in seen:
            seen.append(value)

    raw = str(name).strip()
    add(normalise(raw))
    add(normalise(_TRAILING_PARENTHETICAL.sub("", raw)))
    for form in list(seen):
        add(_CONNECTOR.sub("", form))
    return seen


def canonical(name: str) -> str:
    """The plainest reading of a name, used to collapse duplicates."""
    return min(loosen(name), key=lambda form: (len(form), form))


def phrase_contains(outer: list, inner: list) -> bool:
    """True when inner appears as a run of whole words inside outer."""
    if not inner or len(inner) > len(outer):
        return False
    span = len(inner)
    return any(outer[i:i + span] == inner for i in range(len(outer) - span + 1))


def covers(skill_name: str, requirement_form: str) -> bool:
    """Does holding `skill_name` satisfy this reading of a requirement?

    One-directional on purpose. "machine learning engineer" covers a
    "machine learning" requirement; "react" does not cover "react native",
    and two different single words never cover each other.
    """
    held_name = normalise(skill_name)
    if held_name == requirement_form:
        return True
    held_tokens = held_name.split()
    want_tokens = requirement_form.split()
    if len(held_tokens) == 1 and len(want_tokens) == 1:
        return False
    return phrase_contains(held_tokens, want_tokens)


SIMILAR_ENOUGH = 0.82
MAX_CANDIDATES = 3

REVIEW_PROMPTS = {
    "alias": "{skill} looks like another name for {requirement}. If it is, add "
             "{requirement!r} to that skill's \"aka\".",
    "narrower": "{requirement} is more specific than {skill}, so holding {skill} was "
                "not counted towards it. If it does demonstrate it, say so in that "
                "skill's \"demonstrates\".",
    "overlap": "{skill} and {requirement} share wording, but neither contains the "
               "other. If one demonstrates the other, declare it.",
}


def review(missing: list, reach: list, anything_declared: bool, settled=()) -> dict:
    """Gaps that a second look might close. Advisory only: the score never moves.

    This script cannot tell that Jenkins demonstrates CI/CD, or that Postgres
    and PostgreSQL are one skill. You can. What it can do is notice that a gap
    sits suspiciously close to something already held, and hand that back as a
    question instead of quietly reporting a gap it is not confident about.

    Nothing here is applied automatically. A guess that silently moved the
    score would be worse than the gap it papered over.

    A requirement you have already looked at and confirmed is a real gap goes
    in "reviewed", and stops being raised. Without that the same question
    would come back on every pass and the loop would never end.
    """
    unresolved = []
    for requirement in missing:
        if canonical(requirement["name"]) in settled:
            continue
        want = canonical(requirement["name"])
        want_tokens = set(want.split())
        candidates = []
        for skill, names, _proved in reach:
            score = max(difflib.SequenceMatcher(None, name, want).ratio()
                        for name in names)
            tokens = set(normalise(skill["name"]).split())
            shared = tokens & want_tokens
            if score >= SIMILAR_ENOUGH:
                kind = "alias"
            elif shared and tokens < want_tokens:
                kind = "narrower"
            elif shared:
                kind = "overlap"
            else:
                continue
            candidates.append({
                "skill": skill["name"],
                "kind": kind,
                "similarity": round(score, 2),
                "question": REVIEW_PROMPTS[kind].format(
                    skill=skill["name"], requirement=requirement["name"]),
            })
        if candidates:
            candidates.sort(key=lambda c: (-c["similarity"], normalise(c["skill"])))
            unresolved.append({"requirement": requirement["name"],
                               "candidates": candidates[:MAX_CANDIDATES]})

    notes = []
    if missing and reach and not anything_declared:
        notes.append(
            "No skill said what it demonstrates, so every requirement had to be "
            "met by name alone. If any held skill proves a missing requirement - "
            "a tool proving the practice, a specific product proving the general "
            "skill - declare it in \"demonstrates\" and run this again.")
    if unresolved:
        notes.append(
            "The gaps listed in \"unresolved\" sit close to something already "
            "held. Answer each question, correct the reading, and run this again "
            "before showing anyone the score.")
    return {"unresolved": unresolved, "notes": notes}


def implied_by(skill_key: str, graph: dict, _seen=None) -> set:
    """Everything `skill_key` transitively demonstrates. Cycle-safe."""
    seen = set() if _seen is None else _seen
    for parent in graph.get(skill_key, ()):
        key = normalise(parent)
        if key and key not in seen:
            seen.add(key)
            implied_by(key, graph, seen)
    return seen


# ---------------------------------------------------------------------------
# input
# ---------------------------------------------------------------------------

def parse_skill(raw, index: int) -> dict:
    where = f"skills[{index}]"
    if isinstance(raw, str):
        name = raw.strip()
        if not name:
            raise InputError(f"{where} is an empty string")
        return {"name": name, "status": HELD, "proficiency": None,
                "evidence": None, "aka": [], "demonstrates": []}
    if not isinstance(raw, dict):
        raise InputError(f"{where} must be an object or a string, got {type(raw).__name__}")

    name = str(raw.get("name", "")).strip()
    if not name:
        raise InputError(f"{where} has no name")

    if "status" not in raw:
        raise InputError(
            f"{where} ({name}) has no status. Every skill object needs one of "
            f"{', '.join(STATUSES)} - treating it as held by default would let "
            f"an intention count as a demonstrated skill")
    status = str(raw["status"]).strip().lower()
    if status not in STATUSES:
        raise InputError(f"{where} ({name}) has status {raw['status']!r}; "
                         f"expected one of {', '.join(STATUSES)}")

    proficiency = raw.get("proficiency")
    if proficiency is not None:
        proficiency = str(proficiency).strip().lower()
        if proficiency not in LEVELS:
            raise InputError(f"{where} ({name}) has proficiency {raw['proficiency']!r}; "
                             f"expected one of {', '.join(LEVELS)}")

    def string_list(key):
        value = raw.get(key) or []
        if isinstance(value, str):
            value = [value]
        if not isinstance(value, list):
            raise InputError(f"{where} ({name}) has a {key} that is not a list")
        return [str(v).strip() for v in value if str(v).strip()]

    return {
        "name": name,
        "status": status,
        "proficiency": proficiency,
        "evidence": (str(raw["evidence"]).strip() if raw.get("evidence") else None),
        "aka": string_list("aka"),
        "demonstrates": string_list("demonstrates"),
    }


def parse_requirement(raw, index: int) -> dict:
    where = f"requirements[{index}]"
    if isinstance(raw, str):
        name, priority = raw.strip(), None
    elif isinstance(raw, dict):
        name = str(raw.get("name", "")).strip()
        priority = raw.get("priority")
        if priority is not None:
            try:
                priority = int(priority)
            except (TypeError, ValueError):
                raise InputError(f"{where} ({name}) has a non-numeric priority")
    else:
        raise InputError(f"{where} must be an object or a string")
    if not name:
        raise InputError(f"{where} has no name")
    return {"name": name, "priority": priority, "order": index}


def build_graph(payload: dict, skills: list) -> dict:
    """One implication map from both places the caller may declare it."""
    graph = {}

    def attach(source, targets):
        key = normalise(source)
        if not key:
            return
        bucket = graph.setdefault(key, [])
        for target in targets:
            value = str(target).strip()
            if value and value not in bucket:
                bucket.append(value)

    for skill in skills:
        if skill["demonstrates"]:
            attach(skill["name"], skill["demonstrates"])
            for alias in skill["aka"]:
                attach(alias, skill["demonstrates"])

    extra = payload.get("implications") or {}
    if not isinstance(extra, dict):
        raise InputError("implications must be an object mapping a skill to what it demonstrates")
    for source, targets in extra.items():
        if isinstance(targets, str):
            targets = [targets]
        if not isinstance(targets, list):
            raise InputError(f"implications[{source!r}] must be a list of skill names")
        attach(source, targets)
    return graph


def load_payload(stream) -> dict:
    # Decode as UTF-8 regardless of the console code page, for the same
    # reason emit() encodes as UTF-8: the reading may be in any language.
    buffer = getattr(stream, "buffer", None)
    if buffer is not None:
        text = buffer.read().decode("utf-8", "replace")
    else:
        text = stream.read()
    if not text.strip():
        raise InputError("no input on stdin. Pass the reading as JSON; "
                         "run with --schema to see the shape")
    try:
        payload = json.loads(text)
    except json.JSONDecodeError as exc:
        raise InputError(f"input is not valid JSON: {exc}")
    if not isinstance(payload, dict):
        raise InputError("input must be a JSON object")
    return payload


# ---------------------------------------------------------------------------
# adjudication
# ---------------------------------------------------------------------------

def adjudicate(payload: dict) -> dict:
    raw_skills = payload.get("skills")
    if raw_skills is None:
        raise InputError("no skills. Send what the resume demonstrates, each with a status")
    if not isinstance(raw_skills, list):
        raise InputError("skills must be a list")

    problems, skills = [], []
    for index, raw in enumerate(raw_skills):
        try:
            skills.append(parse_skill(raw, index))
        except InputError as exc:
            problems.extend(exc.problems)

    raw_requirements = payload.get("requirements")
    if not raw_requirements:
        raise InputError("no requirements. Send the skills the target asks for, "
                         "taken from the advert where there is one")
    if not isinstance(raw_requirements, list):
        raise InputError("requirements must be a list")

    requirements = []
    for index, raw in enumerate(raw_requirements):
        try:
            requirements.append(parse_requirement(raw, index))
        except InputError as exc:
            problems.extend(exc.problems)
    if problems:
        raise InputError(problems)

    graph = build_graph(payload, skills)

    # Collapse requirements that are the same thing said twice.
    unique, by_form = [], {}
    for requirement in requirements:
        key = canonical(requirement["name"])
        if key in by_form:
            first = by_form[key]
            if requirement["priority"] is not None and first["priority"] is None:
                first["priority"] = requirement["priority"]
            continue
        by_form[key] = requirement
        unique.append(requirement)

    held = [s for s in skills if s["status"] == HELD]
    excluded = [s for s in skills if s["status"] != HELD]

    # Everything each held skill can stand for: its own names plus what it
    # demonstrates, transitively.
    reach = []
    for skill in held:
        names = {normalise(skill["name"])}
        names.update(normalise(a) for a in skill["aka"])
        proved = set()
        for name in list(names):
            proved |= implied_by(name, graph)
        reach.append((skill, names, proved))

    matched, missing, matched_via = [], [], {}
    for requirement in unique:
        forms = loosen(requirement["name"])
        hit = direct = None
        # Most literal reading first, so a stripped form never beats a real one.
        for form in forms:
            for skill, names, proved in reach:
                if any(covers(name, form) for name in names):
                    hit, direct = skill, True
                    break
            if hit:
                break
            for skill, names, proved in reach:
                if form in proved or any(covers(p, form) for p in proved):
                    hit, direct = skill, False
                    break
            if hit:
                break
        if hit:
            matched.append(requirement["name"])
            if not direct:
                matched_via[requirement["name"]] = hit["name"]
        else:
            missing.append(requirement)

    total = len(unique)
    percentage = round(len(matched) / total * 100, 1) if total else 0.0

    return {
        "target": str(payload.get("target") or "").strip() or None,
        "gap": {
            "requirements_total": total,
            "matched": matched,
            "matched_via": matched_via,
            "missing": [r["name"] for r in missing],
            "match_percentage": percentage,
        },
        "needs_review": review(missing, reach, bool(graph), parse_reviewed(payload)),
        "roadmap": build_roadmap(missing, excluded, payload.get("roadmap") or {}),
        "skills_counted": [
            {"name": s["name"], "proficiency": s["proficiency"], "evidence": s["evidence"]}
            for s in held
        ],
        "skills_excluded": [
            {"name": s["name"], "status": s["status"],
             "reason": EXCLUSION_REASON.get(s["status"], s["status"]),
             "evidence": s["evidence"]}
            for s in excluded
        ],
        "considered_and_rejected": parse_rejections(payload),
    }


def parse_reviewed(payload: dict) -> set:
    """Requirements the caller has already confirmed are real gaps."""
    raw = payload.get("reviewed") or []
    if isinstance(raw, str):
        raw = [raw]
    if not isinstance(raw, list):
        raise InputError("reviewed must be a list of requirement names")
    return {canonical(name) for name in raw if str(name).strip()}


def parse_rejections(payload: dict) -> list:
    raw = payload.get("considered_and_rejected") or []
    if not isinstance(raw, list):
        raise InputError("considered_and_rejected must be a list")
    out = []
    for item in raw:
        if isinstance(item, str):
            out.append({"text": item.strip(), "why": None})
        elif isinstance(item, dict) and str(item.get("text", "")).strip():
            out.append({"text": str(item["text"]).strip(),
                        "why": (str(item["why"]).strip() if item.get("why") else None)})
    return out


def build_roadmap(missing: list, excluded: list, supplied: dict) -> list:
    """Order the gaps and attach whatever the caller supplied for each.

    Ordering uses the caller's priority where given, then the order the
    requirements arrived in, since an advert lists what matters first. No
    estimate is ever invented: a gap the caller said nothing about comes
    back saying so.
    """
    if not isinstance(supplied, dict):
        raise InputError("roadmap must be an object keyed by skill name")

    started = {normalise(s["name"]) for s in excluded if s["status"] == "learning"}
    lookup = {normalise(k): v for k, v in supplied.items()}

    entries = []
    for requirement in missing:
        key = normalise(requirement["name"])
        detail = lookup.get(key) or {}
        if not isinstance(detail, dict):
            raise InputError(f"roadmap[{requirement['name']!r}] must be an object")

        weeks = detail.get("weeks")
        if weeks is not None:
            try:
                weeks = int(weeks)
            except (TypeError, ValueError):
                raise InputError(f"roadmap[{requirement['name']!r}].weeks must be a number")

        priority = detail.get("priority", requirement["priority"])
        entries.append({
            "skill": requirement["name"],
            "already_started": key in started,
            "estimated_weeks": weeks,
            "why": (str(detail["why"]).strip() if detail.get("why") else None),
            "resources": detail.get("resources") or [],
            "practice": (str(detail["practice"]).strip() if detail.get("practice") else None),
            "_priority": priority if isinstance(priority, int) else None,
            "_order": requirement["order"],
        })

    entries.sort(key=lambda e: (
        e["_priority"] is None,
        e["_priority"] if e["_priority"] is not None else 0,
        e["_order"],
        normalise(e["skill"]),
    ))
    for step, entry in enumerate(entries, 1):
        entry["step"] = step
        entry.pop("_priority")
        entry.pop("_order")
    return entries


# ---------------------------------------------------------------------------
# output
# ---------------------------------------------------------------------------

def render_markdown(report: dict) -> str:
    gap = report["gap"]
    target = report.get("target")
    lines = [f"# Skill gap report{': ' + target if target else ''}", ""]
    lines.append(f"**Match: {gap['match_percentage']}%** "
                 f"({len(gap['matched'])} of {gap['requirements_total']} requirements)")
    lines.append("")

    if gap["matched"]:
        lines.append("## Requirements you already meet")
        for name in gap["matched"]:
            via = gap["matched_via"].get(name)
            lines.append(f"- {name}" + (f" _(via {via})_" if via else ""))
        lines.append("")

    if gap["missing"]:
        lines.append("## Gaps to close")
        lines.extend(f"- {name}" for name in gap["missing"])
        lines.append("")

    flagged = report.get("needs_review") or {}
    if flagged.get("unresolved") or flagged.get("notes"):
        lines.append("## Worth a second look")
        lines.append("")
        for item in flagged.get("unresolved", []):
            lines.append(f"- **{item['requirement']}** was counted as a gap.")
            for candidate in item["candidates"]:
                lines.append(f"  - {candidate['question']}")
        if flagged.get("unresolved") and flagged.get("notes"):
            lines.append("")
        for note in flagged.get("notes", []):
            lines.append(f"- {note}")
        lines.append("")

    if report["roadmap"]:
        lines.append("## Learning roadmap")
        lines.append("")
        for step in report["roadmap"]:
            weeks = f" ({step['estimated_weeks']} weeks)" if step["estimated_weeks"] else ""
            started = " - already started" if step["already_started"] else ""
            lines.append(f"### {step['step']}. {step['skill']}{weeks}{started}")
            if step["why"]:
                lines.append(step["why"])
            lines.append("")
            for resource in step["resources"]:
                if isinstance(resource, dict):
                    title = resource.get("title") or resource.get("url") or "Resource"
                    url, provider = resource.get("url"), resource.get("provider")
                    text = f"[{title}]({url})" if url else title
                    lines.append(f"- {text}" + (f" - {provider}" if provider else ""))
                else:
                    lines.append(f"- {resource}")
            if step["practice"]:
                lines.append(f"- **Practice:** {step['practice']}")
            if not step["estimated_weeks"] and not step["resources"] and not step["why"]:
                lines.append("- No study plan was supplied for this gap.")
            lines.append("")

    if report["skills_counted"]:
        lines.append("## Skills counted")
        for skill in report["skills_counted"]:
            level = f" ({skill['proficiency']})" if skill["proficiency"] else ""
            lines.append(f"- {skill['name']}{level}")
        lines.append("")

    if report["skills_excluded"]:
        lines.append("## Not counted, and why")
        lines.append("")
        for skill in report["skills_excluded"]:
            lines.append(f"- {skill['name']} - {skill['reason']}")
        lines.append("")

    if report["considered_and_rejected"]:
        lines.append("## Looked at and ruled out")
        lines.append("")
        for item in report["considered_and_rejected"]:
            lines.append(f"- {item['text']}" + (f" - {item['why']}" if item["why"] else ""))
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def emit(text: str, stream=None) -> None:
    """Write UTF-8 whatever the console claims its encoding is.

    A resume may be in any language, and on Windows a redirected stdout
    often defaults to cp1252, which cannot encode most of them. Capturing
    the output is exactly how this script is normally run, so writing bytes
    is the difference between working everywhere and failing for whoever
    happens to have the wrong code page.
    """
    stream = stream or sys.stdout
    buffer = getattr(stream, "buffer", None)
    if buffer is not None:
        buffer.write(text.encode("utf-8"))
        buffer.flush()
        return
    try:
        stream.write(text)
    except UnicodeEncodeError:
        stream.write(text.encode("utf-8", "replace").decode("utf-8", "replace"))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Adjudicate a resume reading against a set of requirements.")
    parser.add_argument("--format", choices=("json", "markdown"), default="json")
    parser.add_argument("--schema", action="store_true",
                        help="print the input contract and exit")
    args = parser.parse_args(argv)

    if args.schema:
        emit(SCHEMA)
        return 0

    try:
        report = adjudicate(load_payload(sys.stdin))
    except InputError as exc:
        for problem in exc.problems:
            emit(f"ERROR: {problem}\n", sys.stderr)
        emit("Correct the reading and run it again; --schema prints the shape.\n", sys.stderr)
        return 1

    if args.format == "markdown":
        emit(render_markdown(report))
    else:
        emit(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
