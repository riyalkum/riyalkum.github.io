# -*- coding: utf-8 -*-
"""t11 gold by weight: 21K price for 5/10/20/50 g, simple multiplication of the rates.json gram price."""
import json, os
from PIL import ImageDraw
import gen
from gen import *

def f(n): return f"{n:,}"

def t11():
    R = json.load(open(os.path.join(BASE, "..", "rates.json"), encoding="utf-8"))
    a, s = R["gold"]["aden"]["k21"], R["gold"]["sanaa"]["k21"]
    w = h = 1080
    img = bg_navy(w, h, glow_xy=(w//2, 260))
    d = ImageDraw.Draw(img)
    header_strip(img, w, "ذهب عيار 21 بالوزن", "كم يكلف؟ حساب من سعر الجرام")
    # the hijri suffix makes the date line longer; 22pt keeps it clear of the title on this layout
    text(d, (MARGIN, 92), " · ".join(gen.DATE_LINE.split(" · ")[:2]), 22, "SemiBold", fill=MUTED, anchor="la")
    top, rh = 300, 92
    box = (MARGIN, top, w - MARGIN, top + rh*5 + 40)
    shadow_rrect(img, box, 26, NAVY_CARD)
    cols = [w - MARGIN - 60, w//2 + 90, w//2 - 190]
    for x, lbl in zip(cols, ["الوزن", "عدن", "صنعاء"]):
        text(d, (x, top + 46), lbl, 30, "SemiBold", fill=MUTED, anchor="rm")
    for i, g in enumerate([5, 10, 20, 50]):
        y = top + 46 + rh*(i+1)
        text(d, (cols[0], y), f"{g} جرام", 40, "Bold", fill=WHITE, anchor="rm")
        text(d, (cols[1], y), f(a*g), 42, "Black", fill=GOLD, anchor="rm", direction="ltr")
        text(d, (cols[2], y), f(s*g), 42, "Black", fill=WHITE, anchor="rm", direction="ltr")
    text(d, (w//2, top + rh*5 + 90), f"سعر الجرام: عدن {f(a)} · صنعاء {f(s)} ريال", 32, "SemiBold", fill=GOLD_SOFT, anchor="mm")
    text(d, (w//2, top + rh*5 + 140), "ذهب خام بلا مصنعية، والمصنعية تختلف من محل لآخر", 28, "SemiBold", fill=MUTED, anchor="mm")
    footer_bar(img, w, h)
    img.convert("RGB").save(f"{OUT}/t11_gold_weights.png")

if __name__ == "__main__":
    t11(); print("ok")
