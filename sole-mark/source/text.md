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
