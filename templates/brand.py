# Riyalkum brand design system — shared helpers
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import math, os

BASE = os.path.dirname(os.path.abspath(__file__))
CAIRO = os.path.join(BASE, "fonts", "Cairo-Bold.ttf")
LOGO_PATH = "/downloads/image-c29fb967.jpg"
# fall back to the repo's own logo so the generator is self-contained
for _cand in (os.environ.get("RIYALKUM_LOGO", ""), LOGO_PATH, os.path.join(BASE, "..", "logo.jpg")):
    if _cand and os.path.exists(_cand):
        LOGO_PATH = _cand
        break

# Brand palette
NAVY       = (10, 26, 63)      # 0a1a3f
NAVY_DEEP  = (6, 18, 51)       # 061233
NAVY_CARD  = (16, 34, 80)      # lighter card navy
NAVY_CARD2 = (22, 44, 100)
GOLD       = (242, 185, 27)    # F2B91B
GOLD_DARK  = (212, 160, 23)    # D4A017
GOLD_SOFT  = (250, 214, 120)
GREEN      = (11, 122, 46)     # 0B7A2E
GREEN_BR   = (26, 167, 89)
WHITE      = (255, 255, 255)
OFFWHITE   = (228, 234, 248)
MUTED      = (150, 165, 205)
RED_SOFT   = (214, 69, 65)
SILVER     = (192, 200, 214)
BRONZE     = (205, 138, 74)

MARGIN = 64

_font_cache = {}
def font(size, weight="Bold"):
    key = (size, weight)
    if key not in _font_cache:
        f = ImageFont.truetype(CAIRO, size)
        f.set_variation_by_name(weight)
        _font_cache[key] = f
    return _font_cache[key]

def text(draw, xy, s, size, weight="Bold", fill=WHITE, anchor="ra", direction="rtl", **kw):
    draw.text(xy, s, font=font(size, weight), fill=fill, anchor=anchor, direction=direction, **kw)

def text_size(draw, s, size, weight="Bold", direction="rtl"):
    f = font(size, weight)
    b = draw.textbbox((0, 0), s, font=f, direction=direction)
    return b[2] - b[0], b[3] - b[1]

def vgrad(size, top, bottom, horizontal=False):
    w, h = size
    grad = Image.new("RGB", (w if horizontal else 1, h if not horizontal else 1))
    d = ImageDraw.Draw(grad)
    n = w if horizontal else h
    for i in range(n):
        t = i / max(n - 1, 1)
        c = tuple(int(top[j] + (bottom[j] - top[j]) * t) for j in range(3))
        if horizontal:
            d.point((i, 0), fill=c)
        else:
            d.point((0, i), fill=c)
    return grad.resize((w, h))

def radial_glow(img, center, radius, color, alpha=90):
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(glow)
    d.ellipse([center[0]-radius, center[1]-radius, center[0]+radius, center[1]+radius],
              fill=color + (alpha,))
    glow = glow.filter(ImageFilter.GaussianBlur(radius // 2))
    img.alpha_composite(glow)

def deco_circles(img, w, h):
    """subtle gold ring decorations"""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.arc([w-260, -180, w+180, 260], 90, 300, fill=GOLD + (46,), width=26)
    d.arc([-200, h-240, 220, h+200], 260, 80, fill=GOLD + (36,), width=22)
    d.ellipse([w-150, h-260, w-10, h-120], outline=GREEN_BR + (50,), width=10)
    img.alpha_composite(layer)

def bg_navy(w, h, glow_xy=None):
    img = vgrad((w, h), NAVY, NAVY_DEEP).convert("RGBA")
    if glow_xy:
        radial_glow(img, glow_xy, int(w*0.55), (30, 60, 140), 110)
    deco_circles(img, w, h)
    return img

def shadow_rrect(img, box, radius, fill, shadow_alpha=110, shadow_blur=22, shadow_dy=10, outline=None, outline_w=0):
    x0, y0, x1, y1 = box
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([x0, y0+shadow_dy, x1, y1+shadow_dy], radius, fill=(0, 0, 0, shadow_alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(shadow_blur))
    img.alpha_composite(sh)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(box, radius, fill=fill, outline=outline, width=outline_w)

def gold_pill(img, box, fill=GOLD, radius=None):
    x0, y0, x1, y1 = box
    r = radius if radius is not None else (y1 - y0) // 2
    shadow_rrect(img, box, r, fill, shadow_alpha=90, shadow_blur=14, shadow_dy=6)
    # top highlight: a soft lighter band on the upper half, drawn as a real fill.
    # (the old call passed fill=None, and this Pillow draws a 1px outline anyway,
    #  which printed a light line straight through the pill text)
    hl = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(hl).rounded_rectangle([x0 + 5, y0 + 5, x1 - 5, (y0 + y1) // 2], max(r - 4, 2),
                                         fill=(255, 255, 255, 22))
    if img.mode == "RGBA":
        img.alpha_composite(hl)
    else:
        img.paste(Image.alpha_composite(img.convert("RGBA"), hl).convert("RGB"), (0, 0))

def logo_chip(img, cx, cy, d=128, ring=GOLD, ring_w=5):
    """logo pasted in a white circular chip"""
    logo = Image.open(LOGO_PATH).convert("RGB")
    # crop to the circle: logo image is square with circular logo
    side = min(logo.size)
    logo = logo.crop(((logo.width-side)//2, (logo.height-side)//2,
                      (logo.width+side)//2, (logo.height+side)//2)).resize((d, d), Image.LANCZOS)
    mask = Image.new("L", (d, d), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([0, 0, d, d], fill=255)
    chip = Image.new("RGBA", (d, d), (255, 255, 255, 255))
    chip.paste(logo, (0, 0))
    img.paste(chip, (cx - d//2, cy - d//2), mask)
    dr = ImageDraw.Draw(img)
    dr.ellipse([cx-d//2-ring_w, cy-d//2-ring_w, cx+d//2+ring_w, cy+d//2+ring_w],
               outline=ring, width=ring_w)

# ---------- icons (line style, drawn) ----------
def icon_dollar(d, cx, cy, r, color=GOLD, lw=None):
    lw = lw or max(4, r//7)
    d.ellipse([cx-r, cy-r, cx+r, cy+r], outline=color, width=lw)
    fnt = font(int(r*1.25), "ExtraBold")
    d.text((cx, cy - r*0.08), "$", font=fnt, fill=color, anchor="mm")

def icon_riyal(d, cx, cy, r, color=GOLD, lw=None):
    lw = lw or max(4, r//7)
    d.ellipse([cx-r, cy-r, cx+r, cy+r], outline=color, width=lw)
    fnt = font(int(r*0.62), "ExtraBold")
    d.text((cx, cy - r*0.06), "ر.س", font=fnt, fill=color, anchor="mm")

def icon_goldbars(d, cx, cy, w, color=GOLD):
    h = w * 0.30
    y0 = cy + h*0.15
    # bottom bar (trapezoid)
    d.polygon([(cx-w*0.62, y0), (cx+w*0.62, y0), (cx+w*0.48, y0-h), (cx-w*0.48, y0-h)], fill=color)
    # top bar
    d.polygon([(cx-w*0.34, y0-h*1.15), (cx+w*0.34, y0-h*1.15), (cx+w*0.24, y0-h*2.05), (cx-w*0.24, y0-h*2.05)], fill=color)

def icon_chart(d, cx, cy, s, color=GREEN_BR, lw=None):
    lw = lw or max(5, s//9)
    pts = [(cx-s, cy+s*0.6), (cx-s*0.35, cy), (cx+s*0.1, cy+s*0.3), (cx+s, cy-s*0.6)]
    d.line(pts, fill=color, width=lw, joint="curve")
    # arrowhead
    ex, ey = pts[-1]
    d.polygon([(ex, ey), (ex-s*0.34, ey+s*0.05), (ex-s*0.06, ey+s*0.34)], fill=color)

def icon_medal(img, cx, cy, r, color, ribbon=RED_SOFT, label=None):
    d = ImageDraw.Draw(img)
    rw = r*0.42
    d.polygon([(cx-rw, cy-r*1.5), (cx-r*0.1, cy-r*0.5), (cx-r*0.55, cy-r*0.42), (cx-r*1.1, cy-r*1.35)], fill=ribbon)
    d.polygon([(cx+rw, cy-r*1.5), (cx+r*0.1, cy-r*0.5), (cx+r*0.55, cy-r*0.42), (cx+r*1.1, cy-r*1.35)], fill=ribbon)
    # medal disc with gradient feel
    d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=color)
    d.ellipse([cx-r*0.78, cy-r*0.78, cx+r*0.78, cy+r*0.78], outline=(255,255,255), width=max(3, r//12))
    if label:
        d.text((cx, cy - r*0.05), label, font=font(int(r*0.9), "Black"), fill=NAVY_DEEP, anchor="mm")

def icon_up(d, cx, cy, s, color):
    d.polygon([(cx, cy-s), (cx+s*0.8, cy+s*0.5), (cx+s*0.3, cy+s*0.5), (cx+s*0.3, cy+s),
               (cx-s*0.3, cy+s), (cx-s*0.3, cy+s*0.5), (cx-s*0.8, cy+s*0.5)], fill=color)

def icon_down(d, cx, cy, s, color):
    d.polygon([(cx, cy+s), (cx+s*0.8, cy-s*0.5), (cx+s*0.3, cy-s*0.5), (cx+s*0.3, cy-s),
               (cx-s*0.3, cy-s), (cx-s*0.3, cy-s*0.5), (cx-s*0.8, cy-s*0.5)], fill=color)

def icon_flat(d, cx, cy, s, color):
    d.rounded_rectangle([cx-s, cy-s*0.22, cx+s, cy+s*0.22], s*0.2, fill=color)

def footer_bar(img, w, h, note="جميع الأسعار استرشادية", link="t.me/riyalkum"):
    d = ImageDraw.Draw(img)
    y = h - 88
    d.line([MARGIN, y, w - MARGIN, y], fill=GOLD_DARK + (140,), width=3)
    text(d, (w - MARGIN, y + 52), note, 30, "SemiBold", fill=MUTED, anchor="rs")
    text(d, (MARGIN, y + 52), link, 34, "ExtraBold", fill=GOLD, anchor="ls", direction="ltr")

def header_strip(img, w, title, sub=None, logo_d=120):
    """top strip: logo right, title next to it, gold underline accent"""
    d = ImageDraw.Draw(img)
    logo_chip(img, w - MARGIN - logo_d//2, MARGIN + logo_d//2, d=logo_d)
    tx = w - MARGIN - logo_d - 30
    text(d, (tx, MARGIN + 28), title, 52, "Black", fill=WHITE, anchor="ra")
    if sub:
        text(d, (tx, MARGIN + 96), sub, 32, "SemiBold", fill=GOLD_SOFT, anchor="ra")
    return MARGIN + logo_d + 40  # bottom y of header
