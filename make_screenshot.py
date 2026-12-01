#!/usr/bin/env python3
"""Generate the listing cover screenshot.

Shows a real adjudicated report, with the three behaviours that distinguish
the skill called out: a requirement met indirectly, skills the candidate is
still learning being kept out of the matches, and the false positives the
agent ruled out being reported rather than silently dropped.

    python make_screenshot.py

Writes dist/screenshot-cover.png at 1600x940.
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
FONTS = Path(r"C:\Windows\Fonts")

W, H = 1600, 940
BG = (11, 17, 32)
CARD = (17, 27, 48)
CARD_EDGE = (36, 52, 82)
ACCENT = (56, 189, 248)
GREEN = (74, 222, 128)
AMBER = (251, 191, 36)
MUTED_ROW = (148, 163, 184)
TEXT = (219, 231, 247)
DIM = (130, 150, 180)


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / name), size)


def build() -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    mono, small = font("CascadiaCode.ttf", 20), font("CascadiaCode.ttf", 18)
    ui, ui_sb = font("segoeui.ttf", 17), font("seguisb.ttf", 19)

    d.text((56, 30), "Resume Skill Gap Analyzer", font=font("seguisb.ttf", 34), fill=TEXT)
    d.text((56, 70), "You read the resume. The script judges it the same way every time.",
           font=font("segoeui.ttf", 19), fill=DIM)

    card = (56, 112, W - 56, H - 46)
    d.rounded_rectangle(card, radius=18, fill=CARD, outline=CARD_EDGE, width=2)
    d.rounded_rectangle((card[0], card[1], card[2], card[1] + 50), radius=18, fill=(23, 35, 60))
    d.rectangle((card[0], card[1] + 32, card[2], card[1] + 50), fill=(23, 35, 60))
    for i, colour in enumerate([(239, 108, 108), (240, 196, 92), (106, 211, 128)]):
        d.ellipse((card[0] + 24 + i * 26, card[1] + 18,
                   card[0] + 36 + i * 26, card[1] + 30), fill=colour)
    d.text((card[0] + 124, card[1] + 14), "resume-skill-gap-analyzer", font=ui, fill=DIM)

    x, y = card[0] + 44, card[1] + 86

    def row(text="", colour=TEXT, f=None, dy=28, indent=0):
        nonlocal y
        if text:
            d.text((x + indent, y), text, font=f or mono, fill=colour)
        y += dy

    row("Skill gap report: DevOps Engineer", TEXT, font("CascadiaCode.ttf", 25), 38)
    heading = font("CascadiaCode.ttf", 22)
    d.text((x, y), "Match: 62.5%", font=heading, fill=ACCENT)
    d.text((x + d.textlength("Match: 62.5%", font=heading) + 22, y + 2),
           "(5 of 8 requirements)", font=small, fill=DIM)
    y += 46

    row("Requirements you already meet", GREEN, font("CascadiaCode.ttf", 20), 32)
    for name, note in [("Linux", None), ("Docker", None), ("CI/CD", "(via Jenkins)"),
                       ("Bash", None), ("Git", None)]:
        d.text((x + 26, y), "+", font=mono, fill=GREEN)
        d.text((x + 54, y), name, font=mono, fill=TEXT)
        if note:
            d.text((x + 54 + int(d.textlength(name, font=mono)) + 14, y),
                   note, font=small, fill=ACCENT)
        y += 28
    y += 14

    row("Gaps to close", AMBER, font("CascadiaCode.ttf", 20), 32)
    for name in ["Kubernetes", "AWS", "Terraform"]:
        d.text((x + 26, y), "-", font=mono, fill=AMBER)
        d.text((x + 54, y), name, font=mono, fill=TEXT)
        y += 28
    y += 14

    row("Learning roadmap", ACCENT, font("CascadiaCode.ttf", 20), 32)
    for num, name, weeks in [("1.", "AWS", "4 weeks"), ("2.", "Kubernetes", "4 weeks"),
                             ("3.", "Terraform", "2 weeks")]:
        d.text((x + 26, y), num, font=small, fill=DIM)
        d.text((x + 62, y), name, font=small, fill=TEXT)
        d.text((x + 252, y), weeks, font=small, fill=DIM)
        d.text((x + 352, y), "already started", font=small, fill=GREEN)
        y += 26
    y += 16

    row("Not counted, and why", MUTED_ROW, font("CascadiaCode.ttf", 20), 30)
    row("Kubernetes, Terraform, AWS - still being learned", DIM, small, 32, 26)

    row("Looked at and ruled out", MUTED_ROW, font("CascadiaCode.ttf", 20), 30)
    row("the R&D team - not the R language", DIM, small, 28, 26)

    def callout(top: int, title: str, body: list, target, gutter: int):
        """Draw a note on the right, elbowed back to the row it explains."""
        bx0, bx1 = 940, card[2] - 36
        height = 44 + 23 * len(body)
        d.rounded_rectangle((bx0, top, bx1, top + height), radius=12,
                            fill=(23, 38, 64), outline=ACCENT, width=2)
        d.text((bx0 + 20, top + 13), title, font=ui_sb, fill=ACCENT)
        for i, line in enumerate(body):
            d.text((bx0 + 20, top + 40 + i * 23), line, font=ui, fill=TEXT)

        tx, ty = target
        mid = top + height // 2
        d.line([(bx0 - 6, mid), (gutter, mid), (gutter, ty), (tx + 16, ty)],
               fill=ACCENT, width=3, joint="curve")
        d.polygon([(tx + 16, ty - 7), (tx + 4, ty), (tx + 16, ty + 7)], fill=ACCENT)

    callout(276, "Jenkins proves CI/CD",
            ["The resume never writes \"CI/CD\". It says Jenkins,",
             "so the requirement is met and the report names",
             "the skill that satisfied it."],
            target=(392, 390), gutter=880)
    callout(462, "Still learning is not knowing",
            ["Three skills sit under a CURRENTLY LEARNING",
             "heading. They stay out of the match, and the",
             "roadmap marks each one already started."],
            target=(684, 775), gutter=890)
    callout(648, "It shows what it ruled out",
            ["The agent reports the strings it decided were",
             "not skills, so you can tell a careful read",
             "from a lucky one."],
            target=(504, 837), gutter=900)

    return img


def main() -> int:
    DIST.mkdir(exist_ok=True)
    out = DIST / "screenshot-cover.png"
    build().save(out, "PNG")
    build().resize((800, H * 800 // W), Image.LANCZOS).save(DIST / "screenshot-cover-small.png", "PNG")
    print(f"  wrote {out.relative_to(ROOT)}  ({out.stat().st_size:,} bytes, {W}x{H})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
