---
name: flowstone-reel-tierlist
description: FlowStone Agency (stoneflow.ro) TIER LIST reel - plans the ranking script and edits Codrin's raw Romanian talking-head clip (plus the screen recording of the TierMaker board he ranked on) into a finished 9:16 tier-list reel - a dark Apple-card S/A/B/C/D board with the logo-gradient hairline on the FlowStone navy plate, filled one tile at a time as he names each tool, real logos ripped from the recording, Codrin in a floating rounded card with his HEAD CUTOUT popping over the top edge, 2-3 word white captions with gradient keywords, one AI B-roll cutaway and a Romanian "Comentează KEYWORD" end card. Handles dual-source input (camera + OBS screen/mic) and multi-take raw footage. Use when Codrin says "/flowstone-reel-tierlist", "tier list", "fă un tier list", "clasament", "topul uneltelor", "rank these", "S tier A tier", or gives a talking-head clip plus a TierMaker screen recording. NOT for posting and NOT for long-form YouTube.
---

# FlowStone Reel Tier List

Adapted on 4 Oct 2026 from `albert-reel-tierlist` (the original is kept at `/Users/Codrin/albert-reel-tierlist`).
Same pipeline, board mechanics and lessons; what changed is the look (FlowStone navy, Apple dark cards, logo gradient),
the language (Romanian), the safe zones (CLAUDE.md), the transcriber (HyperFrames, Romanian) and the matte (HyperFrames
`remove-background` on CoreML instead of rembg). Validated end-to-end on a 4 s piece of `first.MP4` (2160x3840, 30 fps).

> `<skill>` = `/Users/Codrin/ReelEditor/.claude/skills/flowstone-reel-tierlist`. One project folder per reel:
> `/Users/Codrin/ReelEditor/content/YYYY-MM-DD-tierlist-<topic>/`. Never touch the source files.
> Python: `/Users/Codrin/ReelEditor/.venv/bin/python` (`$PY` below; it has Pillow + numpy, Homebrew python3 has not).
> Every path below is relative to the project root.

> **Two looks.** This skill's own pipeline gives the speaker card with the head popout. The look Codrin asks for by name
> („tabla sus, eu jos, ca la tier list-ul din 11 oct”) is the kit piece `/Users/Codrin/editare-video-ai/piese/ale-mele/tierlist.py`
> (board on the navy plate, video shifted down under it, kit captions on the chest, `social_cta` like/follow buttons).
> Worked example: `content/2026-10-27-tierlist-automatizari/` (27 Oct). The kit tools run on any folder, so the project
> stays in `content/`: `lucru/taie.py` (EDL → taiat.mp4 60 fps + voce.wav + taieturi.json), `lucru/transcript.py` (repaired
> words), `scenariu.json`, then from the kit folder `python3 procese/editare/compozitie.py <dir>` →
> `python3 <dir>/lucru/sunete_in_voce.py` → `python3 procese/editare/randeaza.py <dir>`. The piece's options (two icons,
> drawn glyphs, sub-line, recoil hook, rows lighting up, „Văzut” bubbles, pulses, „?” badge, row glow, face mode,
> hold height) are documented in its docstring; the vote CTA is `piese/ale-mele/camp_comentariu.py`.
> Short explainer scenes beside the tiles (a DM left on „Văzut” → „−1 client”, missed call → WhatsApp reply with ticks, chips
> that pop out of a tile, a Google review + reply, an „AI” post whose likes drop) are `piese/ale-mele/tier_explicatii.py`:
> Codrin asked for them on 23 Oct („animații scurte lângă ele, dacă tot explic ceva”). Plan them in the empty rows, never
> on a tile, and exit each before the next tile moves into that space.

**Why this format.** A tier list is the cleanest fit for the one-object rule: a board drawn empty and then filled gives
~20 authored stages for free, and the repeated move (a tile translating from a hold into its row) IS the signature
move. It is also a comment magnet: everyone disagrees with at least one verdict. Competitor proof (analysis of 3 Oct
2026): „Tu ce AI folosești?” 101K (@gabrielscorteanu), AI plans compared 61K (@baiatu.cu.aplicatii). Cadence: one tier
list every 1-2 weeks, as a series, not every week.


## 0. Plan the script first (CLAUDE.md: table first, build only after Codrin's „ok”)

**Topics that fit FlowStone** (business owners, not developers):
- AI-uri pentru firme (ChatGPT, Claude, Gemini, Copilot, Perplexity, Grok, Meta AI, DeepSeek)
- Unelte de automatizare (n8n, Make, Zapier, Power Automate, Claude Code)
- Platforme pentru site (Wix, WordPress, Shopify, Webflow, Squarespace, site custom)
- Chatboți pentru site (ce aveți voi vs. widgeturile gata făcute)
- Unelte AI pentru video / poze (Higgsfield, Veo, Sora, Midjourney, Canva AI)

**Script shape** (35-55 s, 6-8 tools; more tools = a longer, weaker reel):
1. Hook, one line, the topic + a promise of disagreement: „Am pus AI-urile pentru firme într-un tier list. Unul o să te supere.”
2. Per tool, two beats: the NAME (tile is picked up) and one concrete reason ending ON the verdict
   („…de aceea Copilot e în D.”). The verdict letter or the judging word („genial”, „slab”) closes its clause, so the
   tile lands on it.
3. The payoff tool last (the S that surprises).
4. CTA: „Scrie AI și îți trimit clasamentul complet” (keyword in capitals, no diacritics: AI, SITE, AUTO, PRET, BOT,
   CLAUDE). Link only in the DM, never on screen.

**Rules for the ranking:**
- Honest and reasoned: one real reason per tool, no invented benchmarks, prices or numbers. Anything stated as fact is
  checked on the vendor's site the day of filming.
- Never put a platform FlowStone SELLS (Google Ads, Meta Ads) in a bad tier, and never trash a client's tools.
- A genuinely empty tier stays empty: it reads as an honest ranking.
- FlowStone's own way (site custom, n8n) may win, but give it a reason a business owner understands (cost, control,
  speed), not „pentru că îl facem noi”.

**Plan table** (one row per beat): start/end once filmed, exact words, tile picked up / placed in which row, caption
keyword in gradient, SFX. Filming: camera + OBS (dual source) while he drags tiles on tiermaker.com, so the screen
recording gives both the logos and the ground-truth final board.


## The look

| | |
|---|---|
| Ground | FlowStone navy `#0B0F17` + soft logo light (cyan top-left, violet lower right) + faint glacier grid (`theme.py`) |
| Board panel | Apple dark card `#1C1C1E`, radius 14, gradient hairline (`fsedge`), five FLUSH rows split by `rgba(255,255,255,0.09)` |
| Tier ramp | S `#FF7F7F` · A `#FFBF7F` · B `#FFDF7F` · C `#FFFF7F` · D `#BFFF7F`, **navy ink letters** (the classic ramp is what makes it read as a tier list) |
| Tiles | `#2C2C2E`, 1px `rgba(255,255,255,0.17)`, radius 11, white label, the real app icon ripped from the recording |
| Speaker card | rounded 40, black drop shadow + soft gradient glow, gradient hairline, head popout over the top edge |
| Captions | Montserrat Black, white, 2-3 words at a time, keyword in the logo gradient (`CAP_GRAD`) |
| CTA | FlowStone tile, logo grid, Instagram (RO, dark) comment field „Adaugă un comentariu…” where the keyword sets in letter by letter in the gradient between „ ”, then the gradient hairline lights up |

FlowStone rules carried over from flowstone-reel-dark: no stamps, no eyebrows, no grey sub-lines, no labels slammed
over a scene. Real icons only (ripped, never redrawn).

### Standing preferences (inherited, do not re-litigate)
- **No header on the board.** Captions and audio carry the topic; the rows breathe at 121 px.
- **No rubber stamp.** The tile placement is the move.
- **No decorative underlines or accent dots on tiles.**
- **Keep a genuinely empty tier empty.**


## Layout (CLAUDE.md safe zones)

All numbers live in `scripts/layout.py` (edited PER PROJECT; values belong to the last reel built).

```
0     Reels/TikTok top overlay: nothing important above ~190
200   board panel top (.inner top 200, 936x605; gen.py BOARD_TOP)
805   board bottom
870   CAPTION_CY: 2-3 words, glyphs ~849..891
900   POP_TOP: the head strip drawn above the card edge starts here
~935  head-top at the median (POP 105 above the card)
1040  speaker card top (1000x840, to 1880)
1536  bottom fifth: only the speaker's body here, no text, no tiles
```
Captions sit at ~46% instead of the usual ~65% because in this format the face IS at 55-70%, and captions never
cover the face. Defaults: wide plate = cut scaled to 1000 wide (1000x1778), `VID_Y0 273` for `first.MP4` framing;
re-derive per project with `head_top.py`.

Board geometry (in the generator): `ROW_H 121`, `CHIP_W 108`, `TRACK_X = CHIP_W + 34`, `PILL_W` per tool,
`PILL_H 96`, `PILL_G 12`, hold point `(600, 3*ROW_H)` (right of centre, on the B/C boundary).


## Pipeline

### 1. Align the dual source (camera + OBS)
```bash
$PY <skill>/scripts/align_dual_source.py CAM.MP4 SCREEN.mov
ffmpeg -i CAM.MP4 -ss <offset> -i SCREEN.mov -map 0:v:0 -map 1:a:0 \
       -c:v copy -c:a aac -b:a 192k -shortest edit/master.mp4
```
**Ignore its drift warning** (see ERRORS); verify with long high-energy windows. If the camera audio is the good
one, skip the mux and use `CAM.MP4` as `edit/master.mp4`.

### 2. Transcribe the master (Romanian), and read the screen recording
```bash
$PY <skill>/scripts/transcribe_ro.py edit/master.mp4 edit/master_words.json
```
(Runs `npx hyperframes transcribe -m large-v3-turbo -l ro`; never the default small.en.) While it runs, screenshot the
FINAL state of the TierMaker board: that is the ground truth the reel ends on, not what he says mid-take.

### 3. Pick the takes and build the EDL
Raw tier-list footage is multi-take: the same verdict restated 3-4 times, false starts, direction to the editor.
Keep the last clean take of each clause; cut mid-sentence hesitations > 0.35 s (Codrin flags them). **Choose every cut
point with `speech_map.py`, never from the transcript**, with 0.06-0.10 s of air at each cut. Pauses glue onto the
next word in whisper: confirm starts with `ffmpeg -af silencedetect=noise=-35dB:d=0.25`.
```bash
$PY <skill>/scripts/speech_map.py edit/master.mp4 125.55 0.95 --hop 0.005
$PY <skill>/scripts/cutjoin.py edit/edl.json edit/cut.mp4
$PY <skill>/scripts/silence_keep.py edit/cut.mp4 edit/edl_sil.json -35
$PY <skill>/scripts/cutjoin.py edit/edl_sil.json edit/final.mp4
```
Both cut scripts render at `layout.FPS` (30).

### 4. Wide speaker plate + matte, frame-aligned
```bash
$PY <skill>/scripts/cutjoin_wide.py edit/edl.json edit/wide.mp4 "scale=1000:-2" edit/master.mp4
$PY <skill>/scripts/cutjoin_wide.py edit/edl_sil.json edit/final_wide.mp4 "null" edit/wide.mp4
$PY <skill>/scripts/matte.py edit/final_wide.mp4 edit/final.mp4 edit/final_matte.mp4
```
`matte.py` runs `hyperframes remove-background` (CoreML, ~9 fps at 1000x1778: ~2 min for a 50 s reel), extracts the
alpha into a grey matte and refuses to continue if cut / wide / matte frame counts differ. It keeps
`edit/final_matte.person.webm`: delete it after a re-cut to redo the slow step. **Lock the EDL first.**

### 5. Re-transcribe the cut, repair, measure
```bash
$PY <skill>/scripts/transcribe_ro.py edit/final.mp4 edit/raw.json
$PY <skill>/scripts/fix_transcript.py edit/raw.json edit/transcript.json edit/subs.json
$PY <skill>/scripts/head_top.py edit/final_matte.mp4 --fps 6
$PY <skill>/scripts/build_plates.py
```
Start `edit/subs.json` from `references/examples/subs-ro.json`. `fix_transcript.py` always fixes the brand names
(FlowStone, stoneflow.ro, Claude, Claude Code, SPV, ANAF, Codrin, ChatGPT, n8n); add per project the tool names it
mishears, the „AI” heard as „ei/ea” (context rules only, never a lone „ei”), and any lost diacritic (the same clip
came back once as „firmă”, once as „firma”). Never fold diacritics. Read `head_top.py`'s percentiles and set `VID_Y0`
off the p5/p10, not the absolute min.

### 6. Rip the logos
```bash
ffmpeg -ss <t> -i SCREEN.mov -frames:v 1 -q:v 1 frame.png
$PY <skill>/scripts/extract_marks.py frame.png cards/assets/marks marks-spec.json
```
Then **look at `cards/assets/marks/_contact.png`**. Spec: `references/examples/marks-spec-example.json`.

### 7. Author the cards
```bash
mkdir -p cards/assets && cp -R <skill>/assets/fonts <skill>/assets/logos cards/assets/
cp <skill>/references/examples/gen-tier-list.py cards/gen.py     # rewrite EXPECT, TOOLS, PILL_W, beats, CTA_WORD
cd cards && $PY gen.py ../edit/transcript.json
npx --yes hyperframes check .              # 0 errors before you render
npx --yes hyperframes snapshot . --at <a held tile>,<full board>,<CTA> --no-end --describe false
npx --yes hyperframes render . -o cards_all.mp4 -f 30 -q high
```
`EXPECT` guards every anchor word (Romanian words, with their diacritics). The template still holds Albert's „Best AI
for Research” anchors as the worked example of the beat sheet.

### 8-10. Captions, compose, SFX
```bash
CAP_GRAD="claude,chatgpt,gemini" $PY <skill>/scripts/captions.py edit/transcript.json edit/capt
$PY <skill>/scripts/compose.py project.json
$PY <skill>/scripts/sfx.py renders/v1.mp4 renders/FINAL.mp4 edit/transcript.json cues.json
```
`project.json` example: `references/examples/project-tierlist.json`. **No music in the render**: Codrin adds it
from the Instagram library when posting. Then wire the comment-to-DM automation on the CTA keyword
(flowstone-reel-dark step 8).


## The board, beat by beat

One long beat holds the board; a second holds the CTA. Per tool, exactly two moves:
- **`pick_up(key, t)`** on the word that NAMES it: the tile fades in already held large (1.45) at the hold point and
  `#rowsbg` dims to 0.45 so the held tile is clearly not placed yet.
- **`place(key, t)`** anchored so the translation LANDS on the verdict word (`t = verdict_time - duration` when the
  verdict ends its clause), `power3.inOut`, then a 0.22 wash of the tier colour across the row and a 1.07 chip pulse.

**SFX**: quiet `tick` on every landing (0.20), `whoosh` on the B-roll cut-in, `ding` when the CTA keyword completes;
anchored to word indices so they survive a re-cut. (Every full-screen caption click from flowstone-reel-dark does NOT
apply here: captions are small and constant.)

**B-roll**: one cutaway (Higgsfield, 5 s, 1080p, FlowStone navy/cyan-violet light in the prompt), over the most
filmable sentence mid-reel, starting ≥0.9 s after a tile lands. Never over the CTA, never over the face.

**CTA**: FlowStone tile, then the logo grid (staggered), then the comment field: placeholder clears, the keyword sets
in letter by letter in the gradient, „ ” bracket it, the gradient hairline lights up, one soft breath.


## Verification checklist

- [ ] Final board matches the real TierMaker screenshot exactly.
- [ ] Every Romanian word has its diacritics in the captions (ș ț ă â î); brand names spelled right.
- [ ] First word not clipped; opens ON the word (≤0.05 s lead).
- [ ] **Every drawn-out word survives its cut** (re-map the last word of each range at `--hop 0.005`).
- [ ] cut, wide and matte report the same frame count (`matte.py` checks it).
- [ ] Caption sync frame-exact via `select=eq(n\,N)` on a word boundary.
- [ ] Nothing important above y≈190 or in the bottom fifth; captions never on the face.
- [ ] No tile overlaps a rank chip; no held tile overlaps a placed tile; every label fits its tile.
- [ ] Peak ≤ −1 dB, mean ≈ −16 dB, `+faststart`; output length = the cut's length.
- [ ] Pull frames at the key moments (each landing, the CTA) and look at them before saying it is done (CLAUDE.md).


## ERRORS NOT TO REPEAT

| Error | Rule |
|---|---|
| **Whisper's word END is loose by ~0.3 s on a DRAWN-OUT word, and the cut beheads it** | A stressed long word is where whisper is least reliable. Re-map the last word of every range at `--hop 0.005` and cut on the NEXT word's stop closure rather than on whisper's boundary. |
| **Whisper silently DROPS a word across a hesitation** | If the envelope shows a speech block where the word should be, only the TRANSCRIPT is wrong: insert the word rather than re-cutting. |
| **HyperFrames transcribe defaults to `small.en`** | It wrecks Romanian. `transcribe_ro.py` always passes `-m large-v3-turbo -l ro`; never call it bare. |
| **Diacritics vary between passes** | The same 4 s came back once „firmă”, once „firma”. Read every caption group and add the fix to `subs.json`. |
| **`align_dual_source.py` cries DRIFT on a rock-solid constant offset** | Its short windows land on silence. Real drift is MONOTONIC: re-check with ~20 s high-energy windows before resampling. |
| **`-shortest` on the matte mux drops frames off the end** | The last frames render with no head cutout. `matte.py` muxes without it and checks all three frame counts. |
| **Native ffmpeg VP9 decoding drops the alpha of the remove-background WebM** | Name `-c:v libvpx-vp9` BEFORE `-i` (as `matte.py` does) or ffmpeg's built-in VP9 decoder loses the alpha plane. |
| **`VID_Y0` off the ABSOLUTE min head-top costs dead space for the whole reel** | Pin to p5/p10 when the min sits in one short stretch; `head_top.py` will then say COLLIDES against the min: expected. |
| **A CSS `transform` initial state FIGHTS a GSAP tween** | Never set an initial transform in CSS for something a tween animates: hide the GROUP (`opacity:0`) and let the tween own the transform. |
| **A fixed tile width truncates long labels** | `PILL_W` is per tool (200 „Grok” … 292 „NotebookLM”); rows lay out cumulatively. |
| **A held tile parked at the rows' centre reads as ALREADY PLACED** | Hold on a BOUNDARY between rows and right of the slot-0 column (600, 3*ROW_H); held tiles get a heavier shadow. |
| **The tile gutter needs ~34 px, not 12** | At 12 the tile's shadow darkened the rank chip and read as overlapping. |
| **Light text on the pale B/C tier chips fails contrast** | The ramp needs navy ink letters. `hyperframes check` flags the S chip only during the hold-dim (rows at 0.45): that one is deliberate. |
| **Captions and cards outlive the cut** | Captions run to the last word + 0.3 s; `compose.py` now cuts the output to the cut's own length. |
| **A number split from its unit** („PIERDEA 3” / „ORE”) | `captions.py` never closes a group on a numeral; a group may then hold 4 words. |
| **Re-matting before the edit is final** | The matte is the slowest step: lock the EDL (with a drawn-out-word pass) before `matte.py`, or delete the `.person.webm` and redo it. |
| **He says the LETTER before the thing** („În S vom avea răspunsul la mesaje”) | The verdict can't close the move. Pick the tile up on the letter (its row flashes, `clipeste`) and land it on the thing's name. Say so in the plan. |
| **The hold point sits on a tile the hook already parked in C** | Held tiles covered the C tile for the whole reel. When C (or B) is filled early, hold lower (`tinut_y` 4.6, over the empty D) and check every hold frame. |
| **Whisper on the cut glues pauses onto the next word and puts words across a cut** („Te” before the cut, „pierdut” over the pause) | Re-map every anchor word with `speech_map.py --hop 0.01` on voce.wav and fix the times in the transcript before composing; never anchor on raw whisper. |
| **`?query` image URLs come out broken in `hyperframes snapshot`** | Snapshots can't be trusted with them. Give a logo used twice its own file (`instagram-b.png`) instead of a query string. |
| **Several `tl.set`/`fromTo` on one element's opacity fail the kit's order test** (blinking cursor) | Use ONE `fromTo` with `repeat` + `yoyo` + `steps(1)`, and start the element at `opacity:0` in CSS so a forward and a shuffled pass agree. |
| **Redrawing brand logos instead of ripping them** | A 100 px crop downscaled looks better than an approximation. Use `extract_marks.py`, keep each icon's own background, always pair the mark with the name in type. |


## Retro (mandatory)

When the reel is delivered, say honestly what went well and what went badly, then update this skill: a repeatable
technical error becomes a row above, a new card or motion becomes a beat note, a Codrin preference goes in
„Standing preferences”.
