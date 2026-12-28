---
name: year-in-sport-reel
description: Create an animated "year in sport" recap video (vertical 1080x1920 Instagram Reel, TikTok or Story) from a person's own Strava activities. GPS routes draw themselves on top of each other in a glowing colour and fade while distance, time and elevation count up, with an optional carousel of personal photos and a full-screen photo intro. Use this skill whenever someone wants a Strava recap, year in review, training summary video, animated route map, running or cycling reel, or wants to turn their activities or GPX/FIT files into a shareable video, even if they never say "reel" or "skill".
compatibility: Python 3.9+ with Pillow is enough. The finished page saves the video from the browser. Node 22+, ffmpeg and Chrome are optional, for rendering the MP4 directly.
---

# Year in Sport Reel

Produces an interactive HTML page from the person's own data, with a play button, a timeline and a **Save video** button, and where the tools allow it a finished MP4.

## How to guide the person

Assume they are not technical and may never have used a skill. If they just hand you this file, that means "make me this video". Reply in their language, say in two sentences what they will get, and start with step 1.

- One step at a time: one short instruction or question per message, then wait.
- Do the technical work yourself. Do not show commands, code, JSON or file paths unless asked, and do not ask them to install anything as long as another route works.
- Ask only for what you cannot find: their activities, photos, and taste (language, colours, which photo opens the video).
- Show a first version without photos early, then offer photos. Seeing it makes the rest easy to decide.

`SKILL_DIR` below is the folder containing this file. Work in a new folder of the person's choice, never inside `SKILL_DIR`.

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
