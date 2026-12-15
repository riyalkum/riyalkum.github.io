# -*- coding: utf-8 -*-
"""t10 weekly recap: USD sell, Aden vs Sanaa, from ../rates-history.json (real data only)."""
import json, datetime, os
from PIL import ImageDraw
import gen
from gen import *

DAYS = ["\u0627\u0644\u0627\u062b\u0646\u064a\u0646","\u0627\u0644\u062b\u0644\u0627\u062b\u0627\u0621","\u0627\u0644\u0623\u0631\u0628\u0639\u0627\u0621","\u0627\u0644\u062e\u0645\u064a\u0633","\u0627\u0644\u062c\u0645\u0639\u0629","\u0627\u0644\u0633\u0628\u062a","\u0627\u0644\u0623\u062d\u062f"]
def f(n): return f"{n:,}"

def t10_weekly():
    hist = json.load(open(os.environ.get("HIST") or os.path.join(BASE, "..", "rates-history.json"), encoding="utf-8"))[-6:]
    w = h = 1080
    img = bg_navy(w, h, glow_xy=(w//2, 260))
    d = ImageDraw.Draw(img)
    header_strip(img, w, "حصاد الأسبوع", "الدولار (بيع) في عدن وصنعاء")
    text(d, (MARGIN, 96), " · ".join(gen.DATE_LINE.split(" · ")[:2]), 28, "SemiBold", fill=MUTED, anchor="la")
    a0, a1 = hist[0]["aden_usd_sell"], hist[-1]["aden_usd_sell"]
    s0, s1 = hist[0]["sanaa_usd_sell"], hist[-1]["sanaa_usd_sell"]
    pct = (a1 - a0) / a0 * 100
    _aden_line = f"عدن: {f(a0)}" if a0 == a1 else f"عدن: {f(a0)} إلى {f(a1)}"
    text(d, (w//2, 300), _aden_line, 60, "Black", fill=GOLD, anchor="mm")
    _MONTHS = ["يناير","فبراير","مارس","أبريل","مايو","يونيو","يوليو","أغسطس","سبتمبر","أكتوبر","نوفمبر","ديسمبر"]
    _y, _m, _dd = hist[0]["date"].split("-")
    since = f"{int(_dd)} {_MONTHS[int(_m)-1]}"
    if a1 == a0:
        line2 = f"بدون تغيير منذ {since}"
    else:
        line2 = f"{chr(1575)+'رتفاع' if a1>a0 else 'انخفاض'} {f(abs(a1-a0))} ريال منذ {since}"
    text(d, (w//2, 380), line2, 36, "ExtraBold", fill=WHITE, anchor="mm")
    _sanaa_line = f"صنعاء: {f(s0)}" if s0 == s1 else f"صنعاء: {f(s0)} إلى {f(s1)}"
    text(d, (w//2, 436), _sanaa_line, 32, "SemiBold", fill=GOLD_SOFT, anchor="mm")
    top, rh = 505, 58
    box = (MARGIN, top, w - MARGIN, top + rh*(len(hist)+1) + 24)
    shadow_rrect(img, box, 26, NAVY_CARD)
    cols = [w - MARGIN - 60, w//2 + 90, w//2 - 190]
    for x, lbl in zip(cols, ["اليوم", "عدن", "صنعاء"]):
        text(d, (x, top + 34), lbl, 28, "SemiBold", fill=MUTED, anchor="rm")
    for i, r in enumerate(hist):
        y = top + 34 + rh*(i+1)
        dt = datetime.date.fromisoformat(r["date"])
        last = i == len(hist) - 1
        text(d, (cols[0], y), f"{DAYS[dt.weekday()]} {dt.day}", 34, "Bold", fill=WHITE, anchor="rm")
        text(d, (cols[1], y), f(r["aden_usd_sell"]), 40, "Black", fill=GOLD if last else WHITE, anchor="rm", direction="ltr")
        text(d, (cols[2], y), f(r["sanaa_usd_sell"]), 40, "Black", fill=GOLD if last else WHITE, anchor="rm", direction="ltr")
    footer_bar(img, w, h)
    img.convert("RGB").save(f"{OUT}/t10_weekly.png")

if __name__ == "__main__":
    t10_weekly(); print("ok")
