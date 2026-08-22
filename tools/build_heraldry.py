#!/usr/bin/env python3
"""Convert portraits to HOI4 DDS and bake 32-bit uncompressed TGA flags."""
from __future__ import annotations

import os
import struct
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path("/home/user/VLR")
SRC_P = Path("/tmp/vlr-src/portraits")


def write_dds_bgra(img: Image.Image, dest: Path) -> None:
    """Uncompressed A8R8G8B8 DDS (HOI4 leader size 156x210)."""
    img = img.convert("RGBA").resize((156, 210), Image.Resampling.LANCZOS)
    w, h = img.size
    raw = img.tobytes("raw", "BGRA")
    # DDS_HEADER: size 124, flags CAPS|HEIGHT|WIDTH|PITCH|PIXELFORMAT = 0x1|0x2|0x4|0x8|0x1000
    flags = 0x1 | 0x2 | 0x4 | 0x8 | 0x1000
    pitch = w * 4
    pf_flags = 0x41  # DDPF_ALPHAPIXELS | DDPF_RGB
    header = struct.pack(
        "<4s I I I I I I I 11I I I I I I I I I I I I I I",
        b"DDS ",
        124,
        flags,
        h,
        w,
        pitch,
        0,  # depth
        1,  # mipmaps
        *([0] * 11),  # reserved
        32,  # pf size
        pf_flags,
        0,  # fourcc
        32,  # rgb bits
        0x00FF0000,  # R
        0x0000FF00,  # G
        0x000000FF,  # B
        0xFF000000,  # A
        0x1000,  # caps TEXTURE
        0,
        0,
        0,
        0,
    )
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(header + raw)


def write_tga32(img: Image.Image, dest: Path, size: tuple[int, int]) -> None:
    img = img.convert("RGBA").resize(size, Image.Resampling.NEAREST if min(size) < 16 else Image.Resampling.LANCZOS)
    w, h = img.size
    pixels = img.tobytes("raw", "BGRA")
    header = struct.pack(
        "<BBBHHBHHHHBB",
        0,  # id length
        0,  # no palette
        2,  # uncompressed truecolor
        0,
        0,
        0,
        0,
        0,
        w,
        h,
        32,
        0x28,  # 8-bit alpha, origin top-left
    )
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(header + pixels)


def flag_canvas(color: tuple[int, int, int]) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    im = Image.new("RGBA", (82, 52), color + (255,))
    return im, ImageDraw.Draw(im)


def rect(d, box, color):
    d.rectangle(box, fill=color + (255,))


def ellipse(d, box, color):
    d.ellipse(box, fill=color + (255,))


def poly(d, pts, color):
    d.polygon(pts, fill=color + (255,))


def cross(d, cx, cy, arm, thick, color):
    rect(d, [cx - thick, cy - arm, cx + thick, cy + arm], color)
    rect(d, [cx - arm, cy - thick, cx + arm, cy + thick], color)


def make_flags() -> dict[str, Image.Image]:
    GOLD = (212, 175, 55)
    WHITE = (245, 240, 230)
    BLACK = (18, 16, 14)
    RED = (168, 28, 28)
    BLUE = (24, 56, 130)
    AZURE = (36, 92, 168)
    GREEN = (28, 92, 48)
    DGREEN = (18, 56, 32)
    PURPLE = (92, 24, 72)
    CREAM = (236, 220, 180)
    GREY = (48, 48, 52)

    flags: dict[str, Image.Image] = {}

    # VLD — gules, or walking leopard
    im, d = flag_canvas(RED)
    poly(d, [(18, 34), (28, 22), (40, 20), (52, 24), (64, 22), (62, 28), (50, 30), (54, 38), (46, 36), (42, 30), (34, 36), (26, 34)], GOLD)
    ellipse(d, (36, 16, 46, 26), GOLD)
    flags["VLD"] = im

    # NOV — argent, veche bell + axes
    im, d = flag_canvas(WHITE)
    ellipse(d, (32, 10, 50, 26), GOLD)
    rect(d, [36, 24, 46, 36], GOLD)
    rect(d, [30, 36, 52, 40], GOLD)
    poly(d, [(16, 16), (22, 14), (24, 38), (18, 40)], (80, 60, 20))
    poly(d, [(66, 16), (60, 14), (58, 38), (64, 40)], (80, 60, 20))
    flags["NOV"] = im

    # KIE — azure, or falcon bident
    im, d = flag_canvas(BLUE)
    poly(d, [(41, 8), (36, 22), (30, 18), (28, 24), (38, 28), (38, 44), (44, 44), (44, 28), (54, 24), (52, 18), (46, 22)], GOLD)
    flags["KIE"] = im

    # SMO — argent, sable tower
    im, d = flag_canvas(WHITE)
    rect(d, [30, 18, 52, 46], BLACK)
    rect(d, [26, 12, 56, 20], BLACK)
    rect(d, [28, 8, 34, 14], BLACK)
    rect(d, [38, 8, 44, 14], BLACK)
    rect(d, [48, 8, 54, 14], BLACK)
    rect(d, [36, 28, 46, 46], GREY)
    flags["SMO"] = im

    # SEV — dark green, silver aurochs
    im, d = flag_canvas(DGREEN)
    poly(d, [(22, 32), (30, 20), (40, 18), (52, 22), (60, 20), (58, 28), (48, 30), (50, 40), (40, 38), (34, 42), (28, 36)], (210, 214, 220))
    poly(d, [(30, 20), (26, 8), (34, 16)], (210, 214, 220))
    poly(d, [(52, 22), (58, 8), (48, 16)], (210, 214, 220))
    flags["SEV"] = im

    # PLK — azure, argent stooping falcon
    im, d = flag_canvas(AZURE)
    poly(d, [(28, 10), (50, 22), (40, 24), (54, 40), (36, 30), (30, 44), (24, 20)], WHITE)
    flags["PLK"] = im

    # WES — gules, or wyvern of Wessex
    im, d = flag_canvas(RED)
    poly(d, [(16, 30), (30, 18), (46, 16), (62, 22), (58, 30), (46, 28), (52, 40), (40, 34), (28, 42), (26, 32)], GOLD)
    ellipse(d, (42, 10, 54, 22), GOLD)
    poly(d, [(50, 10), (66, 6), (58, 16)], GOLD)
    flags["WES"] = im

    # DNL — argent, raven of Odin
    im, d = flag_canvas(WHITE)
    poly(d, [(20, 28), (34, 16), (48, 14), (62, 20), (56, 28), (64, 36), (48, 30), (40, 42), (34, 30), (22, 36)], BLACK)
    ellipse(d, (46, 12, 56, 20), BLACK)
    flags["DNL"] = im

    # BYZ — purple, gold cross + 4 betas
    im, d = flag_canvas(PURPLE)
    cross(d, 41, 26, 18, 3, GOLD)
    for cx, cy in ((18, 12), (64, 12), (18, 40), (64, 40)):
        d.text  # noqa: keep draw simple
        rect(d, [cx - 3, cy - 6, cx + 3, cy + 6], GOLD)
        rect(d, [cx, cy - 2, cx + 6, cy + 2], GOLD)
    flags["BYZ"] = im

    # ABB — sable, gold kufic band
    im, d = flag_canvas(BLACK)
    rect(d, [8, 20, 74, 32], GOLD)
    for x in range(10, 72, 8):
        rect(d, [x, 16, x + 4, 36], GOLD)
    flags["ABB"] = im

    # PAP — gules/or keys of Peter
    im, d = flag_canvas(RED)
    rect(d, [0, 0, 82, 26], GOLD)
    # crossed keys
    poly(d, [(20, 40), (38, 16), (42, 20), (24, 44)], (40, 40, 48))
    poly(d, [(62, 40), (44, 16), (40, 20), (58, 44)], (40, 40, 48))
    ellipse(d, (34, 10, 48, 22), (40, 40, 48))
    flags["PAP"] = im

    # PLC — gules, argent Piast eagle
    im, d = flag_canvas(RED)
    poly(d, [(24, 30), (32, 16), (41, 12), (50, 16), (58, 30), (52, 28), (54, 42), (41, 36), (28, 42), (30, 28)], WHITE)
    ellipse(d, (36, 10, 46, 20), WHITE)
    flags["PLC"] = im

    # ASU — azure, gold Cross of the Angels
    im, d = flag_canvas(BLUE)
    cross(d, 41, 26, 16, 4, GOLD)
    ellipse(d, (36, 21, 46, 31), GOLD)
    flags["ASU"] = im

    # COR — argent, gold horseshoe arches
    im, d = flag_canvas(WHITE)
    for x in (12, 34, 56):
        rect(d, [x, 28, x + 14, 46], GOLD)
        ellipse(d, [x, 16, x + 14, 36], GOLD)
        rect(d, [x + 4, 24, x + 10, 46], WHITE)
    flags["COR"] = im

    # KHZ — azure, silver tamga + crescent
    im, d = flag_canvas(AZURE)
    ellipse(d, (44, 10, 68, 34), WHITE)
    ellipse(d, (50, 14, 70, 34), AZURE)
    rect(d, [18, 12, 24, 42], WHITE)
    rect(d, [14, 20, 36, 26], WHITE)
    rect(d, [22, 26, 34, 40], WHITE)
    flags["KHZ"] = im

    # PCH — steppe, horsehair bunchuk
    im, d = flag_canvas((120, 84, 36))
    rect(d, [38, 8, 44, 48], (60, 40, 16))
    ellipse(d, (28, 6, 54, 22), BLACK)
    for x in range(26, 56, 4):
        rect(d, [x, 18, x + 2, 34], BLACK)
    flags["PCH"] = im

    # VBG — vert, argent winged leopard
    im, d = flag_canvas(GREEN)
    poly(d, [(20, 32), (32, 20), (46, 18), (58, 24), (56, 32), (46, 30), (48, 40), (36, 36), (28, 40)], WHITE)
    poly(d, [(30, 20), (18, 10), (34, 16)], WHITE)
    poly(d, [(46, 18), (62, 8), (52, 20)], WHITE)
    flags["VBG"] = im

    # HRE / East Francia — or, sable eagle
    im, d = flag_canvas(GOLD)
    poly(d, [(22, 30), (32, 16), (41, 12), (50, 16), (60, 30), (52, 28), (54, 42), (41, 36), (28, 42), (30, 28)], BLACK)
    flags["HRE"] = im
    flags["FRA"] = None  # filled below

    # FRA — azure, early fleurs
    im, d = flag_canvas(BLUE)
    for cx, cy in ((24, 16), (41, 28), (58, 16), (24, 38), (58, 38)):
        poly(d, [(cx, cy - 8), (cx - 3, cy), (cx, cy + 8), (cx + 3, cy)], GOLD)
        poly(d, [(cx - 8, cy), (cx, cy - 3), (cx + 8, cy), (cx, cy + 3)], GOLD)
    flags["FRA"] = im

    # BUL — white-green-red + lion
    im = Image.new("RGBA", (82, 52), (0, 0, 0, 255))
    d = ImageDraw.Draw(im)
    rect(d, [0, 0, 82, 17], WHITE)
    rect(d, [0, 17, 82, 35], GREEN)
    rect(d, [0, 35, 82, 52], RED)
    poly(d, [(32, 28), (40, 16), (50, 20), (48, 30), (54, 38), (40, 34), (30, 38)], GOLD)
    flags["BUL"] = im

    # SRB — gules, argent Serbian cross
    im, d = flag_canvas(RED)
    cross(d, 41, 26, 14, 3, WHITE)
    for cx, cy in ((22, 12), (60, 12), (22, 40), (60, 40)):
        rect(d, [cx - 2, cy - 5, cx + 2, cy + 5], WHITE)
        rect(d, [cx, cy - 2, cx + 5, cy + 2], WHITE)
    flags["SRB"] = im

    # PAP already. DEN — raven on red (Danish kingdom)
    im, d = flag_canvas(RED)
    cross(d, 32, 26, 20, 4, WHITE)
    flags["DEN"] = im

    # AQI — paly azure/or
    im, d = flag_canvas(BLUE)
    for x in range(0, 82, 16):
        rect(d, [x, 0, x + 8, 52], GOLD)
    flags["AQI"] = im

    # BUR — bendy or/azure + red chief
    im, d = flag_canvas(BLUE)
    for i in range(-40, 90, 10):
        poly(d, [(i, 52), (i + 8, 52), (i + 48, 0), (i + 40, 0)], GOLD)
    rect(d, [0, 0, 82, 12], RED)
    flags["BUR"] = im

    # LOM — iron crown on or
    im, d = flag_canvas(GOLD)
    rect(d, [18, 22, 64, 34], (80, 40, 20))
    for x in range(20, 62, 8):
        rect(d, [x, 16, x + 5, 24], (180, 40, 40))
    flags["LOM"] = im

    # VEN — winged lion on gules (early)
    im, d = flag_canvas(RED)
    ellipse(d, (30, 14, 52, 34), GOLD)
    poly(d, [(18, 28), (32, 20), (30, 32)], GOLD)
    poly(d, [(52, 22), (68, 16), (56, 30)], GOLD)
    rect(d, [36, 32, 46, 46], GOLD)
    flags["VEN"] = im

    # TAH — Samanid black/silver
    im, d = flag_canvas((32, 48, 40))
    rect(d, [8, 18, 74, 34], WHITE)
    flags["TAH"] = im

    # TNG — Tang yellow with sun
    im, d = flag_canvas((196, 148, 40))
    ellipse(d, (30, 14, 52, 36), RED)
    flags["TNG"] = im

    # GUR — Gurjara saffron disc
    im, d = flag_canvas((160, 72, 24))
    ellipse(d, (26, 10, 56, 40), GOLD)
    flags["GUR"] = im

    # EST — tribal blue/black
    im, d = flag_canvas((20, 40, 56))
    rect(d, [0, 20, 82, 32], BLACK)
    flags["EST"] = im

    # IRE — green with gold torque
    im, d = flag_canvas((20, 96, 48))
    ellipse(d, (26, 12, 56, 40), GOLD)
    ellipse(d, (34, 18, 48, 34), (20, 96, 48))
    flags["IRE"] = im

    # SCO — indigo saltire precursor
    im, d = flag_canvas((16, 32, 80))
    d.line((4, 4, 78, 48), fill=WHITE + (255,), width=6)
    d.line((4, 48, 78, 4), fill=WHITE + (255,), width=6)
    flags["SCO"] = im

    # GEO — wine red with gold cross
    im, d = flag_canvas((128, 28, 36))
    cross(d, 41, 26, 16, 3, GOLD)
    flags["GEO"] = im

    # ARM — apricot with lion
    im, d = flag_canvas((180, 84, 40))
    poly(d, [(24, 34), (34, 18), (48, 16), (58, 24), (54, 34), (44, 32), (46, 42), (34, 38)], GOLD)
    flags["ARM"] = im

    # TRK — steppe orange tamga
    im, d = flag_canvas((168, 96, 28))
    rect(d, [36, 8, 46, 44], BLACK)
    rect(d, [24, 18, 58, 26], BLACK)
    flags["TRK"] = im

    # PRM — forest green elk
    im, d = flag_canvas((24, 64, 36))
    poly(d, [(20, 34), (32, 20), (50, 18), (62, 26), (56, 36), (40, 34), (36, 44), (26, 40)], GOLD)
    flags["PRM"] = im

    # OGH — sky blue bow
    im, d = flag_canvas((48, 120, 160))
    d.arc((16, 10, 66, 46), 200, 340, fill=GOLD + (255,), width=4)
    rect(d, [38, 8, 44, 44], GOLD)
    flags["OGH"] = im

    # LIA — Khitan black/gold
    im, d = flag_canvas(BLACK)
    ellipse(d, (28, 12, 54, 38), GOLD)
    rect(d, [38, 8, 44, 44], GOLD)
    flags["LIA"] = im

    # KIR — kyrgyz red tamga
    im, d = flag_canvas((140, 24, 24))
    poly(d, [(41, 8), (20, 44), (62, 44)], GOLD)
    flags["KIR"] = im

    # DRV — drevlian brown oak
    im, d = flag_canvas((72, 48, 24))
    rect(d, [38, 22, 44, 46], (40, 24, 8))
    ellipse(d, (24, 6, 58, 30), GREEN)
    flags["DRV"] = im

    # RAD — radimichi red/white
    im, d = flag_canvas(RED)
    rect(d, [0, 20, 82, 32], WHITE)
    flags["RAD"] = im

    # VYT — vyatichi green/gold
    im, d = flag_canvas((40, 72, 32))
    rect(d, [28, 8, 54, 44], GOLD)
    flags["VYT"] = im

    # SIB — pale north sun
    im, d = flag_canvas((40, 64, 88))
    ellipse(d, (28, 12, 54, 38), WHITE)
    flags["SIB"] = im

    # TIB — snow lion precursor
    im, d = flag_canvas((200, 40, 40))
    rect(d, [0, 0, 82, 52], (200, 40, 40))
    ellipse(d, (30, 14, 52, 36), WHITE)
    flags["TIB"] = im

    # PAL — Pala ochre wheel
    im, d = flag_canvas((140, 88, 32))
    ellipse(d, (26, 10, 56, 40), GOLD)
    ellipse(d, (36, 18, 46, 32), (140, 88, 32))
    flags["PAL"] = im

    # PRU — pagan Prussian white/red
    im, d = flag_canvas(WHITE)
    rect(d, [0, 0, 28, 52], RED)
    flags["PRU"] = im

    # NNZ — Nanzhao jade
    im, d = flag_canvas((16, 88, 64))
    ellipse(d, (30, 14, 52, 36), GOLD)
    flags["NNZ"] = im

    # CRO — red-white weave + cross
    im, d = flag_canvas(RED)
    for y in range(0, 52, 8):
        if (y // 8) % 2 == 0:
            rect(d, [0, y, 82, y + 4], WHITE)
    cross(d, 41, 26, 10, 2, GOLD)
    flags["CRO"] = im

    return flags


PORTRAITS = {
    "VLD_oleg": ("VLD", "portrait_VLD_oleg"),
    "NOV_vadim": ("NOV", "portrait_NOV_vadim"),
    "KIE_askold": ("KIE", "portrait_KIE_askold"),
    "SMO_stavr": ("SMO", "portrait_SMO_stavr"),
    "PLK_rogvolod": ("PLK", "portrait_PLK_rogvolod"),
    "SEV_svyatoslav": ("SEV", "portrait_SEV_svyatoslav"),
    "WES_alfred": ("WES", "portrait_WES_alfred"),
    "DNL_guthrum": ("DNL", "portrait_DNL_guthrum"),
    "BYZ_basil": ("BYZ", "portrait_BYZ_basil"),
    "ABB_mutamid": ("ABB", "portrait_ABB_mutamid"),
}

IDEOLOGIES = ("", "_neutrality", "_democratic", "_fascism", "_communism")


def emit_flags(flags: dict[str, Image.Image]) -> None:
    for tag, im in flags.items():
        if im is None:
            continue
        base = ROOT / "gfx" / "flags"
        for suf in IDEOLOGIES:
            name = f"{tag}{suf}.tga" if suf else f"{tag}.tga"
            write_tga32(im, base / name, (82, 52))
            write_tga32(im, base / "medium" / (f"{tag}{suf}.tga" if suf else f"{tag}.tga"), (41, 26))
            write_tga32(im, base / "small" / (f"{tag}{suf}.tga" if suf else f"{tag}.tga"), (10, 7))


def convert_portraits() -> list[str]:
    done = []
    for key, (tag, stem) in PORTRAITS.items():
        src = SRC_P / f"{key}.png"
        if not src.exists():
            print("missing portrait", src)
            continue
        dest = ROOT / "gfx" / "leaders" / tag / f"{stem}.dds"
        write_dds_bgra(Image.open(src), dest)
        done.append(str(dest.relative_to(ROOT)))
        print("portrait", dest, dest.stat().st_size)
    return done


def main() -> None:
    portraits = convert_portraits()
    flags = make_flags()
    emit_flags(flags)
    print("flags", len(flags), "portraits", len(portraits))


if __name__ == "__main__":
    main()
