#!/usr/bin/env python3
"""Render an approved Riyalkum card from a JSON file, headless and deterministic.

Usage:
    python3 render.py --data rates.json --out out/card.png [--mode square|story] [--type rates|explain]

Types:
    rates    (default) the rates card: texts + sanaa/aden numbers
    explain  the «اعرف معنا» card: headline, subtitle, hijri, gregorian, question, points[3], closing, handle

Exit codes: 0 ok, 2 invalid data, 3 render failure.
"""
import argparse
import base64
import json
import pathlib
import shutil
import sys

STUDIO = pathlib.Path(__file__).resolve().parent / "riyalkm-studio.html"

# JSON path -> input id inside the studio page (rates card)
FIELDS = [
    (("texts", "headline"), "f_headline"),
    (("texts", "hijri"), "f_hijri"),
    (("texts", "gregorian"), "f_greg"),
    (("texts", "citySanaa"), "t_city_sanaa"),
    (("texts", "cityAden"), "t_city_aden"),
    (("texts", "curUSD"), "t_cur_usd"),
    (("texts", "curSAR"), "t_cur_sar"),
    (("texts", "sell"), "t_lbl_sell"),
    (("texts", "buy"), "t_lbl_buy"),
    (("texts", "handle"), "t_handle"),
    (("sanaa", "USD", "sell"), "s_usd_sell"),
    (("sanaa", "USD", "buy"), "s_usd_buy"),
    (("sanaa", "USD", "chg"), "s_usd_chg"),
    (("sanaa", "SAR", "sell"), "s_sar_sell"),
    (("sanaa", "SAR", "buy"), "s_sar_buy"),
    (("sanaa", "SAR", "chg"), "s_sar_chg"),
    (("aden", "USD", "sell"), "a_usd_sell"),
    (("aden", "USD", "buy"), "a_usd_buy"),
    (("aden", "USD", "chg"), "a_usd_chg"),
    (("aden", "SAR", "sell"), "a_sar_sell"),
    (("aden", "SAR", "buy"), "a_sar_buy"),
    (("aden", "SAR", "chg"), "a_sar_chg"),
]

# JSON path -> input id for the «اعرف معنا» (explain) card, same studio page
EXPLAIN_FIELDS = [
    (("headline",), "x_headline"),
    (("subtitle",), "x_subtitle"),
    (("hijri",), "x_hijri"),
    (("gregorian",), "x_greg"),
    (("question",), "x_question"),
    (("points", 0), "x_point1"),
    (("points", 1), "x_point2"),
    (("points", 2), "x_point3"),
    (("closing",), "x_closing"),
    (("handle",), "x_handle"),
]

GOLD_FIELDS = [
    (("headline",), "g_headline"),
    (("subtitle",), "g_subtitle"),
    (("hijri",), "g_hijri"),
    (("gregorian",), "g_greg"),
    (("citySanaa",), "g_city_sanaa"),
    (("cityAden",), "g_city_aden"),
    (("goldLabel21",), "g_lbl21"),
    (("goldLabel18",), "g_lbl18"),
    (("ounceLabel",), "g_ounce_label"),
    (("ounceUnit",), "g_ounce_unit"),
    (("handle",), "g_handle"),
    (("sanaa", "k21"), "g_sanaa_k21"),
    (("sanaa", "k18"), "g_sanaa_k18"),
    (("aden", "k21"), "g_aden_k21"),
    (("aden", "k18"), "g_aden_k18"),
    (("ounce",), "g_ounce"),
]

SIZE = {"square": (1080, 1080), "story": (1080, 1920)}


def die(code, msg):
    sys.stderr.write("ERROR: " + msg + "\n")
    sys.exit(code)


def lookup(data, path):
    cur = data
    for key in path:
        if isinstance(key, int):
            if not isinstance(cur, list) or len(cur) <= key:
                die(2, "missing field in data file: " + ".".join(map(str, path)))
            cur = cur[key]
            continue
        if not isinstance(cur, dict) or key not in cur:
            die(2, "missing field in data file: " + ".".join(map(str, path)))
        cur = cur[key]
    if not isinstance(cur, str) or cur.strip() == "":
        die(2, "field is empty or not a string: " + ".".join(map(str, path)) + " = " + repr(cur))
    return cur.strip()


def _write(data_url, args):
    if not data_url.startswith("data:image/png;base64,"):
        die(3, "studio did not return a PNG data URL")
    png = base64.b64decode(data_url.split(",", 1)[1])

    import struct
    w, h = struct.unpack(">II", png[16:24])  # PNG IHDR width/height
    want = SIZE[args.mode]
    if (w, h) != want:
        die(3, "unexpected canvas size %dx%d, expected %dx%d" % (w, h, want[0], want[1]))

    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(png)
    print("wrote %s (%dx%d, %d bytes)" % (out, w, h, len(png)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, help="card data JSON")
    ap.add_argument("--out", required=True, help="output PNG path")
    ap.add_argument("--mode", default="square", choices=sorted(SIZE))
    ap.add_argument("--html", default=str(STUDIO), help="studio html (default: approved build)")
    ap.add_argument("--type", default="rates", choices=("rates", "explain", "gold"),
                    help="card type: rates (default) or explain")
    args = ap.parse_args()

    data_path = pathlib.Path(args.data)
    if not data_path.is_file():
        die(2, "data file not found: " + str(data_path))
    try:
        data = json.loads(data_path.read_text(encoding="utf-8"))
    except Exception as exc:
        die(2, "data file is not valid JSON: " + str(exc))

    field_map = (EXPLAIN_FIELDS if args.type == "explain"
                 else GOLD_FIELDS if args.type == "gold" else FIELDS)
    values = {dom_id: lookup(data, path) for path, dom_id in field_map}
    if args.type == "rates":
        # optional: a city's read date, shown on the card only when it is older than the bulletin
        texts = data.get("texts") or {}
        for key, dom_id in (("readSanaa", "r_read_sanaa"), ("readAden", "r_read_aden")):
            val = texts.get(key) or ""
            if not isinstance(val, str):
                die(2, "texts.%s must be a string when present" % key)
            values[dom_id] = val.strip()

    html_path = pathlib.Path(args.html)
    if not html_path.is_file():
        die(3, "studio html not found: " + str(html_path))
    exe = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
    if not exe:
        die(3, "no headless chromium found on PATH")

    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=exe, args=["--no-sandbox", "--font-render-hinting=none"])
        page = browser.new_page(viewport={"width": 1200, "height": 1200})
        page.goto(html_path.as_uri())
        page.wait_for_function("() => !!window.RK_APP", timeout=30000)
        page.evaluate("() => document.fonts.ready")

        # push the values into the studio inputs, then read them back from the page
        page.evaluate(
            """(vals) => {
                 for (const id in vals) {
                   const el = document.getElementById(id);
                   if (!el) throw new Error('studio input not found: ' + id);
                   el.value = vals[id];
                 }
               }""",
            values,
        )
        page.evaluate("(t) => { RK_APP.setType(t); RK_APP.setMode('square'); }", args.type)
        # the data file's own date and per-city read dates, so the painter can compare them
        page.evaluate(
            "(d) => { window.RK_DATE = d.date || ''; window.RK_READS = d.reads || null; window.RK_READLBL = d.labels || null; }",
            {"date": data.get("date"), "reads": data.get("reads"), "labels": data.get("readLabels")},
        )

        collected = page.evaluate("() => RK_APP.collect()")
        if args.type == "explain":
            t = (collected or {}).get("texts") or {}
            need = ["headline", "subtitle", "hijri", "gregorian", "question", "closing", "handle"]
            missing = [k for k in need if not (t.get(k) or "").strip()]
            pts = t.get("points") or []
            missing += ["points[%d]" % i for i in range(3)
                        if i >= len(pts) or not (pts[i] or "").strip()]
            if missing:
                die(2, "the studio returned empty explain field(s): " + ", ".join(missing))
            data_url = page.evaluate("(mode) => RK_APP.exportDataURL(mode)", args.mode)
            browser.close()
            _write(data_url, args)
            return

        if args.type == "gold":
            data_url = page.evaluate("(mode) => RK_APP.exportDataURL(mode)", args.mode)
            browser.close()
            _write(data_url, args)
            return

        flat = {
            "texts.headline": collected["texts"]["headline"],
            "texts.hijri": collected["texts"]["hijri"],
            "texts.gregorian": collected["texts"]["gregorian"],
            "texts.citySanaa": collected["texts"]["citySanaa"],
            "texts.cityAden": collected["texts"]["cityAden"],
            "texts.curUSD": collected["texts"]["curUSD"],
            "texts.curSAR": collected["texts"]["curSAR"],
            "texts.sell": collected["texts"]["sell"],
            "texts.buy": collected["texts"]["buy"],
            "texts.handle": collected["texts"]["handle"],
        }
        for city in ("sanaa", "aden"):
            for cur in ("USD", "SAR"):
                for k in ("sell", "buy", "chg"):
                    flat[city + "." + cur + "." + k] = collected[city][cur][k]
        for path, _ in FIELDS:
            key = ".".join(path)
            if not flat.get(key):
                die(2, "the studio returned an empty value for " + key + " (no card written)")

        data_url = page.evaluate("(mode) => RK_APP.exportDataURL(mode)", args.mode)
        browser.close()

    _write(data_url, args)


if __name__ == "__main__":
    main()
