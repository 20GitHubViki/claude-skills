#!/usr/bin/env python3
"""Turns the features of one shoe sole (recipe.json) into a personal mark: SVG, PNG and a page with export buttons.
look    photo out.png                       photo with a ruler in its own pixels, to find toe and heel
prepare photo toeX toeY heelX heelY DIR     straightens the sole, writes flat.png and two grid views
zoom    DIR x0 y0 x1 y1 out.png             enlarged part of the sole with coordinates
ask     DIR x y radius ... out.jpg          the sole with numbered circles, to ask the owner about them
build   DIR                                 recipe.json -> files/, check.png, fonts.png, mark.html
export  DIR STYLE COLOR svg|png [HEIGHT] [noname | TYPEFACE]   one file, any colour"""
import sys, os, re, json, math, zlib, base64, unicodedata
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

W, H, X0, Y0, S = 600, 1020, -299.5, -509.5, 2.4       # drawing grid: 1 cell = 1 unit; flat.png: 2.4 px per unit
X, Y = np.meshgrid(np.arange(W) + X0, np.arange(H) + Y0)
STYLES = ['engraving', 'footprint', 'ripples', 'small', 'icon']
RING, PITCH = 76.5, 17
LISTS = 'panels chevrons bars grooves diamonds windows holes cuts lugs fans smooth light mini_bars mini_cuts wear'.split()

# ---------- geometry ----------
def seg(x, y, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = np.clip(((x - a[0]) * dx + (y - a[1]) * dy) / ((dx * dx + dy * dy) or 1), 0, 1)
    return np.hypot(a[0] + dx * t - x, a[1] + dy * t - y)

def polygon(P, q=3):
    """signed distance to a polygon, positive inside"""
    gx, gy = np.meshgrid(X0 + np.arange(W // q + 2) * q, Y0 + np.arange(H // q + 2) * q)
    m, c = np.full(gx.shape, 1e9), np.zeros(gx.shape, bool)
    for a, b in zip(P, P[1:] + P[:1]):
        m = np.minimum(m, seg(gx, gy, a, b))
        if a[1] != b[1]:
            c ^= ((a[1] > gy) != (b[1] > gy)) & (gx < (b[0] - a[0]) * (gy - a[1]) / (b[1] - a[1]) + a[0])
    m = np.where(c, m, -m)
    i, j = np.arange(W), np.arange(H); a, b = i // q, j // q; u, v = i / q - a, (j / q - b)[:, None]
    r0, r1 = m[b], m[b + 1]
    return (r0[:, a] * (1 - u) + r0[:, a + 1] * u) * (1 - v) + (r1[:, a] * (1 - u) + r1[:, a + 1] * u) * v

def rounded(P, n=2):
    """cuts the corners, at most 7 units each time"""
    for _ in range(n):
        P = [r for p, q in zip(P, P[1:] + P[:1]) for k in [min(.2, 7/(math.dist(p, q) or 1))] for r in ([p[0]*(1-k) + q[0]*k, p[1]*(1-k) + q[1]*k], [p[0]*k + q[0]*(1-k), p[1]*k + q[1]*(1-k)])]
    return P

def union(Ps, soft=False):
    D = np.full((H, W), -99.)
    for p in Ps: D = np.maximum(D, polygon(rounded(p) if soft else p))
    return D

def strokes(L, gap=0):
    """distance to strokes; with a gap, neighbours are kept apart"""
    D, E = np.full((H, W), -99.), np.full((H, W), -99.)
    for s in L:
        p, t = s['p'], s['t']; r = t / 2 + 12; xs, ys = [q[0] for q in p], [q[1] for q in p]
        i0, i1 = max(0, int(min(xs) - r - X0)), min(W, int(max(xs) + r - X0) + 2)
        j0, j1 = max(0, int(min(ys) - r - Y0)), min(H, int(max(ys) + r - Y0) + 2)
        if i0 >= i1 or j0 >= j1: continue
        w = np.s_[j0:j1, i0:i1]; d = np.full((j1 - j0, i1 - i0), -99.)
        for a, b in zip(p, p[1:] or p): d = np.maximum(d, t / 2 - seg(X[w], Y[w], a, b))
        E[w] = np.where(d > D[w], D[w], np.maximum(E[w], d)); D[w] = np.maximum(D[w], d)
    return np.minimum(D, (D - E) / 2 - gap) if gap else D

def blur(a, r):
    for ax in (1, 0, 1, 0):
        c = np.cumsum(np.pad(a, [(r + 1, r) if k == ax else (0, 0) for k in (0, 1)], 'edge'), ax); n = a.shape[ax]
        a = (np.take(c, np.arange(2*r + 1, 2*r + 1 + n), ax) - np.take(c, np.arange(n), ax)) / (2*r + 1)
    return a

def smooth_closed(P, k=10):
    o, n = [], len(P)
    for i in range(n):
        a, b, c, d = P[i-1], P[i], P[(i+1) % n], P[(i+2) % n]
        for t in np.arange(k) / k:
            o.append([.5*(2*b[z] + (c[z]-a[z])*t + (2*a[z]-5*b[z]+4*c[z]-d[z])*t*t + (3*b[z]-a[z]-3*c[z]+d[z])*t**3) for z in (0, 1)])
    return o

wave = lambda v: np.abs(2 * (v % 1) - 1)                # 1 at whole numbers, 0 between them
def soft_min(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h*h*k/4

# ---------- lettering: one-line strokes, capitals 10 high ----------
o_, O_ = 'M3.5 -7a3.5 3.5 0 1 0 0 7a3.5 3.5 0 1 0 0 -7', 'M5 -10a5 5 0 1 0 0 10a5 5 0 1 0 0 -10'
FONT = {k: v.split('|') for k, v in {
'a':f'7|{o_}M7 -7V0','b':f'7|{o_}M0 -10V0','c':'6.2|M6.2 -5.7A3.5 3.5 0 1 0 6.2 -1.3','d':f'7|{o_}M7 -10V0','e':'7|M0 -3.5H7A3.5 3.5 0 1 0 6 -1',
'f':'4|M4 -10A2.3 2.3 0 0 0 1.5 -7.8V0M0 -7H3.8','g':f'7|{o_}M7 -7V-.2A3.3 3.3 0 0 1 .8 1.6','h':'6.2|M0 -10V0M0 -3.7A3.1 3.3 0 0 1 6.2 -3.7V0',
'i':'0|M0 -7V0|M0 -9.9v.01','j':'1.5|M1.5 -7V1A2 2 0 0 1 -.5 2.9|M1.5 -9.9v.01','k':'5.8|M0 -10V0M5.4 -7L0 -2.6M2 -4.2L5.8 0','l':'0|M0 -10V0',
'm':'10|M0 -7V0M0 -4A2.5 3 0 0 1 5 -4V0M5 -4A2.5 3 0 0 1 10 -4V0','n':'6.2|M0 -7V0M0 -3.7A3.1 3.3 0 0 1 6.2 -3.7V0','o':f'7|{o_}','p':f'7|{o_}M0 -7V3','q':f'7|{o_}M7 -7V3',
'r':'3.6|M0 -7V0M0 -3.9A3.4 3.2 0 0 1 3.6 -6.9','s':'5.2|M5 -5.8A2.6 1.9 0 0 0 2.6 -7C-.6 -7 -.6 -4 2.6 -3.6C6 -3.1 6 0 2.6 0A3 2 0 0 1 0 -1.2','t':'4|M1.7 -9.3V-2A2 2 0 0 0 4 0M0 -7H4',
'u':'6.2|M0 -7V-3.3A3.1 3.3 0 0 0 6.2 -3.3V-7M6.2 -7V0','v':'6.2|M0 -7L3.1 0L6.2 -7','w':'9.6|M0 -7L2.4 0L4.8 -7L7.2 0L9.6 -7','x':'5.8|M0 -7L5.8 0M5.8 -7L0 0','y':'6.2|M0 -7L3.1 0M6.2 -7L2 3','z':'5.6|M0 -7H5.6L0 0H5.6',
'A':'8|M0 0L4 -10L8 0M1.4 -3.5H6.6','B':'6.5|M0 -10V0H3.8A2.7 2.7 0 0 0 3.8 -5.4H0M3.4 -5.4A2.3 2.3 0 0 0 3.4 -10H0','C':'8.5|M8.5 -8.5A5 5 0 1 0 8.5 -1.5','D':'7.8|M0 -10V0H2.8A5 5 0 0 0 2.8 -10Z',
'E':'6|M6 -10H0V0H6M0 -5.2H5.2','F':'6|M6 -10H0V0M0 -5.2H5.2','G':'10|M8.5 -8.5A5 5 0 1 0 10 -5H6','H':'7.4|M0 -10V0M7.4 -10V0M0 -5.2H7.4','I':'0|M0 -10V0','J':'5|M5 -10V-2.8A2.6 2.8 0 0 1 0 -2.4','K':'7|M0 -10V0M6.8 -10L0 -3.8M2.6 -6.1L7 0','L':'5.6|M0 -10V0H5.6',
'M':'9.2|M0 0V-10L4.6 -3L9.2 -10V0','N':'7.4|M0 0V-10L7.4 0V-10','O':f'10|{O_}','P':'6.5|M0 0V-10H3.6A2.9 2.9 0 0 1 3.6 -4.2H0','Q':f'10|{O_}M6.4 -2.8L9.8 .4','R':'6.6|M0 0V-10H3.6A2.9 2.9 0 0 1 3.6 -4.2H0M3.4 -4.2L6.6 0','S':'6.8|M6.5 -8.2A3.3 2.4 0 0 0 3.5 -10C-.8 -10 -.8 -5.9 3.5 -5.2C8 -4.5 8 0 3.5 0A4 2.6 0 0 1 0 -1.8',
'T':'7|M0 -10H7M3.5 -10V0','U':'7.2|M0 -10V-3.6A3.6 3.6 0 0 0 7.2 -3.6V-10','V':'7.6|M0 -10L3.8 0L7.6 -10','W':'12|M0 -10L3 0L6 -10L9 0L12 -10','X':'7|M0 -10L7 0M7 -10L0 0','Y':'7.2|M0 -10L3.6 -5L7.2 -10M3.6 -5V0','Z':'7|M0 -10H7L0 0H7',
'0':'7|M3.5 -10A3.5 5 0 1 0 3.5 0A3.5 5 0 1 0 3.5 -10','1':'2.6|M0 -7.8L2.6 -10V0','2':'6.4|M.2 -7.4A3.1 3 0 1 1 5.6 -5.2L0 0H6.4','3':'6.2|M.4 -8.4A3 2.6 0 1 1 3 -5.4A3.2 2.7 0 1 1 0 -1.8','4':'7|M5 0V-10L0 -3H7','5':'6.4|M5.8 -10H1L.5 -5.6A3.3 3.2 0 1 1 0 -1.4',
'6':'6.6|M5.4 -10L.8 -5A3.3 3.3 0 1 0 5.8 -5A3.3 3.3 0 0 0 .8 -5','7':'6|M0 -10H6L2 0','8':'6.6|M3.3 -10A2.6 2.3 0 1 0 3.3 -5.4A3.3 2.7 0 1 0 3.3 0A3.3 2.7 0 1 0 3.3 -5.4A2.6 2.3 0 1 0 3.3 -10','9':'6.6|M1.2 0L5.8 -5A3.3 3.3 0 1 0 .8 -5A3.3 3.3 0 0 0 5.8 -5',
'-':'4|M0 -3.6H4','.':'0|M0 0v.01',"'":'0|M0 -10v2',' ':'3|'}.items()}

def flatten(d):
    """path commands M L H V C A Z -> lists of points"""
    T = re.findall(r'[a-zA-Z]|-?\d*\.?\d+', d); out, i, c, x, y = [], 0, '', 0., 0.
    def n():
        nonlocal i; i += 1; return float(T[i-1])
    while i < len(T):
        if T[i].isalpha(): c = T[i]; i += 1
        if c in 'Zz': out[-1].append(out[-1][0]); continue
        rel, C = c.islower(), c.upper(); ox, oy = (x, y) if rel else (0, 0)
        if C == 'M': x, y = ox + n(), oy + n(); out.append([[x, y]]); c = 'l' if rel else 'L'
        elif C == 'L': x, y = ox + n(), oy + n(); out[-1].append([x, y])
        elif C == 'H': x = ox + n(); out[-1].append([x, y])
        elif C == 'V': y = oy + n(); out[-1].append([x, y])
        elif C == 'C':
            p = [(x, y)] + [(ox + n(), oy + n()) for _ in range(3)]
            for k in range(1, 11):
                t = k / 10; f = ((1-t)**3, 3*(1-t)**2*t, 3*(1-t)*t*t, t**3); out[-1].append([sum(a*q[z] for a, q in zip(f, p)) for z in (0, 1)])
            x, y = p[3]
        elif C == 'A':
            rx, ry = n(), n(); n(); la, sw, ex, ey = n(), n(), ox + n(), oy + n(); dx, dy = (x-ex)/2, (y-ey)/2
            l = dx*dx/rx/rx + dy*dy/ry/ry
            if l > 1: rx *= math.sqrt(l); ry *= math.sqrt(l)
            s = (1 if la != sw else -1) * math.sqrt(max(0, (rx*rx*ry*ry - rx*rx*dy*dy - ry*ry*dx*dx) / (rx*rx*dy*dy + ry*ry*dx*dx)))
            cx, cy = s*rx*dy/ry, -s*ry*dx/rx; a0 = math.atan2((dy-cy)/ry, (dx-cx)/rx); da = math.atan2((-dy-cy)/ry, (-dx-cx)/rx) - a0
            if sw and da < 0: da += 2*math.pi
            if not sw and da > 0: da -= 2*math.pi
            mx, my = (x+ex)/2, (y+ey)/2
            out[-1] += [[mx + cx + rx*math.cos(a0 + da*k/16), my + cy + ry*math.sin(a0 + da*k/16)] for k in range(1, 17)]; x, y = ex, ey
    return out

def say(t, seen=set()):
    if t not in seen: seen.add(t); print(t)

def lettering(name):
    name = unicodedata.normalize('NFC', name).strip()
    if len(name) > 10: raise SystemExit(f'"{name}" has {len(name)} characters. The mark holds at most 10: use a shorter form.')
    x, out = 0, []
    for ch in name:
        d = unicodedata.normalize('NFD', ch); b, m = d[0], d[1:]
        if b not in FONT or set(m) - set('\u0301\u030c\u030a\u0308'): raise SystemExit(f'No letter for "{ch}". Available: a-z A-Z 0-9 - . \' and the accents á č ů ö.')
        w = float(FONT[b][0]); q = FONT[b][1]; c = 1.5 if b == 'j' else w/2; h = 10 if b.isupper() or b.isdigit() else 7
        if len(FONT[b]) > 2 and not m: q += FONT[b][2]
        if '\u0301' in m: q += f'M{c-.3:.2f} {-h-1.5}l1.5 -1.8'
        if '\u030c' in m: q += f'M{w+1.6:.2f} -10l-.5 2.2' if b in 'dtlL' else f'M{c-1.6:.2f} {-h-3.2}l1.6 1.6l1.6 -1.6'
        if '\u030a' in m: q += f'M{c:.2f} {-h-3.4}a1.1 1.1 0 1 0 0 2.2a1.1 1.1 0 1 0 0 -2.2'
        if '\u0308' in m: q += f'M{c-1.4:.2f} {-h-2.4}v.01M{c+1.4:.2f} {-h-2.4}v.01'
        out.append((x, w, flatten(q))); x += w + 3.1 + (1.2 if m and b in 'dtlL' else 0)
    return out, x - 3.1

def typefaces():
    """real typefaces (open licence) as outlines, capitals 200 high; 'line' is the built-in one-line lettering"""
    if not hasattr(typefaces, 'F'):
        try: t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'letters.txt'), encoding='utf-8').read(); typefaces.F = json.loads(zlib.decompress(base64.b85decode(''.join(l for l in t.splitlines() if not l.startswith('# ')))))
        except Exception as e: print(f'! letters.txt cannot be read ({type(e).__name__}); only the simple line lettering is available'); typefaces.F = {}
        typefaces.F['line'] = {'label': 'Line'}
    return typefaces.F

def outlines(d):
    """relative m l q z path -> closed contours of (start, control, end)"""
    out = []; x = y = 0
    for c, a in re.findall(r'([mlqz])([^mlqz]*)', d):
        v = [int(n) for n in re.findall(r'-?\d+', a)]
        if c == 'm': x += v[0]; y += v[1]; out.append([((x, y),)*3])
        elif c == 'l': x += v[0]; y += v[1]; out[-1].append(((x, y),)*3)
        elif c == 'q': e = (x + v[2], y + v[3]); out[-1].append(((x, y), (x + v[0], y + v[1]), e)); x, y = e
    return out

def typeset(name, font):
    """like lettering(), but with the outlines of a real typeface, its accents and its kerning"""
    F = typefaces()[font]; name = unicodedata.normalize('NFC', name).strip(); G, C, x, out, last = F['glyphs'], F['composed'], 0, [], ''
    if len(name) > 10: raise SystemExit(f'"{name}" has {len(name)} characters. The mark holds at most 10: use a shorter form.')
    K = {p[0] + c: int(v) for v, l in (g.split(':') for g in F['kern'].split()) for p in l.split(',') for c in p[1:]}
    for ch in name:
        if ch == ' ': x += 55; last = ''; continue
        if ch not in G and ch not in C: raise SystemExit(f'No letter for "{ch}" in this typeface. Available: a-z A-Z 0-9 - . \' and the accented letters of European languages written in Latin script.')
        q = C[ch].split() if ch in C else [ch, G[ch].split('|')[0]]; b, w = q[0], int(q[1]); P = outlines(G[b].split('|')[1]); x += K.get(last + b, 0)
        for i in range(2, len(q), 3): P += [[tuple((u + int(q[i+1]), v + int(q[i+2])) for u, v in s) for s in c] for c in outlines(F['marks'][q[i]])]
        out.append((x/20, w/20, [[tuple((u/20, v/20) for u, v in s) for s in c] for c in P])); x += w + 8; last = b
    return out, (x - 8)/20

def sample(name, font):
    """the name on a straight line, for the buttons of the page"""
    if font == 'line': G, w = lettering(name); return {'d': ''.join('M' + 'L'.join(f'{x+u:.1f} {v:.1f}' for u, v in p) for x, _, P in G for p in P), 'w': round(w, 1), 'line': 1}
    G, w = typeset(name, font); return {'d': to_path([tuple(np.array([[x + z[i][0], z[i][1]] for z in p]) for i in range(3)) for x, _, P in G for p in P], True), 'w': round(w, 1)}

def place_name(O, D, cost, name, want=None, face='line'):
    """along the edge of the sole, where it covers the least; tops of the letters point outwards"""
    real = face != 'line'; G, w = typeset(name, face) if real else lettering(name); size = max(30 if real else 36, min(typefaces()[face].get('cap', 54), 3240/max(w, 1))); k = size/10; ln = w*k; n = len(O); best = None
    top = max(-v for _, _, P in G for p in P for _, v in ([z[2] for z in p] if real else p))*k; q = np.arange(0, ln + 1, 6)
    pick = lambda F, x, y: F[np.clip(np.round(y - Y0).astype(int), 0, H-1), np.clip(np.round(x - X0).astype(int), 0, W-1)]
    for side in (-1, 1):
        I = sorted((i for i in range(n) if O[i][0]*side > 0 and -400 < O[i][1] < 440), key=lambda i: O[i][1]*side)
        if len(I) < 9: continue
        E = np.array([O[i] for i in I]); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(E, axis=0).T))]); g = np.arange(0, L[-1], 5); E = np.stack([np.interp(g, L, E[:, z]) for z in (0, 1)], 1)
        m = max(5, int(ln/16))                             # the line of writing is calmer than the edge itself
        pad = np.concatenate([2*E[0] - E[m:0:-1], E, 2*E[-1] - E[-2:-m-2:-1]]); E = np.stack([np.convolve(pad[:, z], np.ones(2*m+1)/(2*m+1), 'valid') for z in (0, 1)], 1)
        t = np.gradient(E, axis=0); t /= np.hypot(*t.T)[:, None] + 1e-9
        for inset in [top + v for v in (17, 27, 40, 60, 80, 100, 120, 140, 160)]:
            B = np.stack([E[:, 0] - t[:, 1]*inset, E[:, 1] + t[:, 0]*inset], 1)
            L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(B, axis=0).T))]); R = np.column_stack([B, t]); st = np.arange(10, L[-1] - ln - 10, 8)
            if not len(st): continue
            x, y, tx, ty = (np.interp(st[:, None] + q, L, R[:, z]) for z in range(4)); c = np.zeros(len(st))
            for e in (-.3, .1, .5, .9, 1.15): c += pick(cost, x + ty*size*e, y - tx*size*e).mean(1)*16
            for e in (-.36*size, top): k0 = pick(D, x + ty*e, y - tx*e); c += (k0 < 16).mean(1)*200 + (k0 < 12).any(1)*500
            u, v, tu, tv = (np.interp(np.clip(st[:, None] + np.arange(-.75*size, ln + .75*size, 6), 0, L[-1]), L, R[:, z]) for z in range(4))
            for e in (-.3, .2, .7, 1.15): k0 = pick(cost, u + tv*size*e, v - tu*size*e); c += (k0 > 5).mean(1)*60 + np.minimum(k0, 1.5).mean(1)*14     # the cleared strip is longer than the name
            for e in (-.35, -.1, .15, .4, .65, .9, 1.15): c += (pick(cost, x + ty*size*e, y - tx*size*e) > 5).any(1)*12     # never on the damage
            a = np.unwrap(np.arctan2(ty, tx), axis=1); c += np.abs(np.diff(a, axis=1)).sum(1)*3 + np.abs(a[:, -1] - a[:, 0]) + np.abs(y[:, len(q)//2] - 60)/400 + (.5 if side > 0 else 0) + (inset - top)/90
            if want: c += np.hypot((x + ty*size*.4)[:, len(q)//2] - want[0], (y - tx*size*.4)[:, len(q)//2] - want[1])/4      # name_at: as near as possible
            i = int(c.argmin())
            if best is None or c[i] < best[0]: best = (c[i], st[i], L, R)
    if best is None: raise SystemExit('The name does not fit on this outline.')
    _, s, L, R = best; out = []; m = [float(np.interp(s + ln/2, L, R[:, z])) for z in range(4)]; mid = [m[0] + m[3]*size*.4, m[1] - m[2]*size*.4]
    if want and math.dist(mid, want) > 50: say(f'! the name does not fit at {want}; its middle is at [{mid[0]:.0f}, {mid[1]:.0f}]')
    def at(s):
        v = [np.interp(s, L, R[:, z]) for z in range(4)]; m = math.hypot(v[2], v[3]) or 1; return v[0], v[1], v[2]/m, v[3]/m
    for x, w1, P in G:
        px, py, tx, ty = at(s + (x + w1/2)*k)
        if real:
            g = lambda q: (px + (q[0] - w1/2)*k*tx - q[1]*k*ty, py + (q[0] - w1/2)*k*ty + q[1]*k*tx)
            out += [tuple(np.array([g(z[i]) for z in p]) for i in range(3)) for p in P]; continue
        out += [{'t': 1.6*k, 'p': [[px + (u - w1/2)*k*tx - v*k*ty, py + (u - w1/2)*k*ty + v*k*tx] for u, v in p]} for p in P]
    sp = [at(s - size*.1 + (ln + size*.2)*i/39) for i in range(40)]
    return out, [(p[0] + p[3]*size*.42, p[1] - p[2]*size*.42) for p in sp], size

# ---------- recipe ----------
def along(P, t):
    l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.array(P, float), axis=0).T))]); return [float(np.interp(t*l[-1], l, [p[z] for p in P])) for z in (0, 1)]

class Sole:
    def __init__(s, d):
        s.dir = d; f = os.path.join(d, 'recipe.json')
        if not os.path.exists(f): raise SystemExit(f'{f} is missing')
        try: r = s.r = json.load(open(f, encoding='utf-8'))
        except ValueError as e: raise SystemExit(f'recipe.json is not valid JSON: {e}')
        known = set(LISTS) | set('features outline damage name colors title lang texts icon_center icon_radius name_at font'.split())
        if set(r) - known: print('! ignored keys:', ', '.join(sorted(set(r) - known)))
        for k in LISTS: r[k] = list(r.get(k) or [])
        for z in r['panels']:
            r['smooth'] += z.get('smooth') or []; odd = set(z) - {'p', 'lines', 'rows', 'solid', 'grid', 'smooth', 'lattice'}
            if odd: print(f'! unknown keys in a panel: {", ".join(sorted(odd))} (they belong to the top level)')
        if len(r.get('outline') or []) < 12: raise SystemExit('outline needs at least 12 points')
        for k, t in (('bars', 12), ('grooves', 6), ('cuts', 6), ('mini_bars', 20), ('mini_cuts', 16)): r[k] = [{'t': t, **z} for z in r[k]]
        for v in r['fans']: r['bars'] += [{'p': [along(v['a'], i/(v['n']-1)), along(v['b'], i/(v['n']-1))], 't': v.get('t', 9)} for i in range(v['n'])]
        J = r.get('damage') or {}; s.O = smooth_closed(r['outline']); s.D = polygon(s.O[::2])
        m = np.maximum(union(J.get('holes') or []), strokes([{'t': 5, **c} for c in J.get('cracks') or []])); s.m = np.maximum(m, -40); s.s = blur(np.clip(m/2 + .5, 0, 1), 1); s.H = blur(s.s, 5)
        s.rel = blur(1 - np.exp(-blur(s.s, 16)*9), 5)
        w = os.path.join(d, 'wear.png'); s.w = np.asarray(Image.open(w).convert('L').resize((W, H), Image.BILINEAR), float)/1500 if os.path.exists(w) else np.ones((H, W))
        s.pan = [polygon(rounded(z['p'])) for z in r['panels']]; s.win = union(r['windows'], True); s.hole = union(r['holes']); s.lug = union(r['lugs']); s.smo = union(r['smooth'], True); s.light = union(r['light'])
        area = lambda p: abs(sum(a[0]*b[1] - b[0]*a[1] for a, b in zip(p, p[1:] + p[:1])))/2
        s.big = union([p for p in r['holes'] if area(p) > 900]); s.biglug = union([p for p in r['lugs'] if area(p) > 250])
        s.dia = np.full((H, W), -99.)
        for x, y in r['diamonds']: s.dia = np.maximum(s.dia, (6.1 - np.abs(X-x)*1.02 - np.abs(Y-y)*.92)/1.3)
        s.placed, s.where, s.font = {}, {}, r.get('font') or next(iter(typefaces())); s.face, s.ink = s.font, []
        if s.font not in typefaces(): raise SystemExit(f'font is one of {", ".join(typefaces())}')
        s.cut = strokes(r['cuts']); s.mcut = strokes(r['mini_cuts'] + [c for c in r['cuts'] if c['t'] >= 12])
        s.free = np.minimum.reduce([-p for p in s.pan] + [-s.win]) - 5
        s.thick = s.chevrons() + r['bars']; s.thin = r['grooves']; s.inpan = np.maximum.reduce(s.pan + [np.full((H, W), -99.)])
        s.C = [(p[0], p[1], s.home(p)) for p in r['wear']]
        s.report()

    def chevrons(s):
        """neighbours shrink a little until they no longer touch"""
        A = [{'w': 19, 'h': 17, 't': 10, **c} for c in s.r['chevrons']]; w0 = [a['w'] for a in A]
        ln = lambda c: [[c['p'][0]-c['w'], c['p'][1]+c['h']], c['p'], [c['p'][0]+c['w'], c['p'][1]+c['h']]]
        def gap(a, b):
            P, Q = ln(a), ln(b); return min(min(float(seg(p[0], p[1], V[i], V[i+1])) for p in U for i in (0, 1)) for U, V in ((P, Q), (Q, P))) - (a['t'] + b['t'])/2
        for _ in range(14):
            Z = set()
            for i in range(len(A)):
                for j in range(i):
                    if math.dist(A[i]['p'], A[j]['p']) < 70 and gap(A[i], A[j]) < 4.5: Z |= {i, j}
            if not Z: break
            for i in Z:
                if A[i]['w'] > w0[i]*.55: A[i]['w'] *= .95; A[i]['h'] *= .95; A[i]['t'] = max(7, A[i]['t']*.985)
        return [{'p': ln(a), 't': a['t']} for a in A]

    def home(s, p):
        """the panel a wear point belongs to; None = free disc"""
        j, i = int(min(H-1, max(0, p[1] - Y0))), int(min(W-1, max(0, p[0] - X0))); v = [q[j, i] for q in s.pan]
        return int(np.argmax(v)) if v and max(v) > -15 else None

    def report(s):
        val = lambda F, p: F[int(min(H-1, max(0, p[1] - Y0))), int(min(W-1, max(0, p[0] - X0)))]
        for k in ('bars', 'grooves'):
            bad = [z['p'][0] for z in s.r[k] if all(val(s.free, q) < 0 or val(s.D, q) < 9 for q in [along(z['p'], t) if len(z['p']) > 1 else z['p'][0] for t in (0, .25, .5, .75, 1)])]
            if bad: print(f'! {len(bad)} of {len(s.r[k])} {k} lie on a panel or closer than 9 to the edge and are not drawn, first at {bad[0]}. On rubber use "lugs" (ink) or "cuts" (white).')
        if not s.C: print('! no wear points: the footprint and ripples versions are left out')
        for x, y, h in s.C:
            if val(s.D, (x, y)) < 20: print(f'! wear point [{x}, {y}] is at the edge or outside the sole')
            if val(s.H, (x, y)) > .1: print(f'! wear point [{x}, {y}] lies in the damage: move it beside, so the rings stay whole')

    def styles(s):
        """the versions that make sense for this sole"""
        if not s.C: return ['engraving', 'small', 'icon']
        a, b = (s.field(k) > 0 for k in ('engraving', 'ripples'))
        if (a != b).sum() >= .06*a.sum(): return STYLES
        print('  the ripples version would look like the engraving and is left out (it needs panels with lines)'); return [k for k in STYLES if k != 'ripples']

    def field(s, style, name=''):
        r, e, C = s.r, s.D, s.C; mini = style in ('small', 'icon'); foot, rip = style == 'footprint', style == 'ripples'
        f = np.full((H, W), -9.); hl = e - (26 if mini else 12); rim = (16 if mini else 7) - e
        kl = np.clip((s.w - .045)/.075, 0, 1); kl = kl*kl*(3 - 2*kl); disc = np.zeros((H, W), bool); wp = None
        thick, thin = s.thick, s.thin
        if name and not mini:
            ink = blur((s.field('engraving') > 0).astype(float), 2)*np.clip((e - 9)/3, 0, 1)
            cost = .55*ink + np.where(s.inpan > -2, .4, 0) + np.where((s.H > .03) | (s.m > -11.5), 6., 0) + np.where((strokes(s.thick) > -3) | (s.win > -4) | (s.lug > -6), .9, 0)
            for c in C: cost = np.maximum(cost, np.where(np.hypot(X-c[0], Y-c[1]) < RING, .5, 0))
            face = s.face; NL, sp, size = s.placed.get((name, face)) or s.placed.setdefault((name, face), place_name(s.O, s.D, cost, name, s.r.get('name_at') or s.where.get(name), face)); s.where.setdefault(name, sp[20]); near = lambda p: any(math.dist(p, z) < size*.8 for z in sp)
            def keeps(l):
                u = [along(l['p'], t) if len(l['p']) > 1 else l['p'][0] for t in np.linspace(0, 1, 9)]; return sum(math.dist(a, b) for a, b in zip(l['p'], l['p'][1:])) > 120 or sum(map(near, u))/9 < (.9 if l['t'] > 10 else .12)
            mid = lambda l: along(l['p'], .5) if len(l['p']) > 1 else l['p'][0]
            lone = lambda l, L: not any(o is not l and math.dist(mid(l), mid(o)) < 55 for o in L)
            left = [l for l in thin if keeps(l)]; thin = [l for l in left if not lone(l, left) or lone(l, s.thin)]     # no orphans of a broken row
            thick = [l for l in thick if keeps(l)]
        if rip and C:
            m = sum(np.exp(-np.hypot(X-c[0], Y-c[1])/20) for c in C) + 1e-30; wp = -20*np.log(m); gy = sum(np.exp(-np.hypot(X-c[0], Y-c[1])/20)*(Y-c[1])/(np.hypot(X-c[0], Y-c[1]) + 1e-6) for c in C)/m
        for z, P in enumerate(r['panels']):
            d = np.minimum(s.pan[z] - 3, hl)
            if mini: f = np.maximum(f, d); continue
            ko = np.full((H, W), 99.); rad = np.zeros((H, W))
            if foot:
                for c in C:
                    if c[2] == z: q = np.hypot(X-c[0], Y-c[1]); rad = np.where(q - RING < ko, q, rad); ko = np.minimum(ko, q - RING)
            ring = ko < 0; disc |= (ko < 4) & (s.pan[z] > 0)
            g = {'x0': 0, 'period': 40, 'height': 0, 'spacing': 18, 'angle': 0, 'drift': 0, 'fan': 0, **(P.get('lines') or {})}; rows = P.get('rows')
            a = math.radians(g['angle']); xr, yr = X*math.cos(a) + Y*math.sin(a) - g['drift']*Y/100, -X*math.sin(a) + Y*math.cos(a)
            L = wave((xr - g['x0'])/(1 + g['fan']*(Y + 400))/g['period']); h = g['height']; yy = yr + h*(L - (1 if rows else .5))*kl; p = g['spacing']
            if rows:
                T = np.array(rows, float); i = np.clip(np.searchsorted(T, yy, 'left') - 1, 0, len(T) - 2); p = np.diff(T)[i]; v = i + (yy - T[i])/p + .5; du = .74
            else: v, du = yy/p, .63
            if rip and wp is not None:
                a = np.maximum(0, np.abs(gy) - .55)/.45; v = (wp + np.sign(gy)*h*.8*(L - .5)*kl*a*a*np.clip((wp - 20)/60, 0, 1))/PITCH; p, du = PITCH, .63
            v = np.where(ring, rad/PITCH, v); p = np.where(ring, PITCH, p); du = np.where(ring, .63, du); gap = np.abs(ko) - 2.6
            fl = np.minimum((du - wave(v + s.rel*1.5))*p*.5, gap); lined = np.maximum(soft_min(d, fl, 2), np.minimum(np.minimum(d, 4.2 - d), gap))
            if P.get('lattice'):                          # raised ribs crossing at any angle
                M = {'at': [0, 0], 'angles': [30, -30], 'spacing': [32, 32], 't': 8, **P['lattice']}; b = np.full((H, W), -99.)
                for a, p1 in zip(map(math.radians, M['angles']), M['spacing']):
                    v = (Y - M['at'][1])*math.cos(a) - (X - M['at'][0])*math.sin(a); b = np.maximum(b, M['t']/2 - np.abs((v + p1/2) % p1 - p1/2))
                b = np.minimum(np.maximum(b, 6 - d), d); lined = np.where(ring, lined, np.minimum(b, gap))
            elif P.get('solid'):
                b = np.minimum(d, gap)
                if P.get('grid'):
                    M = {'x0': 0, 'y0': 0, 'dx': 40, 'dy': 40, 't': 5, 'angle': 0, **P['grid']}; a = math.radians(M['angle']); mx, my = X*math.cos(a) + Y*math.sin(a), -X*math.sin(a) + Y*math.cos(a)
                    far = lambda v, o, t: np.minimum((v - o) % t, t - (v - o) % t); b = np.minimum(b, np.minimum(far(mx, M['x0'], M['dx']), far(my, M['y0'], M['dy'])) - M['t']/2)
                lined = np.where(ring, lined, b)
            f = np.where(d < -4, f, np.maximum(f, lined))
        smo = np.minimum(np.minimum(s.smo, hl), -s.hole)     # holes stay visible in flat areas
        if mini: f = np.minimum(f, np.minimum(-s.big, -s.mcut)); f = np.maximum(f, np.maximum(smo, np.minimum(s.biglug, hl + 8)))
        else:
            dia, cut, hole = (np.where(disc, -99, q) for q in (s.dia, s.cut, s.hole)); f = np.where((dia > -6) & (f > -9), np.maximum(f, np.minimum(dia + 3.6, hl)), f)
            f = np.minimum(f, np.minimum(-dia, np.minimum(-cut, -hole))); f = np.where(disc, f, np.maximum(f, smo))
        f = np.maximum(f, np.minimum(np.minimum(strokes(r['mini_bars'] if mini else thick, 2), e - (16 if mini else 9)), 99 if mini else s.free))
        if not mini: f = np.maximum(f, np.minimum(np.minimum(strokes(thin), e - 14), s.free)); f = np.where(disc, f, np.maximum(f, np.minimum(s.lug, e - 9)))
        f = np.maximum(f, np.minimum(s.win, hl))
        for c in C if foot else []:                      # worn spot outside the rubber: a free disc
            if c[2] is None:
                q = np.hypot(X-c[0], Y-c[1]); f = np.where(q < RING + 6, np.minimum(np.minimum((.63 - wave(q/PITCH))*PITCH*.5, RING - 2.6 - q), hl), f)
        sc = (s.H - .16)*22 if mini else (s.s - .42)*4; rubber = (s.inpan > 0) | (s.light > 14); clear = np.where(s.H > .03, np.minimum(f, (.11 - s.H)*30), f)
        if not mini: f = np.maximum(f, np.minimum(s.m + 7.5, np.minimum(s.inpan - 3, hl)))          # a thin rim keeps the true shape readable among the lines
        f = np.where(rubber, np.minimum(f, -sc), np.maximum(clear, np.minimum(sc, e - 4)))
        if style != 'icon' or (r.get('icon_radius') or 0) > 260: f = np.maximum(f, rim)
        if name and not mini:
            m = np.minimum.reduce([np.hypot(X-z[0], Y-z[1]) for z in sp]); f = np.where(s.m > -4, f, np.minimum(f, m - size*.78)); f = np.maximum(f, np.minimum(rim, 9))
            for P in loops(f):                            # crumbs left beside the name
                x, y = P.T
                if 0 < abs((x*np.roll(y, -1) - np.roll(x, -1)*y).sum())/2 < 260 and near((x.mean(), y.mean())) | (np.hypot(x.mean() - np.array(sp)[:, 0], y.mean() - np.array(sp)[:, 1]).min() < size*1.15):
                    w = np.s_[max(0, int(y.min()-Y0)-1):int(y.max()-Y0)+3, max(0, int(x.min()-X0)-1):int(x.max()-X0)+3]; f[w] = np.where((e[w] > 9) & (s.m[w] < -4), np.where(f[w] > 0, -1, f[w]), f[w])
            if face == 'line': f = np.maximum(f, strokes(NL))
            else: s.ink = NL
        f = np.where(e < -3, -3, np.minimum(f, e))
        if style == 'icon':
            cx, cy = r.get('icon_center') or [float(np.mean([p[0] for p in s.O if p[1] < -100])), -250]; z = max(150, min(540, r.get('icon_radius') or 245))/245
            gx, gy = X*z + cx - X0, Y*z + cy - Y0; i, j = np.clip(gx, 0, W-1.001).astype(int), np.clip(gy, 0, H-1.001).astype(int); u, v = np.clip(gx - i, 0, 1), np.clip(gy - j, 0, 1)
            g = (f[j, i]*(1-u) + f[j, i+1]*u)*(1-v) + (f[j+1, i]*(1-u) + f[j+1, i+1]*u)*v; g = np.where((gx < 0) | (gy < 0) | (gx > W-1) | (gy > H-1), -9, g)
            q = np.hypot(X, Y); f = np.maximum(np.minimum(g/z, 226 - q), 12 - np.abs(q - 244))
        return f

    def mark(s, style, name='', face=None):
        s.face = face or s.font; s.ink = []; f = s.field(style, name); box = (-258, -258, 516, 516) if style == 'icon' else (-300, -510, 600, 1020)
        return curves(f, 90 if style == 'icon' else 30) + s.ink, box

# ---------- outlines ----------
def loops(f):
    """marching squares, linked into closed loops"""
    f = np.pad(f, 1, constant_values=-3); b = f > 0; k = b[:-1, :-1]*8 + b[:-1, 1:]*4 + b[1:, 1:]*2 + b[1:, :-1]*1; nxt, pt = {}, {}
    G = {1: 'lb', 2: 'br', 3: 'lr', 4: 'rt', 5: 'lt rb', 6: 'bt', 7: 'lt', 8: 'tl', 9: 'tb', 10: 'tr bl', 11: 'tr', 12: 'rl', 13: 'rb', 14: 'bl'}
    def at(c, i, j):
        a, z = {'t': ((i, j), (i+1, j)), 'r': ((i+1, j), (i+1, j+1)), 'b': ((i, j+1), (i+1, j+1)), 'l': ((i, j), (i, j+1))}[c]; key = (a, z)
        if key not in pt: u, v = f[a[1], a[0]], f[z[1], z[0]]; t = -u/(v - u); pt[key] = (a[0] + (z[0]-a[0])*t + X0 - 1, a[1] + (z[1]-a[1])*t + Y0 - 1)
        return key
    for j, i in zip(*np.nonzero((k > 0) & (k < 15))):
        for e in G[int(k[j, i])].split(): nxt[at(e[0], int(i), int(j))] = at(e[1], int(i), int(j))
    while nxt:
        a, c = nxt.popitem(); P = [pt[a]]
        while c in nxt: P.append(pt[c]); c = nxt.pop(c)
        if len(P) > 8:
            P = np.array(P)
            for _ in range(4): P = (np.roll(P, 1, 0) + 2*P + np.roll(P, -1, 0))/4
            yield P

def simplify(P, eps=.3):
    keep = {0, len(P)-1}; st = [(0, len(P)-1)]
    while st:
        a, b = st.pop()
        if b - a < 2: continue
        A, B, Q = P[a], P[b], P[a+1:b]; l = np.hypot(*(B - A)); d = np.hypot(*(Q - A).T) if l < 1e-6 else np.abs((B[0]-A[0])*(A[1]-Q[:, 1]) - (A[0]-Q[:, 0])*(B[1]-A[1]))/l; i = int(d.argmax())
        if d[i] > eps: keep.add(a+1+i); st += [(a, a+1+i), (a+1+i, b)]
    return P[sorted(keep)]

def curves(f, least=30):
    """each loop as quadratic pieces: gentle turns become curves, real corners stay"""
    out = []
    for P in loops(f):
        x, y = P.T
        if abs((x*np.roll(y, -1) - np.roll(x, -1)*y).sum()/2) < least: continue
        i = int(np.hypot(*(P - P[0]).T).argmax()); V = np.concatenate([simplify(P[:i+1])[:-1], simplify(np.concatenate([P[i:], P[:1]]))[:-1]]); n = len(V)
        if n < 3: continue
        A, B = np.roll(V, 1, 0), np.roll(V, -1, 0); l1, l2 = np.hypot(*(V-A).T) + 1e-9, np.hypot(*(B-V).T) + 1e-9
        t = np.abs(np.arctan2(*(B-V).T[::-1]) - np.arctan2(*(V-A).T[::-1])); t = np.where(t > np.pi, 2*np.pi - t, t); lim = np.where(t < .45, 40, np.where(t < 1, 5, 1.6))
        out.append((V + (A-V)*(np.minimum(l1/2, lim)/l1)[:, None], V, V + (B-V)*(np.minimum(l2/2, lim)/l2)[:, None]))
    return out

def to_path(Q, fine=False):
    n = lambda v: ('%.2f' % v if fine else '%.1f' % v).rstrip('0').rstrip('.').replace('-0.', '-.') if abs(v) >= .05 else '0'; g = lambda p: n(p[0]) + ' ' + n(p[1])
    def loop(U, C, W):
        o, at = '', None
        for u, c, w in zip(U.tolist(), C.tolist(), W.tolist()):
            if at is None: o = 'M' + g(u)
            elif g(u) != g(at): o += 'L' + g(u)
            if u != c or c != w: o += 'Q' + g(c) + ' ' + g(w)
            at = w
        return o + 'Z'
    return ''.join(loop(*q) for q in Q)

def to_svg(mark, color):
    Q, b = mark; return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{b[0]:g} {b[1]:g} {b[2]} {b[3]}" width="{b[2]}" height="{b[3]}"><path fill="{color}" fill-rule="evenodd" d="{to_path(Q)}"/></svg>'

def to_png(mark, color, height):
    Q, b = mark; ss = 3 if height <= 2100 else 2; k = height*ss/b[3]; w, h = round(b[2]*k/ss)*ss, height*ss; M = np.zeros((h, w), bool)
    for U, C, V in Q:
        P = np.stack([U*(1-t)**2 + 2*C*t*(1-t) + V*t*t for t in (0, .25, .5, .75, 1)], 1).reshape(-1, 2); P = (P - [b[0], b[1]])*k
        x0, y0 = np.maximum(0, np.floor(P.min(0)).astype(int)); x1, y1 = np.minimum([w, h], np.ceil(P.max(0)).astype(int) + 1)
        if x1 <= x0 or y1 <= y0: continue
        t = Image.new('1', (int(x1-x0), int(y1-y0))); ImageDraw.Draw(t).polygon([tuple(p) for p in P - [x0, y0]], fill=1); M[y0:y1, x0:x1] ^= np.asarray(t)
    a = M.reshape(h//ss, ss, w//ss, ss).mean((1, 3)); im = np.zeros((h//ss, w//ss, 4), 'u1'); im[..., :3] = [int(color[i:i+2], 16) for i in (1, 3, 5)]; im[..., 3] = np.round(a*255); return Image.fromarray(im)

# ---------- commands ----------
def font(n):
    try: return ImageFont.load_default(n)
    except TypeError: return ImageFont.load_default()

def label(d, x, y, t, f):
    b = d.textbbox((x, y), t, font=f); d.rectangle((b[0]-2, b[1]-1, b[2]+2, b[3]+1), fill=(0, 0, 0)); d.text((x, y), t, fill=(255, 235, 0), font=f)

def ruler(im, x0, y0, k, step, big, size=15):
    d, f = ImageDraw.Draw(im, 'RGBA'), font(size); w, h = im.size
    for ax, (o, n) in enumerate(((x0, w), (y0, h))):
        v = math.ceil(o/step)*step
        while (v - o)*k <= n:
            p = (v - o)*k; m = v % big == 0; d.line((p, 0, p, h) if not ax else (0, p, w, p), fill=(0, 255, 255, 170 if m else 60)); v += step
    for i in range(math.ceil(x0/big), int((x0 + w/k)//big) + 1):
        for y in range(0, h, 420): label(d, (i*big - x0)*k + 3, y + 2, f'x{i*big}', f)
    for j in range(math.ceil(y0/big), int((y0 + h/k)//big) + 1):
        for x in range(0, w, 420): label(d, x + 3, (j*big - y0)*k + 3, f'y{j*big}', f)
    return im

def load(p):
    try: from pillow_heif import register_heif_opener; register_heif_opener()
    except ImportError: pass
    try: return ImageOps.exif_transpose(Image.open(p)).convert('RGB')
    except Image.UnidentifiedImageError: raise SystemExit(f'Cannot open {p}. For an iPhone HEIC photo: pip install pillow-heif, or convert it to JPG (on a Mac: sips -s format jpeg in.heic --out out.jpg).')

def look(p, out):
    im = load(p); k = min(1, 1500/max(im.size)); w = max(im.size); big = 10**math.floor(math.log10(w))//(2 if w/10**math.floor(math.log10(w)) < 4 else 1); print(f'original size {im.size[0]} x {im.size[1]}; the labels are original pixels')
    ruler(im.resize((round(im.width*k), round(im.height*k)), Image.LANCZOS), 0, 0, k, big/5, big).save(out)

def prepare(p, tx, ty, hx, hy, d):
    os.makedirs(d, exist_ok=True); im = load(p); t, h = np.array([float(tx), float(ty)]), np.array([float(hx), float(hy)]); v = h - t; L = np.hypot(*v)
    if L < 300: print(f'! the sole is only {L:.0f} px long; ask for a sharper or closer photo')
    v /= L; u = np.array([v[1], -v[0]]); k = L/1000; o = (t + h)/2 - u*300*k - v*510*k; a = k/S
    r = im.transform((1440, 2448), Image.AFFINE, (u[0]*a, v[0]*a, o[0], u[1]*a, v[1]*a, o[1]), Image.BICUBIC); r.save(f'{d}/flat.png')
    g = ImageOps.autocontrast(r, cutoff=1)
    for n, y in (('top', 0), ('bottom', 1188)): ruler(g.crop((0, y, 1440, y + 1260)), -300, y/S - 510, S, 10, 50).save(f'{d}/grid-{n}.png')
    l = np.log(np.asarray(r.convert('L'), float) + 12); e = np.sqrt(np.maximum(blur(np.clip(l - blur(l, 14), -.35, .35)**2, 34), 0))
    Image.fromarray(np.clip(e*1500, 0, 255).astype('u1')).resize((300, 510), Image.BILINEAR).save(f'{d}/wear.png'); print(f'{d}/flat.png  {d}/grid-top.png  {d}/grid-bottom.png')

def zoom(d, x0, y0, x1, y1, out):
    x0, y0, x1, y1 = map(float, (x0, y0, x1, y1)); k = 1400/max(x1-x0, y1-y0); im = Image.open(f'{d}/flat.png').convert('RGB').crop([round((x0+300)*S), round((y0+510)*S), round((x1+300)*S), round((y1+510)*S)])
    ruler(ImageOps.autocontrast(im.resize((round((x1-x0)*k), round((y1-y0)*k)), Image.LANCZOS), cutoff=1), x0, y0, k, 10, 50 if max(x1-x0, y1-y0) > 160 else 20).save(out)

def ask(d, *a):
    im = Image.open(f'{d}/flat.png').convert('RGB'); g = ImageDraw.Draw(im); v = [float(q) for q in a[:-1]]
    if not v or len(v) % 3: raise SystemExit('give x y radius for every circle, then the output file')
    C = [((v[i]+300)*S, (v[i+1]+510)*S, max(26, v[i+2])*S) for i in range(0, len(v), 3)]; f = font(64); T = []
    for x, y, q in C:
        for w, c in ((14, (0, 0, 0)), (8, (255, 235, 0))): g.ellipse((x-q-w/2, y-q-w/2, x+q+w/2, y+q+w/2), outline=c, width=w)
    for n, (x, y, q) in enumerate(C, 1):                 # the number goes where it touches no other circle or number
        P = [(x + math.cos(t)*(q+52), y + math.sin(t)*(q+52)) for t in np.radians([0, 180, -45, -135, 45, 135, -90, 90])]
        away = lambda p: min([999] + [math.dist(p, c[:2]) - c[2] - 50 for k, c in enumerate(C, 1) if k != n] + [math.dist(p, t) - 92 for t in T] + [p[0] - 50, im.width - 50 - p[0], p[1] - 50, im.height - 50 - p[1]])
        cx, cy = next((p for p in P if away(p) > 0), max(P, key=away)); T.append((cx, cy)); b = g.textbbox((0, 0), str(n), font=f)
        g.ellipse((cx-44, cy-44, cx+44, cy+44), fill=(255, 235, 0), outline=(0, 0, 0), width=4); g.text((cx - (b[0]+b[2])/2, cy - (b[1]+b[3])/2), str(n), fill=(0, 0, 0), font=f)
    im.save(a[-1])

def slug(t): return re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFD', t).encode('ascii', 'ignore').decode().lower()).strip('-') or 'mark'

def hexa(c):
    c = {'black': '#0b0c0b', 'white': '#ffffff'}.get(c.lower(), c)
    if not re.fullmatch(r'#[0-9a-fA-F]{6}', c): raise SystemExit(f'colour "{c}" must look like #ff6a2b (or black, white)')
    return c.lower()

def build(d):
    s = Sole(d); r = s.r; name = (r.get('name') or '').strip(); M = {}; faces = [s.font] + [t for t in typefaces() if t != s.font]
    for st in s.styles():
        M[st] = s.mark(st)
        if name and st in STYLES[:3]:
            for t in faces: M[f'{st}+{t}'] = s.mark(st, name, t)
    cols = [{'name': '', 'hex': '#0b0c0b', 'id': 'black'}, {'name': '', 'hex': '#ffffff', 'id': 'white'}] + [{'name': str(c.get('name', '')), 'hex': hexa(c['hex']), 'id': slug(str(c.get('name', '')) or c['hex'])} for c in r.get('colors') or []]
    out = f'{d}/files'; os.makedirs(out, exist_ok=True); base = slug(name or r.get('title') or 'sole')
    for k, m in M.items():
        if f'{k}+{s.font}' in M or '+' in k and not k.endswith('+' + s.font): continue
        for c in cols:
            f = f"{out}/{base}-{k.split('+')[0]}-{c['id']}"; open(f + '.svg', 'w').write(to_svg(m, c['hex'])); to_png(m, c['hex'], 1024 if k == 'icon' else 2048).save(f + '.png')
    # check sheet: photo, mark over the photo, all versions
    ph = Image.open(f'{d}/flat.png').convert('RGB').resize((588, 1000)) if os.path.exists(f'{d}/flat.png') else Image.new('RGB', (588, 1000), 'white')
    ov = ph.convert('L').convert('RGB'); ov = Image.blend(ov, Image.new('RGB', ov.size, 'white'), .35); t = to_png(M['engraving'], '#ff0050', 1000); t.putalpha(t.getchannel('A').point(lambda v: v*6//10)); ov.paste(t, (0, 0), t)
    sh = Image.new('RGB', (588*5, 1330), 'white'); sh.paste(ph, (0, 0)); sh.paste(ov, (588, 0)); pick = lambda k: M.get(f'{k}+{s.font}') or M.get(k) or ([], (-300, -510, 600, 1020))
    for i, k in enumerate(STYLES[:3]): t = to_png(pick(k), '#0b0c0b', 1000); sh.paste(t, (588*(i+2), 0), t)
    x = 30
    for k, hs in (('small', (300, 96, 48, 32)), ('icon', (300, 96, 48, 32))):
        for h in hs: t = to_png(M[k], '#0b0c0b', h); sh.paste(t, (x, 1320 - h), t); x += t.width + 40
        x += 200
    sh.save(f'{d}/check.png')
    if name:                                             # the name in every typeface, to choose from
        sh = Image.new('RGB', (420*len(faces), 790), 'white'); g = ImageDraw.Draw(sh)
        for i, t in enumerate(faces): z = to_png(M['engraving+' + t], '#0b0c0b', 700); sh.paste(z, (420*i + 4, 70), z); g.text((420*i + 210, 36), f"{i+1}  {typefaces()[t]['label']}", fill='#0b0c0b', font=font(30), anchor='mm')
        sh.save(f'{d}/fonts.png')
    data = {'name': name, 'base': base, 'title': r.get('title') or '', 'lang': r.get('lang') or 'en', 'texts': r.get('texts') or {}, 'colors': cols, 'fonts': [{'k': t, 'label': typefaces()[t]['label'], **sample(name, t)} for t in faces] if name else [], 'marks': {k: {'d': to_path(q), 'box': [round(v, 1) for v in b]} for k, (q, b) in M.items()}}
    page = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'page.html'), encoding='utf-8').read()
    open(f'{d}/mark.html', 'w', encoding='utf-8').write(page.replace('/*DATA*/null', json.dumps(data, ensure_ascii=False).replace('<', '\\u003c'))); print(f'{d}/mark.html  {d}/check.png  {len(os.listdir(out))} files in {out}')

def export(d, style, color, kind, *o):
    if style not in STYLES or kind not in ('svg', 'png'): raise SystemExit(f'style is one of {", ".join(STYLES)}; format is svg or png')
    s = Sole(d)
    if style in ('footprint', 'ripples') and style not in s.styles(): raise SystemExit(f'the {style} version does not exist for this sole')
    full = (s.r.get('name') or '').strip(); n = '' if 'noname' in o else full; t = next((t for t in o if t in typefaces()), s.font); m = s.mark(style, n, t); c = hexa(color); h = next((int(v) for v in o if v.isdigit()), 2048)
    f = f"{d}/files/{slug(full or s.r.get('title') or 'sole')}-{style}{'-noname' if 'noname' in o else '-' + t if t != s.font else ''}-{color.lower().strip('#')}.{kind}"; os.makedirs(f'{d}/files', exist_ok=True)
    if kind == 'svg': open(f, 'w').write(to_svg(m, c))
    else: to_png(m, c, h).save(f)
    print(f)

if __name__ == '__main__':
    F = {'look': look, 'prepare': prepare, 'zoom': zoom, 'ask': ask, 'build': build, 'export': export}
    if len(sys.argv) < 3 or sys.argv[1] not in F: raise SystemExit(__doc__)
    try: F[sys.argv[1]](*sys.argv[2:])
    except TypeError as e: raise SystemExit(f'{e}\n{__doc__}')
