---
name: year-in-sport-reel
description: Create an animated "year in sport" recap video (vertical 1080x1920 Instagram Reel, TikTok or Story) from a person's own Strava activities. GPS routes draw themselves on top of each other in a glowing colour and fade while distance, time and elevation count up, with an optional carousel of personal photos and a full-screen photo intro. Use this skill whenever someone wants a Strava recap, year in review, training summary video, animated route map, running or cycling reel, or wants to turn their activities or GPX/FIT files into a shareable video, even if they never say "reel" or "skill".
compatibility: Python 3.9+ with Pillow is enough. The finished page saves the video from the browser. Node 22+, ffmpeg and Chrome are optional, for rendering the MP4 directly.
---

# Year in Sport Reel

> **For people:** you do not need to read or understand this file. Open Claude, start a new chat, attach this file and write: **"Make me this video."** Claude will guide you step by step. Have your Strava login ready, and a few photos if you like.

Produces an interactive HTML page from the person's own data, with a play button, a timeline and a **Save video** button, and where the tools allow it a finished MP4.

## How to guide the person

Assume they are not technical and may never have used a skill. If they just hand you this file, that means "make me this video". Reply in their language, say in two sentences what they will get, and start with step 1.

- One step at a time: one short instruction or question per message, then wait.
- Do the technical work yourself. Do not show commands, code, JSON or file paths unless asked, and do not ask them to install anything as long as another route works.
- Ask only for what you cannot find: their activities, photos, and taste (language, colours, which photo opens the video).
- Show a first version without photos early, then offer photos. Seeing it makes the rest easy to decide.

## Set up (Claude does this)

This single file contains everything, including the scripts at the end. Unpack them once; `THIS_FILE` is the path of this document:

```bash
python3 -c "import re,os,sys
for n,b in re.findall(r'^### FILE: (\S+)\n\n~~~~\w*\n(.*?)\n~~~~$',open(sys.argv[1],encoding='utf-8').read().replace(chr(13),''),re.S|re.M):
    p=os.path.join('reel-kit',n); os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w',encoding='utf-8').write(b+chr(10)); print(p)" THIS_FILE
```

It should print six files. `SKILL_DIR` below means the `reel-kit` folder. If you can only see this document as text, write the six files yourself, copied exactly. If you cannot run code at all, tell the person to turn on code execution and file creation in Claude's settings (Capabilities), or to use the Claude desktop app.

## 1. Get the activities

First look for data the person already has: an `export_*` folder from Strava in Downloads or Documents. Then pick a source.

**Strava connector, an MCP server (fastest).** If Strava tools are available, call `list_activities` with `include_polyline: true`, `range_start` and `range_end` for the year, `first: 100`, and raw units (leave `use_preferred_units` off, because the script expects metres and seconds). While `has_next_page` is true, fetch the next page with `end_cursor`. Save each complete response as `page1.json`, `page2.json` and so on. Large responses are often already saved to a file by the app; use that file. If the response exists only in the conversation and you have no way to get it into a file untouched, use the export below instead: retyping routes by hand is slow, and one wrong character breaks a route. If it is not connected, offer it as the first option and ask whether the person pays for a Strava subscription, because the server requires one. To connect: Claude's settings > Connectors > Strava > Connect, then sign in on Strava's page. If Strava is not in the list, add a custom connector with the address `https://mcp.strava.com/mcp`. In Claude Code: `claude mcp add --transport http strava https://mcp.strava.com/mcp`, then `/mcp` to sign in. Never ask for their Strava password. Without a subscription, go straight to the export below.

**Strava bulk export (works for free accounts).** Guide the person on a computer: strava.com > Settings > My Account > Download or Delete Your Account > Get Started > Request Your Archive. Warn them that the same page contains account deletion, and that they only need the archive request. The link arrives by email, often within a few hours. They give you the ZIP as it is, without unpacking it. If it is too big to upload, it is usually because of photos in the `media` folder: ask them to unzip it and send a new ZIP with only `activities.csv` and the `activities` folder.

**Another service.** Write `activities.json` yourself: a list of `{"id", "date": "2026-05-24T10:17:00", "name", "type", "km", "moving": seconds, "elev": metres, "pts": [[lat, lon], ...]}`. Leave `pts` empty for activities without GPS.

The only package needed is Pillow, for photos. If it is missing, install it in a virtual environment in the work folder and use that Python below. Then:

```bash
python3 SKILL_DIR/scripts/load_activities.py --year 2026 --out activities.json --strava page1.json page2.json
# or: --export path/to/export_123.zip   (both together also work)
```

Read the output before moving on:

- `POSSIBLE DUPLICATE` usually means one workout recorded by two devices. It inflates the totals, so keep the main device's version and rerun with `--exclude ID`. Tell the person what you dropped.
- `SKIPPED` or `could not read` means missing data. Fix it or say so.
- Export dates are in UTC, so a late-evening activity can land on the neighbouring day.
- Compare the totals with what the person sees in Strava if anything looks off.

## 2. Photos (optional)

They make the video personal. List the activities with dates, names and (if the connector gave them) places so the person can look for matching photos, and highlight trips, races and long days. 10 to 15 photos suit a 35 to 40 second video. Ask for originals, because messaging apps strip the capture date.

```bash
python3 SKILL_DIR/scripts/photos.py scan path/to/photos contact.jpg
```

It takes a folder, so put single photos into one first.

Look at the contact sheet. The grid lines are 10% apart and the yellow ones mark the middle. For each photo note where the face or main subject is, as `[x, y]` fractions of the photo: that is `focus`. Cards are cropped to 4:5 around that point. Use `zoom` 1.3 to 1.8 when the person is small in the frame.

Notes on dates:

- The capture date is read from the photo. If it is missing, ask, or set `date` when the event is obvious (say that you did).
- A photo from a day without an activity is shown between the neighbouring activities with only its own date. To tie it to an activity from another day, set `date` to that activity's date.

Mention it if a photo clearly shows children or someone else prominently, since the video will be public. The person decides.

## 3. Configure

Create `config.json` in the work folder. `SKILL_DIR/assets/config.example.json` is a full example. Only `activities` is required.

| Key | Meaning |
|---|---|
| `activities`, `output` | input JSON and output HTML, relative to the config file |
| `year` | big number on the poster |
| `locale` | `en-GB`, `en-US`, `cs-CZ`, `de-DE`...: number, date and plural formats |
| `units` | `metric` or `imperial` |
| `seconds` | upper limit for the counting part, default 30; few activities give a shorter video |
| `theme` | `neon` (dark, green), `orange` (light cream), or your own colours |
| `sports` | display names for activity types, for example `{"Run": "Run", "MountainBikeRide": "MTB"}` |
| `strings` | every text in the video |
| `photos` | list of `{file, focus, zoom, date, hero}`; only `file` is required |

- **Tagline:** adapt it to the sports the person really does. The default mentions swimming and riding.
- **Language:** translate all `strings` and `sports`, not just some. The `activities` string holds plural forms (`one`, `few`, `many`, `other`); give every form the language needs. Types in `sports` must match the types printed by step 1.
- **Hero:** set `"hero": true` on one strong photo, such as a finish line or a medal. The video opens on the finished poster, the photo grows to fill the screen within a second, and the last frame matches the first, so the reel loops. A portrait photo works best.
- **Own colours:** an object with any of `accent`, `accent_text`, `ink`, `old` (faded routes), `bg` (three colours, top to bottom), `card`, `page`, all as `#rrggbb`. Bright accents such as neon need a dark background to be readable; on a light background choose a deeper accent.

## 4. Build and check

```bash
python3 SKILL_DIR/scripts/build.py config.json
```

If Node 22+, ffmpeg and Chrome are available, check ten stills and then render the MP4:

```bash
node SKILL_DIR/scripts/render.mjs year-in-sport.html --check check.jpg
node SKILL_DIR/scripts/render.mjs year-in-sport.html year-in-sport.mp4
```

Look at `check.jpg` before the full render: faces inside the cards, no overlapping or cut texts, all words in the right language, last frame showing the totals from step 1.

If any of those tools is missing, do not ask the person to install them. Give them the HTML file: they download it, open it in Chrome, Edge or Safari **on a computer**, and click **Save video**. It plays once in real time while recording, so the tab must stay open and visible. The result is an MP4 in current browsers. If it ends in `.webm`, Instagram will not accept it: have them use an up-to-date Chrome. The button may not work inside a preview in the chat, so ask them to download the file first. Since you could not check the stills yourself, ask them for a screenshot if anything looks wrong.

## 5. Hand over

Give the person the video (or the HTML and how to save the video), the totals, and any decision you made for them (dropped duplicates, photos with guessed dates). Also tell them:

- The video is silent on purpose. Adding a song inside Instagram keeps licensing simple.
- Check the preview in Instagram before posting. The layout keeps texts away from its buttons, but phones differ.
- Offer a caption. Use only facts from the data or from the person: a short first line that works before "more", the main numbers, two or three highlights, one question, and a few relevant hashtags.

## Design choices worth keeping

- **Routes are centred on each other, not placed on a map.** People train in many places, so a real map would be mostly empty. It also avoids showing where someone lives. Short routes are enlarged so they stay visible.
- **Newest route on top, glowing, then fading.** This is what makes the video readable. Do not let all routes stay bright until the final frame.
- **Counters move together with the route being drawn**, so each activity visibly adds something.
- **The bottom 250 px, the right edge and the very top stay free of text**, because Instagram covers them.

## Privacy

The person's data goes only to Claude and stays in this conversation or on their computer. Do not upload activities or photos anywhere, and use only their own data. Raw GPS stays in `activities.json` and the Strava files, so they should share the video or the HTML, not the work folder. The HTML contains the photos and the route shapes, but no coordinates.

---

# Files

Nothing below needs to be read by a person.

### FILE: scripts/load_activities.py

~~~~python
#!/usr/bin/env python3
"""Turn Strava data into activities.json.

  load_activities.py --year 2026 --out activities.json --strava page1.json [page2.json ...]
  load_activities.py --year 2026 --out activities.json --export path/to/export_123   (folder or the .zip as downloaded)
Both sources together also work: the connector decides what counts, the export adds detailed tracks.
--exclude ID [ID ...] drops duplicates or unwanted activities.
"""
import argparse, csv, datetime as dt, gzip, io, json, os, re, sys, zipfile, xml.etree.ElementTree as ET

def polyline(s):
    i = la = lo = 0; out = []
    while i < len(s):
        v = []
        for _ in range(2):
            r = sh = 0
            while True:
                b = ord(s[i]) - 63; i += 1; r |= (b & 31) << sh; sh += 5
                if b < 32: break
            v.append(~(r >> 1) if r & 1 else r >> 1)
        la += v[0]; lo += v[1]; out.append((la / 1e5, lo / 1e5))
    return out

def number(s):
    s = re.sub(r'[\s\u00a0\u202f]', '', s or '')
    if not s: return 0.0
    if ',' in s and '.' in s:                      # the last separator is the decimal one
        s = s.replace(',', '') if s.rfind('.') > s.rfind(',') else s.replace('.', '').replace(',', '.')
    return float(s.replace(',', '.'))

def csv_date(s):
    s = re.sub(r'[\u00a0\u202f]', ' ', s).strip()
    for f in ('%b %d, %Y, %I:%M:%S %p', '%d %b %Y, %H:%M:%S', '%d. %m. %Y %H:%M:%S', '%d.%m.%Y, %H:%M:%S',
              '%d.%m.%Y %H:%M:%S', '%d/%m/%Y, %H:%M:%S', '%d/%m/%Y %H:%M:%S', '%Y-%m-%d %H:%M:%S'):
        try: return dt.datetime.strptime(s, f)
        except ValueError: pass

def fit(raw):
    """Minimal FIT reader: only GPS positions and the first timestamp of 'record' messages, no extra packages."""
    pts, first, base = [], None, 0
    while base + 14 <= len(raw) and raw[base + 8:base + 12] == b'.FIT':
        pos = base + raw[base]; end = pos + int.from_bytes(raw[base + 4:base + 8], 'little'); defs = {}
        while pos < min(end, len(raw)):
            h = raw[pos]; pos += 1
            if h & 0xC0 == 0x40:                   # definition message
                order = 'big' if raw[pos + 1] else 'little'; num = int.from_bytes(raw[pos + 2:pos + 4], order); n = raw[pos + 4]; pos += 5
                F = [(raw[pos + 3 * i], raw[pos + 3 * i + 1]) for i in range(n)]; pos += 3 * n; dev = 0
                if h & 0x20: m = raw[pos]; pos += 1; dev = sum(raw[pos + 3 * i + 1] for i in range(m)); pos += 3 * m
                defs[h & 15] = (order, num, F, dev); continue
            order, num, F, dev = defs[(h >> 5) & 3 if h & 0x80 else h & 15]; v = {}
            for f, size in F:
                if num == 20 and f in (0, 1, 253): v[f] = int.from_bytes(raw[pos:pos + size], order, signed=f != 253)
                pos += size
            pos += dev
            if num == 20:
                if first is None and 253 in v: first = dt.datetime(1989, 12, 31) + dt.timedelta(seconds=v[253])
                if v.get(0, 0x7FFFFFFF) != 0x7FFFFFFF and v.get(1, 0x7FFFFFFF) != 0x7FFFFFFF: pts.append((v[0] * 180 / 2**31, v[1] * 180 / 2**31))
        base = end + 2
    return pts, first

def track(path, raw):
    """-> (points, first timestamp or None)"""
    if path.endswith('.gz'): raw = gzip.decompress(raw); path = path[:-3]
    pts, first = [], None
    if path.lower().endswith('.fit'):
        pts, first = fit(raw)
    else:                                          # GPX or TCX
        lat = None
        for e in ET.fromstring(raw.strip()).iter():
            tag = e.tag.rsplit('}', 1)[-1]
            if tag == 'trkpt': pts.append((float(e.get('lat')), float(e.get('lon'))))
            elif tag == 'LatitudeDegrees': lat = float(e.text)
            elif tag == 'LongitudeDegrees' and lat is not None: pts.append((lat, float(e.text)))
            elif tag.lower() == 'time' and first is None and e.text:
                first = dt.datetime.fromisoformat(e.text.strip().replace('Z', '+00:00')[:19])
    return pts, first

def from_export(root, year):
    # Header names are translated to the account language but the column order is stable, so use positions.
    if os.path.isfile(root):
        z = zipfile.ZipFile(root); top = min((n for n in z.namelist() if n.endswith('activities.csv')), key=len)[:-len('activities.csv')]
        read = lambda n: z.read(top + n)
    else: read = lambda n: open(os.path.join(root, n), 'rb').read()
    rows = list(csv.reader(io.StringIO(read('activities.csv').decode('utf-8-sig'))))[1:]
    out = []
    for x in rows:
        d = csv_date(x[1])
        if d and d.year != year: continue
        pts, first = [], None
        if x[12]:
            try: pts, first = track(x[12], read(x[12]))
            except Exception as e: print(f'! could not read {x[12]}: {e!r}')
        d = d or first
        if d is None: print(f'! SKIPPED, unknown date format: {x[1]!r} ({x[2]})'); continue
        if d.year != year: continue
        out.append(dict(id=x[0], date=d.strftime('%Y-%m-%dT%H:%M:%S'), name=x[2], type=x[3], km=number(x[17]) / 1000,
                        moving=number(x[16]) or number(x[15]), elev=number(x[20]), pts=pts))
    return out

def from_strava(files, year):
    out = []
    for f in files:
        d = json.load(open(f, encoding='utf-8'))
        if d.get('has_next_page') and f == files[-1]: print('! The last page says there are more activities: fetch the next page.')
        for a in d['activities']:
            if not a['start_local'].startswith(str(year)): continue
            s = a['summary']
            out.append(dict(id=str(a['id']), date=a['start_local'][:19], name=a['name'], type=a['sport_type'], km=s.get('distance', 0) / 1000,
                            moving=s.get('moving_time', 0), elev=s.get('elevation_gain') or 0, pts=polyline(a.get('reduced_polyline') or '')))
    return list({a['id']: a for a in out}.values())

p = argparse.ArgumentParser(); p.add_argument('--year', type=int, required=True); p.add_argument('--out', default='activities.json')
p.add_argument('--strava', nargs='+'); p.add_argument('--export'); p.add_argument('--exclude', nargs='*', default=[])
o = p.parse_args()
if not (o.strava or o.export): p.error('give --strava and/or --export')
exp = from_export(o.export, o.year) if o.export else []
if o.strava:
    A = from_strava(o.strava, o.year)
    for a in A:
        for e in exp:
            if a['date'][:10] == e['date'][:10] and abs(a['km'] - e['km']) < .015 and abs(a['moving'] - e['moving']) < 3 and len(e['pts']) > len(a['pts']):
                a['pts'] = e['pts']
else: A = exp
A = sorted((a for a in A if a['id'] not in o.exclude), key=lambda a: a['date'])
if not A: sys.exit(f'No activities found for {o.year}.')
for a in A: print(a['id'], a['date'][:16], a['type'], f"{a['km']:.2f} km", f"{a['moving'] / 60:.0f} min", f"{a['elev']:.0f} m", f"{len(a['pts'])} pts", a['name'], sep=' | ')
T = [dt.datetime.fromisoformat(a['date']) for a in A]
for i in range(1, len(A)):
    if (T[i] - T[i - 1]).total_seconds() < 300:
        print(f"? POSSIBLE DUPLICATE: {A[i - 1]['id']} ({A[i - 1]['name']}, {A[i - 1]['km']:.2f} km) and {A[i]['id']} ({A[i]['name']}, {A[i]['km']:.2f} km)")
json.dump(A, open(o.out, 'w', encoding='utf-8'), ensure_ascii=False)
print(f"TOTAL {len(A)} activities, {sum(a['km'] for a in A):.1f} km, {sum(a['moving'] for a in A) / 3600:.1f} h, {int(sum(a['elev'] for a in A) + .5)} m, "
      f"{sum(len(a['pts']) > 10 for a in A)} with a route; types: {sorted({a['type'] for a in A})}")
~~~~

### FILE: scripts/photos.py

~~~~python
#!/usr/bin/env python3
"""Shared photo helpers. As a command: photos.py scan PHOTO_DIR contact.jpg
prints size and capture date of every photo and draws a contact sheet with a 10% grid for picking focus points."""
import glob, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageOps
try:
    import pillow_heif; pillow_heif.register_heif_opener()
except ImportError: pass
EXT = ('.jpg', '.jpeg', '.png', '.webp', '.heic', '.heif')

def load(path):
    """-> (upright RGB image, 'YYYY-MM-DD' from EXIF or None)"""
    try: im = Image.open(path)
    except Exception:
        if sys.platform != 'darwin': raise SystemExit(f'Cannot open {path}: install "pillow-heif" for HEIC, or convert it to JPG.')
        t = os.path.join(tempfile.mkdtemp(), 'x.jpg')
        subprocess.run(['sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', '95', path, '--out', t], check=True, stdout=subprocess.DEVNULL)
        im = Image.open(t)
    ex = im.getexif(); d = ex.get_ifd(0x8769).get(36867) or ex.get(306)
    return ImageOps.exif_transpose(im).convert('RGB'), d and str(d)[:10].replace(':', '-')

def scan(folder, out):
    F = sorted(f for f in glob.glob(os.path.join(folder, '*')) if f.lower().endswith(EXT))
    if not F: raise SystemExit('No photos found.')
    cols, cw, ch = 5, 390, 560; S = Image.new('RGB', (cols * cw, -(-len(F) // cols) * ch), '#222'); g = ImageDraw.Draw(S)
    for i, f in enumerate(F):
        im, d = load(f); print(f"{i + 1:2} | {os.path.basename(f)} | {im.width}x{im.height} | {d or 'NO DATE'}")
        im.thumbnail((cw - 10, ch - 30)); x, y = i % cols * cw, i // cols * ch + 22; S.paste(im, (x, y)); g.text((x + 2, y - 16), f'{i + 1}  {os.path.basename(f)[:34]}  {d}', fill='white')
        for k in range(1, 10):
            c = '#ff0' if k == 5 else '#bbb'
            g.line((x + im.width * k / 10, y, x + im.width * k / 10, y + im.height), fill=c); g.line((x, y + im.height * k / 10, x + im.width, y + im.height * k / 10), fill=c)
    S.save(out, quality=88); print('contact sheet:', out)

if __name__ == '__main__':
    if len(sys.argv) != 4 or sys.argv[1] != 'scan': raise SystemExit(__doc__)
    scan(sys.argv[2], sys.argv[3])
~~~~

### FILE: scripts/build.py

~~~~python
#!/usr/bin/env python3
"""build.py config.json -> one self-contained HTML file. Paths in the config are relative to the config file."""
import base64, io, json, math, os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from photos import load
THEMES = {
 'neon': dict(accent='#39ff14', accent_text='#39ff14', ink='#f3f8f2', old='#889c8e', bg=['#0f1a13', '#0a120d', '#050906'], card='#16211a', page='#000000'),
 'orange': dict(accent='#e8540f', accent_text='#c94309', ink='#12110f', old='#5c5650', bg=['#f7f5f1', '#f6efe5', '#f0e2d6'], card='#d9cfc3', page='#1b1917')}
STR = dict(title='MY YEAR IN SPORT', tagline=['Swim, ride, run and ', 'enjoy it'], distance='DISTANCE', moving_time='MOVING TIME', elevation='ELEVATION',
           activities=dict(one='ACTIVITY', other='ACTIVITIES'), hour='h', minute='m', play='Play', pause='Pause', replay='Replay', save='Save video', saving='Recording, keep this tab open', page_title='My year in sport')
cfgp = os.path.abspath(sys.argv[1]); C = json.load(open(cfgp, encoding='utf-8')); rel = lambda p: os.path.join(os.path.dirname(cfgp), os.path.expanduser(p))
th = C.get('theme', 'neon')
if isinstance(th, str) and th not in THEMES: sys.exit(f'Unknown theme {th!r}: use {list(THEMES)} or an object with your own colours.')
theme = dict(THEMES[th]) if isinstance(th, str) else {**THEMES['neon'], **th}
strings = {**STR, **C.get('strings', {})}

def even(X, Y, n):                                  # equal steps along the route, so the line draws at a steady speed
    D = [0]
    for i in range(1, len(X)): D.append(D[-1] + math.hypot(X[i] - X[i-1], Y[i] - Y[i-1]))
    A, B, j = [], [], 0
    for k in range(n):
        t = D[-1] * k / (n - 1)
        while j < len(D) - 2 and D[j+1] < t: j += 1
        u = min(1, max(0, (t - D[j]) / ((D[j+1] - D[j]) or 1)))
        A.append(X[j] + (X[j+1] - X[j]) * u); B.append(Y[j] + (Y[j+1] - Y[j]) * u)
    return A, B

acts = sorted(json.load(open(rel(C['activities']), encoding='utf-8')), key=lambda a: a['date'])
if not acts: sys.exit('activities file is empty')
n = 600 if len(acts) <= 100 else 250; R = []
for a in acts:
    P = a.get('pts') or []; r = dict(d=a['date'][:10], t=C.get('sports', {}).get(a['type'], a['type']), km=a['km'], s=a['moving'], e=a['elev'], p=None)
    if len(P) > 10:
        k = math.cos(math.radians(sum(p[0] for p in P) / len(P)))
        X, Y = even([p[1] * k * 111.32 for p in P], [-p[0] * 111.32 for p in P], n)
        cx, cy = (min(X) + max(X)) / 2, (min(Y) + max(Y)) / 2; ext = max((max(X) - min(X)) / 900, (max(Y) - min(Y)) / 640)
        if ext > 1e-6: r['raw'] = [(x - cx, y - cy) for x, y in zip(X, Y)]; r['ext'] = ext
    R.append(r)
big = max((r.get('ext', 0) for r in R), default=0)
for r in R:                                         # centred and size-compressed: no real map position survives in the output
    if 'raw' in r: s = (r['ext'] / big) ** .16 / r.pop('ext'); r['p'] = [[round(x * s, 1), round(y * s, 1)] for x, y in r.pop('raw')]

uri = lambda im, q: (lambda b: (im.save(b, 'JPEG', quality=q), 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode())[1])(io.BytesIO())
PH = []; heroes = 0
for k, p in enumerate(C.get('photos', [])):
    im, exif = load(rel(p['file'])); W, H = im.size; date = p.get('date') or exif
    if not date: sys.exit(f"{p['file']} has no capture date: add \"date\": \"YYYY-MM-DD\" in the config.")
    same = [i for i, r in enumerate(R) if r['d'] == date]; before = [i for i, r in enumerate(R) if r['d'] < date]
    i = same[0] if same else before[-1] if before else 0
    fx, fy = p.get('focus', [.5, .4]); cw = min(W, H * .8) / max(1, p.get('zoom', 1)); ch = cw / .8
    x = max(0, min(fx * W - cw / 2, W - cw)); y = max(0, min(fy * H - .55 * ch, H - ch))   # face slightly low: Instagram covers the top
    q = dict(i=i, k=k, label=None if same else date, src=uri(im.resize((648, 810), Image.LANCZOS, box=(x, y, min(W, x + cw), min(H, y + ch))), 90))
    if p.get('hero'):
        heroes += 1; sc = max(1080 / W, 1920 / H)
        q.update(full=uri(im.resize((round(W * sc), round(H * sc)), Image.LANCZOS), 92), W=W, H=H, cw=cw, cx=x, cy=y, fx=fx, fy=fy)
    PH.append(q); print(f"photo {os.path.basename(p['file'])} -> {date}, " + (f"activity {R[i]['t']}" if same else 'no activity that day, shown with its own date'))
if heroes > 1: sys.exit('Only one photo can be the hero.')
PH.sort(key=lambda q: (q['i'], q['k']))
year = str(C.get('year') or R[0]['d'][:4])
CFG = dict(locale=C.get('locale', 'en-GB'), units=C.get('units', 'metric'), seconds=C.get('seconds', 30), year=year, S=strings, theme=theme)
J = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'template.html'), encoding='utf-8').read()
out = rel(C.get('output', 'year-in-sport.html'))
for a, b in (('/*CFG*/{}', J(CFG)), ('/*DATA*/[]', J(R)), ('/*PHOTOS*/[]', J(PH))): t = t.replace(a, b)
open(out, 'w', encoding='utf-8').write(t)
print(f"{len(R)} activities, {sum(r['km'] for r in R):.1f} km, {sum(r['s'] for r in R) / 3600:.2f} h, {int(sum(r['e'] for r in R) + .5)} m, {len(PH)} photos -> {out}")
~~~~

### FILE: scripts/render.mjs

~~~~js
#!/usr/bin/env node
// render.mjs page.html out.mp4 [--check sheet.jpg] | render.mjs page.html --check sheet.jpg
// Draws every frame in headless Chrome and encodes with ffmpeg. --check makes a sheet of 10 stills.
// Needs Node 22+, ffmpeg and Chrome/Chromium/Edge (set CHROME=/path/to/binary if it is not found).
import {spawn,spawnSync} from 'node:child_process';import fs from 'node:fs';import os from 'node:os';import path from 'node:path';import {pathToFileURL} from 'node:url';
const a=process.argv.slice(2),ci=a.indexOf('--check'),sheet=ci>=0?a.splice(ci,2)[1]:null,[html,out]=a,FPS=30;
const die=m=>{console.error(m);process.exit(1)};
if(!html||(!out&&!sheet))die('usage: render.mjs page.html [out.mp4] [--check sheet.jpg]');
if(!fs.existsSync(html))die('File not found: '+html);
if(typeof WebSocket==='undefined')die('Node 22 or newer is required.');
if(spawnSync('ffmpeg',['-version']).status!==0)die('ffmpeg was not found.');
function chrome(){const h=os.homedir(),c=[process.env.CHROME];
 for(const r of [h+'/Library/Caches/ms-playwright',h+'/.cache/ms-playwright',(process.env.LOCALAPPDATA||h)+'/ms-playwright',process.env.PLAYWRIGHT_BROWSERS_PATH])if(r&&fs.existsSync(r))
  for(const d of fs.readdirSync(r).filter(d=>d.startsWith('chromium')).sort().reverse())for(const s of fs.readdirSync(path.join(r,d)))for(const b of ['chrome-headless-shell','headless_shell','chrome','chrome.exe','chrome-headless-shell.exe'])c.push(path.join(r,d,s,b));
 c.push('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','/Applications/Chromium.app/Contents/MacOS/Chromium','/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge','/usr/bin/google-chrome','/usr/bin/chromium','/usr/bin/chromium-browser','C:/Program Files/Google/Chrome/Application/chrome.exe','C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe');
 return c.find(f=>f&&fs.existsSync(f)&&fs.statSync(f).isFile())||die('No Chrome found. Set CHROME=/path/to/chrome.')}
const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'reel-')),prof=path.join(tmp,'profile'),fr=path.join(tmp,'frames');fs.mkdirSync(fr);
const p=spawn(chrome(),['--headless','--remote-debugging-port=0','--user-data-dir='+prof,'--no-first-run','--hide-scrollbars','about:blank'],{stdio:'ignore'});
const wait=ms=>new Promise(r=>setTimeout(r,ms));
try{
 let port;for(let i=0;i<100&&!port;i++){await wait(150);try{port=fs.readFileSync(path.join(prof,'DevToolsActivePort'),'utf8').split('\n')[0]}catch{}}
 if(!port)throw Error('Chrome did not start.');
 const url=pathToFileURL(path.resolve(html)).href+'#render';
 async function open(){const tab=await(await fetch(`http://127.0.0.1:${port}/json/new?${encodeURIComponent(url)}`,{method:'PUT'})).json(),ws=new WebSocket(tab.webSocketDebuggerUrl);await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j});
  let id=0;const cb={};ws.onmessage=m=>{m=JSON.parse(m.data);cb[m.id]?.(m);delete cb[m.id]};
  const ev=e=>new Promise((r,j)=>{cb[++id]=m=>m.error||m.result.exceptionDetails?j(Error(JSON.stringify(m).slice(0,600))):r(m.result.result.value);ws.send(JSON.stringify({id,method:'Runtime.evaluate',params:{expression:e,awaitPromise:true,returnByValue:true}}))});
  for(let i=0;i<100;i++){if(await ev("document.readyState==='complete'&&typeof DUR==='number'"))break;await wait(100)}
  await ev('ready.then(()=>1)');return ev}
 const shot=async(ev,t,f)=>fs.writeFileSync(f,Buffer.from((await ev(`render(${t});c.toDataURL('image/jpeg',.96)`)).split(',')[1],'base64'));
 const ff=(...x)=>{const r=spawnSync('ffmpeg',['-v','error','-y',...x],{stdio:'inherit'});if(r.status!==0)throw Error('ffmpeg failed')};
 const ev=await open(),dur=await ev('DUR');
 if(sheet){for(let i=0;i<10;i++)await shot(ev,[0,1.5/dur,2.3/dur,.13,.25,.4,.55,.7,.85,1][i]*dur,path.join(tmp,`s${i}.jpg`));
  ff('-i',path.join(tmp,'s%d.jpg'),'-vf','scale=400:-1,tile=5x2:padding=4','-frames:v','1',path.resolve(sheet));console.log('check sheet:',sheet)}
 if(out){const total=Math.round(dur*FPS),N=Math.max(2,Math.min(6,os.cpus().length-2)),tabs=[ev,...await Promise.all(Array.from({length:N-1},open))];
  await Promise.all(tabs.map(async(e,w)=>{for(let i=w;i<total;i+=N)await shot(e,i/FPS,path.join(fr,String(i).padStart(5,'0')+'.jpg'))}));
  ff('-framerate',String(FPS),'-i',path.join(fr,'%05d.jpg'),'-vf','scale=in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int+full_chroma_inp+lanczos,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','16','-preset','fast','-movflags','+faststart',path.resolve(out));
  console.log(`${out}: ${total} frames, ${dur.toFixed(1)} s`)}
}finally{p.kill();await wait(400);fs.rmSync(tmp,{recursive:true,force:true,maxRetries:5,retryDelay:200})}
~~~~

### FILE: assets/config.example.json

~~~~json
{
  "activities": "activities.json",
  "output": "year-in-sport.html",
  "year": 2026,
  "locale": "en-GB",
  "units": "metric",
  "seconds": 30,
  "theme": "neon",
  "sports": {"Run": "Run", "TrailRun": "Trail run", "Ride": "Ride", "MountainBikeRide": "Mountain bike", "Swim": "Swim", "Hike": "Hike", "Walk": "Walk", "Workout": "Workout", "NordicSki": "Nordic ski", "InlineSkate": "Inline skate"},
  "strings": {
    "page_title": "My year in sport",
    "title": "MY YEAR IN SPORT",
    "tagline": ["Swim, ride, run and ", "enjoy it"],
    "distance": "DISTANCE",
    "moving_time": "MOVING TIME",
    "elevation": "ELEVATION",
    "activities": {"one": "ACTIVITY", "other": "ACTIVITIES"},
    "hour": "h", "minute": "m",
    "play": "Play", "pause": "Pause", "replay": "Replay",
    "save": "Save video", "saving": "Recording, keep this tab open"
  },
  "photos": [
    {"file": "photos/spring-run.jpg", "focus": [0.5, 0.4]},
    {"file": "photos/big-ride.heic", "focus": [0.6, 0.45], "zoom": 1.4},
    {"file": "photos/from-whatsapp.jpg", "date": "2026-08-30"},
    {"file": "photos/finish-line.jpg", "focus": [0.55, 0.45], "hero": true}
  ]
}
~~~~

### FILE: assets/template.html

~~~~html
<!DOCTYPE html><html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title></title>
<style>html,body{margin:0;height:100%}body{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px}
canvas{height:calc(100vh - 76px);max-width:100vw;object-fit:contain;border-radius:14px}
.c{display:flex;gap:12px;width:min(560px,92vw)}button{font:600 15px system-ui,sans-serif;border:0;border-radius:9px;padding:8px 16px;min-width:88px}input{flex:1}</style>
<canvas id="c" width="1080" height="1920"></canvas><div class="c"><button id="b"></button><button id="v"></button><input id="r" type="range" min="0" step="0.01" aria-label="Timeline"></div>
<script>
const CFG=/*CFG*/{};
const A=/*DATA*/[];
const PH=/*PHOTOS*/[];
const {S,theme:TH,locale:LOC}=CFG,NEON=TH.accent,TXT=TH.accent_text,INK=TH.ink,F='"Avenir Next",Outfit,Montserrat,"Segoe UI","Helvetica Neue",Arial,sans-serif';
const rgb=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)),OR=rgb(NEON),GR=rgb(TH.old),IK=rgb(INK);
document.documentElement.lang=LOC;document.title=`${S.page_title} ${CFG.year}`;document.body.style.background=TH.page;
const cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),ease=v=>v<.5?2*v*v:1-(2-2*v)**2/2;
const HAS=PH.length>0,INTRO=PH.findIndex(p=>p.full),HERO=INTRO<0?PH.length-1:INTRO,SW=1.2,FADE=2.4;
// Timeline: 1.5 s per photo; activities without a photo share the rest of CFG.seconds, at most 0.3 s each.
let T=INTRO<0?.6:3.1;const has=i=>PH.some(p=>p.i===i),plain=A.filter((a,i)=>!has(i)).length,budget=Math.max(0,CFG.seconds-1.5*PH.length);
A.forEach((a,i)=>{const ps=PH.filter(p=>p.i===i);a.w=1;if(a.p){let l=0;for(let k=1;k<a.p.length;k++)l+=Math.hypot(a.p[k][0]-a.p[k-1][0],a.p[k][1]-a.p[k-1][1]);a.w=cl(3500/l,.35,1)}
 a.t0=T;a.dr=ps.length?1.4:.95;
 if(ps.length){if(ps[0].label)T+=.3;ps.forEach(p=>{p.t=T;T+=1.5})}
 else{let b=i,e=i;while(b>0&&!has(b-1))b--;while(e<A.length-1&&!has(e+1))e++;const n=e-b+1;T+=Math.min(.3,Math.max(1.4/n,budget/plain))}});
const END=T+.6,DUR=END+4.2;
const FULL=new Image();if(INTRO>=0)FULL.src=PH[INTRO].full;
for(const p of PH){p.im=new Image();p.im.src=p.src}
const c=document.getElementById('c'),x=c.getContext('2d');
const num=(v,d=0)=>v.toLocaleString(LOC,{minimumFractionDigits:d,maximumFractionDigits:d}),MI=CFG.units==='imperial';
const D=(s,o)=>new Date(s+'T12:00:00').toLocaleDateString(LOC,o),day=s=>D(s,{day:'numeric',month:'short'}),PL=new Intl.PluralRules(LOC);
const mix=k=>OR.map((o,i)=>Math.round(o+(GR[i]-o)*k)).join();
const font=(w,z,ls=0)=>{x.font=`${w} ${z}px ${F}`;x.letterSpacing=ls+'px'};
// max = widest allowed; longer translations shrink instead of overlapping
function text(s,X,Y,z,w,col,{al='left',ls=0,max=1e4}={}){font(w,z,ls);const m=x.measureText(s).width;if(m>max)font(w,z*max/m,ls);x.fillStyle=col;x.textAlign=al;x.fillText(s,X,Y)}
function rule(a,b,d,e){x.strokeStyle=`rgba(${IK},.26)`;x.lineWidth=2;x.beginPath();x.moveTo(a,b);x.lineTo(d,e);x.stroke()}
function path(p,f){const n=(p.length-1)*f,k=Math.floor(n);x.beginPath();x.moveTo(...p[0]);for(let i=1;i<=k;i++)x.lineTo(...p[i]);
 let e=p[k];if(k<p.length-1){const q=p[k+1],u=n-k;e=[e[0]+(q[0]-e[0])*u,e[1]+(q[1]-e[1])*u];x.lineTo(...e)}return e}
function photos(t){
 let pos=INTRO<0?0:HERO*(1-ease(cl((t-2.45)/.65)));for(let i=1;i<PH.length;i++)pos+=ease(cl((t-PH[i].t+.12)/.5));
 pos+=(HERO-pos)*ease(cl((t-END)/.9));
 const o=PH.map((p,i)=>[p,i-pos]).filter(q=>Math.abs(q[1])<2.2).sort((a,b)=>Math.abs(b[1])-Math.abs(a[1]));
 for(const [p,k] of o){const q=Math.min(1,Math.abs(k)),sc=1-.2*q,w=432*sc,h=540*sc,X=540+k*412,Y=304;
  x.save();x.globalAlpha=1-.5*q;x.shadowColor=`rgba(${OR},.28)`;x.shadowBlur=30*(1-q);x.shadowOffsetY=10*(1-q);x.fillStyle=TH.card;x.beginPath();x.roundRect(X-w/2,Y-h/2,w,h,30*sc);x.fill();
  x.shadowColor='transparent';x.clip();const z=1+.05*cl((t-p.t)/2.5)*(1-cl((t-END)/.9));x.drawImage(p.im,X-w*z/2,Y-h*z/2,w*z,h*z);x.restore()}
}
// Intro: finished poster -> hero photo fills the screen -> back into the carousel with counters at zero.
// Frame 0 equals the last frame, so the reel loops without a jump.
function render(t){if(INTRO<0)return frame(t);frame(t<SW?DUR:t);const k=ease(cl((t-.3)/.7))*(1-ease(cl((t-1.85)/.6)));if(k<=0)return;
 const h=PH[INTRO],m=(a,b)=>a+(b-a)*k,push=1+.05*cl((t-.9)/1.2)*k,u=432/h.cw,v=Math.max(1080/h.W,1920/h.H);
 x.save();x.shadowColor=`rgba(${OR},.28)`;x.shadowBlur=30;x.fillStyle=TH.card;x.beginPath();x.roundRect(m(324,0),m(34,0),m(432,1080),m(540,1920),m(30,0));x.fill();x.shadowColor='transparent';x.clip();
 x.translate(540,m(304,960));x.scale(push,push);x.translate(-540,-m(304,960));
 x.drawImage(FULL,m(324-h.cx*u,cl(540-h.fx*h.W*v,1080-h.W*v,0)),m(34-h.cy*u,cl(960-h.fy*h.H*v,1920-h.H*v,0)),m(h.W*u,h.W*v),m(h.H*u,h.H*v));x.restore()}
function frame(t){
 const g=x.createLinearGradient(0,0,0,1920);TH.bg.forEach((b,i)=>g.addColorStop([0,.6,1][i],b));x.fillStyle=g;x.fillRect(0,0,1080,1920);
 let n=0,km=0,s=0,e=0,cur=-1;
 A.forEach((a,i)=>{const f=ease(cl((t-a.t0)/(a.p?a.dr:.3)));if(t>=a.t0){n++;cur=i}km+=a.km*f;s+=a.s*f;e+=a.e*f});
 x.save();if(HAS){x.translate(540,925);x.scale(.82,.82)}else x.translate(540,745);x.lineJoin=x.lineCap='round';const fin=ease(cl((t-END)/1.2)),heads=[];
 for(const a of A){if(!a.p||t<a.t0)continue;const f=ease(cl((t-a.t0)/a.dr)),k=cl((t-a.t0-a.dr)/FADE),hot=1-k,kk=k*(1-fin*.9),h=path(a.p,f);
  if(hot>0){x.save();x.shadowColor=`rgba(${OR},${.75*hot})`;x.shadowBlur=26*a.w;x.strokeStyle=`rgba(${OR},${.45*hot})`;x.lineWidth=6*a.w;x.stroke();x.restore()}
  x.strokeStyle=`rgba(${mix(kk)},${Math.min(1,.42+.58*hot+fin*cl(12/A.length,0,.5))})`;x.lineWidth=(2+3.5*hot)*Math.max(a.w,.5);x.stroke();if(f<1)heads.push(h)}
 for(const h of heads){x.beginPath();x.arc(...h,10,0,7);x.fillStyle='#fff';x.fill();x.lineWidth=5;x.strokeStyle=NEON;x.stroke()}
 x.restore();
 const L=96,RR=900;if(HAS)photos(t);
 if(cur>=0){const a=A[cur],pl=PH.filter(p=>t>=p.t-.12).at(-1),mo={month:'long'},m0=D(A[0].d,mo),m1=D(A.at(-1).d,mo);
  const l=t>END?(m0===m1?m0:`${m0} – ${m1}`):pl?.label&&pl.i===cur?day(pl.label):`${day(a.d)} · ${a.t}`,Y=HAS?600:300;
  font(600,30);const w=x.measureText(l).width+48;x.fillStyle=`rgba(${OR},.15)`;x.beginPath();x.roundRect(540-w/2,Y,w,56,28);x.fill();text(l,540,Y+39,30,600,TXT,{al:'center'})}
 text(S.title,L,1250,38,700,TXT,{ls:1,max:585});
 x.save();font(900,186,-4);const yw=x.measureText(CFG.year).width;x.translate(L-6,1407);x.scale(588/yw,1);text(CFG.year,0,0,186,900,INK,{ls:-4});x.restore();
 rule(714,1260,714,1407);text(num(n),740,1337,92,700,NEON,{max:165});text(S.activities[PL.select(n)]??S.activities.other,742,1391,30,600,INK,{max:165});
 rule(L,1447,RR,1447);rule(362,1471,362,1561);rule(652,1471,652,1561);const sp=/^en/.test(LOC)?'':' ';
 [[S.distance,MI?num(km*.621371,1)+' mi':num(km,1)+' km',NEON,L,250],[S.moving_time,`${num(Math.floor(s/3600))}${sp}${S.hour} ${Math.floor(s%3600/60)}${sp}${S.minute}`,INK,388,248],[S.elevation,MI?num(e*3.28084)+' ft':num(e)+' m',INK,678,232]]
  .forEach(([a,b,col,X,max])=>{text(a,X,1495,25,600,INK,{max});text(b,X,1552,48,700,col,{max})});
 rule(L,1585,RR,1585);
 let z=46;font(700,z);const tw=S.tagline.map(s=>x.measureText(s).width),all=tw[0]+tw[1],q=Math.min(1,(RR-L)/all),X0=(L+RR-all*q)/2;
 text(S.tagline[0],X0,1651,z*q,700,INK);text(S.tagline[1],X0+tw[0]*q,1651,z*q,700,TXT);
}
window.ready=Promise.all([...(INTRO<0?[]:[FULL]),...PH.map(p=>p.im)].map(i=>i.decode()));
if(!location.hash.includes('render'))ready.then(()=>{const b=document.getElementById('b'),r=document.getElementById('r');v=document.getElementById('v');b.style.background=v.style.background=r.style.accentColor=NEON;b.style.color=v.style.color='#0a0a0a';r.max=DUR;let t=0,on=true,last=performance.now();
 const lab=()=>b.textContent=on?S.pause:t>=DUR?S.replay:S.play;lab();let rec=null;
 // Save video: plays once from the start and records the canvas. MP4 where the browser supports it (current Chrome, Edge, Safari).
 v.textContent=S.save;v.onclick=()=>{if(rec)return;const ty=['video/mp4;codecs=avc1.640028','video/mp4','video/webm'].find(q=>window.MediaRecorder&&MediaRecorder.isTypeSupported(q));if(!ty)return alert('Please open this file in Chrome, Edge or Safari.');
  const ch=[];render(0);rec=new MediaRecorder(c.captureStream(30),{mimeType:ty,videoBitsPerSecond:16e6});rec.ondataavailable=e=>ch.push(e.data);
  rec.onstop=()=>{const l=document.createElement('a');l.href=URL.createObjectURL(new Blob(ch,{type:ty}));l.download=`year-in-sport-${CFG.year}.${ty.includes('mp4')?'mp4':'webm'}`;l.click();rec=null;b.disabled=r.disabled=v.disabled=false;v.textContent=S.save};
  b.disabled=r.disabled=v.disabled=true;v.textContent=S.saving;rec.start();t=0;on=true;last=performance.now()};
 b.onclick=()=>{if(!on&&t>=DUR)t=0;on=!on;lab()};r.oninput=()=>{t=+r.value;on=false;lab()};
 (function f(now){if(on)t+=Math.max(0,now-last)/1000;last=now;if(t>=DUR&&on){t=DUR;on=false;lab();if(rec)setTimeout(()=>rec.stop(),150)}render(t);r.value=t;requestAnimationFrame(f)})(last)});
</script></html>
~~~~
