#!/usr/bin/env python3
"""
Build the main-menu hero image with the mod title baked into the artwork.

The inscription intentionally uses the bundled Old-Cyrillic style font
`ofont.ru_ST-Cherty.ttf`, as requested for the main menu:

  Владимирская Русь.
  Мод создан Амброзиевым Олегом

The script uses ImageMagick instead of Python imaging dependencies so it can be
run in a clean modding checkout:

    python3 tools/build_frontend_title.py
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "generated_art" / "hero_menu.png"
OUT = ROOT / "generated_art" / "hero_menu_title.png"
FONT = ROOT / "ofont.ru_ST-Cherty.ttf"
W, H = 1920, 1080

TITLE = "Владимирская Русь."
AUTHOR = "Мод создан Амброзиевым Олегом"


def require_file(path: Path) -> None:
    if not path.exists():
        raise SystemExit(f"Missing required file: {path.relative_to(ROOT)}")


def run(args: list[str]) -> None:
    subprocess.run(args, cwd=ROOT, check=True)


def main() -> None:
    convert = shutil.which("convert")
    if not convert:
        raise SystemExit("ImageMagick `convert` is required to build the menu title.")

    require_file(SRC)
    require_file(FONT)
    OUT.parent.mkdir(parents=True, exist_ok=True)

    # ImageMagick annotates text at a baseline coordinate. The title sits in the
    # upper-left sky where it remains clear of the vanilla menu buttons; the
    # author credit is placed on a dark gilded plate in the lower-right corner.
    args = [
        convert,
        str(SRC),
        "-resize", f"{W}x{H}^",
        "-gravity", "center",
        "-extent", f"{W}x{H}",
        # Warm left-side veil for readability of the title.
        "(", "-size", f"{W}x{H}", "xc:none",
        "-fill", "rgba(16,10,6,0.44)",
        "-draw", "rectangle 0,0 850,1080",
        "-channel", "A", "-blur", "0x70", "+channel",
        ")", "-compose", "over", "-composite",
        "-font", str(FONT),
        "-gravity", "northwest",
        # Title shadow.
        "-pointsize", "150",
        "-stroke", "rgba(18,10,3,0.86)",
        "-strokewidth", "8",
        "-fill", "rgba(18,10,3,0.86)",
        "-annotate", "+86+178", TITLE,
        # Title gilded face and dark cut edge.
        "-stroke", "#3a2107",
        "-strokewidth", "3",
        "-fill", "#f2d17a",
        "-annotate", "+76+166", TITLE,
        # Small highlight pass for a hand-painted gold effect.
        "-stroke", "none",
        "-fill", "rgba(255,244,194,0.36)",
        "-annotate", "+72+160", TITLE,
        # Author credit plate.
        "-fill", "rgba(19,12,6,0.70)",
        "-stroke", "rgba(171,126,43,0.88)",
        "-strokewidth", "2",
        "-draw", "roundrectangle 1020,908 1888,1000 16,16",
        # Author shadow and text, using the same bundled font.
        "-pointsize", "44",
        "-stroke", "rgba(22,13,4,0.90)",
        "-strokewidth", "4",
        "-fill", "rgba(22,13,4,0.90)",
        "-annotate", "+1076+968", AUTHOR,
        "-stroke", "#332006",
        "-strokewidth", "1",
        "-fill", "#edd08b",
        "-annotate", "+1070+964", AUTHOR,
        str(OUT),
    ]
    run(args)
    print(f"saved {OUT.relative_to(ROOT)} ({W}x{H}) using {FONT.name}")


if __name__ == "__main__":
    main()
