"""Build ecodji/feed.xml: one item per day leading with TODAY's puzzle (24 Dec 2026), then yesterday's
under "From the archive" with Try again and "show me the answers" links. Brevo's RSS campaign turns the newest
item into the daily email. Runs many times a day (see .github/workflows/ecodji-feed.yml)."""
import json, re, pathlib, datetime as dt
from zoneinfo import ZoneInfo
from email.utils import format_datetime
from html import escape

ROOT = pathlib.Path(__file__).resolve().parents[2]
SITE = 'https://twominute.games'
START = dt.date(2026, 12, 7)                       # puzzle No. 1
LEVELS = [('easy', 'Easy'), ('hard', 'Hard'), ('fiendish', 'Fiendish')]
UK = ZoneInfo('Europe/London')

redirect = (ROOT / 'ecodji/index.html').read_text()
version = re.search(r'/ecodji/(v[\w.]+)/', redirect).group(1)
page = (ROOT / f'ecodji/{version}/index.html').read_text()
puzzles = json.loads(re.search(r'const PUZZLES = (\[.*?\]);\s', page, re.S).group(1))
have = {(p['lvl'], p['n']) for p in puzzles}

# Build ahead: from 13:00 UK the feed already holds the item for tomorrow's email (dated 00:05 tomorrow),
# because GitHub's scheduled runs can start many hours late. Brevo sends at 10:00 UK (it arrived 10:11 on 11 Dec),
# so the 3-hour gap keeps today's item in place until well after Brevo has read it. Any run from 13:00 to 10:00
# next morning is enough; the item's 00:05 date means nothing goes out early.
today = (dt.datetime.now(UK) + dt.timedelta(hours=11)).date()
today_n = (today - START).days + 1

def cell(href, text, dark):
    # Table-cell buttons: Outlook on Windows ignores inline-block, margins and padding on links
    bg, fg = ('#111111', '#ffffff') if dark else ('#ffffff', '#111111')
    return (f'<td align="center" bgcolor="{bg}" style="border:1px solid #111111;border-radius:22px;background:{bg};padding:10px 18px">'
            f'<a href="{href}" style="color:{fg};font-weight:600;text-decoration:none;display:block;white-space:nowrap">{text}</a></td>')

def buttons(cells):
    gap = '<td width="8" style="width:8px;font-size:0;line-height:0">&nbsp;</td>'
    return ('<table role="presentation" align="center" cellspacing="0" cellpadding="0" border="0" style="margin:0 auto"><tr>'
            + gap.join(cells) + '</tr></table>')

# 20 Dec 2026: new sending domain (hello@ecodji.com), so Hotmail/Outlook may file it as spam until people add us.
# A short box at the top of every email until Project 100's date; after that it drops out by itself.
SAFE_UNTIL = dt.date(2027, 2, 13)
safe_box = ('<table role="presentation" align="center" cellspacing="0" cellpadding="0" border="0" style="margin:0 auto 18px;max-width:440px">'
            '<tr><td bgcolor="#fff8e1" style="background:#fff8e1;border:1px solid #f0d58a;border-radius:10px;padding:10px 14px;font-size:14px;color:#111111;text-align:center">'
            '<b>Keep eCodji out of your spam:</b> add <a href="mailto:hello@ecodji.com" style="color:#2557b8">hello@ecodji.com</a> to your contacts. '
            'If this email landed in spam or Junk, tap <b>Not spam</b> too.</td></tr></table>') if dt.datetime.now(UK).date() <= SAFE_UNTIL else ''

items = []
for back in range(1, 2):                           # only the latest day, so a missed run never sends two puzzles at once
    n = today_n - back
    if n < 1: break
    day = START + dt.timedelta(days=n - 1)
    lv = [(k, name) for k, name in LEVELS if (k, n) in have]
    if not lv: continue
    nice = f"{day:%A} {day.day} {day:%B}"
    nxt = n + 1
    tries = buttons([cell(f'{SITE}/ecodji/?n={n}&l={k}&from=email', name, False) for k, name in lv])
    answers = ' · '.join(f'<a href="{SITE}/ecodji/?n={n}&l={k}&reveal=1&from=email" style="color:#2557b8">{name}</a>' for k, name in lv)
    tday = day + dt.timedelta(days=1)
    tnice = f"{tday:%A} {tday.day} {tday:%B}"
    # 24 Dec 2026 (Daniel): lead with today's puzzle; yesterday's goes below as the archive.
    pre = "The daily emoji code puzzle: every emoji is a letter. Can you crack today's five answers? Plus the puzzle archive and answers."   # inbox preview line (hidden in the email)
    pad = '&#847;&zwnj;&nbsp;' * 60                   # stops inboxes pulling the next text into the preview
    body = f'''<div style="display:none;font-size:1px;color:#ffffff;line-height:1px;max-height:0;max-width:0;opacity:0;overflow:hidden;mso-hide:all">{pre}{pad}</div>
<div style="font-family:Segoe UI,Helvetica,Arial,sans-serif;color:#111111;text-align:center;line-height:1.5">
<p style="font-size:22px;margin:0 0 4px"><b>Today's eCodji is out</b></p>
<p style="margin:0 0 14px;color:#777777;font-size:14px">No. {nxt} · {tnice} · Easy, Hard and Fiendish</p>
<div style="margin:0 0 22px">{buttons([cell(f"{SITE}/ecodji/?from=email", "Play today's eCodji", True)])}</div>
{safe_box}<hr style="border:0;border-top:1px solid #111111;margin:0 0 18px">
<p style="font-size:13px;letter-spacing:1px;color:#777777;margin:0 0 4px">FROM THE ARCHIVE</p>
<p style="margin:0 0 10px"><b>Yesterday's eCodji, No. {n}</b><br><span style="color:#777777;font-size:14px">{nice}</span></p>
<p style="margin:0 0 10px">Didn't crack it? Try again:</p>
<div style="margin:0 0 14px">{tries}</div>
<p style="margin:0;font-size:14px;color:#777777">Still stuck? Show me the answers: {answers}</p>
<p style="margin:14px 0 0;font-size:14px"><a href="{SITE}/ecodji/?archive=1&from=email" style="color:#2557b8">See every past eCodji in the archive</a></p>
</div>'''
    pub = dt.datetime.combine(day + dt.timedelta(days=1), dt.time(0, 5), UK)
    items.append(f'''  <item>
    <title>Today's eCodji, No. {nxt}, is out</title>
    <link>{SITE}/ecodji/?n={n}&amp;l=easy</link>
    <guid isPermaLink="false">ecodji-{n}</guid>
    <pubDate>{format_datetime(pub)}</pubDate>
    <description><![CDATA[{body}]]></description>
  </item>''')

feed = f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
<channel>
  <title>eCodji: today's puzzle</title>
  <link>{SITE}/ecodji/</link>
  <description>Today's eCodji, plus yesterday's to try again and its answers.</description>
  <language>en-gb</language>
  <lastBuildDate>{format_datetime(dt.datetime.now(UK))}</lastBuildDate>
{chr(10).join(items)}
</channel>
</rss>
'''
out = ROOT / 'ecodji/feed.xml'
if not out.exists() or out.read_text() .split('<lastBuildDate>')[0] + out.read_text().split('</lastBuildDate>')[-1] != feed.split('<lastBuildDate>')[0] + feed.split('</lastBuildDate>')[-1]:
    out.write_text(feed); print(f'feed.xml written: {len(items)} items, latest No. {today_n - 1} ({version})')
else:
    print('feed.xml unchanged')
