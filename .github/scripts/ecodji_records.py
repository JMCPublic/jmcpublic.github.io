"""Build ecodji/records.json for the game's "time to beat" lines (v0.35+).
Reads the daily leaderboards in Firestore (public read) for every finished day and writes, per level:
  week: the fastest time in the last 7 finished days (UK), with name, country and day number
  all:  the fastest time ever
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

def best(day, lvl):
    body = json.dumps({'structuredQuery': {'from': [{'collectionId': 'entries'}],
                       'orderBy': [{'field': {'fieldPath': 'ms'}, 'direction': 'ASCENDING'}], 'limit': 1}}).encode()
    req = urllib.request.Request(f'{FB}/ecodji_scores/{day}-{lvl}:runQuery?key={FBK}', data=body,
                                 headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=20) as r:
        rows = [x for x in json.load(r) if x.get('document')]
    if not rows: return None
    f = rows[0]['document'].get('fields', {})
    ms = int(f.get('ms', {}).get('integerValue', 0))
    if ms < 5000: return None                      # same floor as the game: anything under 5 s isn't a real solve
    return {'name': f.get('name', {}).get('stringValue', '???'), 'cc': f.get('cc', {}).get('stringValue', ''), 'ms': ms, 'n': day}

out = {'built': dt.datetime.now(UK).isoformat(timespec='minutes'), 'upto': last, 'week': {}, 'all': {}}
try:
    for lvl in LEVELS:
        for day in range(1, last + 1):
            b = best(day, lvl)
            if not b: continue
            if lvl not in out['all'] or b['ms'] < out['all'][lvl]['ms']: out['all'][lvl] = b
            if day > last - 7 and (lvl not in out['week'] or b['ms'] < out['week'][lvl]['ms']): out['week'][lvl] = b
except Exception as e:
    print('records: Firestore not reached, keeping the old file:', e); raise SystemExit(0)

dest = ROOT / 'ecodji/records.json'
old = json.loads(dest.read_text()) if dest.exists() else {}
if {k: v for k, v in old.items() if k != 'built'} != {k: v for k, v in out.items() if k != 'built'}:
    dest.write_text(json.dumps(out, indent=1) + '\n'); print('records.json written, up to No.', last)
else:
    print('records.json unchanged')
