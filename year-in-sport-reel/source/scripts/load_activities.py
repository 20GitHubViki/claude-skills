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
