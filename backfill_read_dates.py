#!/usr/bin/env python3
"""One-off: record each published day's read dates in rates-history.json.

Why: the archive generator used to take per-city status from *today's* rates.json, which
only knows today's read_dates. Pages for past days therefore lost the "آخر قراءة متحققة"
caveat as soon as the file moved on. The durable fix is build_archive.py + hook.py (both
patched); this script repairs the days already recorded, using the rates.json that was
published on each of those days, recovered from git history.

Run once in the repo root:  python3 backfill_read_dates.py
Idempotent: it only fills sanaa_read_date / aden_read_date, never overwrites a value.
"""
import json, subprocess, pathlib

root = pathlib.Path(__file__).parent
hist_path = root / 'rates-history.json'
hist = json.load(open(hist_path, encoding='utf-8'))

shas = subprocess.run(['git', 'log', '--format=%H', '--', 'rates.json'],
                      capture_output=True, text=True, cwd=root).stdout.split()

# git log is newest-first: the first commit seen for a date is that day's final file
per_day = {}
for sha in shas:
    try:
        d = json.loads(subprocess.run(['git', 'show', sha + ':rates.json'],
                                      capture_output=True, text=True, cwd=root).stdout)
    except Exception:
        continue
    day = d.get('date')
    if not day or day in per_day:
        continue
    rd = d.get('read_dates') or {}
    per_day[day] = {'sanaa': rd.get('sanaa'), 'aden': rd.get('aden')}

filled = []
for e in hist:
    src = per_day.get(e['date']) or {}
    for city in ('sanaa', 'aden'):
        v = src.get(city)
        if v and e.get(city + '_read_date') != v:
            e[city + '_read_date'] = v
            filled.append((e['date'], city, v))

json.dump(hist, open(hist_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f'read dates recovered for {len(per_day)} published days; {len(filled)} fields filled')
for f in filled:
    print('  ', *f)
