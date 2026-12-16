# -*- coding: utf-8 -*-
"""Generate the 6 Riyalkum social templates."""
from PIL import Image, ImageDraw
from brand import *

OUT = os.path.join(BASE, "out")
os.makedirs(OUT, exist_ok=True)

# ---- sample placeholder data (publisher replaces with real rates.json values) ----
DATE_LINE   = "الاثنين ٣٠ نوفمبر ٢٠٢٦ · تحديث ٧:١٥ صباحاً"
HOOK        = "الفرق بين صنعاء وعدن اليوم: 1,036 ريال للدولار"
USD = {"sanaa": ("1,492", "1,505"), "aden": ("2,528", "2,541")}
SAR = {"sanaa": ("398",   "401"),   "aden": ("673",   "676")}
G21 = {"sanaa": "174,500", "aden": "296,800"}
G18 = {"sanaa": "149,600", "aden": "254,400"}
OUNCE = "4,182"

# ---- live data: read ../rates.json when present (falls back to placeholders above) ----
import json, datetime
_AR_DAYS = ["\u0627\u0644\u0627\u062b\u0646\u064a\u0646","\u0627\u0644\u062b\u0644\u0627\u062b\u0627\u0621","\u0627\u0644\u0623\u0631\u0628\u0639\u0627\u0621","\u0627\u0644\u062e\u0645\u064a\u0633","\u0627\u0644\u062c\u0645\u0639\u0629","\u0627\u0644\u0633\u0628\u062a","\u0627\u0644\u0623\u062d\u062f"]
_AR_MONTHS = ["\u064a\u0646\u0627\u064a\u0631","\u0641\u0628\u0631\u0627\u064a\u0631","\u0645\u0627\u0631\u0633","\u0623\u0628\u0631\u064a\u0644","\u0645\u0627\u064a\u0648","\u064a\u0648\u0646\u064a\u0648","\u064a\u0648\u0644\u064a\u0648","\u0623\u063a\u0633\u0637\u0633","\u0633\u0628\u062a\u0645\u0628\u0631","\u0623\u0643\u062a\u0648\u0628\u0631","\u0646\u0648\u0641\u0645\u0628\u0631","\u062f\u064a\u0633\u0645\u0628\u0631"]
def _ar_digits(s):
    return "".join("\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669"[int(c)] if c.isdigit() else c for c in s)
def _fmt(n):
    s = f"{float(n):,.2f}".rstrip("0").rstrip(".")
    return s
def _fmt_sar(n):
    # Saudi riyal on cards: match the site. Whole rates print whole, fractional rates keep two decimals.
    x = float(n)
    return f"{x:,.2f}" if x != int(x) else f"{int(x):,}"
GOLD_BASIS = ""   # e.g. "3,736$ — 18:35": ounce basis printed on the card face when set
ADEN_STALE_NOTE = ""   # e.g. "عدن: قراءة ١٥ ديسمبر": set when the Aden figures are not today's read
GAP = "1,036"
ADEN_USD_SELL = "2,541"
SANAA_USD_SELL = "1,505"
RATES_LIVE = False
try:
    with open(os.path.join(BASE, "..", "rates.json"), encoding="utf-8") as _f:
        _R = json.load(_f)
    USD = {"sanaa": (_fmt(_R["sanaa"]["usd"]["buy"]), _fmt(_R["sanaa"]["usd"]["sell"])),
           "aden":  (_fmt(_R["aden"]["usd"]["buy"]),  _fmt(_R["aden"]["usd"]["sell"]))}
    SAR = {"sanaa": (_fmt_sar(_R["sanaa"]["sar"]["buy"]), _fmt_sar(_R["sanaa"]["sar"]["sell"])),
           "aden":  (_fmt_sar(_R["aden"]["sar"]["buy"]),  _fmt_sar(_R["aden"]["sar"]["sell"]))}
    G21 = {"sanaa": _fmt(_R["gold"]["sanaa"]["k21"]), "aden": _fmt(_R["gold"]["aden"]["k21"])}
    G18 = {"sanaa": _fmt(_R["gold"]["sanaa"]["k18"]), "aden": _fmt(_R["gold"]["aden"]["k18"])}
    OUNCE = _fmt(_R["gold"]["oz_usd"])
    _d = datetime.date.fromisoformat(_R["date"])
    DATE_LINE = _ar_digits(f"{_AR_DAYS[_d.weekday()]} {_d.day} {_AR_MONTHS[_d.month-1]} {_d.year}")
    # Hijri date: read from rates.json only, never computed here.
    _hj = (_R.get("hijri") or {}).get("ar")
    if not _hj:
        raise SystemExit("rates.json has no hijri.ar — refusing to render a card without the Hijri date")
    DATE_LINE = DATE_LINE + " \u00b7 " + _hj
    if _R.get("aden_label") and _AR_DAYS[_d.weekday()] not in _R["aden_label"]:
        _full = DATE_LINE + " \u00b7 " + _R["aden_label"]
        # breathing room: the label suffix joins the date line only if it fits the header zone
        _probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))
        if text_size(_probe, _full, 28, "SemiBold")[0] <= 380:
            DATE_LINE = _full
    GAP = _fmt(_R["aden"]["usd"]["sell"] - _R["sanaa"]["usd"]["sell"])
    HOOK = _R.get("hook") or f"\u0627\u0644\u0641\u0631\u0642 \u0628\u064a\u0646 \u0635\u0646\u0639\u0627\u0621 \u0648\u0639\u062f\u0646 \u0627\u0644\u064a\u0648\u0645: {GAP} \u0631\u064a\u0627\u0644 \u0644\u0644\u062f\u0648\u0644\u0627\u0631"
    # arrows are tofu in the brand font; speak them instead
    HOOK = HOOK.replace("↑", "يرتفع").replace("↓", "يهبط")
    ADEN_USD_SELL = _fmt(_R["aden"]["usd"]["sell"])
    SANAA_USD_SELL = _fmt(_R["sanaa"]["usd"]["sell"])
    RATES_LIVE = True
except Exception:
    pass

# question-of-the-day follows the day's story
Q_LINE = "\u0627\u0644\u062f\u0648\u0644\u0627\u0631 \u0641\u064a \u0639\u062f\u0646 \u0646\u0647\u0627\u064a\u0629 \u0627\u0644\u0623\u0633\u0628\u0648\u0639"
Q_VALUE = ADEN_USD_SELL
CMP_SUB = "\u0641\u064a \u0633\u0639\u0631 \u0627\u0644\u062f\u0648\u0644\u0627\u0631 \u0627\u0644\u064a\u0648\u0645"
CMP_GAP = GAP
CMP_SANAA = SANAA_USD_SELL
CMP_ADEN = ADEN_USD_SELL
CMP_UNIT = "\u0631\u064a\u0627\u0644 \u0644\u0643\u0644 \u062f\u0648\u0644\u0627\u0631"
try:
    if _R.get("hook_type") == "sar_jump":
        Q_LINE = "\u0627\u0644\u0633\u0639\u0648\u062f\u064a \u0641\u064a \u0639\u062f\u0646 \u0646\u0647\u0627\u064a\u0629 \u0627\u0644\u0623\u0633\u0628\u0648\u0639"
        Q_VALUE = _fmt_sar(_R["aden"]["sar"]["sell"])
        CMP_SUB = "\u0641\u064a \u0633\u0639\u0631 \u0627\u0644\u0633\u0639\u0648\u062f\u064a \u0627\u0644\u064a\u0648\u0645"
        CMP_GAP = f"{int(round(_R['aden']['sar']['sell'] - _R['sanaa']['sar']['sell'])):,}"
        CMP_SANAA = _fmt_sar(_R["sanaa"]["sar"]["sell"])
        CMP_ADEN = _fmt_sar(_R["aden"]["sar"]["sell"])
        CMP_UNIT = "\u0631\u064a\u0627\u0644 \u0644\u0643\u0644 \u0633\u0639\u0648\u062f\u064a"
except Exception:
    pass


def currency_block(d, img, box, name, icon_fn, buy, sell):
    """one currency section inside a city card: icon+name, then شراء/بيع columns"""
    x0, y0, x1, y1 = box
    cw = x1 - x0
    # name row (right aligned icon + name)
    icon_fn(d, x1 - 34, y0 + 32, 24)
    text(d, (x1 - 72, y0 + 32), name, 34, "ExtraBold", fill=WHITE, anchor="rm")
    # divider
    d.line([x0 + 20, y0 + 70, x1 - 20, y0 + 70], fill=(255, 255, 255, 40), width=2)
    # columns: بيع on left, شراء on right (RTL reading)
    col_y = y0 + 92
    half = cw // 2
    for i, (lbl, val, col) in enumerate((("شراء", buy, GREEN_BR), ("بيع", sell, GOLD))):
        cx = x1 - half // 2 - i * half
        text(d, (cx, col_y), lbl, 26, "SemiBold", fill=MUTED, anchor="mm")
        text(d, (cx, col_y + 50), val, 52, "Black", fill=col, anchor="mm")


def city_card(img, box, city, usd, sar):
    x0, y0, x1, y1 = box
    shadow_rrect(img, box, 28, NAVY_CARD)
    d = ImageDraw.Draw(img)
    # city pill centered at top
    pw = 210
    gold_pill(img, ((x0 + x1)//2 - pw//2, y0 - 26, (x0 + x1)//2 + pw//2, y0 + 30))
    text(d, ((x0 + x1)//2, y0 + 2), city, 36, "Black", fill=NAVY_DEEP, anchor="mm")
    inner = (x0 + 18, y0 + 42, x1 - 18, y1 - 18)
    mid = (inner[1] + inner[3]) // 2
    currency_block(d, img, (inner[0], inner[1], inner[2], mid - 8), "دولار أمريكي", icon_dollar, usd[0], usd[1])
    currency_block(d, img, (inner[0], mid + 16, inner[2], inner[3]), "ريال سعودي", icon_riyal, sar[0], sar[1])


def gold_strip(img, w, y, h=150):
    d = ImageDraw.Draw(img)
    box = (MARGIN, y, w - MARGIN, y + h)
    shadow_rrect(img, box, 24, GREEN)
    icon_goldbars(d, w - MARGIN - 62, y + h//2, 40, color=GOLD_SOFT)
    text(d, (w - MARGIN - 118, y + h//2 - 26), "الذهب عيار 21", 36, "ExtraBold", fill=WHITE, anchor="rm")
    text(d, (w - MARGIN - 118, y + h//2 + 22), "سعر الجرام", 24, "SemiBold", fill=(200, 235, 210), anchor="rm")
    # two cities: عدن | صنعاء — right label zone ends at w-MARGIN-300
    zone_r = w - MARGIN - 310
    half = (zone_r - MARGIN) // 2
    cx_sanaa = zone_r - half // 2
    cx_aden = MARGIN + half // 2
    text(d, (cx_aden, y + h//2 - 26), G21["aden"], 44, "Black", fill=GOLD_SOFT, anchor="mm")
    text(d, (cx_aden, y + h//2 + 28), "عدن", 26, "SemiBold", fill=WHITE, anchor="mm")
    d.line([zone_r - half, y + 30, zone_r - half, y + h - 30], fill=(255, 255, 255, 60), width=2)
    text(d, (cx_sanaa, y + h//2 - 26), G21["sanaa"], 44, "Black", fill=WHITE, anchor="mm")
    text(d, (cx_sanaa, y + h//2 + 28), "صنعاء", 26, "SemiBold", fill=GOLD_SOFT, anchor="mm")


def hook_pill(img, w, y, s, h=64):
    d = ImageDraw.Draw(img)
    gold_pill(img, (MARGIN, y, w - MARGIN, y + h))
    text(d, ((w)//2, y + h//2), s, 32, "ExtraBold", fill=NAVY_DEEP, anchor="mm")


# ================= 1. daily square =================
def t1_daily():
    w = h = 1080
    img = bg_navy(w, h, glow_xy=(w - 150, 120))
    d = ImageDraw.Draw(img)
    header_strip(img, w, "نشرة ريالكم اليومية", "أسعار الصرف والذهب")
    text(d, (MARGIN, MARGIN + 40), DATE_LINE, 28, "SemiBold", fill=MUTED, anchor="lm")
    hook_pill(img, w, 232, HOOK)
    cw = (w - 2*MARGIN - 28) // 2
    top = 340
    ch = 440
    city_card(img, (w - MARGIN - cw, top, w - MARGIN, top + ch), "صنعاء", USD["sanaa"], SAR["sanaa"])
    city_card(img, (MARGIN, top, MARGIN + cw, top + ch), "عدن", USD["aden"], SAR["aden"])
    gold_strip(img, w, top + ch + 50, h=140)
    _basis = (f"الأونصة {GOLD_BASIS} · " if GOLD_BASIS else "")
    _tail = ADEN_STALE_NOTE or "جميع الأسعار استرشادية"
    footer_bar(img, w, h, note=_basis + _tail)
    img.convert("RGB").save(f"{OUT}/t1_daily_square.png")
    return img

# ================= 2. story =================
def t2_story():
    w, h = 1080, 1920
    img = bg_navy(w, h, glow_xy=(w//2, 300))
    d = ImageDraw.Draw(img)
    # centered big logo
    logo_chip(img, w//2, 180, d=170)
    text(d, (w//2, 306), "نشرة ريالكم اليومية", 68, "Black", fill=WHITE, anchor="mm")
    text(d, (w//2, 370), "أسعار الصرف والذهب في اليمن", 38, "SemiBold", fill=GOLD_SOFT, anchor="mm")
    text(d, (w//2, 424), DATE_LINE, 28, "SemiBold", fill=MUTED, anchor="mm")
    hook_pill(img, w, 484, HOOK, h=76)
    top = 616
    ch = 420
    city_card(img, (MARGIN, top, w - MARGIN, top + ch), "صنعاء", USD["sanaa"], SAR["sanaa"])
    city_card(img, (MARGIN, top + ch + 56, w - MARGIN, top + 2*ch + 56), "عدن", USD["aden"], SAR["aden"])
    gold_strip(img, w, top + 2*ch + 76, h=136)
    # disclaimer right under the gold strip, then CTA owns the bottom
    _basis = (f"الأونصة {GOLD_BASIS} · " if GOLD_BASIS else "")
    text(d, (w//2, top + 2*ch + 76 + 136 + 40), _basis + "جميع الأسعار استرشادية", 24, "SemiBold", fill=MUTED, anchor="mm")
    y = top + 2*ch + 76 + 136 + 96
    text(d, (w//2, y), "تابع النشرة يومياً", 40, "ExtraBold", fill=WHITE, anchor="mm")
    pw = 430
    gold_pill(img, (w//2 - pw//2, y + 38, w//2 + pw//2, y + 38 + 74))
    text(d, (w//2, y + 38 + 37), "t.me/riyalkum", 44, "Black", fill=NAVY_DEEP, anchor="mm", direction="ltr")
    img.convert("RGB").save(f"{OUT}/t2_story.png")
    return img

# ================= 3. gold focus =================
def t3_gold():
    w = h = 1080
    img = bg_navy(w, h, glow_xy=(w//2, 420))
    d = ImageDraw.Draw(img)
    header_strip(img, w, "أسعار الذهب اليوم", "السوق العالمي والمحلي")
    text(d, (MARGIN, MARGIN + 40), DATE_LINE, 28, "SemiBold", fill=MUTED, anchor="lm")
    # world ounce hero
    cy = 470
    icon_goldbars(d, w//2, cy - 130, 90)
    _t = (" · قراءة " + GOLD_BASIS.split("—")[-1].strip()) if GOLD_BASIS else ""
    text(d, (w//2, cy), "الأونصة عالمياً" + _t, 40, "SemiBold", fill=GOLD_SOFT, anchor="mm")
    text(d, (w//2, cy + 96), "$" + OUNCE, 120, "Black", fill=GOLD, anchor="mm", direction="ltr")
    # local rows card
    box = (MARGIN, 660, w - MARGIN, 966)
    shadow_rrect(img, box, 28, NAVY_CARD)
    d = ImageDraw.Draw(img)
    text(d, (w - MARGIN - 36, 716), "سعر الجرام محلياً", 38, "ExtraBold", fill=WHITE, anchor="rm")
    d.line([MARGIN + 36, 764, w - MARGIN - 36, 764], fill=(255, 255, 255, 40), width=2)
    # header row: cities
    cx_aden = MARGIN + 330
    cx_sanaa = MARGIN + 140
    text(d, (cx_aden, 812), "عدن", 30, "ExtraBold", fill=GOLD_SOFT, anchor="mm")
    text(d, (cx_sanaa, 812), "صنعاء", 30, "ExtraBold", fill=GOLD_SOFT, anchor="mm")
    d.line([MARGIN + 235, 800, MARGIN + 235, 946], fill=(255, 255, 255, 40), width=2)
    rows = [("عيار 21", G21, GOLD), ("عيار 18", G18, SILVER)]
    for i, (lbl, data, col) in enumerate(rows):
        y = 866 + i * 60
        d.ellipse([w - MARGIN - 52, y - 14, w - MARGIN - 24, y + 14], fill=col)
        text(d, (w - MARGIN - 70, y), lbl, 34, "ExtraBold", fill=WHITE, anchor="rm")
        text(d, (cx_aden, y), data["aden"], 40, "Black", fill=GOLD, anchor="mm")
        text(d, (cx_sanaa, y), data["sanaa"], 40, "Black", fill=WHITE, anchor="mm")
    footer_bar(img, w, h)
    img.convert("RGB").save(f"{OUT}/t3_gold.png")
    return img

# ================= 4. question of the day =================
def t4_question():
    w = h = 1080
    img = bg_navy(w, h, glow_xy=(w//2, 260))
    d = ImageDraw.Draw(img)
    header_strip(img, w, "سؤال اليوم", "شاركنا توقعك")
    text(d, (MARGIN, MARGIN + 40), DATE_LINE, 28, "SemiBold", fill=MUTED, anchor="lm")
    # big question
    text(d, (w//2, 330), "توقّعك؟", 110, "Black", fill=GOLD, anchor="mm")
    text(d, (w//2, 440), Q_LINE, 52, "ExtraBold", fill=WHITE, anchor="mm")
    text(d, (w//2, 510), Q_VALUE, 64, "Black", fill=MUTED, anchor="mm", direction="ltr")
    # three option pills
    opts = [("يرتفع", GREEN, icon_up), ("يثبت", GOLD, icon_flat), ("يهبط", RED_SOFT, icon_down)]
    bw, bh, gap = 292, 190, 24
    total = 3*bw + 2*gap
    x = w//2 + total//2 - bw
    y = 610
    for lbl, col, icn in opts:
        box = (x, y, x + bw, y + bh)
        shadow_rrect(img, box, 26, NAVY_CARD, outline=col, outline_w=4)
        icn(d, x + bw//2, y + 66, 26, col)
        text(d, (x + bw//2, y + 140), lbl, 40, "Black", fill=col, anchor="mm")
        x -= bw + gap
    # CTA
    text(d, (w//2, 856), "صوّت الآن وشوف توقع الناس", 40, "ExtraBold", fill=WHITE, anchor="mm")
    pw = 430
    gold_pill(img, (w//2 - pw//2, 894, w//2 + pw//2, 968))
    text(d, (w//2, 931), "t.me/riyalkum", 42, "Black", fill=NAVY_DEEP, anchor="mm", direction="ltr")
    footer_bar(img, w, h, note="تفاعل معنا يومياً")
    img.convert("RGB").save(f"{OUT}/t4_question.png")
    return img

# ================= 5. comparison / insight =================
def t5_compare():
    w = h = 1080
    img = bg_navy(w, h, glow_xy=(w - 160, 200))
    d = ImageDraw.Draw(img)
    header_strip(img, w, "معلومة اليوم", "اقرأ السوق بسرعة")
    text(d, (MARGIN, MARGIN + 40), DATE_LINE, 28, "SemiBold", fill=MUTED, anchor="lm")
    text(d, (w//2, 300), "الفرق بين صنعاء وعدن", 56, "ExtraBold", fill=WHITE, anchor="mm")
    text(d, (w//2, 364), CMP_SUB, 36, "SemiBold", fill=MUTED, anchor="mm")
    # hero number
    text(d, (w//2, 530), CMP_GAP, 200, "Black", fill=GOLD, anchor="mm", direction="ltr")
    text(d, (w//2, 660), CMP_UNIT, 44, "ExtraBold", fill=GOLD_SOFT, anchor="mm")
    # two city chips with arrow
    cw, chh, gap = 380, 130, 110
    x_right = w//2 + gap//2 + cw  # صنعاء on right
    y = 740
    for cx, city, val in ((x_right - cw//2, "صنعاء", CMP_SANAA), (w//2 - gap//2 - cw//2, "عدن", CMP_ADEN)):
        box = (cx - cw//2, y, cx + cw//2, y + chh)
        shadow_rrect(img, box, 24, NAVY_CARD)
        text(d, (cx, y + 40), city, 32, "ExtraBold", fill=WHITE, anchor="mm")
        text(d, (cx, y + 92), val, 48, "Black", fill=GOLD if city == "عدن" else WHITE, anchor="mm", direction="ltr")
    # double arrow between
    ax = w//2
    d.line([ax - 44, y + chh//2, ax + 44, y + chh//2], fill=GOLD, width=8)
    d.polygon([(ax + 44, y + chh//2 - 16), (ax + 44, y + chh//2 + 16), (ax + 68, y + chh//2)], fill=GOLD)
    d.polygon([(ax - 44, y + chh//2 - 16), (ax - 44, y + chh//2 + 16), (ax - 68, y + chh//2)], fill=GOLD)
    footer_bar(img, w, h)
    img.convert("RGB").save(f"{OUT}/t5_compare.png")
    return img

# ================= 6. contest =================
def t6_contest():
    w = h = 1080
    img = bg_navy(w, h, glow_xy=(w//2, 300))
    d = ImageDraw.Draw(img)
    header_strip(img, w, "مسابقة ريالكم", "جوائز قيمة للأوائل")
    text(d, (w//2, 268), "ادعُ أصدقاءك… واكسب معنا", 58, "Black", fill=WHITE, anchor="mm")
    # medals
    cy = 442
    icon_medal(img, w//2, cy, 92, GOLD, label="1")
    icon_medal(img, w//2 - 250, cy + 30, 72, SILVER, label="2")
    icon_medal(img, w//2 + 250, cy + 30, 72, BRONZE, label="3")
    text(d, (w//2, cy + 122), "جائزة المركز الأول", 30, "ExtraBold", fill=GOLD, anchor="mm")
    text(d, (w//2 - 250, cy + 134), "جائزة ثانية", 26, "ExtraBold", fill=SILVER, anchor="mm")
    text(d, (w//2 + 250, cy + 134), "جائزة ثالثة", 26, "ExtraBold", fill=BRONZE, anchor="mm")
    # steps (numbered pills, GFX-style)
    steps = [
        "خذ رابط الدعوة الخاص بك من البوت",
        "شاركه مع أصدقائك ومجموعاتك",
        "كل مشترك عن طريقك = نقطة… والأوائل يفوزون",
    ]
    y = 606
    for i, s in enumerate(steps, 1):
        box = (MARGIN, y, w - MARGIN, y + 82)
        shadow_rrect(img, box, 41, NAVY_CARD)
        # numbered gold pill at right
        px = w - MARGIN - 42
        d = ImageDraw.Draw(img)
        d.ellipse([px - 31, y + 41 - 31, px + 31, y + 41 + 31], fill=GOLD)
        text(d, (px, y + 38), str(i), 37, "Black", fill=NAVY_DEEP, anchor="mm", direction="ltr")
        text(d, (px - 50, y + 41), s, 30, "ExtraBold", fill=WHITE, anchor="rm")
        y += 110
    # CTA line (no pill, footer carries the link)
    text(d, (w//2, y + 16), "ابدأ الآن · التفاصيل كاملة في القناة", 32, "Black", fill=GOLD, anchor="mm")
    footer_bar(img, w, h, note="جوائز قيمة بانتظارك")
    img.convert("RGB").save(f"{OUT}/t6_contest.png")
    return img


# ================= 7. bot promo (evergreen, no rates data needed) =================
def t7_promo():
    w = h = 1080
    img = bg_navy(w, h, glow_xy=(w//2, 300))
    d = ImageDraw.Draw(img)
    logo_chip(img, w//2, 186, d=180)
    text(d, (w//2, 322), "بوت ريالكم", 74, "Black", fill=WHITE, anchor="mm")
    text(d, (w//2, 388), "كل أسعار الصرف والذهب في جيبك", 38, "SemiBold", fill=GOLD_SOFT, anchor="mm")
    feats = [
        ("سعر الدولار والريال السعودي في عدن وصنعاء", icon_dollar),
        ("أسعار الذهب عيار 21 و 18", icon_goldbars),
        ("حاسبة تحويل بين العملات", icon_chart),
        ("تنبيه يومي بالوقت اللي تختاره", lambda d, cx, cy, r: icon_up(d, cx, cy, r, GOLD)),
    ]
    y = 448
    for s, icn in feats:
        box = (MARGIN, y, w - MARGIN, y + 84)
        shadow_rrect(img, box, 42, NAVY_CARD)
        icn(d, w - MARGIN - 52, y + 42, 24)
        text(d, (w - MARGIN - 96, y + 42), s, 32, "ExtraBold", fill=WHITE, anchor="rm")
        y += 100
    text(d, (w//2, y + 16), "جرّبه الآن مجاناً على تليجرام", 38, "ExtraBold", fill=WHITE, anchor="mm")
    pw = 470
    gold_pill(img, (w//2 - pw//2, y + 58, w//2 + pw//2, y + 58 + 66))
    text(d, (w//2, y + 58 + 33), "@riyalkum_bot", 46, "Black", fill=NAVY_DEEP, anchor="mm", direction="ltr")
    footer_bar(img, w, h, note="قناة ريالكم على تليجرام")
    img.convert("RGB").save(f"{OUT}/t7_promo.png")
    return img


# ================= 8. breaking-move alert =================
# Parameters; defaults are PLACEHOLDERS — set real values before publishing.
ALERT = {"name": "الريال السعودي", "city": "عدن", "old": "000", "new": "000",
         "pct": "+0%", "dir": "up", "unit": "ريال (بيع)"}

def t8_alert():
    # pick up an optional rates.json "alert" block:
    # "alert": {"name": str, "city": str, "old": number, "new": number, "pct": str, "dir": "up"|"down", "unit": str}
    try:
        _a = _R.get("alert")
        if _a:
            for _k in ("name", "city", "pct", "dir", "unit"):
                if _k in _a:
                    ALERT[_k] = _a[_k]
            for _k in ("old", "new"):
                if _k in _a:
                    ALERT[_k] = _fmt(_a[_k])
    except Exception:
        pass
    w = h = 1080
    img = bg_navy(w, h, glow_xy=(w//2, 420))
    d = ImageDraw.Draw(img)
    header_strip(img, w, "تنبيه ريالكم", "حركة ملحوظة في السوق")
    text(d, (MARGIN, MARGIN + 40), DATE_LINE, 28, "SemiBold", fill=MUTED, anchor="lm")
    text(d, (w//2, 310), f'{ALERT["name"]} · {ALERT["city"]}', 54, "ExtraBold", fill=WHITE, anchor="mm")
    icon = icon_up if ALERT["dir"] == "up" else icon_down
    icon(d, w//2, 436, 52, GOLD)
    text(d, (w//2, 578), ALERT["new"], 190, "Black", fill=GOLD, anchor="mm", direction="ltr")
    text(d, (w//2, 706), ALERT["unit"], 40, "ExtraBold", fill=GOLD_SOFT, anchor="mm")
    box = (MARGIN, 764, w - MARGIN, 896)
    shadow_rrect(img, box, 26, NAVY_CARD)
    d = ImageDraw.Draw(img)
    text(d, (w//2, 810), f'كان {ALERT["old"]} أمس · أصبح {ALERT["new"]} اليوم', 40, "ExtraBold", fill=WHITE, anchor="mm")
    text(d, (w//2, 862), ALERT["pct"], 38, "Black", fill=GOLD, anchor="mm", direction="ltr")
    text(d, (w//2, 946), "تابع التحديثات أول بأول على القناة", 32, "SemiBold", fill=MUTED, anchor="mm")
    footer_bar(img, w, h)
    img.convert("RGB").save(f"{OUT}/t8_alert.png")
    return img


# ================= 9. whatsapp status (forward hook) =================
def t9_status():
    # 1080x1920 status card: today's rates + a built-in forward-to-a-friend hook
    w, h = 1080, 1920
    img = bg_navy(w, h, glow_xy=(w//2, 280))
    d = ImageDraw.Draw(img)
    logo_chip(img, w//2, 170, d=170)
    text(d, (w//2, 296), "نشرة ريالكم", 64, "Black", fill=WHITE, anchor="mm")
    text(d, (w//2, 356), DATE_LINE, 30, "SemiBold", fill=MUTED, anchor="mm")
    hook_pill(img, w, 420, HOOK, h=76)
    top = 540
    ch = 420
    city_card(img, (MARGIN, top, w - MARGIN, top + ch), "صنعاء", USD["sanaa"], SAR["sanaa"])
    city_card(img, (MARGIN, top + ch + 48, w - MARGIN, top + 2*ch + 48), "عدن", USD["aden"], SAR["aden"])
    gold_strip(img, w, top + 2*ch + 96, h=132)
    text(d, (w//2, top + 2*ch + 96 + 132 + 60), "عندك حد يسافر أو يستلم حوالة؟", 40, "ExtraBold", fill=WHITE, anchor="mm")
    text(d, (w//2, top + 2*ch + 96 + 132 + 112), "أرسلها له، تكفيه عن السؤال", 34, "SemiBold", fill=GOLD_SOFT, anchor="mm")
    pw = 430
    py = top + 2*ch + 96 + 132 + 152
    gold_pill(img, (w//2 - pw//2, py, w//2 + pw//2, py + 74))
    text(d, (w//2, py + 37), "t.me/riyalkum", 44, "Black", fill=NAVY_DEEP, anchor="mm", direction="ltr")
    text(d, (w//2, h - 34), "جميع الأسعار استرشادية", 24, "SemiBold", fill=MUTED, anchor="mm")
    img.convert("RGB").save(f"{OUT}/t9_status.png")
    return img


if __name__ == "__main__":
    t1_daily(); t2_story(); t3_gold(); t4_question(); t5_compare(); t6_contest(); t7_promo(); t8_alert(); t9_status()
    print("done:", os.listdir(OUT))
