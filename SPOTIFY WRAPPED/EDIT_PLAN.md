# UNL Spotify Wrapped 2026 — Edit Plan

> **Status (Dec 2):** first cut rendered to `exports/wrapped_unl_2026.mp4` (94s), with `exports/captions.srt`.
> The cut lives in `edl.json`. To change it, edit that file and run `.venv/bin/python scripts/build_edit.py`, then `cd project && npx hyperframes render -o ../exports/wrapped_unl_2026.mp4`.
> Changes from the plan below: Brandon's "Hozier", Max's "Zach Bryan", Kal's 0.1%, Hannah's song, Mackenzie and Ethan's listening age were cut for time. The hook uses "messy", then 0.05% (Alex), then 0.5% (Chris Brown fan). Only first names that were said on camera are shown.
>
> **Music (Dec 2):** an original synth-pop bed (120 BPM, Am–F–C–G), synthesized by `scripts/make_music.py`, so it is royalty-free. The drop lands on the title card and it strips down under the closer. `scripts/add_music.py` ducks it about 18 dB under the voices and writes `exports/wrapped_unl_2026_music.mp4` and `_web_music.mp4` (−14 LUFS). After any re-render, run `make_music.py`, then `add_music.py`. To change the level, use `add_music.py --music-db -8` (louder) or `-12` (quieter). If you'd rather use a trending sound in the TikTok/IG app, post the version without music.

**Deliverable:** ~90s vertical social video (1080×1920, 30fps), word-by-word captions, animated stat cards and chapter titles built in HyperFrames.
**Source:** 13 clips, about 7.7 min total, all shot vertically on phones. Full transcripts are in `transcripts/` (`.txt`, `.srt`, and `.json` with word timings).

---

## 1. What we have (clip log)

Filenames carry the **reporter's** name; the person on camera is different. Names marked ❓ need confirming before they go on screen.

| Clip (file) | On camera | Best material | Usable | Notes |
|---|---|---|---|---|
| Brandon Jurgens `_130105` | ❓ woman, glasses | Hozier, top 10%, top song "In My Dreams" **from *Anastasia* the Musical** | 0.6–7.8 | Short, clean. HDR. The musical reveal is a laugh line |
| Fisher Madsen `fishnsydney1` | ❓ woman, red chair | "My Spotify Wrapped was **messy**." Top song "Midnight Blue" by Lou Gramm (1980s). Top 3% Dua Lipa | 4.2–6.6, 9.7–13.2, 15.5–18.5 | Wide shot, so punch in about 150% |
| Fisher Madsen `fishnsydney2` | ❓ woman at desk | "Not surprised… I listen to Noah Kahan all the time." Top 3% Noah, **top 7% for the podcast *My Brother, My Brother and Me*, "which I listen to when I'm going to sleep"** | 5.0–14.3, 16.8–20.9, 24.7–34.7 | Wide, so punch in. Strong |
| Hannah Nazarenus `9715` | ❓ woman, pink hoodie | Drake, top 9%, "Over My Dead Body" | 2.6–5.1, 8.0–8.5, 10.3–11.8 | **Shows the Wrapped screen on her phone at about 5s**, which works as an insert |
| Izabell Escobar `5208` | **Effie**, senior, biology & psych | **Top 10% in "mystical ambience" because that's what she studies to** | 0–16.4 | Great character beat. 720p HDR, so watch sharpness |
| Jagger Hopkins `7432` | **Ethan Rask**, junior, CoJMC | Listening age 23 → 25 ("old 2000s music"). **0.7% for Remi Wolf**. Roommate has Apple Music and is "**jealous of seeing everybody's stories**" | 2.5–6.0, 11.0–23.8, 27.8–37.6, 55.4–58.8 | Standing by a bike rack outside. Light handheld shake (stabilized). 4K60 |
| Kal O'Bryant `7069` | ❓ man in beanie, outdoors | Top artist ANOTR (Dutch DJ duo), **top 0.1%**, **listening age 73** ("wouldn't expect that for a DJ"), **35,000 minutes** | 8.5–27.6, 33.9–42.2 | Handheld and close. The interviewer talks over him a lot, so take answers only |
| Kalen Krohn `jalenspotify` | **Jalen** ❓ surname (transcribed "Kroger") | Top 5: Malcolm Todd, Geese, ❓"Fake Me", Cameron Winter, Dijon. **Top 0.1% Dijon, "but he was my fifth, so that doesn't make any sense."** Age **72, "I was old."** | 7.0–11.5, 15.9–22.3, 25.3–27.4 | Clean and funny. Leaning on a stair rail |
| Mackenzie Evans `_124810` | ❓ blond man | Pink Floyd, "spacey and atmospheric", only listens in the car | 5.1–6.8, 17.1–20.7 | Lower priority. Long answers |
| Natalie Hill `0184` | **Alex Fernando** | **Four top-1% artists: George Ezra 0.05%, Luke Combs 0.5%, Billy Joel 0.5%** | 7.5–22.1 | **Big red Husker "N" behind him: best-branded shot.** 4K HDR |
| Noora Mohamed Jr `3176` | **Max Simonson** | "I don't know how Spotify works." Zach Bryan, **44,182 minutes**. **Holds his Wrapped up to camera at about 18s** | 5.1–9.4, 21.1–26.9 | Husker hoodie. Phone insert |
| Noora Mohamed Jr `3178` | **Richard Wilson** (faculty/staff?) | 28,253 min, top 12%, **listening age 43, "I'm not 43."** 200 genres, **"I'm all over the place"**, top genre Red Dirt Country | 12.0–21.5, 28.1–32.9, 35.4–42.1 | Framing drifts to sky, so reframe. Ignore transcript after 55s (Whisper hallucination) |
| Sophie Farrell `4625` | ❓ man in cap | **Chris Brown, "C. Breezy," bumping in the gym, top 0.5% fan** | 3.6–12.9, 27.4–31.1 | Fun energy. Warm interior |

**Transcription fixes for captions:** Hosier → Hozier · Lou Graham → Lou Gramm · Noah Conn → Noah Kahan · Remy Wolf → Remi Wolf · Zach Ryan → Zach Bryan · "another another" → ANOTR · Spotify Rap/Raft/rep → Wrapped · "Fake Me" → needs checking (unclear in audio).

---

## 2. Story structure (~90s)

The idea: **"Wrapped, by the numbers"**, a fast run of chapters that copies the Wrapped slideshow rhythm. Interviewer questions are cut and replaced by **chapter title cards**, so every second on screen is an answer.

| # | Time | Section | Content (clip → in–out) |
|---|---|---|---|
| 0 | 0:00–0:04 | **Cold open / hook** | Fisher1 "My Spotify Wrapped was… messy." (4.2–6.0) → smash cut to 3 rapid stat flashes: **0.05%** (Alex), **0.1%** (Jalen/Kal), **0.5%** (Sophie) |
| 1 | 0:04–0:07 | **Title card** | "WRAPPED 2026 · UNL" animated type over a gradient with a Husker-red accent |
| 2 | 0:07–0:27 | **Ch. 1 — TOP ARTIST** | Brandon "Hozier" (0.6–2.6) → Hannah "Drake" (2.6–5.1) + phone insert → Sophie "C. Breezy… bumping in the gym" (3.6–12.9, tightened) → Max "Zach Bryan" (21.1–23.5) + phone insert → Fisher2 "not surprised… Noah Kahan all the time" (5.0–14.3) |
| 3 | 0:27–0:38 | **Ch. 2 — TOP SONG** | Fisher1 "Midnight Blue by Lou Gramm, which came out in the 1980s" (9.7–13.2) → Brandon "In My Dreams… from *Anastasia* the Musical" (3.6–7.8) ← laugh beat, hold a moment |
| 4 | 0:38–0:58 | **Ch. 3 — TOP FAN** | Alex's run of percentages with a counter card per artist (10.1–22.1) → Jalen "0.1% for Dijon… but he was my fifth" (15.9–22.3) → Ethan "0.7 for Remi Wolf" (55.4–58.8) → Effie "top 10% in mystical ambience… when I study" (7.2–16.4) → Fisher2 "top 7% for a podcast… when I'm going to sleep" (24.7–34.7) |
| 5 | 0:58–1:12 | **Ch. 4 — LISTENING AGE** | Jalen "72. I was old." (25.3–27.4) → Kal "73… for a DJ" (21.5–27.6) → Richard "Puts me at 43. I'm not 43." (28.1–32.9) → Ethan "23 → 25, old 2000s music" (27.8–35.0) |
| 6 | 1:12–1:22 | **Ch. 5 — MINUTES** | Big count-up numbers: Kal **35,000** → Richard **28,253** → Max **44,182** (biggest last). Richard "200 genres… I'm all over the place" (35.4–42.1) |
| 7 | 1:22–1:30 | **Closer + CTA** | Ethan: roommate has Apple Music, "jealous of seeing everybody's stories" (11.0–23.8, trimmed) → end card: **"What was YOUR top artist? 👇"** |

Rough total: ~90s. If it runs long, cut first: Mackenzie (already out), Hannah's song, Ethan's age, then Fisher2's podcast line.

**B-roll / inserts:** phone screens from Hannah (~5s), Max (~18s), and Kal or Sophie where they hold the phone. Punch-ins with a quick zoom on stat reveals.

---

## 3. Graphics & text (HyperFrames)

- **Captions:** word-by-word, built from the Whisper word timestamps (with the corrections above). Bold sans, white with black stroke, active word highlighted in a single accent color. Placed in the lower-middle third, clear of the TikTok/Reels UI zones.
- **Chapter cards (0.8–1.2s):** full-screen gradient wipe with a big kinetic word ("TOP ARTIST", "TOP SONG", "TOP FAN", "LISTENING AGE", "MINUTES").
- **Stat stickers:** animated pills that pop in beside the speaker: "TOP 0.05%", "AGE 72", "44,182 MIN" with a count-up.
- **Lower thirds:** first name + year/major the first time each person appears (Effie and Ethan already gave theirs).
- **Look:** a Wrapped-*inspired* palette (bold gradients, chunky type, blobby shapes) with Husker red as the anchor color. **Don't use Spotify's logo or copy its exact Wrapped designs.** Say "Spotify Wrapped" in text, but keep the visuals our own.

## 4. Technical pipeline

1. `scripts/make_proxies.sh`: converts every clip to 1080×1920 / 30fps / SDR (tone-maps the iPhone HDR clips so the colors match).
2. Stabilize Ethan's clip (ffmpeg `deshake` plus a slight crop).
3. Reframe Richard (`3178`) and punch in on both Fisher clips.
4. Cut list → HyperFrames composition (`project/`): video track, caption track, graphics track.
5. Loudness-normalize the dialogue to about −14 LUFS. Duck the music under speech.
6. Render MP4, check it on a phone, then export captions as `.srt` as well.

## 5. Decisions needed from you

1. **Names:** who's on camera in the ❓ clips (Brandon's, both Fishers', Hannah's, Kal's, Mackenzie's, Sophie's), plus Jalen's surname. Should we show names at all?
2. **Music:** add a trending sound in-app on TikTok/IG (safest for copyright), or should I put in a royalty-free bed?
3. **Platform:** IG Reels, TikTok, or both? This affects safe zones and the length cap.
4. **Brand:** an account or logo to include (e.g. a CoJMC or class handle on the end card)?
5. **Jalen's top 5:** what is "Fake Me"?
