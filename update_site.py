#!/usr/bin/env python3
"""Sync index.html (static, crawlable content), sitemap.xml lastmod and JSON-LD dates with rates.json.
Run after every rates.json update:  python3 update_site.py
Only touches: element texts by id, <!--SEO:...--> marked regions, meta description/og:description,
dateModified in JSON-LD, sitemap lastmod. Safe to run repeatedly."""
import json, re, datetime, pathlib
root = pathlib.Path(__file__).parent
d = json.load(open(root/'rates.json', encoding='utf-8'))
html = (root/'index.html').read_text(encoding='utf-8')

def fmt(v, rng=None):
    if v is None: return rng or '—'
    if isinstance(v, int) or float(v).is_integer(): return f'{int(v):,}'
    return f'{v:,.2f}'
def setid(h, i, text):
    return re.sub(r'(id="%s"[^>]*>)[^<]*(<)' % i, lambda m: m.group(1)+text+m.group(2), h, count=1)

DAYS = ['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
MONTHS = ['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر']
dt = datetime.date.fromisoformat(d['date'])
date_ar = f'{DAYS[dt.weekday()]} {dt.day} {MONTHS[dt.month-1]} {dt.year}'
# the visible date line is written exactly as the channel writes it: Arabic-Indic digits, same words
def _ar_digits(x):
    return ''.join('٠١٢٣٤٥٦٧٨٩'[int(c)] if c.isdigit() else c for c in str(x))
date_ar_disp = _ar_digits(date_ar)
# Hijri date: read from rates.json only, never computed here.
hijri_ar = (d.get('hijri') or {}).get('ar')
if not hijri_ar:
    raise SystemExit('rates.json has no hijri.ar — refusing to build the site date line without the Hijri date')
date_ar_full = date_ar_disp + ' · ' + hijri_ar

s, a, g = d['sanaa'], d['aden'], d['gold']
html = setid(html, 'datePill', '📅 ' + date_ar_full)
for city, c in (('sanaa', s), ('aden', a)):
    for cur in ('usd', 'sar'):
        for k, kk in (('Buy', 'buy'), ('Sell', 'sell')):
            html = setid(html, f'{city}{cur.capitalize()}{k}', fmt(c[cur][kk], c[cur].get('range')))
html = setid(html, 'goldOz', fmt(g['oz_usd']) if g.get('oz_usd') else '—')
for city, c in (('Sanaa', g['sanaa']), ('Aden', g['aden'])):
    html = setid(html, f'gold{city}21', fmt(c['k21'])); html = setid(html, f'gold{city}18', fmt(c['k18']))
html = setid(html, 'note', d.get('note', ''))
# hero cards (static no-JS / crawler text) must match the same dated feed as the tables
html = setid(html, 'hSanaa', fmt(s['usd']['sell'], s['usd'].get('range'))); html = setid(html, 'hSanaaB', fmt(s['usd']['buy'], s['usd'].get('range')))
html = setid(html, 'hAden', fmt(a['usd']['sell'], a['usd'].get('range')));  html = setid(html, 'hAdenB', fmt(a['usd']['buy'], a['usd'].get('range')))
html = setid(html, 'hGold', fmt(g['sanaa']['k21'])); html = setid(html, 'hGoldA', fmt(g['aden']['k21']))
# converter static result (no-JS default: 100 USD at today's sell rate, same formatting as the table cells)
_amt = 100
for _cid, _c in (('rSanaa', s), ('rAden', a)):
    _sell = _c['usd'].get('sell')
    html = setid(html, _cid, fmt(_amt * _sell) if isinstance(_sell, (int, float)) else '—')
# JS FALLBACK (used only if rates.json fails to load) is regenerated from the same feed
_fb = {k: d[k] for k in ('date','updated_at','sanaa','aden','gold','aden_label','sanaa_label','movement','note','hook','hijri') if k in d}
_fbtxt = 'const FALLBACK = ' + json.dumps(_fb, ensure_ascii=False) + ';'
html = re.sub(r'const FALLBACK = \{.*?\};', lambda m: _fbtxt, html, count=1, flags=re.S)

html = setid(html, 'ticker', d.get('movement', ''))
html = setid(html, 'sanaaLabel', d.get('sanaa_label', ''))
html = setid(html, 'adenLabel', d.get('aden_label', ''))

# meta description with today's headline numbers
desc = (f'سعر الدولار اليوم في اليمن {date_ar}: صنعاء {fmt(s["usd"]["buy"])} شراء / {fmt(s["usd"]["sell"])} بيع، '
        f'عدن {fmt(a["usd"]["buy"])} شراء / {fmt(a["usd"]["sell"])} بيع. أسعار الصرف والذهب عيار 21 و18 في صنعاء وعدن، تحديث يومي من ريالكم.')
html = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1)+desc+m.group(2), html, count=1)
html = re.sub(r'(<meta property="og:description" content=")[^"]*(")', lambda m: m.group(1)+desc+m.group(2), html, count=1)
html = re.sub(r'(<meta name="twitter:description" content=")[^"]*(")', lambda m: m.group(1)+desc+m.group(2), html, count=1)

# crawlable daily summary text
summary = (
 f'<h2>أسعار الصرف والذهب في اليمن اليوم — {date_ar}</h2>\n'
 f'<p>سعر الدولار اليوم في صنعاء: شراء {fmt(s["usd"]["buy"])} وبيع {fmt(s["usd"]["sell"])} ريال يمني. '
 f'وفي عدن: شراء {fmt(a["usd"]["buy"])} وبيع {fmt(a["usd"]["sell"])} ريال يمني.</p>\n'
 f'<p>سعر الريال السعودي في صنعاء: شراء {fmt(s["sar"]["buy"])} وبيع {fmt(s["sar"]["sell"])}. '
 f'وفي عدن: شراء {fmt(a["sar"]["buy"])} وبيع {fmt(a["sar"]["sell"])} ريال يمني.</p>\n'
 f'<p>سعر الذهب في اليمن (ريال يمني للجرام): عيار 21 في صنعاء {fmt(g["sanaa"]["k21"])} وفي عدن {fmt(g["aden"]["k21"])}؛ '
 f'عيار 18 في صنعاء {fmt(g["sanaa"]["k18"])} وفي عدن {fmt(g["aden"]["k18"])}.</p>\n')
html = re.sub(r'(<!--SEO:SUMMARY-->).*?(<!--/SEO:SUMMARY-->)', lambda m: m.group(1)+'\n'+summary+m.group(2), html, flags=re.S)

# JSON-LD dates
iso = d.get('updated_at') or d['date']
html = re.sub(r'("dateModified":\s*")[^"]*(")', lambda m: m.group(1)+iso+m.group(2), html)
html = re.sub(r'(<title>)[^<]*(</title>)', lambda m: m.group(1)+f'أسعار الصرف في اليمن اليوم {date_ar} | سعر الدولار والذهب – ريالكم'+m.group(2), html, count=1)
(root/'index.html').write_text(html, encoding='utf-8')

# sitemap.xml and the dated archive pages are generated from rates-history.json by
# build_archive.py. Wrapped so an archive problem can never stop the daily publish.
try:
    import subprocess, sys as _sys
    _r = subprocess.run([_sys.executable, str(root/'build_archive.py')],
                        capture_output=True, text=True, timeout=120)
    if _r.returncode == 0:
        print(_r.stdout.strip())
    else:
        print('archive build failed:', (_r.stderr or '').strip()[-400:])
except Exception as _e:
    print('archive build failed:', _e)
print('synced', d['date'])

# IndexNow ping — the growth lab's patch, applied verbatim on 21 Dec (parent's relay).
# Runs in a thread with a 3 second cap and swallows every error, so it cannot break or
# delay the publish. The key file 098c5ce0c2cf5b0e806ea492dc1bf523.txt must stay at the
# repo root: IndexNow rejects the request when its contents do not match its name.

def _indexnow_ping():
    try:
        import json as _json, urllib.request as _ur
        _k = "098c5ce0c2cf5b0e806ea492dc1bf523"
        _locs = re.findall(r'<loc>([^<]+)</loc>', (root/'sitemap.xml').read_text(encoding='utf-8'))
        _body = _json.dumps({"host": "riyalkum.netlify.app", "key": _k,
            "keyLocation": "https://riyalkum.netlify.app/" + _k + ".txt",
            "urlList": _locs[:10000] or ["https://riyalkum.netlify.app/"]}).encode()
        _ur.urlopen(_ur.Request("https://api.indexnow.org/indexnow", data=_body,
            headers={"Content-Type": "application/json; charset=utf-8"}, method="POST"),
            timeout=5).read()
    except Exception:
        pass
import threading as _threading
_t = _threading.Thread(target=_indexnow_ping, daemon=True); _t.start(); _t.join(3)
