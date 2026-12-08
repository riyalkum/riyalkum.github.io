# -*- coding: utf-8 -*-
"""t12 SAR to YER quick table at the buy rate (what a money changer pays for your riyals), from rates.json."""
import json, os
from PIL import ImageDraw
import gen
from gen import *

def f(n): return f"{int(round(n)):,}"

def t12():
    R = json.load(open(os.path.join(BASE, "..", "rates.json"), encoding="utf-8"))
    a, s = R["aden"]["sar"]["buy"], R["sanaa"]["sar"]["buy"]
    w = h = 1080
    img = bg_navy(w, h, glow_xy=(w//2, 260))
    d = ImageDraw.Draw(img)
    header_strip(img, w, "حوالتك بالريال السعودي", "كم تساوي بالريال اليمني؟ (المبلغ بالريال السعودي)")
    text(d, (MARGIN, 60), gen.DATE_LINE.split(" · ")[0], 28, "SemiBold", fill=MUTED, anchor="la")
    top, rh = 300, 92
    box = (MARGIN, top, w - MARGIN, top + rh*5 + 40)
    shadow_rrect(img, box, 26, NAVY_CARD)
    cols = [w - MARGIN - 60, w//2 + 90, w//2 - 190]
    for x, lbl in zip(cols, ["المبلغ", "عدن", "صنعاء"]):
        text(d, (x, top + 46), lbl, 30, "SemiBold", fill=MUTED, anchor="rm")
    for i, g in enumerate([100, 500, 1000, 2000]):
        y = top + 46 + rh*(i+1)
        text(d, (cols[0], y), f"{f(g)} ريال", 38, "Bold", fill=WHITE, anchor="rm")
        text(d, (cols[1], y), f(a*g), 42, "Black", fill=GOLD, anchor="rm", direction="ltr")
        text(d, (cols[2], y), f(s*g), 42, "Black", fill=WHITE, anchor="rm", direction="ltr")
    text(d, (w//2, top + rh*5 + 90), f"بسعر الشراء: عدن {a:g} · صنعاء {s:g} ريال", 32, "SemiBold", fill=GOLD_SOFT, anchor="mm")
    text(d, (w//2, top + rh*5 + 140), "الصراف يحدد سعره وقت الاستلام، والحساب تقريبي", 28, "SemiBold", fill=MUTED, anchor="mm")
    footer_bar(img, w, h)
    img.convert("RGB").save(f"{OUT}/t12_sar_table.png")

if __name__ == "__main__":
    t12(); print("ok")
