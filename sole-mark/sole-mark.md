---
name: sole-mark
description: Turn a photo of the sole of a person's own running shoe into a unique personal mark, logo or emblem that copies the real tread, the worn spots and the real damage of that one shoe, with the person's name set into it. Delivers a page with buttons to save a transparent SVG or PNG in any colour. Use this skill whenever someone shares a photo of a shoe sole, or wants a runner's logo, personal brand mark, shoe-print design, watermark, sticker, T-shirt print or tattoo idea based on their shoes, even if they never say "logo" or "skill".
compatibility: Python 3.9+ with Pillow and numpy, and a model that can see images. The finished page works in any browser with nothing to install.
---

# Sole Mark

> **For people:** you do not need to read or understand this file. Open Claude, start a new chat, tap the plus or paper clip next to the message box, add this file and a photo of the sole of your running shoe, and write, in your own language: **"Make my mark. My name is ..."** Claude will guide you step by step. If Claude says it cannot run programs, switch on code execution and file creation in its settings (Capabilities).
> **The photo:** one shoe, sole facing you, photographed from straight above in daylight, filling the picture, no flash. Brush off loose mud first. Whatever stays on, such as a stain, an old glue mark or a scar, belongs to your shoe and to your mark. A normal phone photo is fine. Choose your most worn pair: cracks, holes and worn spots are what makes the mark yours.
> **Good to know:** two pairs of the same model without clear damage look almost the same as marks. Then it is your name that makes it yours.

The result is one page with up to five versions of the mark (engraving, footprint, ripples, small, icon) and buttons to save an SVG or a PNG with a transparent background.

The goal to hold on to: someone who sees the finished mark next to six different shoe models points at the right one at once, and the owner says "yes, that crack is mine". So copy what makes THIS sole recognisable, and simplify the rest.

## How to guide the person

Assume they are not technical. If they just hand you this file, that means "make my mark". Reply in their language, say in two sentences what they will get, and start.

1. Ask for the photo and for the name to set into the mark (at most 10 characters, a nickname is fine, leaving it out is fine too). Skip whatever they already gave you. If they send several shoes, make one mark per shoe, starting with the most worn one.
2. After you have looked at the sole, send them a picture of it with numbered circles around the damage and every worn area you found or want to draw smooth (the `ask` command in step 2 makes it), with a few plain words to each number ("1 a crack across the arch, 2 a dark spot at the heel, 3 rubber worn smooth"). Ask which numbers would come off with a brush, and whether something is missing. **The rule: everything that stays belongs in the mark,** cracks and holes just as much as stains, discoloured patches and glue marks that cannot be removed, because no other pair has them in the same place. Only loose dirt that brushes off is left out. Point with numbers, not with "left" and "right": a sole seen from below is mirrored. This is the one question worth waiting for: a photo cannot always tell a lasting stain from dried mud, and one false scar spoils the whole idea. If nobody can answer, leave out whatever you are unsure of and say so.
3. Show the picture of the mark first, then hand over the page.

Do the technical work yourself. Do not show commands, code or file paths unless asked, and do not ask them to install anything.

## Set up (Claude does this)

This single file contains everything, including the program at the end. Unpack it once; `THIS_FILE` is the path of this document:

```bash
python3 -c "import re,os,sys
for n,b in re.findall(r'^### FILE: (\S+)\n\n~~~~\w*\n(.*?)\n~~~~$',open(sys.argv[1],encoding='utf-8').read().replace(chr(13),''),re.S|re.M):
    p=os.path.join('sole-kit',n); os.makedirs('sole-kit',exist_ok=True); open(p,'w',encoding='utf-8').write(b+chr(10)); print(p)" THIS_FILE
```

It should print three files. If Pillow or numpy is missing, install them in a virtual environment. If you can only see this document as text, write the files yourself, copied exactly; without `letters.txt` the name is still drawn, in the simple `line` lettering. If you cannot run code at all, tell the person to turn on code execution and file creation in Claude's settings (Capabilities), or to use the Claude desktop app.

You do not need to read the program; everything you need is in this document.

## 1. Straighten the photo

```bash
python3 sole-kit/sole_mark.py look photo.jpg look.png
```

Look at `look.png`. Its labels are pixels of the original photo. Read off the tip of the toe and the end of the heel of one sole, on its long axis, then:

```bash
python3 sole-kit/sole_mark.py prepare photo.jpg TOE_X TOE_Y HEEL_X HEEL_Y shoe
```

This writes `shoe/flat.png` (the sole upright, toe up) and two halves with a ruler, `grid-top.png` and `grid-bottom.png`. View both. If the sole is tilted or cut off, correct the four numbers and repeat.

If the photo was taken at an angle (you see the side wall of the shoe, or one half of the sole is clearly narrower), ask for a new one from straight above; it takes the person ten seconds and decides how good the mark can be. If a new photo is impossible, trace only the sole itself, never the side wall, and tell them that the shape is a little skewed. All measurements below use this ruler: **x from -300 (left) to 300, y from -500 (toe) to 500 (heel).**

To see details, enlarge any part. Do this for every tread you measure and every piece of damage; reading positions off the big view is not accurate enough:

```bash
python3 sole-kit/sole_mark.py zoom shoe X0 Y0 X1 Y1 zoom.png
```

## 2. Look, and name what you see

Before measuring, write down 4 to 8 features that tell this sole from any other: the shape of the rubber areas, light foam areas, windows, the kind, direction and spacing of the tread, dots, slots. Then the wear: where the tread is flat or gone, and every crack, tear, hole and cut with its position. Leave out brand names, logos, stones, dirt and shadows.

Now ask the person about the damage (see above), unless they already told you. Give x, y and radius for each circle:

```bash
python3 sole-kit/sole_mark.py ask shoe X Y RADIUS X Y RADIUS question.jpg
```

**What becomes ink:** the parts that touch the ground, whatever their colour. Usually that is the darker rubber, and the foam between stays empty except for its own grooves and lugs. If the whole sole is one colour, ink the raised parts.

**Which kind of tread is it?** Rows of lines or zigzags: `panels` with `lines`. Crossing ribs like a waffle: `lattice`. Blocks divided by narrow grooves: a `solid` panel with `cuts`. Separate studs with space around them: `lugs`, no panel under them.

**Wear is what tells two pairs of the same model apart,** so look for it on purpose: compare the left with the right half, the inner with the outer heel. Studs worn down are drawn smaller than their neighbours or left out, areas rubbed flat go into `smooth`. If a shoe is hardly worn, say so honestly: the name will carry the difference.

## 3. Write shoe/recipe.json

Real measured positions, never an invented regular grid. A small complete example (a sole with two rubber areas, a foam arch with three grooves, one hole and one crack):

```json
{
 "features": "wide forefoot pad with zigzag tread, solid heel pad cut into blocks, bare foam arch",
 "outline": [[0,-500],[70,-485],[130,-430],[165,-340],[172,-240],[150,-140],[118,-40],[105,60],[112,160],[125,260],[122,360],[95,445],[40,492],[-20,498],[-75,470],[-108,400],[-118,300],[-120,200],[-128,100],[-145,0],[-165,-110],[-175,-220],[-165,-330],[-125,-425],[-65,-485]],
 "wear": [[60,-330],[40,390]],
 "panels": [
  {"p":[[0,-480],[65,-465],[115,-415],[146,-335],[152,-240],[130,-150],[0,-120],[-140,-150],[-155,-225],[-146,-325],[-110,-410],[-55,-468]], "lines":{"x0":0,"period":46,"height":16,"spacing":20}},
  {"p":[[-100,250],[105,250],[104,355],[80,430],[35,474],[-18,480],[-62,455],[-92,395]], "solid":true, "grid":{"x0":0,"y0":300,"dx":52,"dy":46,"t":6}}
 ],
 "grooves": [{"p":[[-90,-40],[0,-60],[85,-40]]},{"p":[[-85,20],[0,0],[80,20]]},{"p":[[-80,80],[0,60],[78,80]]}],
 "damage": {"holes":[[[-52,-262],[-30,-275],[-8,-258],[-14,-236],[-40,-232]]], "cracks":[{"p":[[-70,150],[-35,138],[5,152],[48,140]],"t":6}]},
 "mini_bars": [{"p":[[-80,20],[0,0],[75,20]],"t":18}],
 "mini_cuts": [{"p":[[-170,-370],[-85,-405],[0,-370],[85,-405],[170,-370]],"t":20},{"p":[[-170,-310],[-85,-345],[0,-310],[85,-345],[170,-310]],"t":20},{"p":[[-170,-185],[-85,-220],[0,-185],[85,-220],[170,-185]],"t":20}],
 "name": "Alex", "title": "Trail shoes", "lang": "en",
 "colors": [{"name":"Coral","hex":"#ff5a4a"}]
}
```

Only `outline` is required; leave out what the sole does not have. All keys below stand at the top level, except the rows starting with `…`, which belong inside a panel.

| Key | What it draws |
|---|---|
| `outline` | the edge of the whole sole including the foam rim (what you see from straight below, not the side wall), 24 to 40 points clockwise |
| `wear` | the most worn spot of the forefoot and of the heel (1 to 3 points). The footprint version puts rings with a radius of 77 there, which stand for that worn spot, and the ripples version sends waves out from it. Keep the points well inside one rubber area, at least 40 from the edge, and beside a hole, not in it. On a new sole leave `wear` out: these two versions are then skipped |
| `panels` | areas of rubber, each `{"p":[[x,y],...]}` plus one tread from the `…` rows below. Keep at least 8 between neighbours. Continuous tread is one panel |
| … `lines` | repeating rows. `spacing` from one row to the next (13 to 22 fine, 23 to 30 chunky; ribs finer than 13 cannot be printed, so draw every second one), `height` of the zigzag from valley to peak (0 = straight bars, above 0 = the peak points to the toe), `x0` = the x of one peak, `period` = from peak to peak, `angle` in degrees (above 0 falls to the right). For tread that bends: `drift` = sideways shift of the peaks per 100 of y, `fan` = change of the period along the sole (-0.0005 narrows towards the heel) |
| … `rows` | `[y1,y2,...]` the middle of every inked row, when the spacing is irregular; used together with `lines` |
| … `solid` | `true` = filled, optionally with `grid` `{"x0","y0","dx","dy","t","angle"}` that cuts it into blocks. Best for heel pads, small panels and tread that is not made of lines; add its real grooves with `cuts` |
| … `lattice` | raised ribs that cross (a waffle): `{"at":[x,y],"angles":[25,-34],"spacing":[32,32],"t":8}`: `at` = one crossing, then for each of the two directions its angle in degrees (above 0 falls to the right) and the distance between neighbouring ribs measured at a right angle to them; `t` = thickness of the ribs |
| `cuts` | white grooves through panels: `{"p":[[x,y],...],"t":6}`, any number of points |
| `holes` | white polygons in panels and in `smooth` areas (slots, square windows, dimples) |
| `diamonds` | `[[x,y],...]` small diamond holes in panels, one per real hole |
| `smooth` | a list of polygons where the tread is rubbed or moulded completely flat, drawn solid over panels, ribs and foam alike. In panels with `lines` a slight flattening happens by itself, measured from the photo (`wear.png`) |
| `lugs` | solid polygons anywhere, for single studs and blocks: repeat the shape at its real positions, at least 6 apart. Studs with an area above 250 also appear in the small version and the icon |
| `chevrons` | solid arrows on the foam: `{"p":[x,y],"w":19,"h":17,"t":10}`, tip at p, half-width w; h above 0 points to the toe, below 0 to the heel |
| `bars` | thick strokes on the foam, `{"p":[...],"t":12}`; a single point is a dot |
| `grooves` | thin lines on the foam, `t` 5 to 8 |
| `fans` | ribs fanning out, for example around the heel: `{"a":[inner curve],"b":[outer curve],"n":24,"t":9}` |
| `windows` | big solid shapes in the foam (a window, a visible plate); kept in the small version too |
| `light` | polygons of a foam area full of lugs, where damage should cut them out instead of being drawn solid |
| `damage` | `{"holes":[polygon,...],"cracks":[{"p":[...],"t":5}]}`. The true shape traced from an enlarged view, 8 to 25 points, because this is what makes the mark theirs. White inside rubber, solid in the foam |
| `mini_bars`, `mini_cuts` | only for the small version and the icon, which fill every panel solid and keep windows, bigger lugs, big holes, damage and cuts with `t` of 12 or more. Bars, chevrons, grooves and fans are left out. Where that leaves blobs or empty areas, add 3 to 8 bold strokes (black on the foam, white in the rubber, `t` 15 to 30) that repeat the most typical shape of the tread |
| `icon_center`, `icon_radius` | `[x,y]` the middle of the part shown in the icon circle and how much of the sole it shows: 245 (standard) = the forefoot, 330 = more of the shape, 530 with the centre `[0,0]` = the whole sole. Choose the crop with the most typical shape or damage |
| `name` | at most 10 characters; letters of European languages, digits, space, hyphen, dot, apostrophe |
| `font` | typeface of the name: `montserrat` (standard: bold italic, sporty), `bebas` (Bebas Neue: tall narrow capitals), `unbounded` (wide, modern), `outfit` (clean, round), `fraunces` (with serifs, soft retro), `line` (one thin line, the lightest). The page always offers all of them |
| `name_at` | `[x,y]` where the middle of the name should be, if you do not like the place found automatically. The name always runs along the side of the sole; if it does not fit there, a `!` line says where it went |
| `title`, `lang`, `colors` | for the page: a short title of the shoe, `en` or `cs`, and 1 or 2 colours taken from the shoe |
| `texts` | for any other language: the page's words translated, see step 5 |

Strokes and gaps thinner than 5 disappear when printed small. Shapes that cross the edge are trimmed by themselves; bars and lugs end 9 before it, panels 12.

## 4. Build and compare

```bash
python3 sole-kit/sole_mark.py build shoe
```

It takes under a minute. Lines starting with `!` tell you what was not drawn and why. A few ribs lost at the very edge do not matter; fix the rest first. Then view `shoe/check.png`: the photo, the mark laid over the photo, the big versions (ripples are skipped when they would look like the engraving), and the small version and icon at 300, 96, 48 and 32 pixels. Check:

- Does the red overlay lie on the real tread, row by row, and on the real edge?
- Could you pick this shoe out of six similar ones? Go through your list of features one by one.
- Is every piece of damage in the right place and the right shape, and nothing invented?
- Is the name easy to read, and does it cut nothing typical? It finds the emptiest place by itself and never covers damage; `name_at` moves it.
- Does the icon still show something typical at 32 pixels? If not, change `mini_bars`, `mini_cuts`, `icon_center` or `icon_radius`; a few big shapes beat many small ones.

Fix and build again. Two to four rounds are normal; the first is never the best one.

## 5. Hand over

First send the finished PNG with the name in black (`shoe/files`), so they have something in hand at once, even on a phone. Then give them `shoe/mark.html`: publish it as a private artifact (a private web page in Claude) if you can, otherwise as a file to open in the browser on a computer. On that page they choose the version, the typeface of the name (or no name), and the colour, and save an SVG or a PNG. Explain in one line: PNG for social media, SVG for print, T-shirts and engraving. The page needs no internet.

Everything in black, white and the shoe colours is also in `shoe/files`. If they ask for something specific ("the footprint in white as PNG"), make exactly that and hand them the file:

```bash
python3 sole-kit/sole_mark.py export shoe footprint white png          # engraving, footprint, ripples, small, icon
python3 sole-kit/sole_mark.py export shoe icon "#ff5a4a" png 1080      # any colour, height in pixels
python3 sole-kit/sole_mark.py export shoe engraving black svg noname   # without the name
python3 sole-kit/sole_mark.py export shoe engraving black svg bebas    # name in another typeface
```

White files look empty on a white screen; say so.

The page speaks English and Czech. For another language set `lang` to its code and put translations of these into `texts`: `h, lead, l1, l2, l3, l4, engraving, footprint, ripples, small, icon, a_engraving, a_footprint, a_ripples, a_small, a_icon, line, noname, black, white, custom, light, dark, none, png, svg, share, tip, done, fail` (their English wording is in `sole-kit/page.html`).

If you had to leave out something you were unsure of, say so in the same message.

Always add these two facts in plain words, without being asked:

- If the shoe has no clear damage: "Another pair of the same model would look almost the same; your name is what makes this one yours." If it has damage, name the one or two pieces that make the mark theirs.
- The tread pattern was designed by the shoe's maker. A mark for personal use is one thing, but before selling products with it they should have it checked.

## Design choices worth keeping

One flat colour, one single shape, no background, no gradients: that is why it works as a print, an engraving and a watermark. The mark follows the real tread instead of decorating it. Damage is never made up, not even to make the mark more interesting.

## Privacy

The photo stays in the conversation and on this computer. The finished page contains only the drawing, the name and the colours, not the photo.

# Files

### FILE: sole_mark.py

~~~~python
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
~~~~

### FILE: page.html

~~~~html
<!doctype html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Sole mark</title>
<style>
:root{--bg:#eef0f1;--card:#fff;--ink:#121415;--dim:#5d6468;--line:#d5dadc;--acc:#121415;--on:#fff}
@media (prefers-color-scheme:dark){:root{--bg:#131516;--card:#1c1f20;--ink:#eef1f2;--dim:#9aa3a7;--line:#33383a;--acc:#eef1f2;--on:#121415}}
*{box-sizing:border-box;margin:0}[hidden]{display:none!important}body{background:var(--bg);color:var(--ink);font:16px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:1080px;margin:0 auto;padding:28px 16px 40px;display:grid;gap:24px;grid-template-columns:minmax(0,1fr)}
h1{font-size:clamp(24px,4vw,32px);line-height:1.15;letter-spacing:-.02em;font-weight:650;text-wrap:balance}header p{color:var(--dim);margin-top:6px;max-width:80ch}
#stage{border-radius:14px;border:1px solid var(--line);display:grid;place-items:center;height:min(46vh,620px);padding:20px;transition:background .15s}
#stage svg{height:100%;width:100%;min-height:0}
.check{background:repeating-conic-gradient(#dfe3e4 0 25%,#fff 0 50%) 0 0/22px 22px}
fieldset{border:0;padding:0;margin:0 0 20px;min-width:0}legend{font-size:14px;color:var(--dim);margin-bottom:8px;padding:0}
.row{display:flex;flex-wrap:wrap;gap:8px}
button,.pick{font:inherit;color:inherit;background:var(--card);border:1px solid var(--line);border-radius:10px;min-height:44px;padding:8px 14px;cursor:pointer;display:inline-flex;align-items:center;gap:8px}
button:hover,.pick:hover{border-color:var(--dim)}button:focus-visible,.pick:focus-within{outline:3px solid #3d8bff;outline-offset:2px}
[aria-pressed=true]{border-color:var(--ink);box-shadow:inset 0 0 0 1px var(--ink)}
#styles{display:grid;grid-template-columns:repeat(5,minmax(0,1fr))}#styles button{flex-direction:column;padding:10px 4px;font-size:13px;gap:6px;justify-content:flex-end}#styles svg{height:62px;max-width:100%}
#names{display:grid;grid-template-columns:repeat(3,minmax(0,1fr))}#names button{flex-direction:column;padding:12px 6px 8px;font-size:13px;gap:6px;justify-content:flex-end;color:var(--dim)}#names svg{max-width:100%;height:30px;color:var(--ink)}
i{width:20px;height:20px;border-radius:50%;border:1px solid #8886;flex:none}.pick{position:relative}.pick input{position:absolute;inset:0;opacity:0;width:100%;height:100%;cursor:pointer}
.save{display:grid;grid-template-columns:1fr 1fr;gap:8px}.save button{background:var(--acc);color:var(--on);border-color:var(--acc);justify-content:center;font-weight:600;min-height:52px}.save #share{grid-column:1/-1;background:none;color:var(--ink)}
.hint{color:var(--dim);font-size:14px;margin-top:10px}#done{margin-top:14px;scroll-margin-bottom:24px}#done img{display:block;max-height:220px;max-width:100%;margin-top:10px;border-radius:8px;border:1px solid var(--line)}
@media (max-width:859px){.save{position:sticky;bottom:0;background:var(--bg);padding:10px 0 max(10px,env(safe-area-inset-bottom));margin-bottom:-6px}}
@media (min-width:860px){main{grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:28px 32px;padding-top:44px}header{grid-column:1/-1}#stage{height:calc(100vh - 190px);min-height:480px;max-height:820px;position:sticky;top:20px}}
@media (prefers-reduced-motion:reduce){*{transition:none!important}}
</style></head><body><main>
<header><h1 id="h"></h1><p id="lead"></p></header>
<div id="stage"></div>
<section>
<fieldset><legend id="l1"></legend><div class="row" id="styles"></div><p class="hint" id="about"></p></fieldset>
<fieldset id="nameset"><legend id="l2"></legend><div class="row" id="names"></div></fieldset>
<fieldset><legend id="l3"></legend><div class="row" id="colors"></div></fieldset>
<fieldset><legend id="l4"></legend><div class="row" id="grounds"></div></fieldset>
<div class="save"><button id="png"></button><button id="svg"></button><button id="share" hidden></button></div>
<p class="hint" id="tip"></p><div id="done" role="status"></div>
</section></main>
<script>
const D=/*DATA*/null;
const T={en:{h:'Your mark',lead:'Drawn from the sole of your own shoe. Pick a version, then save it. The background is always transparent.',l1:'Version',l2:'Name and typeface',l3:'Color',l4:'Preview on (not saved)',
engraving:'Engraving',footprint:'Footprint',ripples:'Ripples',small:'Small',icon:'Icon',
a_engraving:'The tread of your sole, redrawn in clean lines.',a_footprint:'The same with decorative rings, like a fingerprint.',a_ripples:'A looser version: waves spread over the rubber.',a_small:'Fewer details, for prints a few centimetres tall. No name.',a_icon:'For a profile picture or a watermark. No name.',
line:'Line',noname:'Without name',black:'Black',white:'White',custom:'Your own',light:'Light',dark:'Dark',none:'Transparent',png:'Download PNG',svg:'Download SVG',share:'Share or save to Photos',
tip:'PNG for Instagram, stories and video. SVG for printing, T-shirts and engraving: it stays sharp at any size.',done:'Saved to your downloads as',fail:'Nothing there? Press and hold the picture (or right-click it) and choose Save image.'},
cs:{h:'Tvůj znak',lead:'Nakreslený podle podrážky tvojí vlastní boty. Vyber verzi a ulož si ji. Pozadí je vždy průhledné.',l1:'Verze',l2:'Jméno a písmo',l3:'Barva',l4:'Podklad náhledu (neukládá se)',
engraving:'Rytina',footprint:'Otisk',ripples:'Vlny',small:'Malá',icon:'Ikona',
a_engraving:'Vzorek tvojí podrážky překreslený do čistých linek.',a_footprint:'Totéž s ozdobnými kruhy jako otisk prstu.',a_ripples:'Volnější verze: po gumě se šíří vlny.',a_small:'Méně detailů, pro tisk vysoký pár centimetrů. Bez jména.',a_icon:'Na profilovku nebo jako vodoznak. Bez jména.',
line:'Linka',noname:'Bez jména',black:'Černá',white:'Bílá',custom:'Vlastní',light:'Světlý',dark:'Tmavý',none:'Průhledný',png:'Stáhnout PNG',svg:'Stáhnout SVG',share:'Sdílet nebo uložit do Fotek',
tip:'PNG na Instagram, do stories a videa. SVG na tisk, trička a gravírování: zůstane ostré v každé velikosti.',done:'Uloženo mezi stažené soubory jako',fail:'Nic tam není? Podrž prst na obrázku (nebo klikni pravým tlačítkem) a zvol Uložit obrázek.'}};
const t={...T.en,...(T[D.lang]||{}),...D.texts},$=q=>document.getElementById(q),S={style:'engraving',font:D.fonts.length?D.fonts[0].k:null,color:D.colors[0],ground:null};
document.documentElement.lang=D.lang;for(const k of ['lead','l1','l2','l3','l4','png','svg','share','tip'])$(k).textContent=t[k];
$('h').textContent=[t.h,D.name,D.title].filter(Boolean).join(' · ');document.title=$('h').textContent;
const key=s=>S.font&&D.marks[s+'+'+S.font]?s+'+'+S.font:s,mark=()=>D.marks[key(S.style)];
const svg=(m,c)=>`<svg xmlns="http://www.w3.org/2000/svg" viewBox="${m.box.join(' ')}" width="${m.box[2]}" height="${m.box[3]}"><path fill="${c}" fill-rule="evenodd" d="${m.d}"/></svg>`;
const lum=h=>[1,3,5].reduce((a,i,n)=>a+parseInt(h.slice(i,i+2),16)*[.299,.587,.114][n],0);
const named=()=>D.fonts.length&&D.marks[S.style+'+'+D.fonts[0].k];
const file=x=>[D.base,S.style,named()?S.font||'noname':'',S.color.id].filter(Boolean).join('-')+'.'+x;
function buttons(id,list,now,pick){$(id).replaceChildren(...list.map(o=>{const b=document.createElement('button');b.type='button';b.innerHTML=o.html||'';b.append(o.text);b.setAttribute('aria-pressed',o.v===now);b.onclick=()=>{pick(o.v);draw();const n=[...$(id).querySelectorAll('button')].find(e=>e.dataset.k===o.k);n&&n.focus({preventScroll:true})};b.dataset.k=o.k;return b}))}
function draw(){const g=S.ground||(lum(S.color.hex)>150?'dark':'light');
$('stage').innerHTML=svg(mark(),S.color.hex);$('stage').className=g==='none'?'check':'';$('stage').style.background=g==='none'?'':g==='dark'?'#151819':'#fff';
buttons('styles',['engraving','footprint','ripples','small','icon'].filter(s=>D.marks[s]).map(s=>({k:s,v:s,text:t[s],html:svg(D.marks[s],'currentColor')})),S.style,v=>S.style=v);$('about').textContent=t['a_'+S.style];
$('nameset').hidden=!named();buttons('names',[...D.fonts.map(f=>({k:f.k,v:f.k,text:f.k==='line'?t.line:f.label,html:`<svg viewBox="-1 -14.5 ${f.w+2} 19" style="width:${((f.w+2)*1.55).toFixed()}px"><path d="${f.d}" ${f.line?'fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"':'fill="currentColor" fill-rule="evenodd"'}/></svg>`})),{k:'none',v:null,text:t.noname}],S.font,v=>S.font=v);
buttons('colors',D.colors.map(c=>({k:c.id,v:c,text:c.name||t[c.id]||c.hex,html:`<i style="background:${c.hex}"></i>`})),S.color,v=>S.color=v);
const own=S.color.id.startsWith('custom'),p=document.createElement('label');p.className='pick';p.setAttribute('aria-pressed',own);const h=own?S.color.hex:'#2f6bff';p.innerHTML=`<i style="background:${h}"></i>${t.custom}<input type="color" value="${h}">`;
p.firstElementChild.nextSibling.textContent=t.custom;const n=p.querySelector('input');n.setAttribute('aria-label',t.custom);n.oninput=()=>{S.color={hex:n.value,id:'custom-'+n.value.slice(1)};p.querySelector('i').style.background=n.value;$('stage').firstChild.firstChild.setAttribute('fill',n.value)};n.onchange=()=>{n.oninput();draw()};$('colors').append(p);
buttons('grounds',['light','dark','none'].map(v=>({k:v,v,text:t[v]})),g,v=>S.ground=v);$('done').replaceChildren()}
const png=()=>new Promise(ok=>{const m=mark(),[x,y,w,h]=m.box,k=(S.style==='icon'?1024:3000)/h,c=document.createElement('canvas');c.width=Math.round(w*k);c.height=Math.round(h*k);const q=c.getContext('2d');q.scale(k,k);q.translate(-x,-y);q.fillStyle=S.color.hex;q.fill(new Path2D(m.d),'evenodd');c.toBlob(ok,'image/png')});
const vec=()=>new Blob([svg(mark(),S.color.hex)],{type:'image/svg+xml'});
function save(b,name){const u=URL.createObjectURL(b),a=document.createElement('a');a.href=u;a.download=name;document.body.append(a);a.click();a.remove();
const p=document.createElement('p'),i=new Image();p.className='hint';p.textContent=`${t.done} ${name}. ${t.fail}`;i.src=u;i.alt=name;i.style.background=lum(S.color.hex)>150?'#151819':'#fff';$('done').replaceChildren(p,i);const go=()=>$('done').scrollIntoView({block:'nearest'});i.onload=go;go()}
$('png').onclick=async()=>save(await png(),file('png'));$('svg').onclick=()=>save(vec(),file('svg'));
try{if(matchMedia('(pointer:coarse)').matches&&navigator.canShare&&navigator.canShare({files:[new File(['x'],'x.png',{type:'image/png'})]})){$('share').hidden=false;$('share').onclick=async()=>{try{await navigator.share({files:[new File([await png()],file('png'),{type:'image/png'})]})}catch(e){if(e.name!=='AbortError')save(await png(),file('png'))}}}}catch(e){}
draw();
</script></body></html>
~~~~

### FILE: letters.txt

~~~~text
# Letter shapes, compressed (JSON, zlib, base85), derived from these typefaces, all under the SIL Open Font License 1.1
# (https://openfontlicense.org). The shapes stay under that licence; marks made with them are free to use, also commercially.
# Montserrat: Copyright 2024 The Montserrat.Git Project Authors (https://github.com/JulietaUla/Montserrat.git)
# Bebas Neue: Copyright © 2010 by Dharma Type.
# Unbounded: Copyright 2022 The Unbounded Project Authors (https://github.com/googlefonts/unbounded)
# Outfit: Copyright 2021 The Outfit Project Authors (https://github.com/Outfitio/Outfit-Fonts)
# Fraunces: Copyright 2018 The Fraunces Project Authors (https://github.com/undercasetype/Fraunces)
c-ri}TaR5wb|&~&4(cVlf!J9)?y>onx>luFr3;gJ;TuVjl&F&;51AyB*)@R2?H+r&XY4k{WB4{0cf$=&+h}_V(-@%LwjV}S|7+Iwt%x}LWF{$5qRLfeL1N~~efEwWmlZ44^;`eyd&dtxKY4uT(W9Fu-@Ed!zPG%2
>(26fSHAb7^;Pq|+YcT-fAs0SPvnm8z1co5+~~q$?~^-=^}XBgetNR_;L(HocW$37cAlJk^5D_q#lQIE<mBPwE8qYAy-!a*d2(y}_JiZ^?><?6dgtWk_2td)&z_bW{-wO`-tzgwPadN;H|2$PntpN|?2uMAE~bTd
i)rP?#klZkuyz#&zbHdq$}bz2(JjWMw}XvwIm9S`;QF*0(lE)z!G@Lm8}i`&kmX}ujDxh8<YQXo!DZfT-NL%TmW3;;K`v$a;nQkdIFBBbl^qvyzl#eO&W`gq1iKohMH-}EXevmn&JOZ$;eXDpMl>4nDGYepOK(<X
Nb)|6OrBUcw<xQ;D2u$n1Gp#P(-0R{9>@63WOi<~Imu=4E4eHkk$118yD}#jmW)%H$b$^US`J3KP*w@UO#=opI4|=d1Hr6Fw}bq@!u&{+4*f=Bn3#gMdyH)<)0U<-slhFrbvoSvqmo(jLJ=~YGb~n+=8C+`PU{JA
FPM<Ho{;I{gp>vTYZDSLnULF<knDv>BA%RNi9!I8NKY4XO^C$F?RFt_;ba7U;%E~ak)|TL8qw8=Ihb{I>Rt7hc2$~9par=mEl5|THJR<S3<-DRX=zO6RLDbyC5xfmk!$jnD39SYiOmP0Y*L=%%mk8~l|C+fZuBPe
z!87kw}tE5!pewc2qb}Nm4$Sq)oH#h<Yuhd5Cc{a^d7M<Fbf$Y8Zf_umyUgF8^gbBW5gG34Eq8)2wXx}>EI4#r8t?D)ak%uR=6>u3`_bO7vv60tg&xInim+G+$5b__&R!*z#(LW*dt|W(Uq0Os>>_ogA88=wBmp!
>?-9jF6my%GQ7Z{a<Rjti*32s{-uj;IfoM#`xx!WrNQED;2n-rB=dniZU^2@`U|oLF(C`|4wNXLmqU_XV{-0da%}p^v8=BhrzOcweseoZJNWGJS$YkondGBTz{+Fe6d?jx9%(bkEP}|SgAtE`g~+60xL~I;8JG?k
o6w^UI+K}@$;fgD-3coZ_5%`>KFhnkcJQ8b(2W)yTttuMiwog0aTPGWBqTVlFt-*<nex)fOPw?oEt(Q~i0BDeylihvE-$<e$3|slz7lgHF&8CfOJYtW<^*E)>y=0{Qdx9ICM*w@g>2GN&z>lotRFoVoWo-~fC(nj
(lqd-stjcs^x%o$yx4@&Dz*z3%#)KH7p}qvGphR~W50l)WDk;);RbpAL|X7d3lZBT;xu6Q^9rX(!7xD&n4S@Avyf|g%=agahu9=-go)iNI2TLX{ur&$J4qme|L5^M{|76<#AOf)&H$l*VU04UXouaA2`;OMy({xb
zEiA{9cUYLg((rPOlFkGG6Q<}sr0Z&2ff$hTu2JP`ObdCgS?Mr86D^nua%d{D`Xbr#Fw537m)TjYnVTtcx7-p%7p2Sb@Na7q5Q>S>L&EzzVu-dqQqoG@_Gz>;Z_M$kcIt*C3aMp8ebLiwGlfVyeac^iC8a>1(mIX
A%gt~9Z#}K0rQi%_)aKJdECYrq?rkAwNXqQMOlv`zHk&%9mQu{YjDP(N5FjfAPX&p8#<X)*>8TCxH+SofoWMr9{Op*rNpo0R%<IEpz&p0rU;f1d_7}kRDzq1vAaQSZj;)0(8_>?S4fXXJuE;-*e=3MJoZiI88zt{
WwD1M&#2U86q(0?dub`Hccw5Wm`<bx`=Jpj__Oj)Ipi9V1|`yQ{a^v(Z4aJfyf1$6QtAeGB6WZM755*97QfQaUi1EYz#fiGt}5+3#d)>}6HY<Uf)lnV%do=ikl6$Zm=25P^-w^o1zS{R5yzsxa4f!}40N2L5X=Uv
yj<p{+~zy0j5Ag_lPso9$-+ajnAQU3!?sk76OpdlGK;VsRtb9z=OfxJ3sU84704aVQ=hm;R3gtHh^Pc1`~zQ=U!2gr>f|eAYwZ%ROG)X9f+kr=J(?X!%aZ={>sG)nR|};JGEjdeoLgnHUyye82=n6d<);?t0K|xW
5<vktltj{#zF?;cKWo32(q_Q2du5FoBZ!zI;jY-~b=~ESkMYJRk{yT!L?`5dErCZDfs6_(j8m$UpKSLLgNBR*VJYEkgg^!QqX^ZcIr->u(cyb&O){Slj73Y385PC?Aso^T)gYN95#1b_;bK}^C23ho2welEA*_c(
n>sXIdaMo(PTWBWnc5m>8S1TFLHfe}a&pQC=$Tp1VtLZbC8z)k>_TZyz7h#iM%;v#i6T8$y$rgm0>pGst+b@nlp%0iiwQm95*FcmBgW<BJ8$)c;22Q4M;z}HM88ZPCtZ?-^zDPIC%wZl1*J*`6qY!;WYeZiAzK;<
O?HqM1xn`fd1}J(k^*0$wj+}O7MUQI%D5c+`-EFj`s<St>ja5X);c$Bu;5wj_$5B1%d8|ae{zUy2(iKy2g*|_hk|trwS!XRGESY+#X)(MoFo{%Ur?|~+@9k?Pm-t9&}CC#W#yd|cx6vu{8L;@a`IDDG5JI0c52d{
JpT;RLyq!%;LR@S^Ozk`_KM7{aNVGrth5GIF%T&TT8GH%@++kIwZLnlhVvz-t&>UQHj#O9UdXS6Ry<TWQFmlJEn}f%Bit)5v+U<0El@i0vU<>~aFlW&(l;TSgtnizwq=T9zz(5a5vrJ{qC2J!<69~H%V%$w6V3w&
RDL!+ay+)_fzl?sA9J56CxRgbtQeJB?s2Ev7V_v4lA^3nUT}FR9iEYa2rCCCUSiKUnNP1|Dtjb5oz>z%tPml5>FQg`{3yGPTEz}l%3-BO;Ta=H11Gk8;3UZ@CzDgS1u$Er0AX}`EB-n=2E(*dJw5yc2^(C1g!BfR
SCNE|2y4V|i@ho8Avhkm6XY|HzHkmqCT$@;R<R^e@dp#IwBPV>rbbm6`3Qpzk7S{FPiqMGvZdx`M;^EtG%Vc=Q`^rVq-qUHRU6OXSQLsTs+>5TWs4*nOCI}2CbTRAAM9$pEWje^gBcr=hK@)*9EYL9ZgU(u>Gn;`
iM2|%;QC+}0b-TQDyS96X*f33{3UDP8=uAPstUt$u{MCEL1pd4v8QS$qG^LhGr2pjf@+gEHdXByEA>VQI}rynbQstsEk-2VE6bi3DCAilEe@w(6&4{<j?Fd(a~66xaf#I;1;HpSC?qX7q5$<4%z(0@8X!F^JeZfa
FfTq`q?OTuRv?_k5p&~7$ru{slL)N~x<5p&35PJJ19ENTQAV1OnQYyTfsD0~cvD#DsZVNGO-Z=jST}l>8MZXeP&0(om{gpQxsx41QzS$K9H3kaSeA5~zTK2Ko5K*GYm8CP4^h+bI_a#iGk#3a=}4%!ihJu$t5X2&
mEWM@cW5{BqQS{U-lwMCQr3+YC34w{<9K<aXzAUyJrl$Z2=y{nPg0~XBBBFKv6(Vj;Smy)0qY?LQD8w^7fBMQG}xHx>3N7%l(6N6BuPcv(jr|*l6Fm!rIRF=K}a6*3P^HPlJsqDl_V$Vz*8eg_euomNsw-XAb&uD
9Ov^4-Ex_8v&WXD9vfrjhq;~1k;jn=kWm@seBOTuD+Nw2JAeAzO}k|CdI$#y2SW8=DK2z5v8XhPonR?zCag25e*!0uRWJ$5tZOD(LZPX{>;4CSf||3S_^3hyXc{tQq_!f|>_ZdZg^%&nc#kYBUf8OtrGhh{6C!lT
`JG)gP$ZZIgos9waBysKvZiq%#}o+5tt}K+dHRNnoPbA+EU5HrN^_AY>4QI_+~F_w%Qd5EggjS7B0*1+yq2f)0$-@jy)Fh%iDAOgmLP@<^|!v~$Bi;B8-L{@NtQ!?g?wR&t0i|xNiDmr)%VeA5QY(_%MJ!%eiNAA
MCKRC{Gd`nWS`LJCi6?m{DdC``ZL%q5lhsck=38^>O5OT_<${PEHXy0?J&yg!ziu~qqMQ}X%P$a!^o|7KFkhv=cn0W6hV9xPhr!BZGjs92(BRl7=?L|v!imSmN!r<X7q!0)Sh1_Zf2Pc(ak0(aX8C$YIsJ#LLvtS
=Z_W=uq;n4G-T-ZIAzmFwXV>j38`)r7B1Z{OHcWL{f7}-gotk1O&n^hraw_(aKKlo`NOvULTlJ`u%yUjSz0Nm8#vAjjpynUu@ntpBeygt()gr2*y?Tu8Nga3T2LCOrH5Z8BEsi{Z)p62Ix6ajKRXuYU)(P<X?^r%
q~(`5hnDn?EUU&L$MlFJ4^jdt%{EG-+6$H9Wt0|Q7o}aJ1OfgnLx-s2p@I4pniGNppP>L6NFsW)SSZe;`W$ISf#r+pk9?q=lm>06>UM68;Bn$;x=<k=dM(WnqRy$43YMipzdv+!j%HfWG8afRQ00c;);4JC>7SKV
g2oR^M3+E8!7@w^+;SEyjFBU^5>^++Cny+^vt_A*$rJ_H7U?iRKRA~T_kl3{0-H-ng$_(m1^s#n`%SH0q*Q7k{3zSaskzMRe9&|uv=7@yq7-96?+|hp87s2K6|oEw*f2x!m{To0*?#)jJk_IJFQbX;6y~G}m6D;w
EF!&&0TM%o6@VT&Pmf%Ia%ZidpGvBYI@+zgy2aqCDYW^*Sq+N}J{NKaNV46#ux<qQDcXHSmw~OvVmUqC3j5qOa4T5unh<B3#?_sq8he41f+pbut5?y)fi&U0(5}n8-Dwk?oP>3;OX`nSFUiS1KYLTrRw3Q^Zt}!c
SM(}=H+kZ)ZSo9NM?~KVn=hymEnF~hf2aC()huL*EPv6JOXEd^8b869G*FNSsgj8t(T6JXN_L{PtLW%dri9JaQdpuar*k4L!qOpPPi`g)91pIbu^ZGkL~4?q8flw~OQjR+N)XLRn<gEa)I&%}t`pLv;;X~#arh%!
ghoc~FvFn$cCX3-4oU`U=y3_>DEETHR#i)s3?65RY;@hej9dT-ChF)oGKQ&H7CrYCHzap(p%D<4cOfK4O<MNU0!`9diHq=8gGIOmRgULXfhS;EOzjBFu!4!)jzc1<;h1hAIB{Sw%P{M!4q~O-6Hbe%ngvAW7M+i_
m#Ag|wX}gVVDIOZvM+d@sWRB+wU0QUMPl@@bf!%;VG3O=_m!v}C0<LDPG37Uw{humHPgdwQ~0_GW3Y5CtNIkG21e})(Nj*H6P^=3a>8M~09!gA&SL4xf!z#hEG7X~1c?1TXvV3vBguS3@J&ynEg9JWr;YLmN+K}!
Q3Xw;OV6>1SVQgz-U>Y?b&Y<S$y|viA^l>$=s@UsQHDbU&q~d+LNG%6vf_=9L##F~QFf}yPb3h|rEn?6g3v86($o`S>hZML;EeA+-%@${M4mpgK?gAMsG$Hd0Jg^CyUGKBTX}>bEx|?v>p)S3px|#e^~J<-)y&9l
ZAONDNVY1xGhh@}m23zyN)cJUtb8f92r4WsSbbX1Fh848ThH&=j0POL^lIsD<oO*FOx=ST#e~z8nGJ#h3<5FGBapDV$b{p@`4qy(&A5?CV>QwxGZ!w-oUb#NnlK{E8Ry|(K}`?{lfqy|4yFqujI2P&7vxf<^PqG-
3nXDYMu4Gz!kL|U*kcn9U;w2B%4E7Q+zR1FAUP3*ee)cE?m-Q7S_ngcW(!v)th4HsfWZTYA${KziUSx2WJS;>)oe>XfzT9n`$I4Z3)(fo;$rodVQ9jN8B$ajQk2Qq;OwP&-ztUDOkBM?uou#40lvN(t8ZQSfd<Tt
D;g!^;Oi!aa08YGH=X*$VDQCC<R*kzrxM37WlAAb;Oz)oY;5~2rDp6%%TUyYWvN7?sluZ}#bX8sWh`p$CSM3B*do}}T-3-#g=f_=e85A_Qj>3i=$<LXXWr|1uUGy6IkV{5;z-?$hLp9Ti3C$luT|mElCk+1ZA2lT
TnBSN;a}LfqpYV&Ode<nS2>dAT&@v`NT`u(BrFCjMb@a0DDVb3&GI@F2q%)d>#`m`IGu#P^fc=MKz&KlY)Ovs0bx>WAMscNQn2(9Vt3F0qm1@5mb~;3$HZ+)qc#W0@D@s&Q`>SjK=DvNKP-nljf0-X6K8DVjHS6W
4N;iU1+w!dhLOU<2f-b#h()S{g33A3e?@^Go;?f!VgcgIK>1l6#~2}H&axTRhw~fJ4b`71CwXTfbO0ub(Q*N7ILv8_?gR*aD++oLX&q)Ayd%J!Kv5-BSANn+PbDI7!2#QD5UTgnI_?Cl4=M@m{jwQXAQi86e>&^}
Gy_f%1R1(ABgf&oDxN8cC@Ekfbl(k>8f3FfvT1Gg;*=J0N5NtnK|6AXQ~xQ*aER(B<hBpG?Tcz?g-&8DsiQ?y*>O|>tHm5eb=N{bXGjH9C%kG)UX?^dPmU)M_G$OTq0_Vge(`^{@V`P8(!zx-^W44I(}s0Y19!)|
!P}vp>x5e>nF#X32<)h#L3M{iOa#+Z2_Otsz0&aGa(^=x$=3Z1?ND_;b&M8<FhYTW^9pj8!>Q+0`h#xcX7NGXHQ4@D#=)*31xIz)fmmrWRqCM(=ax`dJ8Q+Wp~**NyuNya#_kPDkS&t>n=Ql{OD4wI4Oa9`^^Rkj
fBu^wjS<?818Gq0v~?t4?v7Grr0T+7;7&dCFRXPkx;W$xT6>msF7pNdBSndc(pgF^EJQ7>Rd1lFRj4Y3Wth~VC@%}#ixyG|>}bvSEtCXV2J$=K71&QIe?R-_Jo0QF5!lpS-u1^VELg<2L^g|99O0=N$2vetrv)3L
6vJ-(+?zkO*<}c4Kt$TWZ9xubYkZy~sfoY<B}F6vDl0DxG9I~&i+VNw$%Bj`g%t>Vle%B9?X=6jhA&Q(D%9wKt?7iD(Vp+Wab)uUV7_;J^U-I__JDqPY_ZR>Uq-r{nioSTIW&a`f}ImWku{b()FAG8vnS2Kt>8HK
_~qkTC6WUWOf(=cB~H~#N2B1>G>c;husLWf|D^7^Q6t7C4S<&Ah#GjNWWact8W_QE)!i|vWf9wQ($LRH9^w0h^4x=s&}w`hzlHx>+f$<u!XI^Ollthj?oydkdl$^Ou;*HaOCxT&d5`g-X%l3?xsVx=D^;D8#<IL9
I-W^|0Qm_U@X%!hY#4cI9;!VMY8Qf*p;xS%oLY-n9YJ5(BJRo?Emn2pxD+ljwmuYFtSn*(-O@3R(Q9sx<+_6gn&^KldoZ;Vy>IjUmA5$#3KbP$PgJ|2aA~g-EuRWQ1nKj|0psbPj64+RMC36{{Uxi6q~T(1=Tx~^
^g76Jz6v*vO2Rx?StU<!h8m4U0g#&%=h9Ry%cIKO2up)J+GJ&=blFBQ{)QG{Bs#5bqlxsO+XybXKEn`@a00op&ag;2oZ+e|TJBLuc^N@INlltnK3uPRZtD*A!S!FSd%A4h!`U&zC(bnqQc5bX&Pj<)`g5d&@WIrY
#7<>@$uPjpAQ4+i=5U12JOCd-^|y=20R~??oGDW*u>?HrN1kH{i*fAZh~P+(*AVCyDT*?=0Ca>!#^xm<)zerQH~rhr()bHQE&HY{32KlqocfJ#kpkrZ8m$-M&8H>^2Azhuwi?6wFhCkBO11D>Cq1SZ+yW~Vb=j8G
Qf;p^K2c*tFx9wnI?3SU2z^C&FpXZ=i5zLwYK<rkcAShdXC)t))70{`^ctAJh$>+>Ra&_0Tk!qc4~`!`czow$u>LRpgEV<lNVq1Kj5xXfSGjguhyXEVQ7`?TT>6-|LD07gnIA}x|5+~Ik+pXkJ&8O2v|qCI(ii_l
F8%DM3q(jPAmicU&wocQe$Ez29lY`Xk!ug++Q^mWZIB`!$tyuboJw3orys*0hl`V5`%iN1WWlH>OjzyU-^tY{(jtX^uXp}!zb2=fKK;c%$hGG(WU%v5Z~I5NbcR?Xyrg#UFZyhSHd|l(zrE9;cKVCI?{5h0tzZ1t
ep{@!{S2L3)@kv0iN)1_Y*!(r)^Ys&fA7;U_G$Rpzv;b!iJ;E^Z}-I;>*D?VxB66%ZK{9%r+o^?K81hRM?AI>|NQU!wcKan&-;53S)|wgufFW1E&G4$x5YkLf7Ne`?Y6(^)G;ln;o#z5_xnP-?{E8koR)g^FW0on
m=|9B>6*42WG#;5_xl3itk7#e?F+?-Dt#KF^o|@2k@-eKu^#jKzaR%!SczqzWxM*ja`i1a5<rQfGU?SX{%5)RwlwS1C{XYHlYZ6W%&7Nbv;A-}abaD%`g5$}kEO*CZ)<({;(wE??~5$%Xi;nT{*he$sP;?<q+Z1$
U6UE4*w^m`0q@CG+-qCUzCh2e%ZSOJ`@MhDuL_q%&$y%h54n0I=M<06(C)?lxgnzp8)N&eK9j=nTF<`t!#)aOrG0FF*54LpBmRSaZ(QH|v;QVnugao_jY<32KlICP;gvpq{s(<>VC-pkt~&<VN7wyl|5IOKXuj>%
KkBQ7O;&fszwXO}IOaA9f6}L%ytH2ZZ+&VQr(Li9_kK06uYU0xy<cTE3BS|3P}b!1#c%d|VRdX*|82iF&f5LmMr6{aYyJJ=-}QULjCg;q-7AaR$?1#VUX#Bla>~QM`297N%KQ4*{(WCGXu_SI{_noR);BVf<LI+H
kC2li{kn2z&m7^c;mTex`@tLp6OQEX@ygY`BXjiF$kNKrzjABO+?ES>j?9BS^Kj4X9A)#~k-3`9-p$(|-?{f-W%lcb$L64aIt=Eh{&Biv!ruOY$@TA@!EA4tt!?nzE4TI!r13-Z0KXsN$D^G?^E8-e!JG#3JeZx+
{ewfhW!?$qy{FGk-+cG|59LA_%+;sQq}300_RQYn!R+sBn*;fGDEI7)$s8Sj{_xS$XJ=#DHsj%u3EAXrGs&l6&ursGTRSqsa^>cpT)VY%Xni)f_Ydq~J|4^+o6X%|?%}&n2Xi04Kdb$J`s}&9eL0v1`p`rDwZc7*
(D37Ip5TwCJBLTx<{5vUK9_F>^PGR|NE3U5c>_1Ui2<3nWJpKmogMRDeaXq$&fb`cxoXY({O*I(-NUeLKI9+Qw#**JdAM!%G0rEaXK3bdOoKT%f8nq-`Q(i^-+KF<cYpB1_pbiv$M1je;YYG6M`bWaPk66rqh{Qd
DGg7b$$aPgkDu(CB5#{;aX8(<tF767`fN|=>B>#Hc<a9O;<=l)%x(E_-J3hOuz%pZT)Mk6Y@2&>*C*0mHuvSzXVT{B+0GG0cFe1v^XG%!&cps`CHFr<$M%A>^H?rBZ%*1+WCnLe8&Z}|Kao41@{9XIdU*b9Fwf3k
IBm4~M5u!83Y9!Rf7hA(9?TAB<oX!WWZu|2G;j82rT2S>V@zc-Z=LS!?pf!BnBU$%5R!OD8$15|!Nb)f+`7v<x6SSj$l*OK%;P85u21HwE)JT1f8ELltut@PGU+OP@X>WyqZ>XJ^Wpl&k9MWKV6I7D<%6gxX74^%
UB<O5{gy}YVsoAE-IpoV7I(GDYkNmGq72~RMPD4Ur)Sr$-;kz{?w{;l+mklkWNx6(X1ss8vv<R98&{_VbnMX?P)OV|;q=f%`Fj@^vPt*#JCo5a=bqgw_jz?{%?+|JyVsnTeY(w?Y|6tTT)8!v+b7%R&S37|efmtO
;4|x|ZS!C-4+pclZypIX*vZH(PfxOWCjU;YGtcGs&aO9a+HLdpws{BB^zOF#!F}_?`{q4suI`#2-8VnJZ?1v9_V#?<GW*#aWOHcEk#M;i^5A%4-0rpsb)e`~k-LSbWZ4R`w9|<h8cmw*``2zbU(D7XJo#7d;+3B{
^C+9AR%Y)RemuvI9br^g<)zN-TXSHIyn1`bY-I>hS5EJncVvG{C#>1BTXMWz+1>>P#Lb7_yAnrX<G1eIy7_pHWby_sEPj0F$(<J>nf!nMSp*4@=59S-y!FY=N5?l8d(R)<*}e!xf*93Y6C0Qz0V^B+q7ODAxuIsx
+a(+euu<VAq(+KLq_HxHCz+<ISRx5!>aZSYKeqOvkZTYav;*~DB5<0imYN|ajg6`rd-^Mb#oy2y)lU*M&yTj;k!DK<>1a{|WAB(PcXkZ(M9MuBDbVtYaU_Pnj6K;E1}2!K?X(=LO^`2(%(R<Y`blIHj!ndB)1K5s
6`F}EEg3POIiuB+L@bXHX@w&VbtAJH8IFcT)6~3VG^Eit;AwNiU>Kw4rB$Xm&_O=dEV4pRO-uQ<j6R2zg_(auC$Kf;n)hMay}H<8d9BmtXn&={aL~7Eq=|N>*+0?Cj?sb8jnqPb%X&Qv*3&DFK<&Njy|<&&D3|s|
YVf=hsqPmRsuCPr2T<k9xoM7^#OkpNbF7Rp{N#Ajs3!&k*52tyP9m*FBmz>qUaTKu%^%0bhA@FFw5bM2(cz>mau*2wA^T(9jDCzYQo1#BkMriF9oU!I_oNXznA*%>Pwb*K0mMxL$mlSFtLum+QXfcx23K|3O*2xM
ND9n{oJb1OniM9EK(}|@X?0=p#=<mGi04Qlcc=wsEqR?9osap{OfZk|;?%FrZ!K1%EisF>fg?nCTs4(%^MQt3kP$hA$;LDwCy!>x^|ZNJJ}4<KdWIO`jWF(alBw}50fy{qBy}BFz?PSdjOkn8KM2a5m<+Q-*pPJ@
d3CwH5%DS|V0@vW3QU(bT-KymDaU5pKn8?q$e1fphc!{VtanD?XG}x`N&{_Qj9Zk?#BFFRy?&g=TzdVm$9zxSca9Mz+PP`{o>F&Xg3*h=+`2{m7V&VjUDvocCfeI@8Oi(0Nj_a9c|J2IPEX=Y7m3p=Y6yrEu^^6Y
c>EfBqvyt3B(>BeK00<cx4l*V|H9qs#+UFrS2IgHyNmr?igRw~p|8t?<K30nZRDz3(#4`itsnpxo>9ig$ZAY$l3I*vzb!D|N>|_sfUBR8!0v0#^h+02MhR1S`9=%zsLKy8UWl~BF<#H|NULt7pKCeRU=+HY<&@=Q
PNdx)3<T>l4DSf=8a15~p+@wkhYIsxgNBM>ez_0arp#gIGKUqmw&pBrc_FLFF{!OIw7>|;3#m&SsVBdWIA!6`8`bai)z1og@Ft=Wtki$k(7Gb6=8SPBc3e^_?UR4$DQla|FjWGv^K&A+?3~a@paOX%6Llyvn<4Tu
Y<ghdW6KsqLI7i4LiZAGQcBRUz@E;IqaIEhs|*+~vyC&YuW|!SRZf|DZaJvRDywVf!ucr<FFlU+Tp8=R66fd2dI06To0GC_ja?sm8aaeRUquXG4?oIOR)YYP&(g8$H0GTF^BN5Btfe~l7I+xUTHwM{M8_}2P`bvv
b9DqkFda0WGEz#_qglb^!cx;1LeD9;dJ2y`;-|7y7!RjM4WhQjb|mGoosWsJ7(z0<f2^ZPvA!39V3Eql*wf3c#}e~3aPoj4OYB=e;;^;0&L&&Se%%_6;o2JW!4XA{@OPmN<hSDl91(*txizN*p+xK&k1M6-o>Js$
5$`+Svexv*cUn_T0sr;Tn%?@Q)|%da{aVvIuSaWo_t#Hr`oXuLHU03*w5Hu(gx2)lx282+{Tf=+kA6W~(~n=X*7W|bu-5d!uYlI{;Xenh>7##^TGO@fw5Bi9n)bel)^z=sNo(5w##+<CFIa0j{KaTZN3T_Dy73yd
rtw$!XtS;F6cBvhIrumexDex00lcS5(rK133F5+>xSq|5Cc!ur5He~WChk~HYw0+t91=7>p9wn=?K5ixe90m2FN`>uGO?9jSv1`cZ52B59Czz6*cvg9V15k-X2Kq0@(c5jg+GU$(W=Xxd}G(ICc0}15OTQiuGA7?
!c4KvbHx^NYrc%#*0H<GG&DVryIAk58pufaS^RnEoIN!3X`8Et8z_v}u49ZdB^d{6Y6q+45~_+jM^N4*#Ik1Cp-m!T1e6d!B9&eHR23T1N&N_BHE5i3%w%2U;7~s8h|vPw&sP?iOHY+0E!wZWSPdX|VsZ%U0<^?W
Vj|!uQzqkwkk|SmK@5;NA=}e+5?oaj5oV{=t>`fL5MQ!|XET@jkj5s`Q}KNXyU{`U$~rhGe|}I-L0_1+ir&*gQ1fj4A}E46(^%uC=9t>h!izU&V7g0LL`TfEJa$>^^6_e-*yS86&&MyEyW(HZPJ1BJWwPsB)9u?y
U)r+;DqAJn^ApGPEj2{t7j4~0SnDPdB70G{?!^4R2{y87ih5NEx@bZwp>mm*$^#dDWqyh#*r$qP8x>tyM7!mv87fW@NnA}>B7VYhR3v($2QuTfXr_+?;I4(q0<Te6J0L2I>*a8&P;O9dR&WH>>!vj~Br%2;?XN%_
>H?Dr_G|cxle59jG)>wO+kd5Dx`bY22&&VZteF|aYu=7#;9cZLsctID0ArZbWd2f`tdpQLi4;!Yg#w{l2~uT+RHY5%Z$f8RLxye_Kd$%mR{OrFV3wJWPwA&-R5Rm}QkJl~3M3KF>poq`#ep1oBBy0}fw|1(E~19H
?%5<`KB(K^68jzVUI0-U0m2|u2Rr7VP$V^Nkz3TBH)BL*7AOx=p_1*Dv^L7PDuF^^@BoYD_FBk$N<}czyv1+x4a{)()=c5Yei~@)YQ`5}`qx4Up5_;3Q~VkjiIE>SX#ovN|1!{~5->}~cb%fD6lX1O<d@X0e609f
z6~i{7*gmORMnl%TF%SsG)5l}+<7k}p+9~7ugrYsY~&;jU?0DD<o~5wabIjc<z@kL&`Za|+@IHGl01gVE4?CNGS%o;Qq=?G*3|6l8`C?s>HXt>e#W(9;)_8{d?hkqCfRouxffgHSWcn5^0fY^uWiLUmSF;Fmkoc}
`#NX(yI&f^-*E|F#{K^Gm#4G9X7(Fd!Ry54q7`gf9)6kU823Es!s1v%>9E6#BCRq})&q@_S`g}WvBm*#-@N9{Cgja}{-;GPP@4wDLx6-uoWlieP|VDHP1eHWY1FlOG3)%t*JVvSW*xhi5c1_m>|cDV!Yb0*OFu+?
KWx1`6?9TA`Kl$k{%RhVcwhN?gZ}$po{fr182)Pw;=lgt3Oa<w9qNXuZUx^rt?GI>3Q{j-$du|=a>S#0&&zoN6S7~eP1sZ>3RuJs1nQ1L?|5>H)Kxh(W-+__pPRr&^)tV8;{Q$Ge<J}c;UdR5r6)+%69gc=QT+}8
_8?S5<Aq<5eWpbRECobhXy6#0=!g{!N@0h1G))67U#yxyzdaNxnCqs?gXNf$|Lb4^D2^t8mn_*IH^C23CEVb1#dAY(g{$D=v=fVx-iR`v_BfyRQD>d_tuLd8iS%H<Tt7Z*C<(7mDGm9{M2$cFPW5=X>QREK9xs{0
zk6-sT9wu|-sLyM_P>8^@A3qRe$j#b=ijafXxH{iV)W~jB3?|#NhFWgYitTL1J~v6{Ex3;%q*Y=!CK{Ojj0HiiwmsvfEd0|E@#;UDtXPb@bd1_^`xe3*G$)c^A!zl{?$g_09IbJNpbwTBI@6MwP7-3{Oi5pFWUi}
J@LH1;YqkYz!la{3+s56G9)*Z#^rE}6|jnR85gNyr$(GxZXkLj0n-5z<ydu>o)?YLKo`3@?g`{a$ZIXDfI^O0u`J<!Bk&zTuRJR~(q)O@3%b(ctiD=!4RXX;gV=eECS0qyyTlzwRS_8Rrxj)i1;2f@3pipL*_9(O
73>5+@(BdX0+5_SyAElU;H!7^wxa?eCOT<lN?ATYy5a+--m1s|aAVFM!6rSi!)ya+R@5-!2mPw5z-lpev$M_hbM!b=iTToR8%okIi5{G)1?S~MvFE;(T~OuI-}-e?DgNkJR?z<9x4&b?uag;HKyqbq4m+2X*A;^l
mXWx>=@pIaL`{rg*0j~8E6}T=xaQjOOC5{n+yy~9g&2g(jnR427+qdqj0P&NR?Dqbv)0CF0K&U!jCL1{(WGcr`>Dogz=Gn?$(zRLsGycIjISkz5GEC&7L?X5F>Cp?Ah==H%5Bx4cPKYfvyxMu(9KGfy{==Vj;R=0
zwU_ku7i;dGg?uBd`2uvPJn+scQ~VtlIMk~8|`2B;T$!ip&rga)+~B1Tyi)o+-M`~uXoU$N5)hbK+8QIE8?Pp01ETM7%McULI9%H8!BlkFj@rw95MC|*Z3#>Vt=@z|HWDzb6i9JSw{fP3bdxce?+NneW|d2=wENH
f&PtvwrAYf4D(Ol>$E{d{M#5@#rwmx(5_XqKTELOI=F`QHxeGSVkZ7ppRCxQ{lnhr^|e3i?^s{^gMMG?6Rik;gzfZ-$63++CLr$SFbDTTYpx?gRv165(b(tZU-vm3+nhGEKHz4yVKl5hf*ZDL|Gi%;eYn5ThdcFQ
{7zrqsW0zu_WSzK8baU5;nw?pw~;|=WYEC*M$TTn?f2SkvETOlYid~!?cetqwVfs_{2uA0UfcxVd$?_$Z<`Oc&C#~mettw4zU9gDy(4oKKMBKkciSw7Epsw#n|HR&Rr$ClABU4Yvn~I&c8Sh+bIaV_H4k^q$*y@S
jqVO+XUn{^Yd+XDd%I>|-XNET=etK{`{};fy17Hty_<a3Qm&lb+%Zpg&2#y+qaBcod-B)*t~tWp<;qRDa#yZ=HkgOFTmC)U-8O(plW*RUKi?b72Y5vO9mqF_^2XCcv;FLVIC0Mo26OBAk-07ZK0bYZcx3MJ=V!Mo
qLx`cJ1`G;?V&uk;-^P)_fx>Q?F{C$-}xM$9^>ORb0!@?+i%F7Z_2;7_}shv`CfnGs<iz+uYDkGf5=ZC$=&;dIY8To{m!FV+c#tgH=jN`+u1+3v5+xro4Y4_TV^SvJHdyiTjtr8dA?=Nw#|+#5UyR7FZb|af6E+f
nWHUpLss|Z+0G5K1-v?-?KK#$<b)uee17Y}lg~d^9@wC~uJ?;CLh^E>P~hGtcNYED#Rrcb+`n`CWU=$)<dX-F9xwjICnqNlA7A<Y_wRjr^2w81+rn(WfA7JAd&@g_AAElD`1}3M|MCL<7i$|^6fF>ma)I(RTE#+6
?zGgO4X_>+T_`ptg7w!T;)s9NBG(MC*Lv-&u|U*%Vtb=>3Tlz9tCCrbt<9)mR?EfkNwN`b5C_<TFA{;h*cwU<L~FIV+C}Ke5U5q5VD_v#ZxtMtc<_|ME%5p$!j)@^h8^l>)<WYAHI0CRt9sn0Ug#I?H$*dM5yU#O
CMEqvjztseC<;fx3LmU2#3|x1v}{MAYS!ZK_z`FB#3`NHl<Kn-kOys23uoh1OpUFjfT@N=t)Zp1qC5>Lvw|b5DpjMf8x^9TRoqqz^-l<YEg)kDt?Uv9O{rjA6hym^D1x9>)lnpAR`e_`_*4yHSVXNZ;44P??N+tV
7M4S|PHUdQ+ro~w3d_Eg4=RJx;x?{#h~VX_pP-Uvtf?s|rRJQjd(d?cn#S3RmgZGeC*<-{-{v*<OEn)=9#{wtav4gFt&3uhi#qcxprpm99CZiRNmxJfGSF6CS?M964-?&3nk?%QW1+#PvHGNqsLs74{CeMRg|)L;
$*k51K^pXY!=-O~!zFAuRP4frbDW-k>J4|N)mMxtv!Jsaru7~R@&u~y(JYeH|EdKGfSjv^3?RhQ7lKR_ue8n*tqj_yLMoE5Nc>Rdv5UABl-EH69hv@Nxg$c>{Ewt1%o?eTgOb4|qym`UMk*-zat2Rj5fTMM9rDI>
HahM_Mk>lVqW77DBpPk5!R~ik?eht0t!HH`he?|BVXNg?MG#t!tr{DQz`C<sts14Z*aGXM6xMnKFB@p;nphmLT8x9O24h%Esu4myCAB`H8dLpPs|@E_xanTwm^QHb$+%F<9+CRB{v7<)T4<5!7(THI0ycbIRFwQ7
<7D1R!siI`jVn*hh~;wWO^0C+4l)*`K|McJ@NKi3u<#K}EwC63R=AK6`$iKa!M3x=kHL0RD-+DBK<b$5b!R3X0x0C81wi?r8`VsiS4`}4v@OU>QCLAVXXX1$7O~nk%IvtZW`Qi*+gPB(PAvE%x1ERzE2#9qZ&Brn
PiUnD>hn|$E$V(&ygoM;J-Ehr+3AtJR$pV4&(Nu|^i7_%u%Sf=0{%nB-6H4qe2G0<N~=*O7W-vF2`>&)TVbu7=0PNmiCsg^4FQlfmr=+8)*B&eHEFh&Xc})>Ff5g=!`#Mta<#^@%s5KNO_gamp04OmZUu)~>5E}=
s6{u`sx>V0)nNuN>jenE_M%!1zs+6{hj7vrOEmIgH_ny~SU^iTW+L<E<Y%q0n-EA49V+kElO#=x5*q>`YucfeCNwl^XmEobt_Kv>VaY0bxkgQtLCM~_^*4xxEX;LcDZPF;>(ypjM9&e+MPlRgxj$ba-BFwdmE_jX
hYeyYBsLZ|L2)D&L1$H|VXEapycU6CA=_H?8p*gk5XkvMBi4)0m-X{;{=9|7aR~-x8+f7v^u<@5wfM?g?6OgRg)Np;u4=tT1~MyuHi$-6ZjPZJt&ubCCarN!@nBZGm}zs?t;JVmW0pnCwMzTI2L^q(RvmZqV=}x{
qVlt2G6x>!6U9Bs2)bp~vTCfAb0{0y^RglRB$HM)imfJ*iYS2zgT9H$uI2PPTgBv7Yv<ui-q)4Y{U;(xr{pkG1HubstFNU7Tqfwv)c_Uv7cpHb@P}_#;GgCK|Ef)tXsf7>10I>yr|zV3?7YgGWoq1o;gv6uW2YC0
u`EJSHuOda8#!?ARF}_Jltt}DS+tW`m4xG_BwW6lB-}wQgUnR&Gm^sHnx<^qW=}O4oivkLaZy&Z4lE(Ao+Y8{Rt5^D>X3W6#9pe&R*wg3ht&jG);trDQ43w7!m<cq9e#2`Kpk}Mk<{uIT5gt=GgFOzvSdZ{t3jed
%|7B)RE~f(4(h6jH2s4YO{}y_w@xeT3hOmv^`N!Fa5q(z&1vAImabKZI!9lGgI6I$mbRoEj*v|Ve2Fy@vkGdK1DiB@lNHNIF5q(+Vp2l+i~=|)x1xa=Wu0V7QH&(B(wyqu1=S7LMM@F;Rg0~%2k@k3R!(ED)pZ1a
6lH!#&n;?AOBX~t%vyh1w1`yI7U^c`kd_JMOJ$DfxC>3-j--ERv>qA(SWTeC0o8B=CQj!P9u>IsxKWqNQ&>|EI0V=en4^~TENrJ%X@o?wWEsn(gcoWh!z$NTm#^qC>MGXqdrv4(3K>%cqqWwf93+o04=2ysegnF}
nYoNKFomk|!qX2OqH&4r8$Lqk!;U&!;dbNJjCursIq*M4eaO9y5>+xsX>rU|V#(Fepf=q||1=eY0rK4#Y8~;69pp4GIorB3wMaS;Jwk)p^l%J2R0R*DcEGY|iE`0Rh|v=D8u|kS2KbH{orRs|mt<F7FU33)7vSuh
N=Mk7AcR>C4PXFSr902iM_-VItHsDtMBV}J3>7N`4Fy(-9Po?R<VTJTR+Gzyn*s<2X1ztIB$S{+c&q>|E4qnrD&-|T%5ig2;CZfd$hY7?C|XG#jwr1lTk09E3#jGB2Q_SXje%Z{HPT_C@Z&pTCuLQf6SxD#QuWC7
6U%Oo%ZZVNya76J&1zpV=^Hg!b<6<lbO?fSQNO5RHQDQ5^yH&5*HTy(UNh2Jm|2~E;^8qxR`})ny~j&MEY#Kk*XcYuilE9d(z(fs-YmpNxu4EGo_y+oPilwa*%CCu%+iB~eU#OUD@0;}{8^=ltePZX3&532t;#ql
&_W?bO6C!+OcG_!(K-Tv<kpmyxoz<(TnkHDp`cjl(c`SG-Aif91cjRTkFl#Nkumv+<$QYq?HVm#Q36wKgw?8JgYt9%^>g8v<uDvw%^|C8xfugTVlotJO?oI(o>RGn#v7-q6FsY}WX~bzdNvgnFJEPv74`6<CmK(w
V$ABNtlz{JK(*jom)Z@l)zNu~GS&x%SXjLs;tr763o8Y@@?aVaoFJJ8tG0}~Zx#%}@dR0nWRBpTyodKM^kFq#uuVn<FGBNXzr`8LdIsBqGmis>$RJyKTE~Oo;|lRH3x2n9NlPR{bjCchtbHU7fg*Bv(jCMH+ym+u
GfO|$QpsqK&==lnnexoJ0vb*&GfeD_AvXjdtBc9S;sFfA%}LeCw<#5}PBHD9HIo4cjD7~0!t$p38V8Im8nQ{XX{f(#ncYCBMm*QBMjax(McmZbF;W$)4b~}Ya=MlGEA}JrsGs@zYEpZbi~`d>0amMNiadcZPQOrT
2irR`zJ*adS^$<r$-Su|<E0kohIa3rZrDncz)upQOx;=&K$Hx8u~zGzLXN3K8OSmwwc!Dn2x<X@BGnu~K%`JeLM%iId@!6w6{5td{6c#ZtlbKt<8WdJnC%(2gzs7TeW4FhU=b#tt2G-o3xvck2&~4y1YzP!5p=R*
qm4Y>2Ks!JTgMve@B_}OXvaAy-;MFY+Mq<X!cMGB1oL}wxYav^D>c~D2@Zy7Zps+fri@+Ep28^i1G(Z1v#{+VP)0+v0vul}n*3?Px92rr3k~=ZyJD=qF+AfdG|Z@QSd?VEV*y=_u5xN+)SBj_=AER5o$9>9SZWL)
r-tEg6H+WiP?ev0-a`?!a`?-J3XGE<nc{0H2;pa+fUDdZf%6`w3VAx8d|N6e5zwPteG1U2-pguvJA*dk{v*#r5J<8NK%ED|wG=IRMM}g^<;0{&31?I>sD|A9m;^x$BLi?s&T^R=*^_x4oE&|PbG2Y`_?2gPtZgk7
Rrme2Z4+Z===e!2D-TY+NSt`bQz0<+4N3(NT?X)J2Fmgy8KWQc9&%h!c68OiVFzuKSXOJ6AIb9Ln&tDO4V~qm9Sdg)ex*inPm7=OjZhCWnx0@CtcRH%>WIOTPs%s=Jy^_wPl4zcY>JT`&}k+xXev5Xc@V<|6}oWy
yBS8S8sjs-s%UYCjadZh#*sJnWpWT<$Ib&L@PM*l)Djg#0xT&^mQ|vr86#<66HgbW6BBR-YkE=kC@S=;KFUGMm$Jl_SUzlv>o5>sMN&tcx?kuzZV;AQ_eG*wYMODPa0Dh%U~2Hpu1weg-f8<;eNW&1ibG_|a1_DD
(g9(e%VY%EY0#kTAo)lwPx>kXt(Fp}E(gsQ%A}huanO_~I=WUB&kOf>+Hw$K4(;FCa)GtGv*S_W=!IqQL{n7*j-W~cS;fy%D~u=V^2%Bpw5xNG`#aU^)&CNxIN)4{_9>dCV<=HrlobnzMy9@dxUz^vM%OR#-3U~L
o^zMb)kn}jTugKb1BiN1TNQkvT6r34XRU_j(xSCebKBHy)&a=EBNH>F7m>wyMZnjy+$wl<^-|Ie9XW{(A$SpLGecH~XvrrKCJA$>Q<Et}xjm2XL<b?z)R?jg5sZ2vE;yX-iLta<bKj~FCsyl^N0e^0r^c>}$v{bx
3G)#fVypwIw*|_ZF!h}JiQz_FYx$h(8Q8c!&w&OS>pYGitQ^fzusPD+pkBE+KRsD0IM8+FSesW)QrD^v%dEF0#R09}z6jCk{Hg3`?b-%$hDjzVS7^9e3}J0lh}9&TDEX%bGfTzA;#;^llX`@B>`oe{PPKEY={2ex
;{*&-gPHY7#1xkpMLqy_54HzAxZ%l0d(G3t$CE0gJPbqP$p}xg{Nkl#=dVH`*iah6tV$7-Tf$OgZkS+G)7Qb0;4Uh32+0ek#iWNg?j{F=*GM+0g}SKEQKt<JTGoX`SpQ-biN3D3e3~>=UTrC`1|V)IY4{MYO<2LH
p~||N@(@TtB8p6U-Un8drz#Hr06qHD7N+Wj_Dkh4yvu5-h_Pu)qNz?RS`ZdUAe8eTJ2Da1(-Gay6CYJkOF<Ux-0*sCP}J6Yi1g?OeVAdpgSI(1Wgyc_RX&~@ya)b%s~RO@v$<liSuUMMAVkufd`ANTeHSp!B$m(M
J*-ZykFpv39|$8@cvI*&wI1|prx|!Xmn7G0RGC4H$yWT@CM-JgSP&}uq7E~Smk%|B2B9no{%3lfwPpal0%_)50pK93eNPSe6n&(19JXMDm8Zsr3XO@#r$}HTYT;3|8UzYdd4$WbLQF<j$Zim&QyoWYSmfnN&re6m
x~0<xCY4~h;NlNu%~|Oglhv81Bc&E!?;H$!7~!bQmYTFz&-2RFtRbjxw%HUY1xTZ*8v83iB;q?bNKBaLQC3Sj$R74Iz$Eqa@uXmaPih&%HILUiHDp_Ak30*4#zy2CwZP!>YIU|34nz9<<dK4q)>2IkK@Y=1f1VbP
396>(VF-(U(bL^B3?^wzH~{cv!7*bil`|O4P-@&(s87401qeE7J5w{&7jzmhG3afdeByG}6a@#3!<GrQOe~{=qNCd!zJZ{2J==o+yN-wnT}Pl02l7~%zbX@1)(WJRr<P-&oM)<g!`4u%!kjsx=0)`o73Q5-#G(|K
)W`0!P%00spfRp+#0IsXF&rvZG7sv`Vp7CL^pWE2WrlU+x_(X_MIzwQYY^!I4J(3pM&wq&1}~q$-dqhSqvV0z#B6dU{~D>J(pgbY+XV8D%-onX$tPAD1{oR5f<a@SIEyWr!a48}9C#C*D`+L56&0a1xJtRGhww%F
4<l)W&MGV9N9<Kv6@0F|xmv%h9_CYxl4HDCjT3ZLr?_NDo;nL4Tezc{YB<uZRg|N+QS**u@6zwk;e-=fQrjStp=P$hqGp)XeVQJJp!%RPrL<9fP|8)1K{lbA6D4F8kpN>(*jngU^KE%06t9HBYDs~vCC#*&5y}KQ
acerEB#0gku0e9cDcLes+=wtjuSs51vhYDgk*t|t%0nm3TEP-G9M!`82BB_36w#zdohS{FhY@Uda%{Iliay)!g2kbhG%9Uc=$b<-V}ePnmZm@p%S5|YfWHf|6J(7r639oMXFRrCsYjk-q}o-J4>5-bvVh5nvYvw%
Ux^~)|KI>J2~338ERTg=z(`;6kZL>^gzTg)TYSvb_=X#()bc5+R5o-)#8%up%>Tqq?C5e|i;5aLMh_)@fcTGTWE#i<BQtQf7@ep|n`(HbZ;*#XW~NSsc}a`hvWB?tlE|_+UEt@z?oVqmrUuT@j_$Yt0V`X@7=EM^
0NAd~g5{Q^#m2AWF&L)-9_*Q@SzXJvLI;mE*H7cx7!ZifMSp1xyR_UjAa}KB>W;(gEi|7`otvS#fhM~281bbR5bDDStZHEhn!?Xr#}f=pkg6it;sSdP7G9_8LEp0q5(v!kZc&<V3H{JeIY+}NeA7|W2kDgXtDwO3
2(oFObXBj>O0#(5d|dFqhFwgbI5lXsQ&CvWb`4%!P}phYrY8(^&?5xV27G5wQe;dYW7)GFme9HI9RvQDm<T?=&RWt4>IeiSn@JCwP;JC^rKis#G=$^~8BVn;f&k(ut1i|Kk?bfVMg|+h_!3*lfo*;ikkCYK46B0%
uxK7ts<G7-N_(oJ4#N~2M4gI+FDEnWA++awjk^h(qM@~n^5CMv`a#-oy2<Er2aKJ}Sq%b3hOhAWLZ1rh0v;7cTjy$<nwsGvXjra>*a(OAHLOO1cp;-#Kc`!%tOvK8*O~*2L21TXPiSyOgbA6l4482Yj9GP>aGEqb
f-DQR<*){M2Etwm8)274vtJdidx;_*xY%Qg;EB<TkZ@?wXDzc1>+IO3r*b&bhT06}nbJ(G;&d4*p5FyqFHCY4%A{=$R2<8x!zzCly+4oMr<-hmn~W;2FEj^ex;g_4m~`qwy(XuM8bB0Y_}49d9a@}ym6<q(VK;o^
koTYc^cCWR8yNDhSYRgM?PCua`D$dQu*AQtL1o7p`?onJO^S9e8Pk9GE)eY(9*Bme!qJ)Q?%r6eN`OumD{L&*Kfb1L9q>u(&av6cXoatz8k_y&#%5vpQon9dd5*FeBIBk(!&(_Oy8%u@&%+E9!V;%|g<c|KVpM2^
Ek4xfo-pUsZkloGNKWlEOif)SR3eL7)~Q`AX`ibx890aMtlGamR=siFuoef5PZ<+IFb?WXR(qdRBhg48YAHo|5n{-|fLFdDgA}GVFo3XGMAAx8PpY4hKx^M+mVV_#x8pRaKLi@1Rp%#AZ{Sd=3Wj3G{hCP<*-?_{
!*=Uo6Q&S3Wv@YQAlTbi&MR_dNK+$C={IV@;xmYoWoP84*Dv7}>M(0xJ#i_}e3!9f3dCKjJSxk9tlm#e86wz}`~((@ntc^{CHLK0Q-%<+1I{UnmWb-I(Wt_?v_|u#jq(hy=rFa>R=bG69N&fSedX}IV?^P|j24DY
EJYeY)LN||Oi*FkWTtve+6`LI<#&G_g8q()h?rh=?0@p@1_~Z)UA#*=6|__Fl1>pV=C#EsF{7GMQ0#<uu}U^CnHfUS{F4T6WTLIo+k9!S>(m8)k6uIB166(ffRCU5`F9Z?{}d4)D(_9NxOoYJ^tGczST8AsS0S(l
l=S+72#yoL2;-M`Vq@ThD*C301vm<$5?-vK5+NbghMxIjoUHEh#Dgz>=UZl)ajMlsC+(Zt>{|m@LKN<cLwgA?J8Ckr3QY(*2H|4CP&yIhJL&~UoON!0@2j;;l>t_8?vB(^>{6AbSkqBusiNslww#lta9ab#gMv<2
Pb|+Wy>hGWWvyO>6NDixYoxDFUGnc>f;0so=|?FD5@aarcn#Y5As&a8eANnaGIG!o6V8?Doeyf!_B;k^%sAtcRd!e0L`Ys_&J4wZh>o<$R_T_yEj<)bEh<6r7)PBHtG;t2_h@nm?kD1zMqM+x+jcxdj4lU;yE7iN
rhLmh%3J~+bW#AqQmf%GXfic74+NE=sBxrDa^cby%Mx`kwDin4`?5yWB~Q-iUeIU*QbZ(=1Gt`&GR+@~!>MKoHIY;l(^8cKA{%BofR@Bzq}QDB`Bq(TEQeb0+xdT~<_kMFUzAPrMYmd9FkfK3QHwUMkP3*BzBF~=
kVBbW8e}?RBJ`EiKnp^jrKT)!z6SU`TsQ|>P-m$s3k4c)!$9b;idlF{tCo&3)d5B>8WM>9sK0Fk&3Cn|Q6`ckQV)n02|8?QGp!a8P?D@m>WMvS>5OJLFj6EVY+FIWH|V-hZ<d|IFmOcNv79uS*(D<bJG3LFe5{Bc
6<0)yeptdL!<|1ch=tgv&_PykNFh>@mOIwx$P4ves&|ngOslB@lvXT7n1AWqqw#=BR0YnoV;iicqMioU3kda-8gN)!xzv<7f=-sG6v|?dQ2jxn_4L4To7Cb`x$XK}SE*HjDI-rMGTM+j_n*N*qGT?Ex!3lUxVEnZ
_3pT|sx`Zn_k_7kC(dj-%v2AR^=P33(UT)VNMX?cPi=NjOGHtX%cjP9V5}jH)4)Lfg{AR~%38tt5*J#^-L>TvikLK#I(06QDriUJ5>w?8)K_!&Fwf|Jll6GAo(qj$&U$*I;bo1Y&&n<V;Z9LO1v8CYqA;RM2;r<O
A+Qu);G?0P6ChxoBdqG&&k-9d8*nyWU<2)#BSUx*8$c9*;tpt!H`stBmw~?QxWjU12Mn#-U<ZK_W>yWAh@AnftgmpwVUg+vL0pd>LVnE+YR&VNnt%$T4G<WBQ?ax_560!F1xa0zOv7=CjMVr+Ug#mn&gVueY67bX
t-{89?5tp-Wmp86#tE!40Jq5r9ErLbA*r<2AitpXcVlA(43I-q&9q>IP-6t#^lp<8<jx4xLh5U7wpAXMP_BIJ>B&ss=Eg_j0`)Y8*lm2B)$9%->^x{I{4qC$v~jd&1?yxD+K=TL0wvs-0gT$}xZVLs22B)-rilut
Kl|yTFeOJXp-|`pSu03a2uW_`4NpXqLW^>*%zZ0D_=IneJ1gks-}Y+`VKQT@X!pF`r!BJXoA%o`z*E*-(>Hr)PGc)crtNvq@7OAQ>3xhs8CxB!WgCYGY^{zJuUU*&XMv@s9xa%}3m4DW>Mm(#pp;hlRTvs>%bWdd
bU=OmT;9ytuGph+CO-xa(Rx~0rsZrw5x&Eb{(Zle;OiM%84!IjG-$o{SACg62R;4kehtojz4n*Ae;Fp{u@x!M{uP|LV}tS6*@7irul=;os$8q>Df};#CIFm|b6j6%6>W8zWB4L=9PgRo^}3kn4=d)b^E{98GzZ<~
MGJj-hPvwl>*ka=huCF@gqAiicKIT?Smq$RY}565{DbwKzGD|F%&r^5y6+Wdm)F9g*g4X!a~x3CY5Uo_N7ARf0l({L^<R_<=le%}-q8DT4$A8y@0{WsmDkaY-En>ume*OmIL>i-oramG4ZvMa5&}Eth`X*<De!ZA
U8jCWSGVSGuREXGiz>t}`<WN9%prC;ou$3KLhN$lD^~CfVmFj4caF@1BXjl09NoV2U?JN3m0L&V_L2GI$Q&P;&yUQ*BlGyk?8pr_Kfbrxkz2+qSNF`(<An%gSMKbYd(y(5Ssj@ta@)SSx^MQRsoia}zhjOb?gpUo
9+~aEqb;+wEf2XXH;>G%J#%}{e6nYb_sr*e=HZ@sv~3>mnKNl)&s^OydpAE`?GTvv?#Yuglef+G{sNf5xAx8LeRF5u+}$=0_RYh6^LXE!90AYwtt0a;ka>X^ym#;MVD@j`{`k(l2P<=Q{P`m@?3t|{VhDe-Z$6Xp
?VHc{&7++|^Ym!jJUcSa<=53`*1UgYKG-oI9+|yh_8;#CbM*Atb7J4-9kcz^D(>)(d2nbR$*}kK%~NUQ*`Ya=HssUUp4oY7%^OGN%_H;HA#jP`J9#>os|V(TLvu~qJtMB}wmFoUI(hnRFh{3jGUJg6M`k)Q!~UV!
K2YRhY5ms0p}8&p?i`qV^5-W9=J>#TeqbIPn1^zCCD$J9na2m_WY0X^GtYMRw$16Tc`nnrZ+7mUJUhsPc~knaW8S;_%v`;D@_aDwADRyj%}3Iihfid9X8-O(ndgH#V>{;X=ErweZ@#+=#NTVaOvW7<FCE-B>B!_@
igZ(E<5@OafndqEths$^&7G$<n@_CyY<F)k$JTsq&4be&x%SYSM>3a>56#KGd2(Q$?gw*<*F9LtozLa39hnWz^L3ewH}=h&LQZeVzjyb|u5?}R)h=Dl=6(6*gCp~y{Q79$T$3r=yDQ6la%!#%;o#F#HYRNyJPw07
eEj73wb2~8XvQ76JM0~pC_||ue!M%F3D<|y15g_$3GmV7%FP3F>*?w9of~<}+<y9eM}FOTCVw9SRXUh^2j-Kf&*kE0t%vV_D5E*%wa@wUfz0rYE%UIovN|x2_HUTSPtlB(3nwxkts@-a4f9N9<1yyw-s9Th^K*Bc
9he<#%EwQ3ulXoT^oDe9PblKe(>?Q+ylYQL>}}Z;Pi3gGA>X^lDM;ojC)vFJ^b~h|AWeU$A3xF&1as}_skCJFNcGocFF!lI=J<{S(21fyAKnYe9NjQC@YG%D7>In7X57B<vMd2`&KO;kKa%__@^3mY!}A-~Z0kas
Eqx^+u-|y|ZCteG*2%N8H{N>toge)0y{kX^@dqDWH@9)+?dvzp$L!LbyC<7B+%R|B>^wL3cI4JWdC4ay&(7WT*}can*A8S3jxT)m`GqSF&b`DuywI-|Iwh3dUamv9b}*R7C+zP@{YI9C%XZB?dHTki(#E^m$on6B
_|bLQ9#8Me_@rk(rUE=~Sy#RP;Kmr!U{0mm=K01=XXl%~E>f-8IlJM4c|*4S>6x_qrmVr)!3`nlw=jb@vU$5L*W(lHe0_Eg5aqmn{P}~2t4H|m^!eH0Q84eGJOh!MA2e?I!}eiUKRjGLJ~Qvhj`KkX<Z7D=p~^8$
=11-BAGZ(hOOM!-58AB<H_V6a;zvTI>uw#y!CaHEJU=sg*JL7!xjuWT?4bkhblFF{oR!HOq9dTxBWrFPfBx{%<0q}P{UdN$V2sOq?2&Q!C`;v^K9^k+?w$(sj=XkgP0|l0KYRj`i>5r~-;+KMjQOXSQMYBb@5wl~
<iuHoD<8|rw103Yr`_qPd2h??3;l2HA1%t2yL+M;Rbcaw<QRVN<mB$BCv#Nu_w~w4Ak8fy&Go*oglDd|e)^z(7~TQ0`9(Z)o2H)}`-x~d8ppn{E$cisTbLh;7G?|;w!jk(sus_JipAtVMXiI|UlD0*jhv3cr*M!g
98)?bY^jj2iTM(uW~IoWzzI(<^j>4Up~^AtoAKcc-m37f$OVxPK^?7#@zzYFPy@@UP=*@+4cnWq9<=~fyyKK}CeoxP5oEf-CNb3ls4WO4)GRv0>}eVitR6@l&@}$gFfr*z9ICYj6;Ys&C$(5L46abo{>Idb6TvW}
UCk^%Pq5Ak4b&$htS7>K{fR)XTT9_!@vFSj!a=qgoo_Qn(z2`*F@!5puOgO>192gcl%{5i!gxQ%fmy6t##mD~KAc~_2rEQ|=Y_rLCH+Pw3DhgZO)u+vv;wdT8pep&M)qhE0iK~1r9%;?i%`V8%;2Zg5XUcUh`8Pm
i5?AFi8JFw+lIgr)>?#%oNK|QvF5HZNGo;pn^)ctaiSku6C%1x;oH~{jSdh6MMRbkDPC(LRyq*HbgBUmPU(PH+OVTy2h{L58*3aU3~h^WDNrP=lq`0XmJ^IwtjG#~j2h}SscmXF8Iid}VFPq_W5v@Z`1A`_Jl7RJ
PD3v8Dvz>TtDu%|6xBi}@(`<ACNsQL^Hm*dTDwJ22)7O_j$~LSezf@EzM*Zy`#~f`gZ}YcC8pU#Ci@Oi%bn4xZxQ3VWa1WPij|}|Q+9|g@qSVRR%tPnmKj5^1!LzaW9~(mkoH-7dygb8tBJ%$!mk!AXX){N*x(h{
UNK7&?eB`HJa)D}sXxoAH|QeQpBjyOt_E|oksZLQfnX(Z4L8{E5b@Od<cR~LmlIz`Zat}+e_W?e)C?vfe^+eQB?&+mnr0g3&KS==+DrCOP}4Y5c>5kga5||r>K+;|-$Tq#9CZ)Tcfo|C!Pk<)NfWOcnz&8G8X&8v
Jio@$7ru_0!Pj8xq^GX$6qp&QR!e8+(w;3v^KbGR&rT8aDo%=eS(AD_=pcfj6l<Alj6j1C&p}h17>tacA<T|?0^1?8QKRs(CY@|V;nlRkfjRH$<JEw<u?Ng07S|%HVFkj}(8F{7$uZM#vc`!LXQGC%4NTn26&Vmi
Wa1Nph+=2DHl&s)YOD9vVwtt1n$x^&+PxivvKR^nr^^|Q`E-eY{ee~Ib#B!RQwJoE@$yAa{G{L!uqk`sRz;wwX<!)VJh{H<>Pju^O2uh*>~txjA(CrU+$D=y#zt!JCL$BCs3XXBQiGfVKR(t8sZir9J_{nv>u3Es
-2*OvMi&-EPQIK>Cq;OVJUv{Eyi`Pgy*FJ-(nRx`P1NVJ9d}_GzWI)0NM^dQ;{Yo;l#T9Hk&o=tuKV|Z{qyZmU6(<qxXe>Sz~+1C3Q{(_hK{QFc8Q^B@nsm%#MRH2or>cnau5QheYn6Y^DD@mg>uA;<j#DF+*vet
vtfu+2wN}R)CJ^}n}D3Ybum59Y3jHL%gC2V<F7{w`%-Cq)n|o`p)SbO)iL1Gd^_scmuQ7>iji1;q1qZD!CiX6=1!V6$+&PmZy>cdXCs6+SwrBY_!)a)Y_+e>@?QKnoZGd;`UdnyU~Gd`&zG+`wH%F26%0jFW4%J{
4}hGl@@`FDrfBEuR2B76GOxnHRlgePy-kdpAd4++b~qzgm1QO4si{JxW^{Rt`^m~r)2dAe!yCy*vX<VhvEeJYehK5y(xY=LhEreX30sTs0IgdZyL;I((7<k{u_n%%5)ccfvQ{lLU%2|Gj^B-}T%=!ICN<Y`>yVo3
$C&$ZANy6xwl(MD2~S*Qs<Aq>AtE>SP!u2zu}9!hta0HT&$fPymQlB0q!gDFfu{$)wA$R{@?O=v-hiJqP?%4(B1(y4I(|jewowix6|0DkRETi1Wb7a$tyIHMN@8>$e!;=k;Itizjac3riayR*h75rYsfCkX2&J~y
av{+}q4}b~+x$bX`QG`Cr5&}FdWK*ECzpD`0d{SdP7#hqh2sKBY)GiL!d_~eLeYw{Md1nHBTuDaY1^m;G$w}g$a5_eLspb?F!h#X3K<PW;7(oxs+rc4CEB$Y4uGSNWr{i^3v;d~Vt6BEN{i8=B<dUqM-jI=*fjvY
OAVYX8Z^m;K(s+xX2xCu$wU49B0p55C??$m2r9Y81wcIEBxT#cu5CFFRay|~tS5a^;CCg;u@mK}>9Kr&Ehd~*GbMt|#Apa*4DNzF(nKp<L<}quqqHC}z~116ZH5)!l$dFSv>4w(2AJ2v_!@<m^osr)iB6bHg=Ny5
nMLeUUw@c81{&ESHZ-R}bNt_AURGqu?TD?3Ang`)LX;ZC&Bc5ynL=f2ZrG#|fXq71b8vKpunH8!eASp0Svcqy3aO9M?k>#>c9e=Z?rMyB=#_YI!Xr9Om4s#O2J`a=cCEqcxHYVff@(~P*+KjcMt35TPa%<kx1eY*
j#_sG6Xy5oJ7y$%N3^!#JmJ`eZysC&aPZ`2>>2ZO8TyDYqcFA{>!3pSH0bwQ2!@aVw!t(wl1ZayKh=<(n&ZM?)3Q(_19=+WOI4mr)o@d78@7UQX`GG%R5f^Oo6ir*)`OdAuTzVxE>ma!^&?V7Dh73_`0owT+NON2
(NGgIN^fXdHx!psSU2RS8JacN>v_VQ6iW(;LmE$|XfnP+_#|L;5>+U69>Yx88mZ`b<~q`EE92$I4(j4<g)S;g@*=tkIKmtb+bd&0Dlt)9ORX4Dle`$VOH&F`95jWCc}2{fpj8y-GLsiBkg8UXP^>-H{{Bj&8rG!x
gT_HGTL9tRSrf73Q<%X{hl;-;E1)-Et%eqd2ej(qflzqi352m%xN06Iz(lH{tcb8v_#m3GSe{XnTDtx;b&a|rUV3*y<W@|K)FZe{kKoP~CdcxKt_4kr*QJq%M5Z3c%co*0Na>KDdIABBWE47=rD-@P03Doo>$skZ
s~qTbe$#lrCTqn2WM*iX!BV^6&-bL-bl}Meaw=<jR1kSn{X4eZ!3p;jKwG{bKHR|H-px>{$LaF10v!%fNJv!h7nYECbyHN_x+c64mD-h!?dO_Z5*P*Rb3xf%B)j9*n85CAXLokS?!0b=K(6g(>~6gk@=99(*LGi@
Ya=^1j4g-QuI-aw`GBf>ogin*3s@6_973aGgC0wa;6@okSh1W+@G8qQADuu`zFLF9lwAX}wz<53QL@s?I2V<pCapWyP$OGjoVp{_93OO2q2Ayr0HC%rBx(eBmo&1vaMsXnvG2UJR(5AQuTr2$9i<~%6R;Iv+&GhA
=VqZ-$_b9v!Lc9hFQf|p6{y0lsUo}zRgi%a<9eawbSWWo&}Bg4Ok>xxQ{ih7O}Uh4RAJvFn%s#-p?xaRKvi}W%b^pg7X@OT4-FGr@hUE3@~F+rqB%uT>rsP8C;<a?ng;}hm((<NYO<PWGpT^b@Z>63k(wf@$(^I7
mKvF9uWcfytMcj^4!x<29S~c69(3xIwjxXkM$|kpJz(;HaG(}-Jvf;Mtr!lB=f+xe)V*;~@Xt`QnW)ZV>udtttp)d~CEz<&5E{F9=_V~=$B<<=HSrR~V}=fYPc;<ED6#d3fynr5J;5T)<}3A5@h~fzFAtl<sKqi$
O}m6)a?)grX<m(n;AFM>T`eIP*RXT0!m!iX%fpYR0`IC-W{)HyCo+-)6E*r|`+*=ITftjEYNe^6nY2WS>kYmpCdF?@uW5E-c1loGHBJ8EbYW#C7Q=N71GS$oVY5PEQ8e0(!b(<)#>VP83bklm;mWeXFl*3OOa@C#
28GO!?LKwb>k&FLw?@v~8%)sanj-Z^0A~59pw|3d6?>pwyAoOhDQE*xW6M#b!fV9}UP@I_)r8CX%}{StT}!XVdNr;MSceU%4B(Zc;_<P(mMZF0=Y<nntxqukW&>E)iOAUMsu0%5gb2sH2=4YIEG0M0Yt`*o|4As$
cODU0CX6LO)Of%m9l#~c708e^#T26Y2G1&)Qk<lq6T7svWCmn*CawbB5MSaBq~W$YDunPP-l*2?97&fGO&XvkCSV03igwEKq%6d{6Yts)6W}6Hq~+nEWgGYapeZV_E6YODOUr$U(}|wZg+i|@$SX57BDnyL3axj6
fETZ2Z8fc>;T4sdYGFgQA;M3L%xLEG@l(*+n|exT&D?7sGuY&6fO4Al6>DZRbX`y2U6Os34~T|cE7aLUz%ThZ7YK`MbL?knl{SqVc9^i%t(d|Lm<Pp1B-kJDoWQ!6N}>r|HNT`($)Z$Xan(z}Rtco5bF9Tt$sUF(
0RWpuPZcz8<zv!3BBnOg!-DpS!qg_GIE3;k@l(*472s*+T%nIWrS1YZ`9Lo@l8~Evp@;aUmt2tps-LS+&1NADJGGP<LY!ro%ObN9nLXU8R^j83pB}XAc2M`X1L_zp<$X9EH2gfA@=TJ_F_z6#Fz41~OcU`#D<daP
0OrxQ)J+RqOgoNRf?R%tX2V&!^**d00eMu-r~IfD^Z=01GUpO^qY}tec~NYNjYo104kft2YBFMA5J>68Q<^VFMV{((D7A9QIwFL)aTOEPX|ktmiY1eVYL-29eogm=-Al%!$Q=U_8-djXRHp6-ENc_^rt_*zcRO9|
Mx={BS9-Tj_tfykSVhov^k}*&XRg5VQdeMF)7sP!pQp{aP;nfQJTPUGx5G%QtT!eR)EFN{VDd$@YhPe$)p?V~9)-(%fiH+bOW(ljwWi*gD=;$zZDI`tFe8?t0aIeqeIf=y-ATT*om8eZZZqjCfb4-afq5-;UNh|{
ppJM!C=Cp=S=F-l3M&*fN+eZav&fV`>vXINTW(cy)Bv^8Y6~(DrdndxaXVVxAoHBjvO|uvu362r$*3qt?-$a1>2qX)@3=@6{}o(kB4)5<1eT_QPN>c`F(ExF(vhzLWW@IHJty6-7m;W{tbrJsZ#=AmwrofBj>qPO
n%Rvvfx7AU4fEiaW7)@}Mt*2n)fzRSSRq7sOBw>mPXttA>BbsRkXtZ9T31VKxx3snc~b8~Su|t-5$J`wk%ma$U$kpv^j>YLgQhi}p;2UcG0hRvHvHwOM=mv_XJXE;y-Z#c^@s}M^L)>gU*w({=o$gsIkXtxINn&j
Wu>Dp6Mk#a5`ZTn_(OrRMdMv^t++(3=R5>N>Bv`B4_3PQWP5d7Wdx2Eisf2*js9u)bULiEO|bT4<^XFU^J;u&L3@?n6;*Vqr6gi4CGE9}XJph<Y)E)x-KCD9JE6vHwW<rbSN<$b-E=Bqgw8FM3N*B=1+S6kG5E|=
CJLc@DML~eRL)syq?<K8U-PL8Ju8u>4+bcy9s-~*@S^TRT@G4+k@zEPt4X+MHR*u(0nNb1In{^--!foPe*#+>8+yqUT&DqyHOp9GmPb8$Ge#vp>Y%2)<Z)AN@7xSTHtG(}Ng<PMwRIylaqK|LlpAKPZrCZ+&KsvC
_@Z0O5EfLLVizJNd-)p(wEWL0B>8v(a4HMjDxMC@T(h2KSgOEFcpbYWW=(LlAcevx|9ZykPPR@-xNJ%YKP0TCPl?5p9Bb94=^MxT5>a^;fY+lVH3p@FDF4!io*i4*JmUH33*(%kbo#=aq7*Ut+l;w!E#_v0S*UT+
>u!(XOS^r^Mo>`X?;>`-am3Cs%8*R{l{t|D9e?vkjblQSrShVEf1v}mb>R2Ei?qBn((;%EY+PCD0Swdls4(Cf#uEYa#^4+~|31#XZ+Hd2v@uu51fom+rDH@NHovc940Vh|bp0-5<>k&#VEIL>+p}E8pbNLBTk{9E
MsfYM3UoOx6J7c*n+dm`3EO7kPhNX;j2!kt(dm3wW;}CqQCe3N$@O*l_Kz)K@xMkd{^+05=V<M#clwwC9QGS{Dv9L!ovZR&bybQi8NZxYU9v+7-1>DroG9sgkt=-pCisWf<q2c?J4ah-{7PMDESmT--$mwpTah`U
n*ug3UX-(}$|&Vh870lWZ+Jhyg6{KU1zPtn8QlvcG*wqH`U^0z&{c}3UBi3!LdM9I>rk<9g#}Kz1r}-03R|pm1{Uoqgte`Zo;3-#bbH96Y+6A_Cd`pTS+aH3%Ie6o#FYn}H`!=2HcWIQL@f=*I>E7G2-0U%Hk43K
^EAYD7h+A6YsE3yRP`XxF%Z@LYyH`=LYxyQkN!Z2)^KtOg$H^zSi=SNp#2P}6SoGf4zU_5?q<iMWep+slDtVZq`f>LG`ED%I)k#>zLjN2my~5_jaI13bB(51S%%suKCSU+QQXKbtF}nbQK(L9RVpp(;*$RjG=p?N
TF|0LcSyN2pxF#@164p!TgbDv!@$~?v@|VTGs(j0%m35@1Xj{aC027Y)b{}F&sGGbR!a@*>O^4;MGM<n{5rFKaf13Hb|~6HsALvEhf5cj?JR!nyKC(j$8J$$1F#osQCO`+TBx2@I81BTwt3OPmx1*eXkVg!EC<-4
*4r7G{|*>S1}Y4!zJgkr1rwPR-O;Me1-1Ifn2PSJSy50Nwl-!p(Wd6(pt)nJQx3By%i7XeHO+1D^+m2Jo^&XvsVWWYa#Ap;Os$I7QdNS$VqRr!14?se01_5ogcC`5p&|Y?oJh}tn!?71<YqXLkpP`x11A#rbc<n{
14XiA6e<bNfg&TCOhE1${TeCKMz0Fc3@H-V9IDdJkRtK;*ij+>qW7HBJVT1at2y2oQY6|#qWlaf61Ro+Xa$PoKw=$n1&Xu)-3FARUTsK`G~(H5jueT`#D-{Cfg)|NT2gjwrLS}jQF?bV_%(W@O>TW-Lyu&Y1m`x;
BPor$P4q~gGz5Qa^_;XbxwXfFMEYVBW16E(;=a()Bmb)3$1u{d739%H4vV2J$zS&yiT60R!a91RUknXj@Gtu`l(xndj}jxE`ok4xl4zi@G@?_WNy~K!xm{JHNg((xhEAUqYm%kXQg1-PCKZM=wtFkuB(4e{vF%=k
o3s<*IbFN@TfJihO{`b{u)mG*T=nXo^>$ItvR(ayes5UQQN^6Jv2MM3^&k3G-6`5%g`HI3P~Tfv_Y87gnd46CAbJB8coOp{=km0HJ2`S{I(aMbB+J1;(ymt(dD3Q;y4%(N-mfNvH`L+&M(<XhP2=zM9^`eq4X1L1
v2fkOzwP%DM5A8)-L~o=!#?HzuHQ@RdcFF4?OwUEUWniBb5lCT=<oMgAP5NVoP$-4SB@%P*e<ar-`O>Ly9z|<uIy}?59IF#D0XW0<*QQ#d@NUXj?5mQzyK_EX7(S*_XoQ`g_KJ>+h+TSNPjL|d9-bI_Vy3VdrzMO
6ca#_I~7K9wPOx;2nBgY0LbTZ>r?aI-l4g=x4&if27nIY70=JMflBu9(PMLTZ7{>$Q8wHAmT-=@w#<Vq^Ki@TJbO+&#%IL#J0dvb`@0Qz@}t4*0d#NZfQ&?A8_eNdVCn%BlQ4K;3&@z$wi%?)+k08j^yGGhWV}0U
o6iRGXfRK=0R(xvgQpJ78@uMsUBFVld$etKcNJQZ0DezScdi}WP=G-5{?4BHU@#x<nU8k%WCr!6*AC6~U9*4pL_QqcJ$WWg9M-p<?(FXEAIe~kKD~c%cw|C0NqQ)AuzP5|*?#)`U@}{e6F?R3N_WgBTjsO7k54c*
bG&6f-!hMG-fByDW*%>ulWp_t*|s@79nAA*r!oUO^<4w;H7hXZk$HP}Fz=koV!X>fY!NZ?@$Pk?U0%CBnD_S&4!4Cy4v%h_4;#`UUvo{qG1qo6Kv{YD8t{>5RR22QnD=ngp`ytt`r&~&nj-=3?N=N`;PI_N^`wC@
ZyCRBg55Sz<|CUNk{M2S05QqcH(P8F4D`yayTq~+3cB6bWB}TsOi@KRtoVGS<WHX|=;Xam@9X6!GFK0J8xQ-ZmCWqjPd>f>*%D(Q?w=wPDh{B`YlolY6F?wjySRYWIbGk3XP<MK?%u0SDq^7QnX_51ckVyY8QRq;
x_14Bc|&IM(7f625^|G`^LCx%BgG(OFP`f(-x$ohGS@#iy=HzW|8}nlS-m%(_>MP7EKTzxx#`F9@BPzjH`e%qd;8|2yBzgd!(QC&;EOl5%r!ntO1O?U$QC%f^~q<;b9j(PxOUy#xO;MNIGAzUh&p9_Ho=8BnYe9|
^^?h?&t)=2q?Ii*1zGVy*5UctwHwZC*B*^R16x=MIf$;@k`*4zgTXwM!RpS#&%uCjhx&w4%H0zH38EY3{rhH5HrJNf+Cv1|mF@d-R9v}t-`u~y06y)OXbD$V_Z#A148lwAKDznj^V@eG&oKwzY1dwiIw+zoPzT$c
UkP{c$>$&6d35{c<2xtMAKv+Xd-O8k!TghB0Hf6+l~B!4*OCT8syZvhw)TvEX^}y-^sd$&by^;)meN2aiy9+KK|g3M3JT>xO`Iri3)PAN3{264wRqH`!j6SA7Kjn>`XL~V6P6+cjj!b%Mf)7rg&H)|8g>-EObayx
Y6pmTW0Gi8cTg);Kvg$toI!y#U{?76ApxwwL=-CZD0>33sWKswVpYir0uuae5J`*Mx>|4@00E9pJjci)z0)pik0W#yz@L8LY6*_#pvhqKgXo8pRvLsg65>{~g=Q#7z5xV5Uz$|YrFj99*UQGj{KKR!TVr#RPPFue
`W}$aWYvLBzwk>;KBKKs=NG>11xrLG25}>zV5RzmXZKJkCSq_XHp>dXf#FwCi^EW7Z;_uMr<NS5F5myZy>IK4>^QIcD~-JHrF*dJUYl>@BnGSqiQr5~4&Nw>pab@hY*H6<5Ce&0*v`$45hpP01i2tVZpcMQ5WtS@
7mEKYwbuHocJ1yyhm=H7G89M{p4ro9_uh5+>btCOt;!0iAq6YN#{@2Rg0Apw7DniuM#U*$tYB(f(ALQjXe$I_EP|DQsjWyJIx#f_+~9@I`p^wJNpzjz;%fEJL?uYW4dQM@+q4%Ow2Y*c3T;KXE<I6(^n@ceM8#_=
^#ETGh(ronntNT?GIU|Xx}k2ek-%hb!~sg~W!+)`BEUBW#E#t(Co#ei6oE~H;W{|wMOfqJ3Xj+LbOTIhgUY*X`7d$aRRQgoVGb10px7{yZGDWf<E%gcoI#qha+@xdYBHxX$R5#k!wigIe!%p{MfLi!anv~u0%fDz
7zA$jED76oO)ymx!AfndB1mKw4Ot@3EJmJ95C#a@NtqTHq@c?rmu%yj@9Zb^Knxutq<C-l6TZmXe)3oQiSaFTH4xczKOrU0=JUWBQLo=@Xa;~42t)(sr`kk9rDvi-D$186k?E}z$CYrF;V!AgjohO2oAPE_s$`ZU
AE|}B8{;H8$|FP^`QaqeL~-4%o$11Nri*=(h}%DZzM5O;Ef~;UP>gwnQ?DZ=@_&vMzUslb!lPEWZ!Z^#TskZ|C@}Cz!%>Mu>nohnB*MIPKvC5WJ(mIYjHe`Vzbe|sz7~?8Rb%Ow-O{fzFUs{M8I?k#G&56H>e=#<
Jr`Fsn5ojM=xtBJq;dyyCIbocoCIj*m59M!l{jAe57I}A;!+G$8N!)(34-B9Bex7DS+%m;d_oV4Z|;yg?wdTTd7sX#SY4|~9$DjqRxX|t56C$;9s^I5JK?qzlpz2&w=s&8sc+{1A0jh*xF|mhF?p_R>=>OyiAxf=
HT+}L^0bpEisu!;D#=hX*NZ;3-gc61w_;*y6a6SiB5>B%dBo{moc!6&aICW=?Xh=95pZFSc|AD;#(1t0j5r=X=!8B&Q%9oYqnm~eON9*|>qW|S?4S~)aAgU(POvmtBu~U7_9<o(MPa!D(jEh*jJaCATHpk0L6W|c
2U*@L|7FAeo3bYH_Ff9ezL@&E52pGyYJjYk=UpY4jv}!dG}1=G(6xjJs-j?!ux_yfTVuygFM`p-c_1*Fx~AA=qAqoYld6N#k!zGP;^-xb$T+ppV2TIl88wXo7q`Y7mY^4Hb?QmcOhrfuvZ{&qtS3~X{b>c}6v+>d
E&@Qsx=$dnH9v%n!q{$J66{oS6ckb9AcBYmqiD?1!E57$R&$IUi}@Ta_FOT+YuC^rNUtd#)F{VM3F6YES@WEyPLRfi78Gqw01O3>VjfT!w5O}1;3hgh4Z`}x&$M*!OmlWv;7m)?nKt=|vCv0UJAM0Ad=v`k98(=$
@;b2&u(Px6b<bkGS)t{mr%iwiaZSP|M%!%*4QXNVR6>r6k=8=o$~5{Cmlv7j+Vb%nRo9;?jHilx#==F}9My9UKZNUmshC{{?6Q^CL`4jLF=U8Wja%i5bf_kEO9iw}1G^T^mKXP-=liRX?7m08;2p+nd3kuZc9cMB
n=N-WTP6JHlNCR2oD#<A-rV7=#YRcezC=fsLQJgcS=Fv<AX0!%JzQzXxuImdS_zn$^tDskVj$~c$1a7(fN))dt^fK+jP&D=D0@WIEP@jc`(8&ZjR}gYt4v?%9VNt|FO!nmC=e^^ts<viM8e9Zv#qpfjX`-Z{H~qh
x6rUrqEJHg5Ln!#4@qXk?o&atI8O9Ecv8gi6I~-*@jrp-dT#^*?&N<|L*VPVJqA$o&9hX;&)DXuqxKMJ<QAMwXD~+tQ98uTbi$7H%w})-2U^b~8nn5I;GT*JU2sZwxJ8_vy=f)UneqVQO!q_uHS1OdK1ZUW9!zoW
#cR_Nya~#2#<Dg~*-^Nw>WxA>^UtVx@7&2d^Y(av6~3eZ%bs>K`+VBapEmt?_H8={uI*drg06l#f7#u6ZGWyO=%;GYfBfT@P4jC{yWsqdN(p3l=ll%^d(UL&FX-g~E1ey5oPp)xP(82qNa2h={YY0i524H93xxhG
8PDQwhUkH3@zWw`<G_@ljKYJ?!19PMASKXx;|q{iz0k?V!cY`1&mk<+r?YtuY4aT3zj5?_9v0ePR6md0<AoVS%&Q}S7g4%bL(9ywan-L_wuTnv=BuR%5m{QFq3goxx*s!(fE=dl<{Gaqnq6}ZS~eV8^?DO|QQ*M_
IW=gS!n)9T6!%6vWiEtcys~!ThAMnkV8=SKc|_?^a?>LtfaHvl1^5QE%XbR$nnjc2fvm0j<*ZQbjw|ffv7QUtC#RDh>)F|QR&v{2C%1!ec7mvGOULOzj{6-FsrLIhXGNIT5(s-v?#6~ya(Ey+iV6%UI2Li!jzl?H
=8*)$a@eQI%jc)bsm8FNi3|;DkEF=+myjZ78h#L_<M3O{A*Ua9nBoJ&<Vw$l6@4WY>c>KWM}utU*|3O#4s3cj#oC)+%T4+jGO-t;ApLSL{Tx-=LS+bI3n|=LIq9*LqtrvbPUxmFtl@`A=;ntKy3866*7gV(ITjZ1
cWTQa?Zi6LU$S(0Y%99Y!9C=H`74KUv1204$ArIgOoUyg?xAC%^dx@0S}s$@4qcI6+S+`XzFsm3lP}8Qz-D<<zz%HO53FvbowF#G3!)iiuZm#hf{tH`7@3p0SgIxM2&Z31PiGHwoZ#C|LpA8@F$1-pL|wz2RWx*{
cUFEW9U6&lyR4NCBAul#CYBNd&(1TU?anH47RZPT!$u4tOCTAp8-+v+GMsDW>kx6Uh2O(%!YVqj$>mZ_>?e-KTtYH=j;OeW=p}e{x?nb3RZ~AKQ63p@CZv;O@1yeF!tZukN+cqQfsLYDNz84+KvzU$v{?DVMggLA
$tR)wEc+Gu(jD=W*D~uxfo>yuURUP_!(CoO!XMo4Jhuf1H?l4@4|waAL1V7j>B<Im%iBfbOPN6DL6diIZF24V=ANy@`DYWE!t-rQkDJ6ZYusE35=b3nz&GtPwj3$}U&L1?YiI=#8w7C<g>HwiPkICLz@J;$IggG`
YT_**W9n`hBHXzu5&DkHCqLSzybfl6GGm*&pNXlZzg3awZ{CUz%4KFf5Z~ksLw7go^>bu5v;}J0JEW4K2El55y^j4R8adGh5QI<!g*G~hi&IN~P<wTAqSbl$V-yH2J@-X@?6~)_)AW{`PvUQUlAL;>o3&fd4wCtV
unq#AyzU`4Dc{X+-F+n4^INyymg*2vKu<T6-T}SVI5P6XX3g!a2GfKWHxpAyv|Fci4vf%9pLcOO`|hMeLVYkD(icXW(jm6<*b2bD6>uX$DJ3eH5_>qS5BUriEQ}{`_5`rwl@!pA<zf8DHF(x~dOXxN|Cwdag`gN!
yO84YLpcJ5KchvIdyEA+8!prwQG53o%IqiwP_{dq;c$#!NcIcCVSK~g@x|LAe$t}W_=avHG`{=F+hgM!;W%?`P;M%*w<fK`?`L*Zu$xh(DmZV=K3#a4vwX#^zKw6@#KJpWS>@QLx3tbS%n658b1KmhoRMC0D%wc<
&iiwEy{gLc1(R&IlS_wjxt^LK*+ByQr40o+d+3b^8}x-KgLYS18LZO%BZfPVn7RcGX2N>~Q;!%qDTVc1<^mzX5;ZeES_}VTTYO?V0vv~%KJ~ti>qsWU4lOrX(8(_P%`RFaNIK~(W}%8n(0V4f-6inO3|G6;=N`xn
%%K#E^6_&Fv&Jm<LrHb}faYwBe-J1J52I2xRXd`&LpLjA+ZStJArI~gtyA#B^)xJ<8nk|TV@La>i$xVe&Xlw$#GwUd=&No$9FyGNCn^V0R9#%Ht53|Moi}bu^w$lpmw5yZxSlvjiNj0GMiV9!7|!K$MDz|jY(2-Z
=T(9QhmTl}^%2X_Q|U?_Z<d*P!KjYGm7+3z7kgO_BpdP<-Nj$XM00+S15l;Bo-;gzI@D`ujuASYbMvKE7T8f~^F~p$+nT6Ms59M8UN28_ia*ozEbwcXSUGT?T9H1QwCG~*7|&T)5~APOftWN4nK_dan<mj%-z?6m
t*ms?f&Tp1H$mR~glj-0oHnXjFpz8~q5o?=#b7v^GOBb&Sl0I^>EH9AlN(}X7o+kbX9XP*7z;){L&(Q3Y|i!!u>u|c5vn<bYILU<ath_rTk;}Zn=|?(&*VM9S`Iu-1KS@NML&%2kfrf@XPJ;}N2a&ZxY7*6i;bGW
qU9aQu0>*H7g*bYTPt~5g;3pg5J|URmn)YCOE{Sh;BH+iq;-a1k=+>nisP1YJ{jO3v-uFau#ldh=Pi@cS#y|NIP-X25OVT$+t|MZ?_c%C4GlLqLlCLvE{NnEXrxxsZ#iKBtDz>yvFUSXNK%()6-iXIq-!uF3p->x
Fw2N{0g7=w#~l>J0`GT<wd)}5MhMFU#{&;l21b!vB<#vf-he)N0{UcuX9G%)H?!}sC@=6K$=MKIzBsKF<3Qw99_$cah$jLD0g6-XuYOP11JAKvb&?n>+j>y9{sP#kixx34dM<)O6G@UJ#T3l`*M1&%uA%d3?T(Q0
XXeHu&z(XSYVr&DNJuf8EsY$uO*K%ST-V#)?XrRbPMSjTY8V?bY8z^rNe9nzt+;7&Pc8-e?p%@W8$~Bdbn>d~fOWohdJ6U3hYOq8Ko(a?-nNh8Daga!$ox5yk8X<Mb)JtXKJ*se*r(krZB?!(*r8a7ykU^$L<LnY
BBlwBQK!)sAe`Q43$UheR0h(46Ohy5!9a#-0CC8Krc56SxOi5Aw?NCGRH0JU6p9K-acO;cNuvAif}pwGx=R^(N*M+6os(ZElDrQNbtD;rCr1Jv8z(ryOIVWPa;PLrxo2~J<Q*k?x_aq&VicE|cCvH<muVn118Yp{
857&-kGdl0B1#cQBv@Mrk+gnRwm`#q6g(`;T^-6)V0a?iZ~cjyhGeF4qQ(ncq)3bv9vOk&K%zU_c4Yy@;)#6lo;i-FEK=<mIl5$U^>`+76|7xAcQP7oav!dC{3<(Q+@*TgYH%=iScrmnb0IcYmRsV?=}7{+kO^kz
lSCzd#_<v@^GJeG;}->}tY?qC0E~`BfoQlDG|pmD0pLt@edh!nDhXa$Hs)ia*TW<uHxBB-Pjh~xDoMmd3H;|}omTS@7o&b(z;1B+Psgw3G^ugQL2r)D6gr6Kb(v739k;_AG&$bJ<T`WA9-Uk_d<~7KCfD6eu4)I#
sxt~PqLI-u9OUE{r4X)ju0W{Z0eIy3$y^tUznCN+=DN*kyq?nuKxI{5o4KLphE~&H!&a%hO{k*da>24eWbB4}H6vt3;8E%JkCa928D2lRSBhQ(!NSR=9h2@^0-^A|%{m;fs4S$pReEkWG_WN|%=)O8K2R|?hDZa%
a1lhCsHU<C;MC4TMncgx`F<|K9P-C;FlzT?LnFI!Fm59qQMXV%?Iyilwybv4<}UqUT=xefF|Nv95+lFt_<X_*pASsG4n|L88n_H8n#cSqIV}TO7C^^yAT+qQdw~lM=O$wp+L^@KSg|V0ma0fZfg>vH;YoK}yObTs
4A(3!k8KZS1qJQ+<dk#jZ5T-2?8Ud5ZU4^Bab522UjXP@ESmeS&HG(TL!k^Q7bW(1Cf^8NYqbTsRUyS{w_BiC)3QhHvChTP{%M!?2YI^Q4BFcB7p6O3==&Ek;3(@?V*vR*x53mrfMEm6{}QVm<<2C|L+T!Q!%@$v
Kb1Fpe2Lf_eyyj!osVKil(Y)9U`b57*+~un+cJ2K|GM(P{hY~8+hl8Xg+3JPes%55-+FhI6&5xF`2kejXJQH)kvwiDJ{!7*fS-$#v-1~+^S9~VdTXc=KNC?ei|D>9C2_1wQ&`t3B%vbLTwr1X$%Uca2yXFJWyY<B
8{-*6Tu`vdi-9|<@zeC455G?;rkxc)5*;eScdWojPoNH#CQA@{QZY*p+ml7dxsJoh0#Lv!R6RM3r1ve_GhMCg>>ilRt?>mJm^q1t^O?gMOxyu)-n<C*!-k(#%TXR1bOY3$t!%k%FlugArqsbUzWj_>3Af}qc1XOu
#SZyS?2z0RJGeP^7}flYbm2;<fKqL4OSKVA!d~IPR9hSej0TKeH4SUHHmpO0v>@3N(fUC-vQ=xGA_dXB1ym;}pWU(KjxXO6y3Ad26y;YXu0_YP46_=9br9?9dWktrIKZjcaGR)$;jZPK5_K##r0&|RO1WVPv=LsZ
qK3k~L+cJJyl$jhqfJb*iIGR*Aga}Vc|ETLx(#o_(SL}x2;xIe-rb7Hpo9q*I@Wd&l4<W>I3?0SRz|QH5le-KYGy*%_vG-ECp@orO_fqdhuBLyFbK^;u4$;lx|ImJJ7+e%!lDXs=`ao2^_4H?Oz#5eW@koeVcSBX
R^5b$4dcC?f#svUpVy7m1kj-ySY4rW@Ox`(%Pfvnf~oFpaHco!dsf)sSZPHhOv<%;HRprx6XcG}trAL;mGY$xjOl?=kDn@S`HcP8;ic8=htzsKPs_m5GKlLx+p>Sig2V~Vv=iNRsVecIFoPvE0YSr!*B*L0OGK9F
zKBNfSV2foh*)E~i=Q<mRJK$@U2rf`PQ=dPVp4R@cs5ZO64H?L=i$;(NlHg;#Gx-=U<$GOkT+D82a*EJgTzBWFz0q<)8onN5;1|N(m8F}XA0OOzX{buEFz-b*dSPqjvIg18Js)p4N(=jY)QYU6cir>vPC2}>O#EU
QJXoVBdC)TdjrLK=;aCKIt09FGLxtRd8mD9Ik!jh4&kobZFz^$UG-qzfnZkt59@%6XYrad9l&7lw7bQlD;Of#<l{EsS`t9AHJH7f%I~p#CrR*16)Otv&h(^3=oH@{VCV;XkXmO?O+O6Z+Bs_<U3&F)>BWh&Ha@mn
;={Y8V7Jt1x5Oc=ZZU2gF)m)lWJ!ntBkl-U+br5yHgu}=Hi0xm7;P2B4ec^Y>CUR?b1icqr<@2;OaLaB=0#-hT(b}<bQEBPD<b?8mLWJsma)sqPhpqcHwHm`twH=RP6#{}7g>TB=?>)zT|a_T*FW~q5%CMQVjk6y
XfhFAG7*8gYP^o+v!2q5^X@D4cZC;qJjwP2$GxY!i*d-u%{7Ir3v+VF$VMgR%s;Vaws5DJjilUIpY3hdFI4*+PeEuOaR-!HwH_WyfGMX<nqaauu!Ztm_7-9hS?pvXs#H#iM(9MUzM8nWI7!Fq9|F;Alv?@zo|!T`
rxx|jQ!H^3LpQa*+?TQ!uXRVk6Z5CjG%#8<7K31|+k+_q6bM@5vJO_)a-DYF^Zd8{4v6e7Q(8y1HW7j4n2Ham<m@t~-ms^$w~>{%_1)iG%#>$s^IqCoMh1`ai8w<mdENb_j3)h!jPcGCrdeskqPS!T`^RE8d?fja
qclpA+VHtzs~yyozRBidB9fIzjY0;(QiOf>>e`vAArrWWK3em!<4Sn4B>KFO7qCHRBz^T?dC_!%$$jia+8Sg5o()ZeWCG0V*wmC~Ran(=8T>&3cF=~W01yEFL{MP2t#lUi!B`ar_=K$%uy1%t1=|3^i)_Y&-)Ir9
cJg!dV7bT}1F_3OtXBr&ZWeO03+*d5cHUq(W0j-X*&7A3>Ir4HODJnWLb&2)Jx*xV(xaW)f4~cONpSBFhC}N!1JqLzjV9|s*!PR^7!xzjwq+AYRl^btF$bqwUfsX}&g38!{}^Kle({{Z;^gk+UD?n@Oyh>nxyq20
2ciVTE$awi%aj>Ir{78wN@A|8K-P&Ig^OaSPKGYbTJfTC52#3tGckhvMsm4KdUhkl7sFwf`VTw<3g@`;j3-kBYB!95`de;s)peFRg{!coA7#w1TXZT6Bj#z{`X2odOLwTt#G6uU5BQxSxD-{9xr@gj0)7}1w@BH%
w~DLJj5wLZxr(-*9}Z#5x|^%{Kn65B84q<Lo{Nka=ZN-z#Wdkc2il{(Wh6m6zY9c<cRdhthy^op2I@h;2B8OphoS4a8gEC7a;@2OgZ!jBkRQd6X)9PlN<L6d2LYWU@@8E|e+KE>4#_%AwudI{a;v(HK2uZ$_|OQ`
C7!neS?vO-&Q>9R=SPmaM~-)PNemCTLR%+Kvh}0c7sAnIA4mCmR?A0JLDFrre~rWK!*-p^F7bf~$`2fFUxD5lC4|G}%Am#*WiZJB7L{Rl;ztl1I9nDrYtFALiRFPxV($^ef{UY1BiXP3*cTB{CzkNE2)SE!^EqI&
`R*d@MsF~-K$cJ7tT%dKTALpdAOjM(^>}s)^ry}r9kH=9y3H@pakLB|^W!P+$q}?7ju9OA?hz&rnXl$d#d0wS6E=yI+l^<vSS43RnHVq=W!%9;_eREW%mkQkfVd8%ZJQ=Ua`H#gS|!5>`W@Cg?$(&C^D)T+YfdS4
f0JVGCHLL~76*DXol_e^6NFzoidqClabl~dmozm`hx<9sxNBm&amZb#Ng04@#`jTxY6yuDw)&hN5R`>M{S#ojs-!ft7>5X=?LA*-KOC(6R=i5B`3DT~JWt&mcpe4@=XGoX%7R@NOR-IeNzPMYAiUoBVx~_YvO{TS
hvs?~kh}?2Xc2kd1GV7m0PTy_g3B&C+cGJUd80RbRiaQs2->Sz^BFkoagQ4wh-sk_cj^hQ3sPX`Im?$U2Wyd%r&`1fNKdsI*Je~Tee+b$fGnpiQXf0Bm|{3-5a}!9VYx(OPj<U2n^B05D*GCTGYs){jU%w3?~K0n
`gt{uq{OJ>N)vvLg$;EnELLo!b<3mL5llyZ892xUE<aNFk$z5L9jN?ISP|m*V<$d1V3<B3$S$#cf+(hhmM~)d96qC@Nn%hWKaQ>YOadY;8i?!wBCvfOliY!Xm?YgHG_SpHM$ddiDk&27aY)=gJc^V8t<twNV#0D5
GB(vjSc$d`3KVI3X&#mX<H%t2sJ^iO)TyuSpl(D&1`PWp4C07vZ{8i+lZ&P4hrdhOKO$3Eq10-~)-5dv2zYXDf)<LG-!WiCyT(QFqB+g{L|Bx)*aP|hsS%Ah7v?V5yhI6YyaR@s8mBv(6uD-_In$#^J(d=T?`#3+
caY4K2==7;ggl>jLm*u_ENpN?s-V=Nj`pDq?6{kW$zh9dH$9+vbistBvY=D#!<0I}?zN<dIyI?t;z3a=(M>pTa8uTPzJ`wDaubd#b%D@}Sd;VC9?V1l9@x@>YzL=OoP`!Aq>S)BWEVNaMAC=CodEs`9N~Uwu@`p4
6Y3qP5$&j~ii|4_HCY|w0MnvN-kJVlHEIA3t>@56GtP*Vhm<{1%Ek*d(LzulUYxO!8HjA818g*`A{~HS9L)s>!AlC8p!9>Ohq^EtB6C+o5=$e}ipx1yfXxaeVK68UH+BdVYCs32Ur8c^_%L}HVL#<B=7w~5>DG!C
*`*vrO>$0^Dn=QQDz4$wk10R(ZqTbGZlmYaeBafj>-FKmiS;6dH9?d+{)M2rmSmDUb+w~!UX3V>s6mnZvZ#z1t-@vi9gh2x?glK5P;P{81m|Wd7w{J<Ne-3qCn}vuI0>*1Rb`3~BJoCgve?NP#D2YWHK=CF|IUjw
k^(`X4Fq!@85HR2wL><q7gA~+B(t4GJRI4_?*{_Ksm)-;Q^XB|g0&^^tv417QY0vU;Z-J1RMraiUnN@C&c<faL{5=U3n^pK!pNO*bYB(LJQhMOVIOWi6TxX@Wkqa>N;_o&@0P$PH$9vUf^)|^@w>L|WdJ_%6mgm4
bMBsUy5f6?6Gb$G{167&K-b`Mr4Z(xeWz3ReypFcTR%x^D1H6JUTXBz=-Sqg#QjbzzOmbF7$PjHAViU<sSiwd2Gh_=<jF%DcFYEw^(HS)W=$`SO>a~xQt351;cC5sPD$k08MA{ryy=g_91wep8B5|XEqVZ-?Bt?J
cHJb?p<Bf$KwyQR!LfI&3yR?=oX#$4nYbH*Koz|!tT5PG39KaNhvDv{P9XB>1t#8MV?*k25+Wj$$)%m>f}@*dKK0U&K(5;cs$J}ijrR@&`{+ZHVmj-$<V{Fk&KG;uLR9CQXM>Oz=~ob|24~2#OTSqT&srKu^7mCq
(G^ii)-j*RL?PA>mr3DyC6P!1&`5`Foh_EOj`~eB5n{Uq`pXoNWOme>w@i!RdtJ+K)c&63A1!WDa*_4W^oiM6S&jJJFN65qUyN27O{Ws0C5}S#SCu{vr`V54=~PnEjvB`vrX@&l-ozno)!<lBj6(hM$TikXQkRQ!
c>#MORw>mP6*(9<nKhVIB8NOjL<w!ipAX=xHII7gsCOy36?sgSk%Ig<cGL2tsa8fwEa43ni7;i@L_2f|I)77lUcE!>dO*}dcX+YLsTj}OdNFX1cwMF_em<8YkbuiLmV-$pE|wzJu^c5Qi3ce>mSGCffZjFq$eD&b
C~%4BOM%5&6$gNYNfM*pT@yA}p&u?ik<Hd05?!H{3tGkpQKNTeexpvu;#g_u{7FpE((aY&sx}ibesGBq*?7_7r(WYBm>g@w=q~7p8oy0772eF9nAC(~_{)i@*&Reg_5wM5C-(WskcxM*QgJbqSk$xA@Ma#ob<ntk
PUC`xGYW7m!ji7Snes3Slv{>Jlr6u`*#RALA|NzVoK;3lr7O6Clr^lQvfxa%pdR}9Zt}{REGAYBTu6|7aq^s9S0kkLLdUb6ODvVJ6N@X>ljI1|US+gLlK`{Dc_oDq9UD(&`FJtDx2P>3xshNx?qkxdU2ZWFnM&n1
3_qYam^Av%f%t+#Nk3MdB&<R`6tGhtqWbme<I?t#><KI6ZX1y^q8`!BlY&(}zGV9*m-p=WF(u;d;D&_YOQtsD`S9s`r!PTG2JPjzE6rz^8L}yXlEz#$wNW|jCJKonCc+_&d~zf+<_Xh62+k5gzda#iuL}d%zx8aO
<e-w1+o%F&t^#Gd>RAnTcHrXcp0uy4Yg+^Zq=DG3%KAIc99k4tIt!iUVkF;uS60pP=)X6`1;HbnnmeP)V5Bt9gjFksE0R}a`skJR5U|sn&1yYAVTT~Z!(;KW_Y!p#UyN_5@6V)@S(S8dFJAyr%bqocq%-@|f6YuX
yAl_OvYT%uwsJ{&Bog;};W}`RUYRWG2j)+9u1&7JV#IE-sJo->z7XnRTxt~Jo)W=s->o0EJnXqnxqh|n5VyYW-RL+KSTVu%hT1=Ejo-me76zewA5Z=~E6@3)Zcb%VDx=t9cFRq6t5e=FQK5l1CJp6#_kH-#2XYkd
MA!OiFqtaO!(@HI@g!OHsDAo9s@SoET%8CumI;~e_wBJ;g_C0AQ#mPEyA5+I69pJ+sYd@Nnw88$lfcP5QGuzS6F$2q$pn@~5kYA`|KPDx_xjg2R$mtxVuY`P)we*qcC}V{(U_b%P?dVgAP^vB;0+z<SHu4cq)a*c
MZ9xNyIzyVZhhOL4xwA}+28v-?E9C1<gf1B7xPTUf+MkyJIB0@8bIt=VX^*9pyioK#)0B2m2BYBJmB*Eym|yKkCGO}ndU0evNhC)X=31-KwT>>*DV&9tsg+fbp=sr>74zy<lZ|5E|#O(`V$cD(bXSr2o;?b8%Z#K
m*IAx!sZ)pcGipX_Lk!O8gGA>^z3EV`8B#DTYAB47!3phiX?BX^V7f~^owv}zK$3wkV9a|uM4bVgd|}T_F1Oh9?vXVn%W){+a3qok~6wT%AEuQr!GXHB8C0`)#<L(>AnQ%KfyHM(1ZK2e)&pwRE&11ZL-v!p`MGI
C<-H~i){WNJI739Wr`rk+u2eCU7Tti@@qSBs$hhI>rQ<wT?A^SHr0VP@M54rC1Wj{;Egv#x(2q|%UJEPQ!(uqyYB`^I&Je}XIXIv5zJSMJ@mznY6OK9VASBW5q-JtgyCZEOR>c*O3|=Ka62*uu@E=wW#PQ11Bg<W
?G+3qT||~`W@#*f{$p=<Us)*0lQfpdBVTr1ZO}gae3;J{j3{F{!%Ge$0+{)k#JR<$84?(V(iMkhzT;iFo-{#7^Aynrb)1nOXr7)^48Rh29$XYE|9KjDHtDX4M-8=115$QEXROdM<|40l8I)^f6cCDJ)9@2SQ5=07
yXo5RY2sUUPhpYs7rSRyH7A#r<NfJkxnO53X;av{cVGltyVdcg!<w&*PG*$*xhHJ6GCHnPYA+qEu${1r%B9I@T*4XE^Pf|`t)DvA87y^MinX>#f9CrVR`eyb++V!)(R)<>1(@PRK$@%=O(aCt$W23EW#aX|wjT%v
khIL^wZUoU!JSq8tk&et%!vwdEQ}OYkN{110SzGpA8I)hDzwLkd4p-`0f4vjE9_bzWkl($n-h5|!lD*ttuU0q9HOhz+2Dr{XEg<N%)kpW=ldZ_SI=U)U)WTWx+yb2?9$u2(TvWrK9g~g32raN2i8!OmP~9!p>Kh$
yY>S03pj>}O+x?+qiCK48X#M7Wr^EaWz(slfyC8m(^6sqlFZ!jti1BO42oVtOf^K4K<ToN(TF&$zdsCO&{c?orLWJi!I|$3y;A$4tbArNbg#W7iZ$h;MO5a3GZmxQr)!zogEbYDVd;vjC*$j@yVeKpnyFzp-!)$d
GAL#O?XFg=<Wei~tTwPXDHZ3tM=e(nhd@PZ85tX$jzZB<%Oy#mR=7H9vu%}vqc+%4o4MtXMCnbC#-f`f>oGusGXQtma?(pS&wFJRsmPoYc^&MuV#0;Ol$LKS{9f$Eb;J;*12gK7605sJaTpZ#Ko!<8wEU?T!Fu_G
C4{`3dj}U+EdJl8t0-woO@^v;S0Eb>Jwh;E8uy+9*wyt)uG_gp?$mXSQ_twXNDE;bAULGyvSgSW`3taV+kv#Ho?e7s?Zmi5<o7daxW?u_#9jd&(z1d>W@a;x%8y9#MWg=9ijEjnsH_TuDE7o`!pZ{sENEJ1me$c2
gI*#bdLynVjJ*XAh*0Uwxl!k_=TXyWxL^9w6)nkjGPAm>)*G$EJDt3dmiFC4<e7MB{c0+kt0lV<v*)oF=Zfi$R!bMIlzOJg;aYIC?TELQBv@aiHI=SL2QF_Lg`N)0DdbkYQ%PRQ_z{q+b%LpUwr;Bk%EgqR`JD{7
%2f(($p^nIZVT#+9Jd1LUG%Rni?*At>2~>!JTbuCSE}&uoZHBbvODJ%>pdIQk;GZk$a#4(k^8FB^wqhgQYx}fNRn!Zx3j}rY#E0JAK?|Y_*9P$qOOuWsE=C>DB97%rA3em>zdHr;n5*)24`}z2^T8Hn%%usVWQ~h
wTJfE7d7_tnRRyPnMuvCiX)KgJ9ksGS@|Lmf`OH`v%|=a?d-^Qb_AXs{jR3b@yK24)m`tLNO<Vf=Q*b{hyNm>+JoCg9jGs#G=E!wc6(}U0U8&C<!3j#WOcYTGtU*p2jF>87Dzt}N6fr^>bZsoQf!*eb)R(jiKp0-
YWhwdo=zNW)oc%dZ|hmBVHB%jO{NoP(TP*`Cr+Vn;JcO4k%Q$V@=#BC9C6LE-mN+vOXdU-n}`+RDNZuNCPM{2F447iYt&Di-Z*1S9eOdHIdFm&%@_@}Ejb!$igA=XcG_PZIcA`}T&^ezj<hq-Cg-`13Vyj`o(=Ks
%rJZNjcr9O^0_@v81&t(7HlG|r6V(ap0RWUlZKJCS{T*lJH|4c@-UXES!VVpGXQq-bli=nv*}*!zs~FHqP|Xi(-$YIlKt1QNfw??3vb^3;Khd@eEiP05aE3KZ`(V+)m{_lGJ-1v)c>Sid%Hag;Oxi(;@a=FYu{=U
Nb`oWGtwgexm|pxeUQKG^}#<H*NC0q=l)x}_Ji*qR@z_v?q|Q<uD##P5#LL{`|1B`*FI<~SvuAF9P*hTwRf!B!+eH^{@AWLyWf9k*S_5r4(m2cJ4|uIKWP`g)1Dd-9WWx|ga2b(YnItw<j>l*PxM}gVqg5{?b=KG
5|nQ7xqm-K3lWg6{h#sBKndyEpN{W{urR##zsKjG_pZUh^PLaS{KC7P@`{Up-Y>R*)t>pEk3rZ5`nSd`K`c_A`;9TEs0QoWAC18R9iXoL$#}PIp#OASD`Q;#&3NAmBnYqlr!m1mV(Hqy8=qs#C$IgN@wqe>!hapt
kU`b8|2W<Qp@Ob`e_I?ae%A*-`@J!MfI{n&pM8IfG*UwLIH(FfZGJ9_1FLW2nlNDhxLy6r%|J%BF@$zG<MQvc%YUU=e<t(WK<d+<{)2Y;uO7h1nXx479)CEl0st5Khp}UR3EWP?Md|8in4!Pk*2KEM^FM2s|3-T{
c=hc@_TfKhSAV%ZhD4M~zl<69o9+Eb4;;p)u@IlNcj2wuY}u{xcz>&XBTxFa3GCDVeOw0obUgLHYL}n4o4`w0$2VdxyxG37>~H-WV@zR4`k;RLFUHH@^7!<>+`bXuvwr#aw@<fi&_DfyKW>-5&aceargrtu##PUK
?eKKJKZa?Z+TR>g+fL8gXZ8=a$!Z_At@QWDq|7h<hhv!A6ZFUZ?2pG#wA+qp{lD7)wSVZh`1J2?1Jq`A4DxSp4^h!PW0!w@`*a(Le(z8J;r8h?t*_r1>kHyv{pvs3J{*B=v&+A`eYo9sT>h;wMr*h9pZ?yqLfggh
hW~U-6Wob$`G1Z{MgM}<VmnXXd*>rasy4sm)u*o<zy8Yc8&8hUo*Z9$a(w;C@%fWuiN`0;UVHudE5}!!9GcJZ>Nne8jvwHU5Anyx&yT;@e&emTzxB?$A6z~@zSe(wd3=5Q@wtBd5I?{2wB5(Q`WAlso6nAKKR>?n
{P-*Q+Y9{hKJWkR_~EnT1wVe&zT>smkKcZN{O;5CJm13~zlwkO1V6pRPfx%5y-(UR9)I!Or(ZjM9Z!4w#?#}o_LtZG_KWvF{OH@?`R@0A^^^A3*Y|&Y-u`NT``YnIyUF2HUw!M@@tbcP-^Tsk!5_c!?D*o@@%?AV
58gO__{Q<0r?0*K#*^c>+rNCb{dD{u{`drcJbm~1@fYwEcvlR?Uu$<feuIBG{xTlw8NTo3@eN+WKR$nYd=vj|_V5&6eee14^6dE3e)|{Nz<zlAI`8rB$NcpVzjJ)!+uu2srOj=8_1!m*@4b1bufF@NP4C-pefXDN
P4U-$?f(G@cml2
~~~~
