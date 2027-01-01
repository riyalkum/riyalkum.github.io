#!/usr/bin/env python3
"""Build one dated archive page per published day from rates-history.json, plus the
archive index and sitemap.xml. Run after update_site.py (update_site.py calls it).

Only days whose figures the price file stands behind are built: entries recorded on a
basis later found wrong (mixed-source, kuraimi) are skipped, never rendered as history.
Safe to run repeatedly; rewrites archive/ and sitemap.xml in place.
"""
import json, html as H, pathlib, datetime, re

ROOT = pathlib.Path(__file__).parent
SITE = 'https://riyalkum.netlify.app'
SKIP_BASES = {'mixed-source', 'kuraimi'}
DAYS = ['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
MONTHS = ['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر']

def ar_digits(x):
    return ''.join('٠١٢٣٤٥٦٧٨٩'[int(c)] if c.isdigit() else c for c in str(x))

def num(v):
    if v is None: return '—'
    return f'{int(v):,}' if float(v).is_integer() else f'{v:,.2f}'

def date_ar(dt):
    return f'{DAYS[dt.weekday()]} {dt.day} {MONTHS[dt.month-1]} {dt.year}'

def buildable(e):
    return (e.get('aden_basis') not in SKIP_BASES
            and e.get('aden_usd_buy') and e.get('aden_usd_sell')
            and e.get('sanaa_usd_buy') and e.get('sanaa_usd_sell')
            and e.get('gold21_sanaa') and e.get('gold21_aden'))

CSS = """
:root{--navy:#061233;--navy2:#0a1a3f;--navy3:#0e2358;--gold:#F2B91B;--gold2:#D4A017;
--green:#14b04f;--white:#fff;--muted:#aab6d6;--line:rgba(242,185,27,.22);
--fh:'RK','Cairo','Tajawal','Segoe UI',Tahoma,system-ui,sans-serif;
--fb:'Segoe UI',Tahoma,'Noto Naskh Arabic','Geeza Pro',system-ui,sans-serif}
@font-face{font-family:'RK';src:url(../../cairo-bold.woff) format('woff');font-weight:700 900;font-display:swap}
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:var(--fb);background:var(--navy);color:var(--white);line-height:1.8;
background-image:radial-gradient(900px 600px at 85% -10%,rgba(242,185,27,.16),transparent 60%),radial-gradient(700px 500px at 5% 110%,rgba(20,176,79,.10),transparent 60%);
background-attachment:fixed}
a{color:var(--gold);text-decoration:none}
.wrap{max-width:760px;margin:0 auto;padding:18px 16px 48px}
header.top{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:10px 0 18px}
.brand{display:flex;align-items:center;gap:10px;font-family:var(--fh);font-size:20px;color:#fff}
.brand img{width:36px;height:36px;border-radius:50%}
.top a.today{font-size:14px;border:1px solid var(--line);border-radius:999px;padding:7px 14px;color:var(--gold)}
h1{font-family:var(--fh);font-size:26px;line-height:1.45;margin:6px 0 6px}
.pill{display:inline-block;font-size:14px;color:var(--navy);background:var(--gold);
border-radius:999px;padding:4px 14px;font-weight:700;margin-bottom:14px}
.lede{color:var(--muted);font-size:15px;margin-bottom:18px}
.warn{background:rgba(242,185,27,.10);border:1px solid var(--line);border-right:4px solid var(--gold);
border-radius:12px;padding:12px 14px;font-size:14px;color:#f4e3b0;margin:0 0 18px}
.city{background:linear-gradient(180deg,var(--navy2),var(--navy3));border:1px solid var(--line);
border-radius:16px;padding:16px;margin-bottom:14px}
.city h2{font-family:var(--fh);font-size:19px;margin-bottom:2px}
.city .st{font-size:12.5px;color:var(--muted);margin-bottom:10px}
.row{display:flex;justify-content:space-between;align-items:baseline;gap:10px;padding:9px 0;border-top:1px solid rgba(255,255,255,.07)}
.row:first-of-type{border-top:0}
.row .k{font-size:15px;color:#dfe6f7}
.row .v{font-family:var(--fh);font-size:19px;color:var(--gold)}
.row .v small{font-size:12px;color:var(--muted);font-weight:400;margin-inline-start:4px}
.gold{background:linear-gradient(180deg,#131a2f,#0a1226);border:1px solid var(--line);border-radius:16px;padding:16px;margin-bottom:14px}
.gold h2{font-family:var(--fh);font-size:19px;margin-bottom:8px}
.oz{font-size:13px;color:var(--muted);margin-bottom:6px}
.nav{display:flex;justify-content:space-between;gap:10px;margin:18px 0 6px;font-size:14px}
.nav a{border:1px solid var(--line);border-radius:10px;padding:8px 12px;flex:1;text-align:center}
.nav a.off{opacity:.35;pointer-events:none}
.src{font-size:12.5px;color:var(--muted);margin:14px 0;line-height:1.7}
footer{border-top:1px solid rgba(255,255,255,.08);margin-top:22px;padding-top:14px;font-size:12.5px;color:var(--muted)}
footer .links{display:flex;flex-wrap:wrap;gap:10px;margin-top:8px}
footer .links a{border:1px solid var(--line);border-radius:999px;padding:5px 12px}
ul.days{list-style:none;display:grid;gap:10px}
ul.days li{background:linear-gradient(180deg,var(--navy2),var(--navy3));border:1px solid var(--line);border-radius:14px;padding:12px 14px}
ul.days .d{font-family:var(--fh);font-size:16px;display:block;margin-bottom:4px}
ul.days .n{font-size:13px;color:var(--muted)}
.moves{background:rgba(20,176,79,.07);border:1px solid rgba(20,176,79,.22);border-radius:14px;
padding:14px 16px;margin:0 0 14px;font-size:14.5px;color:#dbe7f7}
.moves h2{font-family:var(--fh);font-size:18px;margin-bottom:8px;color:#fff}
.moves p{margin:0 0 6px}
"""

def head(title, desc, canon, extra_ld, depth=2):
    up = '../' * depth
    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{H.escape(title)}</title>
<meta name="description" content="{H.escape(desc)}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{canon}">
<link rel="alternate" hreflang="ar" href="{canon}">
<meta property="og:site_name" content="ريالكم">
<meta property="og:locale" content="ar_AR">
<meta property="og:type" content="article">
<meta property="og:url" content="{canon}">
<meta property="og:title" content="{H.escape(title)}">
<meta property="og:description" content="{H.escape(desc)}">
<meta property="og:image" content="{SITE}/og.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{H.escape(title)}">
<meta name="twitter:description" content="{H.escape(desc)}">
<meta name="twitter:image" content="{SITE}/og.jpg">
<link rel="icon" type="image/png" href="{up}favicon.png">
<meta name="theme-color" content="#061233">
<link rel="preload" href="{up}cairo-bold.woff" as="font" type="font/woff" crossorigin>
<script type="application/ld+json">{json.dumps(extra_ld, ensure_ascii=False)}</script>
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
"""

def foot():
    return """<footer>
<p>أسعار استرشادية من السوق الموازي في اليمن، قد تختلف من صراف لآخر. هذه صفحة أرشيف تعرض ما نشرته نشرة ريالكم في يومها.</p>
<div class="links"><a href="../../">الأسعار اليوم</a><a href="../">كل الأيام</a><a href="https://t.me/riyalkum">قناة ريالكم</a><a href="https://t.me/riyalkum_bot">بوت الأسعار</a></div>
</footer>
</div></body></html>
"""

def status(e, city):
    """Per-city label for THAT day, from that day's own record. Never invents a read date.

    A page built today for a past day must use the status recorded with that day, not
    today's rates.json: the current file only knows today's read_dates, so archived pages
    used to lose the caveat (25 Dec wrote Sanaa as "published in this day's bulletin").
    """
    rd = e.get(city + '_read_date')
    if rd:
        if rd != e['date']:
            return 'stale', f"آخر قراءة متحققة {ar_digits(date_ar(datetime.date.fromisoformat(rd)))}"
        return 'current', ''
    if e.get(city + '_basis') == 'unverified':
        return 'stale', (e.get(city + '_note') or 'آخر قراءة متحققة')
    if city == 'aden' and e.get('aden_basis') == 'stale-market':
        return 'stale', (e.get('aden_source') or 'آخر قراءة متحققة')
    # Older days carry no read date, but the hook chosen for that day's bulletin can still
    # say a city was on a stale reading ('stale_aden'); it never says the opposite.
    if city == 'aden' and e.get('hook_type') == 'stale_aden':
        return 'stale', (e.get('aden_source') or e.get('aden_note') or 'آخر قراءة متحققة')
    return 'current', ''


def _age_words(n):
    return {0: 'نفس اليوم', 1: 'يوم واحد', 2: 'يومين'}.get(n, f'{ar_digits(n)} أيام')


def basis_sentences(e):
    """How old each city's reading is on that day, in words. Two days can carry the same
    figures and the same source note, so this is often the only thing that differs."""
    out = []
    for city, label in (('aden', 'عدن'), ('sanaa', 'صنعاء')):
        rd = e.get(city + '_read_date')
        if rd and rd != e['date']:
            delta = (datetime.date.fromisoformat(e['date']) - datetime.date.fromisoformat(rd)).days
            out.append(f'قراءة {label} تعود إلى {ar_digits(date_ar(datetime.date.fromisoformat(rd)))}، '
                       f'أي بفارق {_age_words(delta)} عن هذا اليوم.')
        else:
            out.append(f'قراءة {label} مؤرخة لهذا اليوم نفسه.')
    return out


def moves(rows, i):
    """Two to four sentences about THIS day, from the record only: what the figures were
    the day before, whether the read basis changed, and the recorded read time.
    No direction words: a changed basis is not a market move, and saying "rose" would lie."""
    e = rows[i]
    older = rows[i + 1] if i + 1 < len(rows) else None
    if not older:
        return ['لا يوم سابق في الأرشيف تُقارن به أرقام هذا اليوم، فهذه أقدم صفحة فيه.']

    def line(label, key, basis_key=None):
        a, b = older.get(key), e.get(key)
        if a is None or b is None:
            return None
        if float(a) == float(b):
            return f'{label}: بلا تغيير عن اليوم السابق، {num(b)}.'
        s = f'{label}: {num(a)} في اليوم السابق، ثم {num(b)} في هذا اليوم.'
        if basis_key and e.get(basis_key) != older.get(basis_key):
            s += ' وتغيّر أساس القراءة بين اليومين، فلا يُقرأ الفرق كحركة سوق.'
        return s

    out = [x for x in (
        line('الدولار في عدن', 'aden_usd_sell', 'aden_basis'),
        line('الدولار في صنعاء', 'sanaa_usd_sell'),
        line('ذهب عيار 21 في عدن', 'gold21_aden'),
        line('ذهب عيار 21 في صنعاء', 'gold21_sanaa'),
    ) if x]
    rt = str(e.get('read_time') or '').strip()
    if re.match(r'^\d{1,2}:\d{2}$', rt):
        out.append(f'وقت القراءة المسجّل في نشرة ذلك اليوم: {ar_digits(rt)}.')
    out.extend(basis_sentences(e))
    return out


def page(rows, i):
    e = rows[i]; dt = datetime.date.fromisoformat(e['date']); d = date_ar(dt); dd = ar_digits(d)
    a_usd_b, a_usd_s = e['aden_usd_buy'], e['aden_usd_sell']
    s_usd_b, s_usd_s = e['sanaa_usd_buy'], e['sanaa_usd_sell']
    a_sar_b, a_sar_s = e.get('aden_sar_buy'), e.get('aden_sar_sell')
    s_sar_b, s_sar_s = e.get('sanaa_sar_buy'), e.get('sanaa_sar_sell')
    canon = f"{SITE}/archive/{e['date']}/"
    st_a, det_a = status(e, 'aden')
    st_s, det_s = status(e, 'sanaa')
    stale_a, stale_s = st_a == 'stale', st_s == 'stale'
    title = f'أسعار الدولار والذهب في اليمن {d}: صنعاء {num(s_usd_s)} وعدن {num(a_usd_s)} – أرشيف ريالكم'
    desc = (f"أرشيف ريالكم ليوم {d}: الدولار في صنعاء {num(s_usd_b)} شراء / {num(s_usd_s)} بيع، "
            f"وفي عدن {num(a_usd_b)} شراء / {num(a_usd_s)} بيع. الذهب عيار 21: صنعاء {num(e['gold21_sanaa'])} "
            f"وعدن {num(e['gold21_aden'])} ريال للجرام."
            + ("".join(x for x in (
                " عدن على آخر قراءة متحققة لا قراءة اليوم." if stale_a else "",
                " صنعاء على آخر قراءة متحققة لا قراءة اليوم." if stale_s else ""))))
    # Structured data for the day: an Article whose dates come from the record itself
    # (that day's own read time, and the bulletin's own updated_at when it has one).
    rt = str(e.get('read_time') or '').strip()
    if not re.match(r'^\d{1,2}:\d{2}$', rt):
        rt = '10:00'
    hh, mm = rt.split(':')
    published = f"{e['date']}T{int(hh):02d}:{mm}:00+03:00"
    modified = str(e.get('updated_at') or published)
    article = {"@type": "Article", "@id": canon + "#article", "url": canon,
               "headline": f"أسعار الدولار والذهب في اليمن — {dd}",
               "datePublished": published, "dateModified": modified, "inLanguage": "ar",
               "mainEntityOfPage": {"@type": "WebPage", "@id": canon},
               "author": {"@id": SITE + "/#org"},
               "publisher": {"@type": "Organization", "@id": SITE + "/#org", "name": "ريالكم",
                             "url": SITE + "/", "logo": {"@type": "ImageObject",
                                                        "url": SITE + "/logo-512.jpg",
                                                        "width": 512, "height": 512}},
               "isPartOf": {"@id": SITE + "/#website"},
               "about": ["سعر الدولار في اليمن", "سعر الذهب في اليمن", "أسعار الصرف في صنعاء وعدن"]}
    ld = {"@context": "https://schema.org", "@graph": [
        article,
        {"@type": "WebPage", "@id": canon + "#page", "url": canon, "name": title,
         "description": desc, "inLanguage": "ar", "isPartOf": {"@id": SITE + "/#website"},
         "publisher": {"@id": SITE + "/#org"}, "datePublished": e['date'], "dateModified": e['date'],
         "about": ["سعر الدولار في اليمن", "سعر الذهب في اليمن", "أسعار الصرف في صنعاء وعدن"]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "ريالكم", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "الأرشيف", "item": SITE + "/archive/"},
            {"@type": "ListItem", "position": 3, "name": dd, "item": canon}]}]}
    out = [head(title, desc, canon, ld)]
    out.append(f"""<header class="top"><a class="brand" href="../../"><img src="../../logo-512.jpg" alt="شعار ريالكم" width="36" height="36">ريالكم</a><a class="today" href="../../">الأسعار اليوم ←</a></header>
<span class="pill">📅 {dd}</span>
<h1>أسعار الدولار والذهب في اليمن — {dd}</h1>
<p class="lede">هذه صفحة أرشيف: أرقام يوم {dd} كما نشرتها نشرة ريالكم في ذلك الصباح، مع أساس كل رقم كما سُجّل يومها.</p>""")
    if stale_a or stale_s:
        bits = []
        if stale_a: bits.append('عدن: ' + det_a)
        if stale_s: bits.append('صنعاء: ' + det_s)
        _why = ' ولم يبلغ يومها نصاب ثلاثة مصادر متقاربة، فنُشرت آخر قراءة متحققة بتاريخها.'
        out.append(f'<div class="warn">⚠️ ليست كل الأرقام قراءة يوم {dd}. {" · ".join(H.escape(b) for b in bits)}.{_why}</div>')
    for city, nm, b, s, sb, ss in (
            ('sanaa', '🏙️ صنعاء', s_usd_b, s_usd_s, s_sar_b, s_sar_s),
            ('aden', '🌊 عدن', a_usd_b, a_usd_s, a_sar_b, a_sar_s)):
        stale = stale_a if city == 'aden' else stale_s
        det = det_a if city == 'aden' else det_s
        st = ((det or 'آخر قراءة متحققة') + ' — لا تُنسب لهذا اليوم') if stale else 'الرقم المنشور في نشرة هذا اليوم'
        out.append(f"""<section class="city"><h2>{nm}</h2><p class="st">{st}</p>
<div class="row"><span class="k">الدولار الأمريكي — شراء</span><span class="v">{num(b)}<small>ريال يمني</small></span></div>
<div class="row"><span class="k">الدولار الأمريكي — بيع</span><span class="v">{num(s)}<small>ريال يمني</small></span></div>
<div class="row"><span class="k">الريال السعودي — شراء</span><span class="v">{num(sb)}<small>ريال يمني</small></span></div>
<div class="row"><span class="k">الريال السعودي — بيع</span><span class="v">{num(ss)}<small>ريال يمني</small></span></div></section>""")
    out.append(f"""<section class="gold"><h2>🪙 الذهب</h2>
<p class="oz">الأونصة عالمياً: <b>{num(e.get('oz_usd'))}</b> دولار</p>
<div class="row"><span class="k">عيار 21 — صنعاء</span><span class="v">{num(e['gold21_sanaa'])}<small>ريال/جرام</small></span></div>
<div class="row"><span class="k">عيار 21 — عدن</span><span class="v">{num(e['gold21_aden'])}<small>ريال/جرام</small></span></div>
<div class="row"><span class="k">عيار 18 — صنعاء</span><span class="v">{num(e.get('gold18_sanaa'))}<small>ريال/جرام</small></span></div>
<div class="row"><span class="k">عيار 18 — عدن</span><span class="v">{num(e.get('gold18_aden'))}<small>ريال/جرام</small></span></div></section>""")
    out.append('<section class="moves"><h2>ما تغيّر عن اليوم السابق</h2>'
               + ''.join(f'<p>{H.escape(s)}</p>' for s in moves(rows, i)) + '</section>')
    src = e.get('source_line') or ''
    basis = e.get('aden_source') or ''
    out.append(f'<p class="src">الأساس المسجّل لذلك اليوم: {H.escape(basis)}{(" · " + H.escape(src)) if src else ""}</p>')
    prev = rows[i+1] if i+1 < len(rows) else None
    nxt = rows[i-1] if i > 0 else None
    p = f'<a href="../{prev["date"]}/">اليوم السابق: {ar_digits(date_ar(datetime.date.fromisoformat(prev["date"])))}</a>' if prev else '<a class="off">لا يوم أقدم</a>'
    n = f'<a href="../{nxt["date"]}/">اليوم التالي: {ar_digits(date_ar(datetime.date.fromisoformat(nxt["date"])))}</a>' if nxt else '<a class="off">لا يوم أحدث</a>'
    out.append(f'<nav class="nav">{n}{p}</nav>')
    out.append(foot())
    return ''.join(out)

def index_page(rows):
    canon = f'{SITE}/archive/'
    title = 'أرشيف أسعار الدولار والذهب في اليمن يوماً بيوم – ريالكم'
    desc = (f'أرشيف نشرة ريالكم: أسعار الدولار والريال السعودي والذهب عيار 21 و18 في صنعاء وعدن، '
            f'يوماً بيوم من {ar_digits(date_ar(datetime.date.fromisoformat(rows[-1]["date"])))} '
            f'إلى {ar_digits(date_ar(datetime.date.fromisoformat(rows[0]["date"])))}.')
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "url": canon, "name": title,
          "description": desc, "inLanguage": "ar", "isPartOf": {"@id": SITE + "/#website"}}
    out = [head(title, desc, canon, ld)]
    out.append("""<header class="top"><a class="brand" href="../"><img src="../logo-512.jpg" alt="شعار ريالكم" width="36" height="36">ريالكم</a><a class="today" href="../">الأسعار اليوم ←</a></header>
<h1>أرشيف أسعار الدولار والذهب يوماً بيوم</h1>
<p class="lede">كل يوم منشور له صفحته بتاريخه: الدولار والريال السعودي والذهب في صنعاء وعدن، بالأرقام التي نشرتها نشرة ذلك اليوم.</p>
<ul class="days">""")
    for e in rows:
        d = ar_digits(date_ar(datetime.date.fromisoformat(e['date'])))
        out.append(f'<li><a class="d" href="{e["date"]}/">{d}</a><span class="n">الدولار: صنعاء {num(e["sanaa_usd_sell"])} · عدن {num(e["aden_usd_sell"])} — ذهب 21: صنعاء {num(e["gold21_sanaa"])} · عدن {num(e["gold21_aden"])}</span></li>')
    out.append('</ul>')
    out.append(foot())
    return ''.join(out)

def main():
    hist = json.load(open(ROOT / 'rates-history.json', encoding='utf-8'))
    rows = sorted([e for e in hist if buildable(e)], key=lambda x: x['date'], reverse=True)
    rates = json.load(open(ROOT / 'rates.json', encoding='utf-8'))
    today = rates['date']
    adir = ROOT / 'archive'
    adir.mkdir(exist_ok=True)
    keep = set()
    for i, e in enumerate(rows):
        p = adir / e['date']; p.mkdir(exist_ok=True)
        (p / 'index.html').write_text(page(rows, i), encoding='utf-8')
        keep.add(e['date'])
    for old in adir.iterdir():          # drop pages for days no longer buildable
        if old.is_dir() and old.name not in keep:
            for f in old.iterdir(): f.unlink()
            old.rmdir()
    (adir / 'index.html').write_text(index_page(rows), encoding='utf-8')
    urls = [(f'{SITE}/', today, '1.0', 'daily'), (f'{SITE}/archive/', today, '0.8', 'daily')]
    urls += [(f'{SITE}/archive/{e["date"]}/', e['date'], '0.7', 'monthly') for e in rows]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, lm, pr, cf in urls:
        sm.append(f'  <url><loc>{loc}</loc><lastmod>{lm}</lastmod><changefreq>{cf}</changefreq><priority>{pr}</priority></url>')
    sm.append('</urlset>')
    (ROOT / 'sitemap.xml').write_text('\n'.join(sm) + '\n', encoding='utf-8')
    print(f'archive: {len(rows)} day pages + index, sitemap {len(urls)} urls ({rows[-1]["date"]}..{rows[0]["date"]})')

if __name__ == '__main__':
    main()
