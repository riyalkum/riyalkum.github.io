# -*- coding: utf-8 -*-
"""Build the social preview image (Open Graph) for riyalkum.github.io.

1200x630, the 1.91:1 shape link previews want. Deliberately carries no rates,
so it can never go stale: the daily numbers live on the page and in the cards.
Output: ../og.jpg in the site root.
"""
import os
from PIL import Image, ImageDraw, ImageFilter
from brand import (NAVY, NAVY_DEEP, NAVY_CARD, GOLD, GOLD_SOFT, GOLD_DARK, WHITE,
                   MUTED, OFFWHITE, GREEN_BR, font, text, vgrad, BASE, LOGO_PATH)

W, H = 1200, 630
MARGIN = 72

img = vgrad((W, H), (12, 30, 72), NAVY_DEEP)
d = ImageDraw.Draw(img, "RGBA")

# soft gold glow, bottom left, so the plate is not a flat field
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.ellipse((-260, H - 260, 460, H + 260), fill=(242, 185, 27, 34))
gd.ellipse((W - 300, -220, W + 220, 300), fill=(11, 122, 46, 26))
img = Image.alpha_composite(img.convert("RGBA"), glow.filter(ImageFilter.GaussianBlur(90))).convert("RGB")
d = ImageDraw.Draw(img, "RGBA")

# ---- logo coin, left side ----
coin = 268
cx, cy = MARGIN + coin // 2, H // 2 - 6
d.ellipse((cx - coin // 2 - 14, cy - coin // 2 - 14, cx + coin // 2 + 14, cy + coin // 2 + 14),
          outline=(242, 185, 27, 70), width=3)
try:
    logo = Image.open(LOGO_PATH).convert("RGB")
    logo = logo.resize((coin, coin), Image.LANCZOS)
    mask = Image.new("L", (coin, coin), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, coin, coin), fill=255)
    ring = ImageDraw.Draw(img)
    ring.ellipse((cx - coin // 2 - 7, cy - coin // 2 - 7, cx + coin // 2 + 7, cy + coin // 2 + 7),
                 fill=GOLD)
    img.paste(logo, (cx - coin // 2, cy - coin // 2), mask)
except Exception as e:
    print("logo skipped:", e)

# ---- text block, right aligned ----
right = W - MARGIN
text(d, (right, 126), "ريالكم", 104, "Black", fill=GOLD, anchor="ra")
text(d, (right, 292), "أسعار الصرف والذهب اليوم في اليمن", 42, "ExtraBold", fill=WHITE, anchor="ra")
text(d, (right, 366), "صنعاء وعدن — تحديث يومي", 31, "Bold", fill=OFFWHITE, anchor="ra")

# ---- handle pill, bottom right ----
pill_w, pill_h = 392, 76
px2, py1 = right, 478
px1, py2 = px2 - pill_w, py1 + pill_h
d.rounded_rectangle((px1, py1, px2, py2), radius=pill_h // 2, fill=GOLD)
text(d, ((px1 + px2) // 2, (py1 + py2) // 2), "t.me/riyalkum", 40, "Black",
     fill=(10, 22, 52), anchor="mm", direction="ltr")

out = os.path.join(BASE, "..", "og.jpg")
img.save(out, quality=92, optimize=True)
print("written:", os.path.abspath(out), os.path.getsize(out), "bytes")
