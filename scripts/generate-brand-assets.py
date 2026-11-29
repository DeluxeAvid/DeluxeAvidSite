"""Generate the site's share card and favicon.

The visual language mirrors public/favicon.svg: a dark canvas, an accent ring
and a small gold dot.

Usage:
    python scripts/generate-brand-assets.py [--root PATH]

Outputs (relative to --root, default: repository root):
    src/assets/og-default.png  1200x630 social share card
    public/favicon.ico         16/32/48/64 favicon
"""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BG_TOP = (27, 32, 48)
BG_BOTTOM = (18, 21, 28)
INK = (242, 244, 249)
MUTED = (160, 172, 195)
FAINT = (107, 122, 153)
ACCENT = (139, 154, 255)
GOLD = (232, 182, 76)

FONT_DIR = Path("C:/Windows/Fonts")
FONT_CANDIDATES = {
    "bold": ["seguisb.ttf", "segoeuib.ttf", "arialbd.ttf"],
    "regular": ["segoeui.ttf", "arial.ttf"],
}


def load_font(weight: str, size: int) -> ImageFont.FreeTypeFont:
    for name in FONT_CANDIDATES[weight]:
        path = FONT_DIR / name
        if path.exists():
            return ImageFont.truetype(str(path), size)

    return ImageFont.load_default(size=size)


def vertical_gradient(width: int, height: int) -> Image.Image:
    image = Image.new("RGB", (width, height), BG_BOTTOM)
    draw = ImageDraw.Draw(image)

    for y in range(height):
        ratio = y / max(height - 1, 1)
        color = tuple(
            round(top + (bottom - top) * ratio)
            for top, bottom in zip(BG_TOP, BG_BOTTOM)
        )
        draw.line([(0, y), (width, y)], fill=color)

    return image


def draw_mark(
    draw: ImageDraw.ImageDraw,
    center: tuple[int, int],
    radius: int,
    stroke: int,
) -> None:
    x, y = center
    draw.ellipse(
        [x - radius, y - radius, x + radius, y + radius],
        outline=ACCENT,
        width=stroke,
    )
    dot = max(6, radius // 7)
    draw.ellipse([x - dot, y - dot, x + dot, y + dot], fill=GOLD)


def build_share_card() -> Image.Image:
    width, height = 1200, 630
    image = vertical_gradient(width, height)
    draw = ImageDraw.Draw(image)

    draw_mark(draw, (935, 315), 140, 20)

    draw.rectangle([(92, 176), (148, 182)], fill=ACCENT)

    eyebrow = load_font("regular", 24)
    title = load_font("bold", 78)
    subtitle = load_font("regular", 34)
    footer = load_font("regular", 22)

    draw.text((92, 206), "OKUIME · PERSONAL SITE", font=eyebrow, fill=MUTED)
    draw.text((92, 258), "Okuime's Home", font=title, fill=INK)
    draw.text((92, 372), "Welcome to Dystopia", font=subtitle, fill=MUTED)
    draw.text(
        (92, 540),
        "deluxeavid.github.io/DeluxeAvidSite",
        font=footer,
        fill=FAINT,
    )

    return image


def build_favicon() -> Image.Image:
    size = 128
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    draw.rounded_rectangle(
        [(0, 0), (size - 1, size - 1)],
        radius=28,
        fill=BG_BOTTOM + (255,),
    )
    draw_mark(draw, (64, 64), 30, 9)

    return image


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Repository root to write assets into.",
    )
    args = parser.parse_args()

    root = args.root.resolve()
    card_path = root / "src" / "assets" / "og-default.png"
    icon_path = root / "public" / "favicon.ico"

    card_path.parent.mkdir(parents=True, exist_ok=True)
    icon_path.parent.mkdir(parents=True, exist_ok=True)

    build_share_card().save(card_path, format="PNG", optimize=True)
    build_favicon().save(icon_path, format="ICO", sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])

    print(f"wrote {card_path}")
    print(f"wrote {icon_path}")


if __name__ == "__main__":
    main()
