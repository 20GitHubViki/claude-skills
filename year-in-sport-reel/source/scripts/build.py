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
