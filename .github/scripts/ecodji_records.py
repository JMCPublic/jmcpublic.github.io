"""Build ecodji/records.json for the game's "time to beat" lines (v0.35+).
Reads the daily leaderboards in Firestore (public read) for every finished day and writes, per level:
  week: the fastest time in the last 7 finished days (UK), with name, country and day number
  all:  the fastest time ever
  par:  the middle (median) time of everyone on the boards in the last 14 finished days, to the nearest 15 s
Today's own board is read live by the game, so only finished days are counted here.
Runs with the feed workflow; if Firestore can't be reached the old file is kept."""
import json, pathlib, urllib.request, datetime as dt
from zoneinfo import ZoneInfo

ROOT = pathlib.Path(__file__).resolve().parents[2]
START = dt.date(2026, 12, 7)                       # puzzle No. 1
LEVELS = ['easy', 'hard', 'fiendish']
UK = ZoneInfo('Europe/London')
FB = 'https://firestore.googleapis.com/v1/projects/aperture-c0961/databases/(default)/documents'
FBK = 'AIzaSyCLMslnXssvPk7S7l_0MuajudNtHRK-VAI'

today_n = (dt.datetime.now(UK).date() - START).days + 1
last = today_n - 1                                  # the last finished day

def times(day, lvl, lim):
    body = json.dumps({'structuredQuery': {'from': [{'collectionId': 'entries'}],
                       'orderBy': [{'field': {'fieldPath': 'ms'}, 'direction': 'ASCENDING'}], 'limit': lim}}).encode()
    req = urllib.request.Request(f'{FB}/ecodji_scores/{day}-{lvl}:runQuery?key={FBK}', data=body,
                                 headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=20) as r:
        rows = [x['document'].get('fields', {}) for x in json.load(r) if x.get('document')]
    out = []
    for f in rows:
        ms = int(f.get('ms', {}).get('integerValue', 0))
        if ms < 5000: continue                     # same floor as the game: anything under 5 s isn't a real solve
        out.append({'name': f.get('name', {}).get('stringValue', '???'), 'cc': f.get('cc', {}).get('stringValue', ''), 'ms': ms, 'n': day})
    return out

out = {'built': dt.datetime.now(UK).isoformat(timespec='minutes'), 'upto': last, 'week': {}, 'all': {}, 'par': {}}
try:
    for lvl in LEVELS:
        recent = []
        for day in range(1, last + 1):
            ts = times(day, lvl, 300)
            if day > last - 14: recent += [t['ms'] for t in ts]
            if not ts: continue
            b = ts[0]
            if lvl not in out['all'] or b['ms'] < out['all'][lvl]['ms']: out['all'][lvl] = b
            if day > last - 7 and (lvl not in out['week'] or b['ms'] < out['week'][lvl]['ms']): out['week'][lvl] = b
        if len(recent) >= 3:
            recent.sort(); m = len(recent) // 2
            med = recent[m] if len(recent) % 2 else (recent[m - 1] + recent[m]) / 2
            out['par'][lvl] = int(round(med / 15000) * 15000)
except Exception as e:
    print('records: Firestore not reached, keeping the old file:', e); raise SystemExit(0)

dest = ROOT / 'ecodji/records.json'
old = json.loads(dest.read_text()) if dest.exists() else {}
if {k: v for k, v in old.items() if k != 'built'} != {k: v for k, v in out.items() if k != 'built'}:
    dest.write_text(json.dumps(out, indent=1) + '\n'); print('records.json written, up to No.', last)
else:
    print('records.json unchanged')
