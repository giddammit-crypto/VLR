#!/usr/bin/env python3
"""
Composite the authentic Old-Cyrillic-style title inscription onto the
main-menu hero artwork, then export a 1920x1080 PNG for DDS conversion.

Stack:
  line 1  ВЛАДИМИРСКАЯ РУСЬ        large gilded ustav, embossed gold
  line 2  ЭПОХА VIII — XIV ВЕКОВ   chervlenaya enamel / silver
  line 3  (author credit panel — handled by GUI, but we bake a subtle mark)

Gold embossing is faked with: a deep warm drop shadow, a thin dark
outline, and a vertical gold gradient lit near the top.
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC   = "generated_art/hero_menu.png"
OUT   = "generated_art/hero_menu_title.png"
W, H  = 1920, 1080

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_REG  = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"

GOLD_TOP    = (255, 236, 170)
GOLD_MID    = (218, 165,  52)
GOLD_BOTTOM = (140,  92,  20)
SHADOW      = (30,  18,   6, 235)
OUTLINE     = (52,  32,  10, 255)
ENAMEL      = (176,  32,  32, 255)   # chervlen'
ENAMEL_EDGE = (90,   8,   8, 255)
SILVER      = (225, 226, 230)
SILVER_EDGE = (70,  72,  80, 255)


def gold_gradient(size):
    """Vertical gold gradient texture (RGB) for text fill."""
    w, h = size
    grad = Image.new("RGB", (w, h), GOLD_MID)
    px = grad.load()
    for y in range(h):
        t = y / max(1, h - 1)
        if t < 0.35:
            a = t / 0.35
            r = int(GOLD_TOP[0] + (GOLD_MID[0]-GOLD_TOP[0])*a)
            g = int(GOLD_TOP[1] + (GOLD_MID[1]-GOLD_TOP[1])*a)
            b = int(GOLD_TOP[2] + (GOLD_MID[2]-GOLD_TOP[2])*a)
        else:
            a = (t - 0.35) / 0.65
            r = int(GOLD_MID[0] + (GOLD_BOTTOM[0]-GOLD_MID[0])*a)
            g = int(GOLD_MID[1] + (GOLD_BOTTOM[1]-GOLD_MID[1])*a)
            b = int(GOLD_MID[2] + (GOLD_BOTTOM[2]-GOLD_MID[2])*a)
        for x in range(w):
            px[x, y] = (r, g, b)
    return grad


def measure_tracked(text, font, tracking):
    w = 0
    for ch in text:
        w += font.getlength(ch) + tracking
    return int(w) - tracking if text else 0


def draw_tracked(base_xy, text, font, fill, tracking, anchor="lt"):
    """Draw letter-spaced text onto the base RGBA image using a temp layer."""
    # We render each char separately onto base.
    x, y = base_xy
    if anchor[0] == "r":
        total = measure_tracked(text, font, tracking)
        x -= total
    for ch in text:
        layer = Image.new("RGBA", (300, 300), (0,0,0,0))
        d = ImageDraw.Draw(layer)
        d.text((0,0), ch, font=font, fill=fill)
        bb = layer.getbbox()
        if bb:
            crop = layer.crop(bb)
            base.alpha_composite(crop, (int(x), int(y) + bb[1]))
            x += (bb[2]-bb[0]) + tracking
        else:
            x += font.getlength(ch) + tracking


def text_mask(text, font, tracking, pad=40):
    """Return (RGBA layer with the text in white, w, h, baseline offset)."""
    w = measure_tracked(text, font, tracking) + pad*2
    asc, desc = font.getmetrics()
    h = asc + desc + pad*2
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    x = pad
    for ch in text:
        md.text((x, pad), ch, font=font, fill=255)
        x += font.getlength(ch) + tracking
    return mask, w, h, pad


def emboss_text(base, xy, text, font, tracking, fill_kind="gold",
                shadow_off=(6,8), outline_w=2):
    """Draw a letter-spaced, embossed text line onto base at xy (top-left)."""
    mask, w, h, pad = text_mask(text, font, tracking)
    x, y = xy

    # 1) soft deep shadow
    sh = Image.new("RGBA", (w, h), (0,0,0,0))
    sh.putalpha(mask)
    # tint shadow
    colored = Image.new("RGBA", (w, h), SHADOW)
    colored.putalpha(mask.point(lambda v: int(v*0.9)))
    sh = colored.filter(ImageFilter.GaussianBlur(3))
    base.alpha_composite(sh, (x + shadow_off[0], y + shadow_off[1]))

    # 2) dark outline (dilate mask)
    outline = mask.filter(ImageFilter.MaxFilter(2*outline_w+1))
    ol = Image.new("RGBA", (w, h),
                   ENAMEL_EDGE if fill_kind=="enamel" else
                   (SILVER_EDGE if fill_kind=="silver" else OUTLINE))
    ol.putalpha(outline)
    base.alpha_composite(ol, (x, y))

    # 3) fill with gradient (gold) or solid
    if fill_kind == "gold":
        fill = gold_gradient((w, h))
        frgba = Image.new("RGBA", (w, h), (0,0,0,0))
        frgba.paste(fill, (0,0))
        frgba.putalpha(mask)
        base.alpha_composite(frgba, (x, y))
    else:
        solid = Image.new("RGBA", (w, h),
                          ENAMEL if fill_kind=="enamel" else
                          (SILVER[0],SILVER[1],SILVER[2],255))
        solid.putalpha(mask)
        base.alpha_composite(solid, (x, y))

    # 4) top specular highlight (thin light strip inside top of letters)
    if fill_kind == "gold":
        hl_mask = mask.filter(ImageFilter.GaussianBlur(0.4))
        # narrow top band
        band = Image.new("L", (w, h), 0)
        bd = ImageDraw.Draw(band)
        bd.rectangle([0, pad, w, pad + int(h*0.30)], fill=255)
        band = Image.composite(band, Image.new("L",(w,h),0), hl_mask)
        band = band.filter(ImageFilter.GaussianBlur(1.2))
        hi = Image.new("RGBA", (w, h), (255,250,225,120))
        hi.putalpha(band)
        base.alpha_composite(hi, (x, y-1))

    return w, h


def main():
    img = Image.open(SRC).convert("RGB")
    # upscale/canvas to 1920x1080, cover-fit
    scale = max(W/img.width, H/img.height)
    nw, nh = int(img.width*scale), int(img.height*scale)
    img = img.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new("RGB", (W,H), (0,0,0))
    canvas.paste(img, ((W-nw)//2, (H-nh)//2))
    base = canvas.convert("RGBA")

    # ---- subtle vignette to seat the text on the left sky ----
    vign = Image.new("L", (W,H), 0)
    vd = ImageDraw.Draw(vign)
    # left-side darkening
    for i in range(640):
        alpha = int(95 * (1 - i/640))
        vd.rectangle([i, 0, i+1, H], fill=alpha)
    vign_rgba = Image.new("RGBA",(W,H),(15,12,20,0))
    vign_rgba.putalpha(vign)
    base.alpha_composite(vign_rgba)

    # ---- TITLE ----
    f_title = ImageFont.truetype(FONT_BOLD, 96)
    f_sub   = ImageFont.truetype(FONT_BOLD, 40)
    f_auth  = ImageFont.truetype(FONT_REG, 30)

    tx, ty = 70, 78
    w1, h1 = emboss_text(base, (tx, ty),
                         "ВЛАДИМИРСКАЯ РУСЬ", f_title,
                         tracking=6, fill_kind="gold",
                         shadow_off=(7,9), outline_w=2)
    # ornamental divider
    div_y = ty + h1 - 12
    dd = ImageDraw.Draw(base)
    dd.line([tx+4, div_y, tx + w1*0.62, div_y], fill=(200,150,55,255), width=3)
    dd.ellipse([tx+w1*0.62+4, div_y-5, tx+w1*0.62+14, div_y+5],
               fill=(220,170,60,255), outline=(90,55,15,255))

    sub_y = div_y + 14
    w2, h2 = emboss_text(base, (tx+4, sub_y),
                         "ЭПОХА VIII — XIV ВЕКОВ", f_sub,
                         tracking=4, fill_kind="enamel",
                         shadow_off=(3,4), outline_w=2)

    # ---- AUTHOR MARK (lower right, subtle gold) ----
    auth = "Разработка: Амброзиев О.А."
    fa_w = int(f_auth.getlength(auth))
    ax = W - fa_w - 60
    ay = H - 64
    # subtle plate
    plate = Image.new("RGBA",(fa_w+44, 56),(0,0,0,0))
    pd = ImageDraw.Draw(plate)
    pd.rounded_rectangle([0,0,fa_w+44,56], radius=10,
                         fill=(20,14,8,150), outline=(160,120,45,200), width=2)
    base.alpha_composite(plate, (ax-22, ay-12))
    ad = ImageDraw.Draw(base)
    ad.text((ax, ay), auth, font=f_auth, fill=(235,205,130,255),
            stroke_width=1, stroke_fill=(40,28,10,255))

    base.convert("RGB").save(OUT, "PNG")
    print("saved", OUT, base.size)

if __name__ == "__main__":
    main()
