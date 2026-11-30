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
GAP = "1,036"
ADEN_USD_SELL = "2,541"
SANAA_USD_SELL = "1,505"
RATES_LIVE = False
try:
    with open(os.path.join(BASE, "..", "rates.json"), encoding="utf-8") as _f:
        _R = json.load(_f)
    USD = {"sanaa": (_fmt(_R["sanaa"]["usd"]["buy"]), _fmt(_R["sanaa"]["usd"]["sell"])),
           "aden":  (_fmt(_R["aden"]["usd"]["buy"]),  _fmt(_R["aden"]["usd"]["sell"]))}
    SAR = {"sanaa": (_fmt(_R["sanaa"]["sar"]["buy"]), _fmt(_R["sanaa"]["sar"]["sell"])),
           "aden":  (_fmt(_R["aden"]["sar"]["buy"]),  _fmt(_R["aden"]["sar"]["sell"]))}
    G21 = {"sanaa": _fmt(_R["gold"]["sanaa"]["k21"]), "aden": _fmt(_R["gold"]["aden"]["k21"])}
    G18 = {"sanaa": _fmt(_R["gold"]["sanaa"]["k18"]), "aden": _fmt(_R["gold"]["aden"]["k18"])}
    OUNCE = _fmt(_R["gold"]["oz_usd"])
    _d = datetime.date.fromisoformat(_R["date"])
    DATE_LINE = _ar_digits(f"{_AR_DAYS[_d.weekday()]} {_d.day} {_AR_MONTHS[_d.month-1]} {_d.year}")
    if _R.get("aden_label") and _AR_DAYS[_d.weekday()] not in _R["aden_label"]:
        DATE_LINE += " \u00b7 " + _R["aden_label"]
    GAP = _fmt(_R["aden"]["usd"]["sell"] - _R["sanaa"]["usd"]["sell"])
    HOOK = f"\u0627\u0644\u0641\u0631\u0642 \u0628\u064a\u0646 \u0635\u0646\u0639\u0627\u0621 \u0648\u0639\u062f\u0646 \u0627\u0644\u064a\u0648\u0645: {GAP} \u0631\u064a\u0627\u0644 \u0644\u0644\u062f\u0648\u0644\u0627\u0631"
    ADEN_USD_SELL = _fmt(_R["aden"]["usd"]["sell"])
    SANAA_USD_SELL = _fmt(_R["sanaa"]["usd"]["sell"])
    RATES_LIVE = True
except Exception:
    pass


def currency_block(d, img, box, name, icon_fn, buy, sell):
    """one currency section inside a city card: icon+name, then شراء/بيع columns"""
    x0, y0, x1, y1 = box
    cw = x1 - x0
    # name row (right aligned icon + name)
    icon_fn(d, x1 - 34, y0 + 30, 24)
    text(d, (x1 - 72, y0 + 30), name, 34, "ExtraBold", fill=WHITE, anchor="rm")
    # divider
    d.line([x0 + 20, y0 + 66, x1 - 20, y0 + 66], fill=(255, 255, 255, 40), width=2)
    # columns: بيع on left, شراء on right (RTL reading)
    col_y = y0 + 84
    half = cw // 2
    for i, (lbl, val, col) in enumerate((("شراء", buy, GREEN_BR), ("بيع", sell, GOLD))):
        cx = x1 - half // 2 - i * half
        text(d, (cx, col_y), lbl, 26, "SemiBold", fill=MUTED, anchor="mm")
        text(d, (cx, col_y + 52), val, 56, "Black", fill=col, anchor="mm")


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
    currency_block(d, img, (inner[0], inner[1], inner[2], mid), "دولار أمريكي", icon_dollar, usd[0], usd[1])
    currency_block(d, img, (inner[0], mid + 8, inner[2], inner[3]), "ريال سعودي", icon_riyal, sar[0], sar[1])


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
    hook_pill(img, w, 250, HOOK)
    cw = (w - 2*MARGIN - 28) // 2
    top = 356
    ch = 440
    city_card(img, (w - MARGIN - cw, top, w - MARGIN, top + ch), "صنعاء", USD["sanaa"], SAR["sanaa"])
    city_card(img, (MARGIN, top, MARGIN + cw, top + ch), "عدن", USD["aden"], SAR["aden"])
    gold_strip(img, w, top + ch + 40)
    footer_bar(img, w, h)
    img.convert("RGB").save(f"{OUT}/t1_daily_square.png")
    return img

# ================= 2. story =================
def t2_story():
    w, h = 1080, 1920
    img = bg_navy(w, h, glow_xy=(w//2, 300))
    d = ImageDraw.Draw(img)
    # centered big logo
    logo_chip(img, w//2, 190, d=200)
    text(d, (w//2, 330), "نشرة ريالكم اليومية", 68, "Black", fill=WHITE, anchor="mm")
    text(d, (w//2, 396), "أسعار الصرف والذهب في اليمن", 38, "SemiBold", fill=GOLD_SOFT, anchor="mm")
    text(d, (w//2, 452), DATE_LINE, 28, "SemiBold", fill=MUTED, anchor="mm")
    hook_pill(img, w, 512, HOOK, h=76)
    top = 640
    ch = 380
    city_card(img, (MARGIN, top, w - MARGIN, top + ch), "صنعاء", USD["sanaa"], SAR["sanaa"])
    city_card(img, (MARGIN, top + ch + 56, w - MARGIN, top + 2*ch + 56), "عدن", USD["aden"], SAR["aden"])
    gold_strip(img, w, top + 2*ch + 116, h=160)
    # follow CTA
    y = top + 2*ch + 116 + 160 + 56
    text(d, (w//2, y), "تابع النشرة يومياً", 40, "ExtraBold", fill=WHITE, anchor="mm")
    pw = 430
    gold_pill(img, (w//2 - pw//2, y + 36, w//2 + pw//2, y + 112))
    text(d, (w//2, y + 74), "t.me/riyalkum", 44, "Black", fill=NAVY_DEEP, anchor="mm", direction="ltr")
    text(d, (w//2, h - 34), "جميع الأسعار استرشادية", 26, "SemiBold", fill=MUTED, anchor="mm")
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
    text(d, (w//2, cy), "الأونصة عالمياً", 40, "SemiBold", fill=GOLD_SOFT, anchor="mm")
    text(d, (w//2, cy + 96), "$" + OUNCE, 120, "Black", fill=GOLD, anchor="mm", direction="ltr")
    # local rows card
    box = (MARGIN, 640, w - MARGIN, 940)
    shadow_rrect(img, box, 28, NAVY_CARD)
    d = ImageDraw.Draw(img)
    text(d, (w - MARGIN - 36, 700), "سعر الجرام محلياً", 38, "ExtraBold", fill=WHITE, anchor="rm")
    d.line([MARGIN + 36, 750, w - MARGIN - 36, 750], fill=(255, 255, 255, 40), width=2)
    # header row: cities
    cx_aden = MARGIN + 330
    cx_sanaa = MARGIN + 140
    text(d, (cx_aden, 790), "عدن", 30, "ExtraBold", fill=GOLD_SOFT, anchor="mm")
    text(d, (cx_sanaa, 790), "صنعاء", 30, "ExtraBold", fill=GOLD_SOFT, anchor="mm")
    d.line([MARGIN + 235, 780, MARGIN + 235, 920], fill=(255, 255, 255, 40), width=2)
    rows = [("عيار 21", G21, GOLD), ("عيار 18", G18, SILVER)]
    for i, (lbl, data, col) in enumerate(rows):
        y = 850 + i * 52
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
    # big question
    text(d, (w//2, 330), "توقّعك؟", 110, "Black", fill=GOLD, anchor="mm")
    text(d, (w//2, 440), "الدولار في عدن نهاية الأسبوع", 52, "ExtraBold", fill=WHITE, anchor="mm")
    text(d, (w//2, 510), ADEN_USD_SELL, 64, "Black", fill=MUTED, anchor="mm", direction="ltr")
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
    text(d, (w//2, 872), "صوّت الآن وشوف توقع الناس", 40, "ExtraBold", fill=WHITE, anchor="mm")
    pw = 430
    gold_pill(img, (w//2 - pw//2, 910, w//2 + pw//2, 986))
    text(d, (w//2, 948), "t.me/riyalkum", 42, "Black", fill=NAVY_DEEP, anchor="mm", direction="ltr")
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
    text(d, (w//2, 364), "في سعر الدولار اليوم", 36, "SemiBold", fill=MUTED, anchor="mm")
    # hero number
    text(d, (w//2, 530), GAP, 200, "Black", fill=GOLD, anchor="mm", direction="ltr")
    text(d, (w//2, 660), "ريال لكل دولار", 44, "ExtraBold", fill=GOLD_SOFT, anchor="mm")
    # two city chips with arrow
    cw, chh, gap = 380, 130, 110
    x_right = w//2 + gap//2 + cw  # صنعاء on right
    y = 740
    for cx, city, val in ((x_right - cw//2, "صنعاء", SANAA_USD_SELL), (w//2 - gap//2 - cw//2, "عدن", ADEN_USD_SELL)):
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
    cy = 450
    icon_medal(img, w//2, cy, 92, GOLD, label="1")
    icon_medal(img, w//2 - 250, cy + 30, 72, SILVER, label="2")
    icon_medal(img, w//2 + 250, cy + 30, 72, BRONZE, label="3")
    text(d, (w//2, cy + 128), "جائزة المركز الأول", 30, "ExtraBold", fill=GOLD, anchor="mm")
    text(d, (w//2 - 250, cy + 140), "جائزة ثانية", 26, "ExtraBold", fill=SILVER, anchor="mm")
    text(d, (w//2 + 250, cy + 140), "جائزة ثالثة", 26, "ExtraBold", fill=BRONZE, anchor="mm")
    # steps (numbered pills, GFX-style)
    steps = [
        "خذ رابط الدعوة الخاص بك من البوت",
        "شاركه مع أصدقائك ومجموعاتك",
        "كل مشترك عن طريقك = نقطة… والأوائل يفوزون",
    ]
    y = 618
    for i, s in enumerate(steps, 1):
        box = (MARGIN, y, w - MARGIN, y + 84)
        shadow_rrect(img, box, 42, NAVY_CARD)
        # numbered gold pill at right
        px = w - MARGIN - 42
        d = ImageDraw.Draw(img)
        d.ellipse([px - 31, y + 42 - 31, px + 31, y + 42 + 31], fill=GOLD)
        text(d, (px, y + 39), str(i), 37, "Black", fill=NAVY_DEEP, anchor="mm", direction="ltr")
        text(d, (px - 50, y + 42), s, 30, "ExtraBold", fill=WHITE, anchor="rm")
        y += 103
    # CTA line (no pill, footer carries the link)
    text(d, (w//2, y + 20), "ابدأ الآن · التفاصيل كاملة في القناة", 32, "Black", fill=GOLD, anchor="mm")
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
        ("سعر الدولار والريال السعودي لحظة بلحظة", icon_dollar),
        ("أسعار الذهب عيار 21 و 18", icon_goldbars),
        ("حاسبة تحويل بين العملات", icon_chart),
        ("تنبيه يومي يوصلك أول بأول", lambda d, cx, cy, r: icon_up(d, cx, cy, r, GOLD)),
    ]
    y = 452
    for s, icn in feats:
        box = (MARGIN, y, w - MARGIN, y + 84)
        shadow_rrect(img, box, 42, NAVY_CARD)
        icn(d, w - MARGIN - 52, y + 42, 24)
        text(d, (w - MARGIN - 96, y + 42), s, 32, "ExtraBold", fill=WHITE, anchor="rm")
        y += 102
    text(d, (w//2, y + 12), "جرّبه الآن مجاناً على تليجرام", 38, "ExtraBold", fill=WHITE, anchor="mm")
    pw = 470
    gold_pill(img, (w//2 - pw//2, y + 54, w//2 + pw//2, y + 54 + 70))
    text(d, (w//2, y + 54 + 35), "@riyalkum_bot", 46, "Black", fill=NAVY_DEEP, anchor="mm", direction="ltr")
    footer_bar(img, w, h, note="قناة ريالكم على تليجرام")
    img.convert("RGB").save(f"{OUT}/t7_promo.png")
    return img


if __name__ == "__main__":
    t1_daily(); t2_story(); t3_gold(); t4_question(); t5_compare(); t6_contest(); t7_promo()
    print("done:", os.listdir(OUT))
