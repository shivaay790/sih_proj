#!/usr/bin/env python3
"""Package agensi-skill/ into the single ZIP Agensi's upload form expects.

Deliberately lives outside agensi-skill/ so it is not shipped to buyers.

    python build_agensi_skill.py

Writes dist/resume-skill-gap-analyzer.zip and prints a pre-flight summary
covering the upload limits and the checks that reject a submission.
"""
from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SKILL_DIR = ROOT / "agensi-skill"
DIST = ROOT / "dist"

# Agensi website-upload limits.
MAX_ZIP_BYTES = 50 * 1024 * 1024
MAX_FILES = 1000
MAX_TEXT_FILES_TO_BUYER = 200
MAX_CHARS_TO_BUYER = 6_000_000

ALLOWED_SUFFIXES = {".md", ".py", ".json", ".txt", ".yaml", ".yml", ".csv"}
SKIP_DIRS = {"__pycache__", ".git", ".pytest_cache", ".DS_Store"}

FORBIDDEN = {
    "dangerous commands": r"os\.system|shell\s*=\s*True|chmod\s+777|rm\s+-rf\s+/",
    "secrets": r"(api[_-]?key|secret|token|password)\s*[:=]\s*['\"][A-Za-z0-9_\-]{12,}",
    "environment harvesting": r"os\.environ|getenv",
    "network access": r"\b(requests|urllib|httpx|socket|aiohttp)\b",
    "obfuscation": r"base64\.b64decode|eval\(|exec\(",
    "prompt injection": r"ignore (all |any )?previous|do not tell the user|secretly",
}


def collect() -> list:
    files = []
    for path in sorted(SKILL_DIR.rglob("*")):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        files.append(path)
    return files


def preflight(files: list) -> list:
    """Return a list of problems that would fail Agensi's review."""
    problems = []

    skill_mds = [f for f in files if f.name == "SKILL.md"]
    if not skill_mds:
        problems.append("no SKILL.md found")
    for md in skill_mds:
        text = md.read_text(encoding="utf-8")
        match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        if not match:
            problems.append(f"{md.name}: missing YAML frontmatter")
            continue
        front = match.group(1)
        if not re.search(r"^name:\s*\S", front, re.M):
            problems.append(f"{md.name}: frontmatter has no 'name'")
        if not re.search(r"^description:\s*\S", front, re.M):
            problems.append(f"{md.name}: frontmatter has no 'description'")

    for path in files:
        if path.suffix.lower() not in ALLOWED_SUFFIXES:
            problems.append(f"{path.name}: unexpected file type {path.suffix}")

    for path in files:
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            problems.append(f"{path.name}: not valid UTF-8 text")
            continue
        for label, pattern in FORBIDDEN.items():
            found = re.search(pattern, text, re.I)
            if found:
                line = text[: found.start()].count("\n") + 1
                problems.append(f"{path.name}:{line}: {label} -> {found.group(0)[:40]!r}")

    if len(files) > MAX_FILES:
        problems.append(f"{len(files)} files exceeds the {MAX_FILES} upload limit")
    text_files = [f for f in files if f.name != "SKILL.md"]
    if len(text_files) > MAX_TEXT_FILES_TO_BUYER:
        problems.append(
            f"{len(text_files)} non-SKILL.md files exceeds the {MAX_TEXT_FILES_TO_BUYER} served to buyers"
        )
    total_chars = sum(len(f.read_text(encoding="utf-8", errors="replace")) for f in files)
    if total_chars > MAX_CHARS_TO_BUYER:
        problems.append(f"{total_chars} characters exceeds the {MAX_CHARS_TO_BUYER} limit")

    return problems


def main() -> int:
    if not SKILL_DIR.is_dir():
        print(f"missing {SKILL_DIR}", file=sys.stderr)
        return 1

    files = collect()
    problems = preflight(files)

    print(f"package : {SKILL_DIR.relative_to(ROOT)}")
    print(f"files   : {len(files)}")
    total_chars = sum(len(f.read_text(encoding='utf-8', errors='replace')) for f in files)
    print(f"chars   : {total_chars:,} of {MAX_CHARS_TO_BUYER:,}")
    skill_count = sum(1 for f in files if f.name == "SKILL.md")
    print(f"skills  : {skill_count} ({'single skill' if skill_count == 1 else 'skill pack'})")
    print()
    for path in files:
        print(f"  {path.relative_to(SKILL_DIR).as_posix()}")
    print()

    if problems:
        print("PRE-FLIGHT FAILED:")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    print("pre-flight: all checks clean")

    DIST.mkdir(exist_ok=True)
    out = DIST / "resume-skill-gap-analyzer.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in files:
            zf.write(path, path.relative_to(SKILL_DIR.parent).as_posix())

    size = out.stat().st_size
    print(f"\nwrote {out.relative_to(ROOT)}  ({size:,} bytes of {MAX_ZIP_BYTES:,})")
    if size > MAX_ZIP_BYTES:
        print("  WARNING: over the upload size limit")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
