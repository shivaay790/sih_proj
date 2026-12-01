#!/usr/bin/env python3
"""Render the listing cover from a real adjudicator run.

Nothing here describes the report. The script is run for real, its JSON is
rendered into an HTML page, and headless Chrome photographs that page. If the
adjudicator's output changes, the cover changes with it, so the image cannot
drift away from what the product actually prints.

    python make_screenshot.py
    python make_screenshot.py --payload path/to/input.json --open

Writes dist/report.html and dist/screenshot-cover.png.
"""
from __future__ import annotations

import argparse
import html
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
SCRIPT = ROOT / "agensi-skill" / "scripts" / "adjudicate.py"
DEFAULT_PAYLOAD = ROOT / "agensi-skill-source" / "demo" / "cover.json"

WIDTH, SCALE = 940, 2

CHROME_CANDIDATES = [
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    Path("/usr/bin/google-chrome"),
    Path("/usr/bin/chromium"),
    Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
]


def find_chrome() -> Path:
    for name in ("chrome", "google-chrome", "chromium", "msedge"):
        found = shutil.which(name)
        if found:
            return Path(found)
    for path in CHROME_CANDIDATES:
        if path.exists():
            return path
    raise SystemExit(
        "No Chrome, Chromium or Edge found. The cover is a photograph of a real\n"
        "rendered page, so one of them has to be installed to produce it."
    )


def run_adjudicator(payload: Path) -> dict:
    """Run the shipped script exactly as a buyer's agent would."""
    result = subprocess.run(
        [sys.executable, "-I", str(SCRIPT)],
        input=payload.read_text(encoding="utf-8"),
        capture_output=True, text=True, encoding="utf-8",
    )
    if result.returncode != 0:
        raise SystemExit(f"adjudicate.py exited {result.returncode}:\n{result.stderr}")
    return json.loads(result.stdout)


# --------------------------------------------------------------------------
# rendering: every section is driven by what the report actually contains
# --------------------------------------------------------------------------

EXCLUSION = {
    "learning": "still being learned",
    "denied": "the resume says they do not have it",
    "third_party": "it belongs to someone else",
    "unclear": "could not tell whose skill it is",
}


def esc(value) -> str:
    return html.escape(str(value), quote=False)


def section(title: str, body: str, kind: str = "") -> str:
    # An empty <ul> is still a non-empty string, so check for real rows.
    if not body or "<li" not in body:
        return ""
    cls = f"section {kind}".strip()
    return f'<section class="{cls}"><h2>{esc(title)}</h2>{body}</section>'


def render(report: dict, target: str) -> str:
    gap = report.get("gap", {})
    matched = gap.get("matched", []) or []
    missing = gap.get("missing", []) or []
    via = {k.lower(): v for k, v in (gap.get("matched_via") or {}).items()}
    pct = gap.get("match_percentage")
    total = gap.get("requirements_total", len(matched) + len(missing))

    met = "".join(
        f'<li><span class="tick">&#10003;</span><span class="name">{esc(name)}</span>'
        + (f'<span class="via">via {esc(via[name.lower()])}</span>'
           if name.lower() in via else "")
        + "</li>"
        for name in matched
    )
    gaps = "".join(
        f'<li><span class="dash">&#8211;</span><span class="name">{esc(name)}</span></li>'
        for name in missing
    )

    steps = ""
    for i, step in enumerate(report.get("roadmap", []) or [], 1):
        name = esc(step.get("skill", ""))
        weeks = step.get("estimated_weeks")
        est = f'<span class="weeks">{esc(weeks)} weeks</span>' if weeks else \
              '<span class="weeks none">no estimate</span>'
        started = '<span class="started">already started</span>' if step.get("already_started") else ""
        why = f'<p class="why">{esc(step["why"])}</p>' if step.get("why") else ""
        steps += (f'<li><span class="num">{i}</span><span class="name">{name}</span>'
                  f'{est}{started}{why}</li>')

    excluded = "".join(
        f'<li><span class="name">{esc(item.get("name", ""))}</span>'
        f'<span class="why">{esc(EXCLUSION.get(item.get("status"), item.get("status", "")))}</span></li>'
        for item in (report.get("skills_excluded") or [])
    )
    rejected = "".join(
        f'<li><span class="name">{esc(item.get("text", ""))}</span>'
        f'<span class="why">{esc(item.get("why", ""))}</span></li>'
        for item in (report.get("considered_and_rejected") or [])
    )

    headline = f"{pct}%" if pct is not None else "&mdash;"
    fill = f"{pct}%" if pct is not None else "0%"
    sub = f"{len(matched)} of {total} requirements"

    flagged = report.get("needs_review") or {}
    asks = ""
    for item in flagged.get("unresolved", []):
        questions = "".join(f'<p class="q">{esc(c["question"])}</p>'
                            for c in item["candidates"])
        asks += (f'<li><span class="name">{esc(item["requirement"])}</span>'
                 f'<span class="tag">counted as a gap</span>{questions}</li>')
    for note in flagged.get("notes", []):
        asks += f'<li class="note"><p class="q">{esc(note)}</p></li>'

    body = (
        section("Requirements you already meet", f'<ul class="met">{met}</ul>', "met")
        + section("Gaps to close", f'<ul class="gaps">{gaps}</ul>', "gaps")
        + section("Worth a second look", f'<ul class="asks">{asks}</ul>', "asks")
        + section("Learning roadmap", f'<ol class="road">{steps}</ol>', "road")
        + section("Not counted, and why", f'<ul class="muted">{excluded}</ul>', "quiet")
        + section("Looked at and ruled out", f'<ul class="muted">{rejected}</ul>', "quiet")
    )

    return TEMPLATE.format(target=esc(target), headline=headline, fill=fill,
                           sub=esc(sub), body=body)


TEMPLATE = """<!doctype html>
<html><head><meta charset="utf-8"><title>report</title><style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; background: #0b1120; font-family: "Segoe UI", system-ui, sans-serif;
          -webkit-font-smoothing: antialiased; }}
  .page {{ width: %(w)dpx; padding: 30px 34px 34px; }}
  .head {{ display: flex; align-items: baseline; gap: 14px; }}
  .head h1 {{ margin: 0; font-size: 23px; font-weight: 600; color: #e8f0fb; letter-spacing: -.2px; }}
  .head .for {{ font-size: 13px; color: #7f93ad; }}
  .score {{ display: flex; align-items: baseline; gap: 12px; margin: 16px 0 24px; }}
  .score .pct {{ font-size: 42px; font-weight: 700; color: #38bdf8; line-height: 1;
                 font-variant-numeric: tabular-nums; }}
  .score .sub {{ font-size: 14px; color: #8aa0ba; }}
  .bar {{ flex: 1; height: 7px; border-radius: 4px; background: #1b2942; overflow: hidden;
          margin-left: 6px; }}
  .bar i {{ display: block; height: 100%%; background: linear-gradient(90deg,#0ea5e9,#38bdf8); }}
  .section {{ margin-bottom: 19px; }}
  .section h2 {{ font-size: 11px; font-weight: 700; letter-spacing: .09em; text-transform: uppercase;
                 margin: 0 0 9px; color: #6f86a3; }}
  .met h2 {{ color: #4ade80; }} .gaps h2 {{ color: #fbbf24; }} .road h2 {{ color: #38bdf8; }}
  ul, ol {{ list-style: none; margin: 0; padding: 0; }}
  li {{ display: flex; align-items: baseline; gap: 9px; padding: 3px 0; font-size: 14.5px;
        color: #d7e4f4; }}
  .tick {{ color: #4ade80; font-size: 13px; }} .dash {{ color: #fbbf24; }}
  .name {{ font-weight: 500; }}
  .via {{ font-size: 12px; color: #38bdf8; background: #10243a; border: 1px solid #1d4a6b;
          border-radius: 20px; padding: 1px 9px; }}
  .road li {{ flex-wrap: wrap; padding: 5px 0; }}
  .road .num {{ width: 19px; height: 19px; border-radius: 50%%; background: #1b2942; color: #8aa0ba;
                font-size: 11px; display: flex; align-items: center; justify-content: center;
                flex: none; }}
  .weeks {{ font-size: 12px; color: #8aa0ba; font-variant-numeric: tabular-nums; }}
  .weeks.none {{ color: #64748b; font-style: italic; }}
  .started {{ font-size: 11px; color: #4ade80; border: 1px solid #1d5236; background: #0f2a1c;
              border-radius: 20px; padding: 1px 9px; }}
  .road .why {{ flex-basis: 100%%; margin: 1px 0 0 28px; font-size: 12.5px; color: #7f93ad; }}
  .asks h2 {{ color: #c084fc; }}
  .asks li {{ flex-wrap: wrap; padding: 6px 0; }}
  .asks .tag {{ font-size: 11px; color: #fbbf24; border: 1px solid #4a3a16;
                background: #2a2210; border-radius: 20px; padding: 1px 9px; }}
  .asks .q {{ flex-basis: 100%%; margin: 4px 0 0; font-size: 13px; color: #b9a6d8;
              border-left: 2px solid #6d28a8; padding-left: 11px; }}
  .asks .note .q {{ border-left-color: #3b4a63; color: #93a6c0; }}
  .quiet li {{ font-size: 13px; color: #90a4bd; }}
  .quiet .name {{ color: #c0d0e4; }}
  .quiet .why {{ color: #70849d; }}
  .quiet .why::before {{ content: "\\2014\\00a0"; }}
</style></head>
<body><div class="page">
  <div class="head"><h1>Skill gap report</h1><span class="for">{target}</span></div>
  <div class="score"><span class="pct">{headline}</span><span class="sub">{sub}</span>
    <span class="bar"><i style="width:{fill}"></i></span></div>
  {body}
</div></body></html>
""" % {"w": WIDTH}


def shoot(page: Path, out: Path) -> None:
    chrome = find_chrome()
    subprocess.run(
        [str(chrome), "--headless", "--disable-gpu", "--hide-scrollbars",
         f"--force-device-scale-factor={SCALE}",
         f"--window-size={WIDTH},{WIDTH}",
         f"--screenshot={out}", page.resolve().as_uri()],
        capture_output=True, text=True, timeout=120,
    )
    if not out.exists():
        raise SystemExit("Chrome produced no image.")
    trim(out)


def trim(path: Path, pad: int = 30 * SCALE) -> None:
    """Cut the empty page below the report.

    Chrome photographs the whole window, and the window has to be tall
    enough for the longest report. Measuring where the content actually
    stops beats guessing a height that is wrong for every other input.
    """
    try:
        from PIL import Image
    except ImportError:
        return
    with Image.open(path) as image:
        picture = image.convert("RGB")
        width, height = picture.size
        pixels = picture.load()
        background = pixels[2, 2]
        last = height - 1
        while last > 0 and all(pixels[x, last] == background
                               for x in range(0, width, 5)):
            last -= 1
        bottom = min(height, last + pad)
        if bottom < height:
            picture.crop((0, 0, width, bottom)).save(path, "PNG")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--payload", type=Path, default=DEFAULT_PAYLOAD)
    ap.add_argument("--out", type=Path, default=DIST / "screenshot-cover.png")
    args = ap.parse_args(argv)

    DIST.mkdir(exist_ok=True)
    # Chrome resolves --screenshot against its own working directory, so a
    # relative path here would silently land somewhere else.
    args.out = args.out.resolve()
    payload = json.loads(args.payload.read_text(encoding="utf-8"))
    report = run_adjudicator(args.payload)

    page = DIST / f"report-{args.out.stem}.html"
    page.write_text(render(report, payload.get("target", "")), encoding="utf-8")
    shoot(page, args.out)

    size = args.out.stat().st_size
    print(f"  ran      {SCRIPT.name} on {args.payload.name}")
    print(f"  rendered {page.relative_to(ROOT)}")
    print(f"  shot     {args.out.relative_to(ROOT)}  ({size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
