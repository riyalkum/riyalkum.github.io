#!/usr/bin/env python3
"""Daily hook picker for the Riyalkum card.
Run after writing rates.json and before rendering the card:  python3 hook.py
Reads rates.json + rates-history.json (+ optional archive-sourced.json), appends/updates today's
history entry, writes "hook" (and "hook_type") into rates.json. Uses only real recorded data.
archive-sourced.json (optional): [{"date":"2025-11-29","aden_usd_sell":1650,"source":"<named source>"}]
A year-ago hook is produced only for an entry within 3 days of today-365 that carries a source."""
import json, datetime, pathlib
root = pathlib.Path(__file__).parent
rp, hp, ap = root/'rates.json', root/'rates-history.json', root/'archive-sourced.json'
d = json.load(open(rp, encoding='utf-8'))
hist = json.load(open(hp, encoding='utf-8')) if hp.exists() else []
today = datetime.date.fromisoformat(d['date'])
f = lambda v: f'{int(round(v)):,}'
cur = {'date': d['date'], 'aden_usd_sell': d['aden']['usd']['sell'], 'sanaa_usd_sell': d['sanaa']['usd']['sell'],
       'gold21_sanaa': d['gold']['sanaa']['k21'], 'gold21_aden': d['gold']['aden']['k21'],
       'aden_sar_sell': d['aden']['sar']['sell'], 'sanaa_sar_sell': d['sanaa']['sar']['sell']}
prev_entries = [e for e in hist if e['date'] < d['date']]
prev_type = prev_entries[-1].get('hook_type') if prev_entries else None
yday = prev_entries[-1] if prev_entries and (today - datetime.date.fromisoformat(prev_entries[-1]['date'])).days <= 2 else None

def near(days_back, tol):
    t = today - datetime.timedelta(days=days_back)
    c = [e for e in prev_entries if abs((datetime.date.fromisoformat(e['date']) - t).days) <= tol]
    return min(c, key=lambda e: abs((datetime.date.fromisoformat(e['date']) - t).days)) if c else None

cands = []
# big-move rule: a notable SAR or USD jump in a city is the real story and beats routine lines.
# threshold: >=3% or >=10 riyals for SAR, >=3% for USD, vs the previous recorded day.
big = []
if yday:
    for key, label, cityname, minabs in (('aden_sar_sell','الريال السعودي','عدن',10), ('sanaa_sar_sell','الريال السعودي','صنعاء',2),
                                         ('aden_usd_sell','الدولار','عدن',45), ('sanaa_usd_sell','الدولار','صنعاء',16)):
        a0, a1 = yday.get(key), cur.get(key)
        if a0 and a1 and a1 != a0 and (abs(a1-a0) >= minabs or abs(a1-a0)/a0 >= 0.03):
            big.append((abs(a1-a0)/a0, f'{label} في {cityname} {"↑" if a1>a0 else "↓"} إلى {f(a1)} ريال'))
if big:
    big.sort(reverse=True)
    cands.append(('bigmove', big[0][1]))
if yday:
    dm = cur['aden_usd_sell'] - yday['aden_usd_sell']
    if dm: cands.append(('day', f'الدولار في عدن اليوم {"↑" if dm>0 else "↓"} {f(abs(dm))} ريال عن أمس'))
wk = near(7, 1)
if wk:
    wm = cur['aden_usd_sell'] - wk['aden_usd_sell']
    if wm: cands.append(('week', f'خلال 7 أيام: {"↑" if wm>0 else "↓"} {f(abs(wm))} ريال في عدن'))
if ap.exists():
    arch = json.load(open(ap, encoding='utf-8'))
    t = today - datetime.timedelta(days=365)
    for e in arch:
        if e.get('source') and abs((datetime.date.fromisoformat(e['date']) - t).days) <= 3:
            cands.append(('year', f'قبل سنة كان الدولار في عدن {f(e["aden_usd_sell"])} ريال')); break
gap = abs(cur['aden_usd_sell'] - cur['sanaa_usd_sell'])
cands.append(('gap', f'الفرق بين صنعاء وعدن اليوم: {f(gap)} ريال للدولار'))
cands.append(('gold', f'جرام الذهب عيار 21 في صنعاء: {f(cur["gold21_sanaa"])} ريال'))
if yday and cur['aden_usd_sell'] == yday['aden_usd_sell']:
    cands.append(('calm', 'سوق هادئ اليوم: لا تغيّر يُذكر في عدن'))
cands = [c for c in cands if len(c[1]) <= 48 or c[0]=='bigmove'] or cands
pick = cands[0] if cands[0][0] == 'bigmove' else next((c for c in cands if c[0] != prev_type), cands[0])
cur['hook_type'] = pick[0]
_prev = next((e for e in hist if e['date'] == d['date']), None)
if _prev:                      # keep what other steps recorded for today (aden_basis, sources, notes)
    _prev = dict(_prev); _prev.update(cur); cur = _prev
_rd = d.get('read_dates') or {}   # the read date behind each city's figure, recorded with the day itself
if _rd.get('sanaa'): cur['sanaa_read_date'] = _rd['sanaa']
if _rd.get('aden'):  cur['aden_read_date']  = _rd['aden']
hist = [e for e in hist if e['date'] != d['date']] + [cur]
hist.sort(key=lambda e: e['date'])
json.dump(hist[-800:], open(hp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
d['hook'], d['hook_type'] = pick[1], pick[0]
json.dump(d, open(rp, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print(pick[0], pick[1], len(pick[1]))
