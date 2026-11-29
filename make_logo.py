#!/usr/bin/env python3
"""Generate the listing logo for the Resume Skill Gap Analyzer.

Three ascending bars: the first two filled, the third drawn as an outline.
The hollow bar is the gap the skill exists to find and close. It is a shape
rather than a glyph so it still reads at the 32px size used on skill cards.

    python make_logo.py

Writes dist/logo-512.png (and a 128px copy for eyeballing small sizes).
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"

SIZE = 512
BG = (15, 23, 42, 255)        # slate-900
ACCENT = (56, 189, 248, 255)  # sky-400
MUTED = (56, 189, 248, 70)    # same hue, low alpha, for the gap fill
CORNER = 112                  # rounded-square radius


def build(size: int = SIZE) -> Image.Image:
    scale = size / SIZE
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    def s(value: float) -> int:
        return int(round(value * scale))

    draw.rounded_rectangle(
        [(0, 0), (size - 1, size - 1)], radius=s(CORNER), fill=BG
    )

    # Three ascending bars on a shared baseline.
    baseline = s(390)
    width = s(78)
    gap = s(40)
    left = s(96)
    heights = [s(104), s(176), s(248)]
    radius = s(18)

    for index, height in enumerate(heights):
        x0 = left + index * (width + gap)
        box = [(x0, baseline - height), (x0 + width, baseline)]
        if index < 2:
            draw.rounded_rectangle(box, radius=radius, fill=ACCENT)
        else:
            # The gap: an empty outline, so the dark background shows through.
            # A translucent fill read as a third solid bar and lost the idea.
            draw.rounded_rectangle(
                box, radius=radius, fill=None, outline=ACCENT, width=s(16)
            )

    # Baseline rule, grounding the bars.
    draw.rounded_rectangle(
        [(left, baseline + s(22)), (left + 3 * width + 2 * gap, baseline + s(34))],
        radius=s(6),
        fill=ACCENT,
    )
    return img


def main() -> int:
    DIST.mkdir(exist_ok=True)
    big = build(SIZE)
    out = DIST / "logo-512.png"
    big.save(out, "PNG")

    small = build(SIZE).resize((128, 128), Image.LANCZOS)
    small.save(DIST / "logo-128.png", "PNG")

    print(f"  wrote {out.relative_to(ROOT)}  ({out.stat().st_size:,} bytes, {SIZE}x{SIZE})")
    print(f"  wrote {(DIST / 'logo-128.png').relative_to(ROOT)}  (small-size check)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
