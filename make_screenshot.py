#!/usr/bin/env python3
"""Generate the listing cover screenshot for the Resume Skill Gap Analyzer.

Shows a real report, with the two behaviours that distinguish the skill called
out: a requirement met indirectly (PostgreSQL proving SQL), and a skill the
resume only intends to learn being kept out of the matches.

    python make_screenshot.py

Writes dist/screenshot-cover.png at 1600x1000.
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
TEXT = (219, 231, 247)
DIM = (130, 150, 180)


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / name), size)


MONO = lambda s: font("CascadiaCode.ttf", s)
UI = lambda s: font("segoeui.ttf", s)
UI_SB = lambda s: font("seguisb.ttf", s)


def build() -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # ---- window card -------------------------------------------------
    card = (56, 96, W - 56, H - 58)
    d.rounded_rectangle(card, radius=18, fill=CARD, outline=CARD_EDGE, width=2)

    # chrome
    d.rounded_rectangle((card[0], card[1], card[2], card[1] + 52),
                        radius=18, fill=(23, 35, 60))
    d.rectangle((card[0], card[1] + 34, card[2], card[1] + 52), fill=(23, 35, 60))
    for i, colour in enumerate([(239, 108, 108), (240, 196, 92), (106, 211, 128)]):
        d.ellipse((card[0] + 24 + i * 26, card[1] + 19,
                   card[0] + 36 + i * 26, card[1] + 31), fill=colour)
    d.text((card[0] + 124, card[1] + 15), "resume-skill-gap-analyzer",
           font=UI(17), fill=DIM)

    # ---- heading above the card --------------------------------------
    d.text((56, 34), "Resume Skill Gap Analyzer", font=UI_SB(34), fill=TEXT)
    d.text((56, 72), "Deterministic. Offline. No API key.", font=UI(19), fill=DIM)

    # ---- report body -------------------------------------------------
    x = card[0] + 44
    y = card[1] + 92
    mono, mono_s = MONO(21), MONO(19)

    def line(text="", colour=TEXT, f=None, dy=30, indent=0):
        nonlocal y
        if text:
            d.text((x + indent, y), text, font=f or mono, fill=colour)
        y += dy

    line("$ analyze_resume.py --resume arjun_mehta.txt --role \"backend engineer\"",
         DIM, mono_s, 44)

    line("Skill gap report: Backend Engineer", TEXT, MONO(26), 40)
    match_font = MONO(23)
    d.text((x, y), "Match: 50.0%", font=match_font, fill=ACCENT)
    d.text((x + d.textlength("Match: 50.0%", font=match_font) + 22, y + 2),
           "(4 of 8 requirements)", font=mono_s, fill=DIM)
    y += 52

    line("Requirements you already meet", GREEN, MONO(21), 34)
    for item, note in [("Python", None), ("SQL", "(via postgresql)"),
                       ("REST APIs", None), ("Git", None)]:
        d.text((x + 26, y), "+", font=mono, fill=GREEN)
        d.text((x + 56, y), item, font=mono, fill=TEXT)
        if note:
            d.text((x + 56 + 11 * len(item) + 14, y), note, font=mono_s, fill=ACCENT)
        y += 30
    y += 18

    line("Gaps to close", AMBER, MONO(21), 34)
    for item in ["Docker", "Data Structures", "Algorithms", "Linux"]:
        d.text((x + 26, y), "-", font=mono, fill=AMBER)
        d.text((x + 56, y), item, font=mono, fill=TEXT)
        y += 30
    y += 18

    line("Learning roadmap", ACCENT, MONO(21), 34)
    for num, skill, weeks, src in [
        ("1.", "Data Structures", "6 weeks", "NPTEL"),
        ("2.", "Algorithms", "6 weeks", "NPTEL"),
        ("3.", "Linux", "2 weeks", "Linux Journey"),
        ("4.", "Docker", "2 weeks", "Docker docs"),
    ]:
        d.text((x + 26, y), num, font=mono_s, fill=DIM)
        d.text((x + 66, y), skill, font=mono_s, fill=TEXT)
        d.text((x + 316, y), weeks, font=mono_s, fill=DIM)
        d.text((x + 436, y), src, font=mono_s, fill=DIM)
        y += 28

    # ---- callouts ----------------------------------------------------
    def callout(top: int, arrow_y, title: str, body: list):
        bx0, bx1 = 1010, card[2] - 36
        height = 46 + 24 * len(body)
        d.rounded_rectangle((bx0, top, bx1, top + height), radius=12,
                            fill=(23, 38, 64), outline=ACCENT, width=2)
        d.text((bx0 + 20, top + 14), title, font=UI_SB(19), fill=ACCENT)
        for i, row in enumerate(body):
            d.text((bx0 + 20, top + 42 + i * 24), row, font=UI(17), fill=TEXT)
        if arrow_y is None:          # a standalone note points at nothing
            return
        d.line((bx0 - 26, arrow_y, bx0 - 4, arrow_y), fill=ACCENT, width=3)
        d.polygon([(bx0 - 4, arrow_y - 7), (bx0 + 8, arrow_y), (bx0 - 4, arrow_y + 7)],
                  fill=ACCENT)

    callout(
        352, 404,                     # points at the "SQL (via postgresql)" row
        "Knows PostgreSQL proves SQL",
        ["The resume never says \"SQL\". It says PostgreSQL,",
         "so the requirement is met, and the report says",
         "exactly which skill satisfied it."],
    )
    callout(
        516, 548,                     # points at "Docker" under Gaps to close
        "Intent is not achievement",
        ["The resume says \"currently learning Docker\".",
         "That is a gap, not a skill, and it can never",
         "satisfy a requirement."],
    )
    callout(
        690, None,
        "And never the reverse",
        ["Java does not satisfy JavaScript. SQL proves",
         "nothing about PostgreSQL. React is not",
         "React Native."],
    )

    return img


def main() -> int:
    DIST.mkdir(exist_ok=True)
    out = DIST / "screenshot-cover.png"
    build().save(out, "PNG")
    build().resize((800, 500), Image.LANCZOS).save(DIST / "screenshot-cover-small.png", "PNG")
    print(f"  wrote {out.relative_to(ROOT)}  ({out.stat().st_size:,} bytes, {W}x{H})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
