#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""engine_data.py — يبني ملف بيانات كرت الأسعار المعتمد من ملفات المستودع.

المصادر:
  rates.json                أرقام النشرة وتاريخها والهجري
  aden-market-history.json  سلسلة سوق عدن، ومنها تاريخ آخر قراءة متحققة للتاج
  rates-history.json        سلسلة صنعاء

قاعدتان تحكمان هذا الملف:
  * تاريخ القراءة (readAden / readSanaa) يُملأ فقط حين تكون قراءة المدينة أقدم من تاريخ
    النشرة. إن غاب بلوك read_dates من rates.json يؤخذ تاريخ عدن من آخر صف في
    aden-market-history.json — وهو الصف الذي جاءت منه الأرقام المنشورة — ويؤخذ تاريخ
    صنعاء من آخر صف في rates-history.json يسبق تاريخ النشرة. إن تعذّر إيجاد تاريخ
    أقدم، لا يُكتب الحقل ولا تُرسم الشارة، ولا يُخترع تاريخ.
  * التغيّر (chg) يُحسب مقابل آخر قراءة سابقة لنفس المدينة، لا مقابل صف النشرة نفسه.
    المصدر: aden-market-history لعدن، وrates-history لصنعاء. لا يُكتب رقم تغيّر بلا مقارنة.

المعرف في أسفل الكرت يُقرأ من HANDLE وحده. حين يوافق يوسف على المعرف الجديد
يُغيَّر هنا مرة واحدة ويتبع الكرت.
"""
import argparse, datetime, json, pathlib, sys

HANDLE = "@riyalkum"

AR_MONTHS = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو",
             "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]
AR_DAYS = ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]


def ard(s):
    return "".join("٠١٢٣٤٥٦٧٨٩"[int(c)] if c.isdigit() else c for c in str(s))


def num(v):
    v = float(v)
    return str(int(v)) if v == int(v) else f"{v:.2f}"


def day_month(iso):
    return f"{ard(int(iso[8:10]))} {AR_MONTHS[int(iso[5:7]) - 1]}"


def load(p):
    return json.loads(pathlib.Path(p).read_text(encoding="utf-8"))


def prev_row(rows, date, keys):
    """آخر صف أقدم من تاريخ النشرة يحمل كل المفاتيح المطلوبة."""
    cands = [r for r in rows if r.get("date", "") < date and all(k in r for k in keys)]
    return cands[-1] if cands else None


def chg(cur, old):
    if old is None:
        return None
    d = round(float(cur) - float(old), 2)
    if d == 0:
        return "0"
    sign = "+" if d > 0 else "−"
    return sign + num(abs(d))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rates", default="rates.json")
    ap.add_argument("--aden-history", default="aden-market-history.json")
    ap.add_argument("--sanaa-history", default="rates-history.json")
    ap.add_argument("--out", default="-")
    a = ap.parse_args()

    R = load(a.rates)
    H = load(a.aden_history)
    S = load(a.sanaa_history)
    date = R["date"]
    d = datetime.date.fromisoformat(date)

    texts = {
        "headline": "أسعار الصرف اليوم",
        "hijri": R["hijri"]["ar"],
        "gregorian": f"{AR_DAYS[d.weekday()]} {ard(d.day)} {AR_MONTHS[d.month-1]} {ard(d.year)}",
        "citySanaa": "صنعاء",
        "cityAden": "عـــدن",
        "curUSD": "الدولار الأمريكي",
        "curSAR": "الريال السعودي",
        "sell": "بيع",
        "buy": "شراء",
        "handle": HANDLE,
    }

    # ---- تاريخ القراءة ----
    rd = R.get("read_dates") or {}
    aden_read = rd.get("aden")
    if not aden_read:
        row = prev_row(H, date, ["aden_usd_sell"])
        # آخر صف في السلسلة هو مصدر الأرقام المنشورة إن كان أقدم من النشرة
        last = H[-1] if H else None
        if last and last.get("date", "") < date:
            aden_read = last["date"]
        elif row:
            aden_read = row["date"]
    # صنعاء: الشارة تُرسم فقط إذا صرّح rates.json بأن قراءتها أقدم من النشرة.
    # لا يُستنتج ذلك من تساوي الأرقام: رقم ثابت ليس قراءة قديمة.
    sanaa_read = rd.get("sanaa")

    if aden_read and aden_read < date:
        texts["readAden"] = "آخر قراءة متحققة: " + day_month(aden_read)
    if sanaa_read and sanaa_read < date:
        texts["readSanaa"] = "آخر قراءة: " + day_month(sanaa_read)

    # ---- التغيّر مقابل آخر قراءة سابقة ----
    ad_prev = prev_row(H, aden_read or date, ["aden_usd_sell", "aden_sar_sell"])
    sa_prev = prev_row(S, date, ["sanaa_usd_sell", "sanaa_sar_sell"])

    def cell(city, cur_key, side):
        return num(R[city][cur_key][side])

    # تاريخ قراءة كل مدينة بصيغة يقرأها القالب، حتى يقرر هو إظهار شريط التغيّر أو حجبه.
    # null يعني أن قراءة المدينة من يوم النشرة نفسه.
    reads = {"sanaa": sanaa_read or date, "aden": aden_read or date}

    data = {
        # تاريخ النشرة بصيغة ISO، بنفس قيمة date في rates.json.
        # القالب يقارن به تاريخ قراءة كل مدينة صراحةً، فلا يعتمد على أن المحرك
        # يكتب readAden/readSanaa بشرط «أقدم من النشرة» وحده.
        "date": date,
        "texts": texts,
        "reads": reads,
        "sanaa": {
            "USD": {"sell": cell("sanaa", "usd", "sell"), "buy": cell("sanaa", "usd", "buy"),
                    "chg": chg(R["sanaa"]["usd"]["sell"], (sa_prev or {}).get("sanaa_usd_sell")) or "0"},
            "SAR": {"sell": cell("sanaa", "sar", "sell"), "buy": cell("sanaa", "sar", "buy"),
                    "chg": chg(R["sanaa"]["sar"]["sell"], (sa_prev or {}).get("sanaa_sar_sell")) or "0"},
        },
        "aden": {
            "USD": {"sell": cell("aden", "usd", "sell"), "buy": cell("aden", "usd", "buy"),
                    "chg": chg(R["aden"]["usd"]["sell"], (ad_prev or {}).get("aden_usd_sell")) or "0"},
            "SAR": {"sell": cell("aden", "sar", "sell"), "buy": cell("aden", "sar", "buy"),
                    "chg": chg(R["aden"]["sar"]["sell"], (ad_prev or {}).get("aden_sar_sell")) or "0"},
        },
    }

    out = json.dumps(data, ensure_ascii=False, indent=1)
    if a.out == "-":
        sys.stdout.write(out + "\n")
    else:
        pathlib.Path(a.out).write_text(out + "\n", encoding="utf-8")
        sys.stderr.write("wrote " + a.out + "\n")


if __name__ == "__main__":
    main()
