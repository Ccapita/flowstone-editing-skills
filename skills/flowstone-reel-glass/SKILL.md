---
name: flowstone-reel-glass
description: FlowStone Agency (stoneflow.ro) reel editor, fast "glass" variant - turns ONE raw Romanian talking-head clip into a split 9:16 reel (face in the bottom half, animated HTML/GSAP schemas on the FlowStone navy plate with the logo gradient in the top half), one-word karaoke captions with gradient payoff words, SFX, music and 1-2 Higgsfield AI B-roll cutaways. Use when Codrin says "/flowstone-reel-glass", "reel rapid", "reel split", "reel cu scheme", "varianta glass", "fă-mi un reel simplu/rapid", or wants a quick high-volume FlowStone reel. For the premium full-screen Apple-UI reels (physical hooks, recreated UI, gates) use flowstone-reel-dark instead. NOT for posting and NOT for long-form YouTube.
---

# FlowStone Reel Glass (split reel on the FlowStone navy plate)

Copy of `famous-reel-editor` (the green-glass "Ambra" pipeline), rebranded for **FlowStone Agency** on 3 Oct 2026.
Same pipeline, scripts and lessons; what changed is the look, the language and the content rules
(section **FlowStone brand** below, read it first). Turn ONE raw vertical talking-head clip into a finished 9:16 reel:
Codrin in the bottom half, animated schemas in the top half, karaoke one-word captions, music, SFX and by default
**1–2 AI B-roll cutaways** generated with the Higgsfield MCP.

> `<skill>` = `/Users/Codrin/ReelEditor/.claude/skills/flowstone-reel-glass`. Work inside one project folder per reel:
> `/Users/Codrin/ReelEditor/content/YYYY-MM-DD-<topic>-glass/`. Never touch the source files in Downloads.
> Python: `/Users/Codrin/ReelEditor/.venv/bin/python` (has Pillow/requests/numpy; the Homebrew python3 has no Pillow).
> The ElevenLabs key is NOT stored in this skill: `transcribe.py` reads it from `~/.claude/skills/famous-reel-editor/.env`
> (or `ELEVENLABS_API_KEY`). Use the same key for the SFX API calls.

## FlowStone brand (Oct 2026, overrides the "Style" section where they differ)
- **Theme lives in `scripts/fs_theme.py`.** `gen.py` and every `references/examples/gen-*.py` import it; put `{FS_CSS}`
  last in `<style>` and `{SVG_DEFS}` right after `<body>`. Change colours there, not per card.
- **Ground:** FlowStone navy `#0B0F17` with soft logo light (cyan top-left, violet lower right), never pure black.
- **Accent:** glacier `#5ED3E6` (`A`) for single-colour details (dots, arrows, small units).
- **Logo gradient** cyan `#19E4F8` → blue `#3C6CF0` → violet `#8828DE` (`GRAD`, SVG `url(#fsg)`) on: card edges
  (class `fsedge`), graphs going up, meters, the highlighted calendar day, payoff keywords (class `fsg`; `.kw` is gradient
  by default). White stays the text colour. Red `#ff5470` stays for "lost / expensive / the rival" (graphs going down).
- **Logo:** `assets/logos/flowstone.png` = the mountain mark on its white app tile (the mark is navy: never put
  `assets/brand/flowstone-mark.png` straight on the dark plate). Card `fshero` pops the tile + "FlowStone" on the name.
  Full lockup for an end card: `assets/brand/flowstone-logo-lockup.png`.
- **Captions:** Montserrat Black has every Romanian glyph (Ș Ț Ă Â Î verified). Payoff words are drawn in the logo
  gradient: `CAP_GRAD="automat,non-stop" /Users/Codrin/ReelEditor/.venv/bin/python <skill>/scripts/captions.py ...` or `"color":"grad"` on the word in
  `*_cap.json`. One or two per reel, on the payoff, not on every keyword.
- **No stamps, no labels, no eyebrows** (rules 32 and 24 of flowstone-reel-dark, Codrin keeps them): never slam a word
  over a scene (IMPOSSIBLE, 60 SECONDS, GONE, FREE…), no small caps line above a title, no grey sub-line under it.
  `eb()` in `gen.py` returns nothing and `comstep` has no stamp. The examples in `references/` still contain stamp and
  eyebrow cards from the original skill: copy the motion, drop the stamp/eyebrow. A real interface's own copy
  (WhatsApp bubble, a real button) is fine.
- **Romanian:** transcribers default to `--language ro`. `norm()` (in fs_theme) folds diacritics so triggers like
  "în fiecare zi" match even when the transcript drops a diacritic. Fix the brand in the caption JSON
  ("Flow Stone", "Flostone" → `FlowStone`; site `stoneflow.ro`) and restore missing diacritics ("si" → "și").
  Numbers on screen in Romanian format with `num_ro()`: `1.500 lei`, `3,5%`.
- **Content facts:** what FlowStone sells and every price comes from stoneflow.ro scraped the day of the reel
  (presentation sites, online stores, custom platforms, AI automations n8n/Make/Zapier, chatbots). No invented numbers.
- **CTA:** the spoken keyword in capitals without diacritics (`SITE`, `AUTO`, `PRET`, `BOT`) as a gradient `.kw`; no link
  chip. The link goes in the DM (comment-to-DM automation, see flowstone-reel-dark step 8).
- **Hook:** never shoot or break a platform FlowStone sells (Google Ads, Meta Ads); use a generic object for the idea.
- **B-roll prompts:** "dark navy environment, cyan-to-violet rim light (#19E4F8 → #8828DE)" instead of the single green light.
- **Music:** Codrin picks the song; `assets/bg-music.m4a` is only a placeholder from the original skill (say so in the report).
- **Language of the report:** Romanian, short.

## Stack
- **Transcriber check first (3 Oct 2026):** the ElevenLabs key in `~/.claude/skills/famous-reel-editor/.env` returned
  **401 invalid_api_key** (Scribe AND the SFX API are down until Codrin replaces it). Working fallback with the same JSON shape:
  **Fish Audio** via the dark skill, key in `ReelEditor/.env` (free auth check: `.venv/bin/python <dark>/scripts/fish_audio.py`):
  `/Users/Codrin/ReelEditor/.venv/bin/python /Users/Codrin/ReelEditor/.claude/skills/flowstone-reel-dark/scripts/transcribe.py <file> --edit-dir <dir> --language ro`
  → `<dir>/transcripts/<stem>.json`. Fish leaves ~10% of words **zero-width** (start==end) and sometimes puts a pause
  inside the previous word: repair the times on the cut's 10 ms RMS map before captions (`references/examples/fix_words-claude10.py`).
  Fish garbles fast Romanian phrases differently on every pass: transcribe the raw, raw slices and slowed slices (`atempo=0.85`)
  and settle each doubtful phrase against the teleprompter text. Torch is NOT installed, so the MMS_FA aligner fallback is unavailable.
- `scripts/transcribe.py` for TRANSCRIPTION (ElevenLabs Scribe, word-level timestamps — tightest word boundaries, best for the one-word karaoke captions). **This is the DEFAULT transcriber — the API key is preconfigured in this skill's `.env`, no setup needed.** Alternatives with the SAME CLI + output shape: `scripts/transcribe_groq.py` (Groq API whisper-large-v3, needs `GROQ_API_KEY`, near-free and very fast) and `scripts/transcribe_local.py` (free local Whisper, offline, slowest). Whisper-based timings (groq/local) are slightly looser than Scribe — expect an occasional extra caption-sync fix round. For the CUT use `scripts/cutjoin.py` (NOT a generic renderer: see ERRORS).
- `hyperframes` (via `npx hyperframes render`) to render the HTML/GSAP cards. `npx` fetches it on first use; needs Node.js.
- `ffmpeg` for composition + music. **Local ffmpeg usually has no libass** → subtitles are baked with PIL (captions.py), NOT with `subtitles=`.
- Caption font: Montserrat (bundled at `assets/fonts/Montserrat-VariableFont_wght.ttf`, weight 900). captions.py finds it automatically.
- Bundled assets: `assets/logos/` (whatsapp, claude, openai, github), `assets/bg-music.m4a` (default background track — swap it for your own with `MUSIC=/path/to/track.m4a`).
- **Higgsfield MCP** for AI-generated B-roll (Seedance 2.0, image-to-video / text-to-video). Deferred tools — load via ToolSearch before calling (search "higgsfield generate_video media_upload jobs_wait", or `select:` the `mcp__…__generate_video`, `media_upload`, `media_confirm`, `jobs_wait`, `job_display`, `balance` tools of the Higgsfield server; the server-name prefix varies per session).

## Pipeline (run in order, inside one project folder, e.g. `~/reels/<name>/`)

0. **Read the "FlowStone brand" section above.** Scrape stoneflow.ro if the script names a service or a price.
0b. **If you were given a reference reel (IG/TikTok link)**: study it FIRST (see "Replicate a reference reel"). Download, make a contact-sheet, sample the accent color → copy its layout and rhythm, NOT its palette (the FlowStone theme stays).
1. **If the RAW is LANDSCAPE** (e.g. 4K 16:9): pre-crop to vertical 1080x1920 centered on the face, then work on `edit/raw9.mp4`:
   `ffmpeg -i <raw.MP4> -vf "crop=1215:2160:<x>:0,scale=1080:1920" -c:v libx264 -crf 18 -c:a aac edit/raw9.mp4`
   (1215 = 2160*9/16; tune `<x>` by extracting a frame and centering the face; for a 3840-wide source `x≈1293`).
2. **Transcribe the RAW**: `/Users/Codrin/ReelEditor/.venv/bin/python <skill>/scripts/transcribe.py <raw> --edit-dir edit --language ro --num-speakers 1`
   (Romanian is the default; or `scripts/transcribe_groq.py` / `scripts/transcribe_local.py` with the same args.)
3. **Read the transcript word-by-word** (`edit/transcripts/*.json`, print indices+times). Raw clips are often **multi-take with spoken director's notes** ("put a clip of…", "ok so…", "show the bit where…"). Those must NOT end up in the voiceover. **Hand-pick the CLEAN take of every sentence** and build an EDL of KEEP-ranges (the final narration), discarding repetitions, false starts, and director's notes.
4. **Write the EDL** by hand (list of `ranges` with start/end of the good takes) — exact shape: `{"sources":{"src":"<abs path>"},"ranges":[{"start":a,"end":b},...]}` (the top-level key is `sources`, a dict — NOT `source`; cutjoin.py KeyErrors otherwise). `make_edl.py` is fine ONLY for single-take raws; for multi-take, build the keep-list manually. **EXTEND each `end` by +0.2/0.4s** to include the word release + a breath (otherwise you clip it). If the transcriber collapses a multi-take zone into ONE very long "word" (e.g. a 4s blob), that's a red flag: inspect that window with `silencedetect`, SPLIT keeping the clean take and dropping the blob in the middle.
5. **Cut**: `/Users/Codrin/ReelEditor/.venv/bin/python <skill>/scripts/cutjoin.py edit/edl.json edit/cut.mp4` (extract+concatenate, native resolution, no OOM).
6. **Trim residual silences** (CRITICAL): `/Users/Codrin/ReelEditor/.venv/bin/python <skill>/scripts/silence_keep.py edit/cut.mp4 edit/edl_sil.json` (defaults: -40dB / MIN 0.35 / PAD 0.12, protects the last word; for a very punchy short add `... -40 0.30`) → `/Users/Codrin/ReelEditor/.venv/bin/python <skill>/scripts/cutjoin.py edit/edl_sil.json edit/cutF.mp4`. **NEVER -30/-32dB**: it eats the soft word releases. Afterwards, CHECK the gaps in the re-transcribed cut: a `gap = start - prev_end` > 0.30s between two sentences = a pause to tighten.
7. **RE-TRANSCRIBE the final cut** (exact sync): `/Users/Codrin/ReelEditor/.venv/bin/python <skill>/scripts/transcribe.py edit/cutF.mp4 --edit-dir edit/tF --language ro --num-speakers 1`. Then **VERIFY no word is clipped**: the transcriber AUTO-COMPLETES cut words (it prints "output" even if the file only contains "out"). Signs of a clip: a word whose `end` exceeds the file duration, sentences that "jump", a vanishing last word. If you find one → extend that range's `end` in the EDL and re-cut. **Do NOT trust the transcript text alone.**
8. **Author the BEATS** in `cards/gen.py` (copy from `<skill>/scripts/gen.py`, or from one of the example generators in `references/examples/`) by reading `edit/tF/transcripts/cutF.json`. Each card has a `trigger` = the word/phrase it MUST appear on. Cards are **contiguous**. Timing rule: a beat lasts as long as its sentence; if you need a multi-stage sequence (logo→price→strike) anchor the stages to DIFFERENT words and finish BEFORE the beat's last word (otherwise the exit clips it).
9. **Project assets**: `mkdir -p cards/assets/logos cards/assets/fonts && cp <skill>/assets/logos/* cards/assets/logos/ && cp <skill>/assets/fonts/*.ttf cards/assets/fonts/` (includes `flowstone.png`; the font is loaded by `@font-face` in `gen.py` — Montserrat is NOT installed on this Mac, so without the copy the cards silently render in Helvetica). Missing logos: find them on svgl, GitHub org avatars, or the brand CDN. For real screenshots (e.g. an A/B comparison of two pages) resize them into `cards/assets/` and show them inside a browser-frame.
10. **Generate + render cards**: `cd cards && /Users/Codrin/ReelEditor/.venv/bin/python gen.py ../edit/tF/transcripts/cutF.json && npx --yes hyperframes render . -o cards_all.mp4`
11. **Patch transcriber errors + Subtitles**: the transcriber mangles names/terms ("Claude"→"Cloud", etc.); patch the JSON in `cutF_cap.json` (substitute on the "text" field) and generate: `/Users/Codrin/ReelEditor/.venv/bin/python <skill>/scripts/captions.py edit/tF/transcripts/cutF_cap.json edit/capt 12 92` (last arg = font size; ~92 default, long words like AUTOMATICALLY at 100 fall off-frame). captions.py already has a **soft shadow** (readable over bright B-roll, no hard stroke). The card triggers stay on the ORIGINAL transcript.
12. **B-roll (default: 1–2 AI cutaways per reel)**: unless the user said "no B-roll" or supplied their own clips, generate 1–2 B-roll cutaways with the **Higgsfield MCP** and overlay them in the top band — see the "AI B-roll via Higgsfield" section. Pick the windows from the FINAL transcript (`edit/tF`), kick off generation right after the EDL is final (it takes 1–3 min — run it in parallel with card rendering), download the MP4s into `broll/`. User-supplied clips follow the same compositing rules ("User B-roll in the top band").
13. **Compose + music**: `bash <skill>/scripts/compose.sh edit/cutF.mp4 cards/cards_all.mp4 edit/capt renders/<name>-FINAL.mp4 <crop_y>`. For a head-and-shoulders crop (already-vertical source) crop_y varies per clip (~120-300; c0886 needed 300; Codrin's phone setup, 1080x1828 .mov, needed **590**). ALWAYS tune it on test frames (`scale=1080:-2,crop=1080:1056:0:$cy` at 3-4 values, contact-sheet them) so the face sits in the UPPER part of the lower band — "too far down" was real user feedback. compose puts the voice at dialog level (loudnorm) and music at 6% (`MUSIC_VOL=...` to change it, `MUSIC=...` to swap the track) and adds `+faststart`.
   With B-roll present, compose with the overlay chain from `references/examples/compose-broll.sh` (extra `-i broll/*.mp4` inputs + black-band cover + `enable='between(t,A,B)'` overlays) instead of plain compose.sh.
14. **Self-evaluate**: extract a frame (`ffmpeg -ss T -i ...`) of each schema, build a contact-sheet (PIL or `tile`) and COMPARE against the reference reels BEFORE showing it. Show only if it's decent. **Always also check**: first word (not clipped), last word + subtitle (not clipped), subtitles readable over every B-roll, beat-to-beat transitions with no flash, **A/V sync** (`ffprobe` video stream duration ~= audio, drift < 1 frame) and **subtitle == spoken word** (sample 3-4 points at mid/end: the caption must match the transcript, see the desync error).
15. **Retro + self-learning** (MANDATORY, see section below): when the reel is done, say what went well and what went badly, and update THIS skill with the lessons.

## Style (original skill; colours are now the FlowStone theme above)
- 9:16, talking-head in the bottom ~55% (overlay y=864), top band 0-864 black for the schemas.
- **FlowStone theme on every video** (`fs_theme.py`): navy plate, glacier accent, logo gradient for edges/graphs/payoffs. Red #ff5470 for "no/lost/expensive", grey #8b93a3 for the "neutral competitor". Do not re-theme per video.
- Subtitles: Montserrat **Black**, white (payoff words in the logo gradient), UPPERCASE, **ONE word**, **no black outline**, at the edge with the video (CY=700 + overlay y=78). Font ~100px (parametric in captions.py).
- Decorative layer ALWAYS on: rising particles, streaks, a breathing glow, a scrolling grid → the top band is never empty/static.
- Big schemas that FILL the band (keyword ~112px, numbers ~200px, tall graphs).
- **LESS TEXT on cards** (user preference, Aug 2026): cards carry the VISUAL — a big logo, one word, an icon, a graph. No explanatory sublines ("THE FREE X ALTERNATIVE"), no price pills, no eyebrow+title+chip stacks unless each element earns its place. The voiceover + captions carry the words; if a card needs a sentence to make sense, redesign it. Hooks especially: one visual + at most one word.

## Sound effects (default ON since the yoom reel — user asked for them)
Layer SFX under the card animations after compose. **While the ElevenLabs key is invalid, use the bundled kit `assets/sfx/`**
(pop, whoosh-snap, thud, caption-mouse-down click; mixed in the same audio pass as voice + music, see
`references/examples/compose-claude10.py`). Otherwise generate them with the **ElevenLabs sound-generation API** (same `ELEVENLABS_API_KEY` as transcription): `POST https://api.elevenlabs.io/v1/sound-generation` with `{"text": <prompt>, "duration_seconds": D, "prompt_influence": 0.4}` → mp3. **Min duration 0.5s** (0.4 → HTTP 400). Standard kit (cache in `sfx/`): shatter (glass crack, 1.5s), whoosh (1.0), pop (soft UI pop, 0.6), ding (success, 0.8), boom (cinematic impact, 1.0), stamp (rubber-stamp slam, 0.8), tick (soft click, 0.5).
Cue map = one (file, time, volume) per animation hit: slams/logos → boom 0.4, shatters → shatter 0.5, pill/tile pops → pop 0.25-0.3, morphs/transitions → whoosh 0.35, stamps → stamp 0.45, calendar/counter steps → tick 0.22, CTA/link reveals → ding 0.35. Time the cue at the tween START (a hair before the visual lands feels right for shatters).
Mix with ffmpeg over the composed render, video untouched: each cue `[n:a]volume=V,adelay=ms|ms[sn]`, then `[0:a][s1]..[sN]amix=inputs=N+1:normalize=0:duration=first,alimiter=limit=0.891:level=false[aout]`, `-map 0:v -c:v copy`. **alimiter needs `level=false`** — its auto-level default re-boosts the mix to 0dB (clipping); with it, peaks cap at -1dB and the voice stays at dialog level. Verify with `volumedetect` (max ≤ -1dB).

## Replicate a reference reel strictly („strict”, „exact cum e editat”)
When Codrin says to follow a reference exactly (10 nov, @jackroberts___ DffCRViIf_V → REA reel), copy the EDITING, keep the brand:
- **Rhythm and modes 1:1:** count the reference's scene cuts (`select='gt(scene,0.25)',showinfo`), map every one to a spoken phrase,
  same mode order (split / full / face). ~2 s per change.
- **Hard cuts** between modes (no slides), a **hard seam** (y 960) with a 2 px dark line, face framed like the reference
  (split: head top at the seam, s≈1,45 · face: eyes ~y 790, s≈1,6).
- **Captions like the reference:** 1–3 words, sentence case as spoken, Montserrat 800 ~64 px, white on a grey translucent rounded
  box; on the seam in split, y 1250 in full and face. 1–2 gradient words only.
- **Palette stays navy** (ask once: Codrin chose navy over the reference's pastel). The reference's soft pastel blobs become 3–4
  large blurred cyan/blue/violet blobs drifting on the navy plate; the reference's single accent colour becomes the logo gradient.
- **No B-roll** if the reference has none. Real brands only where the reference shows them as tools (Claude, OpenCode, model
  logos from `@lobehub/icons-static-svg`); never imply analysing an app you may not analyse (generic app tiles instead).
- Generator + compositor: `references/examples/gen-rea-glass.py`, `compose-rea-modes.py`.

## Replicate a reference reel (when you're given a link)
1. **Download**: `yt-dlp -o ref.%(ext)s "<reel url>"` (IG/TikTok ok).
2. **Study it closely**: contact-sheet at 2fps with ffmpeg `tile` (`ffmpeg -ss A -t 15 -i ref.mp4 -vf "fps=2,scale=216:384,tile=5x6:padding=4:color=black" sheetA.jpg`) and READ it. Extract: layout (where the talking-head sits, where the schemas go), the VOCABULARY of schemas used (terminal? grid? versus? count-up? command-bar?), the rhythm (how often the graphic changes), the subtitle style.
3. **Sample the accent**: extract a frame with a vivid color and read the bright pixels (PIL) → set A/AB in gen.py.
4. **Map** your beats onto the schemas observed in the reference. Do NOT copy the reference's text: use YOUR content.

## Schema vocabulary
Implemented in the `gen.py` template: intro-plane · stat+count-up · self-drawing line graph (down=red / up=green) · CRM contacts · checklist · calendar · step-by-step compare · iPhone reveal · WhatsApp dark chat + logo · template message ([name]/[place] highlighted) · vertical flow · CTA meter.

**Ready-made cards (copy-paste CODE in `references/card-snippets.md`)**: staged hook with logo · TERMINAL that types (typewriter) · per-word pill + result · numbered blocks 1-2-3-4 · before/after swap · skilltitle (badge+name+chip) · bigstat pop · colored-word CTA. **Complete working generator**: `references/examples/gen-reel1-skills.py` (all these cards + B-roll in `references/examples/compose-broll.sh`). Copy the card you need, don't rewrite it.

**Cards added in reel2 (in `references/examples/gen-reel2-claude.py`, ORANGE accent)**: **claudehero** (big logo + wordmark + sub, logo pops on its word) · **asciiwin** (mac window typing an ASCII WIREFRAME, e.g. a landing page: nav/hero/CTA/features/footer, typewriter via `textContent` on `<pre>`) · **staged terminal** (typed `/command` + lines appearing after: the model's questions, or scan + ⚠ vulnerability + ✓ done) · **mdfile** (markdown file viewer, `#`/`##`/`li`/`tx` lines revealed in stagger, filename tab + MD badge) · **githubcard** (big logo + top + chip, logo pops on the word) · **risinggraph** (exponential curve that draws itself + stamp) · **triple-pulse hooks** (giant word scale-punch + expanding ring on EACH repetition, for rhetorical triads "X, X, X") · **twopill** (two stacked pills entering on their word). For `<` `>` tags inside the typewriter use `json.dumps(string)` to embed the JS string safely.

**Wider palette to vary (don't limit yourself to the schemas above):** see `references/animation-library.md` — bar chart, gauge/donut, heatmap, star rating, code-diff, terminal, table, map+pin, odometer, carousel, timeline, toast, etc. `references/style.md` has the base catalog + the reference-reel URLs.

## AI B-roll via Higgsfield (default: 1–2 per reel)
A standard IG reel gets **1–2 AI-generated B-roll cutaways** by default. Skip only if the user says "no B-roll", supplies their own clips for every visual moment, or the reel is <20s with wall-to-wall cards. They live in the top band over the cards, same compositing as user B-roll (next section).

**1. Pick the windows (from the FINAL transcript, `edit/tF`)**
- Choose 1–2 sentences that describe something **concrete and filmable** ("I sit down and build it", "clients calling", "working late on the laptop") — not abstract claims or numbers (those belong to cards/schemas).
- NEVER over the hook (first ~2s, the hook card owns it) and NEVER over the CTA.
- Window = the sentence's word times, 2–4s each. Space the two B-rolls apart (e.g. one ~1/3 in, one ~2/3 in), never back-to-back.

**2. Generate (Higgsfield MCP — never local AI tools)**
- Load the deferred Higgsfield tools via ToolSearch first (see Stack).
- **Identity B-roll** (the creator doing the action — preferred when a photo of the user is available or one can be grabbed from a clean raw frame): upload the photo with `media_upload` → `curl --upload-file` to the returned URL → `media_confirm` (`type: "image"`), then `generate_video` with `model: "seedance_2_0"`, the photo as `medias: [{value: <media_id>, role: "image"}]` (role `image`, NOT `start_image` — more dynamic motion), `duration: 10`, `aspect_ratio: "16:9"`, `resolution: "1080p"`.
- **Generic B-roll** (scene without the creator): same call, no media, text-to-video. For a 2–3 s window ask for
  `duration: 5`, `aspect_ratio: "4:3"` (closest to the 1080x864 band, less crop than 16:9), `generate_audio: false`:
  45 credits at 1080p (claude-10 reel, a phone glowing on a nightstand at dawn: one take, usable as is).
- **Prompt recipe**: `<scene/action>, dark navy moody environment, cyan-to-violet rim light (#19E4F8 to #8828DE), cinematic shallow depth of field, slow dolly/slider move, 35mm texture, identity preserved.` Dark/moody is mandatory — the B-roll must blend into the black band and keep the white subtitle readable (bright footage = illegible captions).
- Optionally preflight cost with `get_cost: true` once. Poll with `jobs_wait`/`sync: true`; generation takes 1–3 min, so **fire the jobs right after the EDL is final and render cards while you wait** — don't block the pipeline. If still pending, `ScheduleWakeup` 120s+, never busy-poll.
- Download each result MP4 into `broll/` (`curl -L -o broll/<name>.mp4 "<url>"`).

**3. Trim + place**
- The 10s generation covers a 2–4s window: pick the **best-motion 2–4s slice** (scrub a contact-sheet, `fps=2,tile`) and use `trim=START:END` in the overlay chain — don't just take 0:DUR.
- Composite exactly like user B-roll (next section): full-bleed `scale=-2:864,crop=1080:864`, black-band cover under the window, `enable='between(t,A,B)'`. Full chain: `references/examples/compose-broll.sh`.
- Self-eval extra checks: subtitle readable over the B-roll, no card flash at the window edges, the footage actually matches the spoken sentence (AI B-roll that contradicts the voiceover is worse than none — regenerate or drop it).

## User B-roll in the top band (over the face)
Sometimes you'll get clips (a screen-recording of a site, a report, a list) to show "over the face" while talking about them. They go in the top band (0-864), in their time window, ON TOP of the cards.
- **Map the windows** to the words (e.g. report on "report", site on "website", list on "skills"). Each window = `enable='between(t,A,B)'`.
- **Cover the card** underneath with a black-band for the whole B-roll window (`color=black:s=1080x864` overlay with `enable`), extended to the START of the next beat (so the card doesn't reappear at the edges).
- **Framing**: landscape/screen clip → full-bleed `scale=-2:864,crop=1080:864` (fills the band, no letterbox); portrait clip (a document) → `scale=-2:824` centered. Dark B-roll blends into the black; for bright ones rely on the subtitle shadow.
- **Clip timing**: `[N:v]trim=0:DUR,setpts=PTS-STARTPTS,fps=25,scale=...,setpts=PTS+A/TB[bv]` then `overlay` with enable in the window. Full example: `references/examples/compose-broll.sh`.

## ERRORS NOT TO REPEAT (learned the hard way)
| Error | Rule |
|--------|--------|
| Card = text inside a box | NO. Use **schemas/graphs/summary phrases**. The WORDS are carried by the subtitles; the cards carry the VISUAL. |
| Boxes that pulse on every word | NEVER per-word pop-scale on the cards. Movement = snappy entrances + continuous decorative layer + self-drawing graphs. |
| Sync computed on paper | It accumulates drift. **ALWAYS re-transcribe the final cut** and anchor cards+subtitles to the real word times. |
| Trimming only word-gaps | Leaves 0.6-1.1s silences. ALWAYS run `silence_keep.py` (silencedetect on the audio). |
| Graphics only at the top | Fill the whole top band + animated decorative layer. |
| Black outline on subtitles | Clean white only, no stroke. |
| Sparse cards (1 every 5s) | Cards **contiguous**, one always present, each on the word that triggers it. |
| "you-plural / everyone" subtitles | Use singular second person consistently (the creator's voice). |
| Showing half-baked versions | Self-evaluate on frames vs reference; come back only if it's decent. |
| **Keeping director's notes in the voiceover** | Raws are multi-take with spoken notes ("put a clip", "ok so"). Hand-pick the clean take of each sentence (keep-EDL), drop the rest. |
| **A generic renderer for the cut** | A renderer that resolves the source path relative to the EDL folder (→ `edit/edit/...`) and forces `scale=1920` will OOM on many segments. Use `cutjoin.py`. |
| **Music too loud** | Old default 0.15 covered the voice. compose now: voice loudnorm -16, music 0.06. Measure levels (`volumedetect`) if the voice was recorded low. |
| **File won't open (QuickTime/IG)** | Needs `+faststart` (moov atom up front). Already in compose.sh; if you remux by hand: `ffmpeg -i in.mp4 -c copy -movflags +faststart out.mp4`. |
| **Subtitles with transcriber typos** | Patch "Cloud"→"Claude" etc. in the CAPTION JSON before generating (card triggers stay on the original transcript). |
| **Multi-stage sequence in a short beat** | Logo→price→strike won't fit if the trigger is the last word. Anchor stages to different words and close before the beat exit. |
| **Clipping words (THE MOST EXPENSIVE)** | At -30dB the silence-trimmer eats soft tails → "output"→"out" etc., 3 rounds of fixes. Rule: silence_keep defaults (-40dB, last word protected) + extended EDL `end`s + **VERIFY the cut's AUDIO**, NOT the transcript alone (it auto-completes cut words). |
| **find() grabs the FIRST occurrence** | A word that occurs earlier (e.g. in the hook AND the next sentence) starts the beat on the wrong occurrence (animation too early). Use `find_after(trig, after)` to anchor to the right one. |
| **White subtitle on white B-roll** | A bright screen-recording (a site) + white subtitle = illegible. captions.py now has the soft shadow; also send bright B-roll full-bleed so the subtitle sits at the dark bottom edge. |
| **TextPlugin for the typewriter** | TextPlugin writes to innerHTML → eats tags like `<role>` (parses them as HTML). To type text with `<` `>` use a tween on a counter + `textContent=val.slice(0,n)`. |
| **Count-up in a tiny beat** | A count-up from 0 to 91,000 in 0.9s is unreadable: if the beat lasts <1.2s, POP the final number (scale-in), no counting. |
| **Card under the B-roll reappearing at the edges** | When a B-roll covers a card in its window, the faded card can flash 1-2 frames when the B-roll detaches. Cover with a black-band (`enable=between`) up to the start of the next beat, not just to the end of the B-roll. |
| **Dupes/false-starts hidden in one long word** | The RAW transcriber collapses repeated takes into ONE long word (a 2s "save" hiding a repeated phrase; an "I'll ma--" before "I'll make"). They only show up by re-transcribing the cut: after cutF, SCAN the transcript for consecutive duplicate phrases and micro-truncations (`ma--`, `us--`), then `silencedetect` the original window to find the split, divide the range dropping the dupe, re-cut. Dropping director's notes from the RAW isn't enough. |
| **A/V desync that grows mid/late clip** | Concat-COPY of AAC segments (old `cutjoin.py`: `concat -c copy`) accumulates encoder priming per segment → audio drifts from video, visible after ~40s (mouth not aligned, so subtitles aren't either). FIX: `cutjoin.py` now JOINS segments with the **concat FILTER** (`[0:v][0:a]...concat=n=N:v=1:a=1`), which re-decodes and concatenates decoded streams → sample-accurate sync. Runs on short segments, no OOM. Verify: `ffprobe` video stream duration ~= audio (drift < 1 frame). |
| **A logo SVG that was broken** | github.svg once had `viewBox 0 0 1024 1024` but path coords 0-16 → invisible. Verify ALL logos on a black background before rendering: no fill = black-on-black. A `currentColor` logo (e.g. openai.svg) loaded via `<img>` = BLACK: bake `fill="#fff"`. |
| **Inter-sentence pauses too long (short not punchy)** | Old `silence_keep.py` default (MIN 0.5, PAD 0.16) left 0.3-0.5s pauses → "too much pause" feedback. Default now MIN **0.35**, PAD_AFTER **0.12** (word tails still protected by -40dB + PAD_LAST 0.45). For a very punchy short pass `MIN 0.30`. After the cut CHECK the gaps in the transcript (`gap = start - prev_end`): if >0.30s between two sentences, tighten. |
| **Key visual entering on the LAST word** | The main element of a card anchored to the beat's last word leaves the card half-empty for 2-3s and "appears late". Anchor the key visual EARLY in the beat (one of the first words or `s+0.2`), not the last; keep it present for the whole beat. |
| **User image with window chrome "baked" in** | Screenshots of windows have the light window border INSIDE the PNG: on a black band it makes an ugly edge. Detect the frame via PIL (bbox of non-cream pixels) and CROP the inside; then on black add an **accent border** via CSS (`border:4px solid {A}`) to separate the dark logo from the black. |
| **Spoken triplets repeated identically** | If the RAW repeats the SAME sentence 3 times ("use hooks, use hooks, use hooks") you usually want to keep ONE in the cut (the cleanest/most emphatic take), not all three. Different from content rule-of-three (lists/numbers): keep those. When in doubt, one. |
| **A bare number stat = sterile** | A big static number ("1000+ HOURS") is flat. Make it a VISUAL: a curve/area that draws itself (svg path + gradient + glow) with the number popping at the peak. Applies to hours/percentages/counts. |
| **"Landscape" source that's actually vertical** | ffprobe can report 1920x1080 while a rotation side_data makes the clip VERTICAL (phone/camera metadata; ffmpeg auto-rotates on decode). Extract a frame and LOOK at it before pre-cropping — a needless crop=1215:2160 here would have failed/mangled. If the frame is portrait, skip step 1 entirely. |
| **silence_keep finds 0 silences (noisy room)** | With a noise floor above -40dB, silence_keep's default threshold detects nothing and long emphasis pauses (0.5-1.1s) survive. Diagnose with `silencedetect=n=-35dB:d=0.35`, then hand-write a tight keep-EDL on the cut (pad ~0.15s around each detected window, protect word tails) and re-cut + re-transcribe. Don't blindly lower silence_keep to -30/-32 (eats releases). |
| **Word-index anchors without a guard** | Anchoring cards to word INDICES is precise but one miscounted index desyncs a beat silently. Put an `EXPECT={idx:"word"}` assert block at the top of gen.py that verifies every anchor word before building the timeline — it catches off-by-ones at generation time instead of in the rendered video. |
| **npx hyperframes ETARGET flake** | npm registry can transiently 404 the latest hyperframes version ("No matching version found"). The package is already in the npx cache: run it directly via `find ~/.npm/_npx -name hyperframes -type d` → `<that>/node_modules/.bin/hyperframes render ...`. |
| **CTA beat empty before its trigger word** | A CTA's key visual (e.g. COMMENT "SKILLS") legitimately MUST anchor late (on the spoken trigger), so the "anchor key visual early" rule can't apply — but that left the c0886 CTA card as an empty bordered box for ~3s. Fix: fill the beat's FRONT with secondary visuals that echo the sentence (skill pills popping on "this skill" / "all my skills"), then dim them (opacity 0.35) when the key visual pops. A beat may never show >1s of empty card; if the hero must wait, stage supporting elements first. |
| **Retake hidden in CONTINUOUS speech (no silence to split on)** | A >2s "word" blob can hide a retake even when silencedetect at -30dB shows NO gap (speaker restarted without pausing). silencedetect can't find the split. FIX: **slice-transcribe** — extract a ±2s window around the blob (`ffmpeg -ss A -t D`) and run the transcriber on the slice alone; whisper re-resolves the hidden words and exposes the dupe ("use this specific front end— / because Claude is now going to use this specific front-end design skill"). Iterate with narrower slices to pin the clean take's start. c0886 needed 3 slices to find that the clean take restarts at "Because". AND assume the blob may hide MORE takes than you found: c0886's "specific" blob hid a THIRD take ("because Claude is now going…" spoken 3×), so the first fix still shipped a dupe. After re-cutting, **slice-transcribe the spliced region of the FINAL cut** (±2s around every splice point) to prove the dupe is gone — the full-pass transcript re-hid the surviving dupe inside a loose neighboring word, so it alone proves nothing. |
| **Noisy room: -35dB is the working middle** | c0886 (same room as the "0 silences" lesson): silence_keep default -40 found 0, but `silence_keep.py cut.mp4 out.json -35 0.35` worked perfectly (7 removed, no clipped words). Before hand-writing a keep-EDL, try -35 explicitly; only -30/-32 eats releases. |
| **Zero-width words in the caption JSON** | After splice-heavy cuts, whisper can emit a word with start==end (e.g. 'specific' 26.64-26.64) and push the neighbor late — the caption flashes 0 frames / desyncs. Scan the final transcript for `end-start==0` and hand-repair those times in `*_cap.json` (estimate from neighbors + speech map). Audio may be fine (verify with silencedetect: no real gap) — it's purely a caption-timing repair. |
| **transcribe_groq.py serves a stale cached transcript after a re-cut** | It caches by filename: re-rendering `cutF.mp4` and re-running the transcriber returns "cached: cutF.json" — the OLD transcript — so the clipped-word verification silently passes against stale words. After ANY re-cut, `rm -rf` the edit-dir (or the transcripts json) before re-transcribing, and check the tool didn't print "cached". |
| **Scribe collapses a hyphenated phrase into ONE mega-word** | ElevenLabs Scribe can emit a spoken phrase as a single hyphenated "word" (e.g. "know-everything-about-me", 24 chars, ~1s) — as a one-word karaoke caption it overflows the frame. Scan the final transcript for words >14 chars containing 2+ hyphens; in `*_cap.json` split them into their component words with evenly-interpolated times across the original window. Card triggers can keep the original mega-word (it's a fine anchor). |
| **Identity B-roll drifts wardrobe mid-clip** | Seedance identity B-roll can silently change wardrobe partway through the 10s (shortvid: the cap disappears after ~5s while the talking head wears one). When scrubbing the contact-sheet for the best slice, ALSO check wardrobe/identity consistency vs the talking head (hat, glasses, clothing) and slice only from the consistent region. |
| **Hook "before" visual waits for its trigger word** | In a "from this to this" hook, anchoring the BEFORE visual to the first "this" leaves the opening ~1.3s of the reel with an empty top band — the worst second to be empty (c0886 feedback: "show bad website first"). Rule: the BEFORE state of any before/after hook is on screen from t=0 (frame 1), with only a small scale-punch on its trigger word; the swap to AFTER stays on its word. Also make the swap sequential, not a crossfade: old exits fully (fast, ~0.16s, ending at the trigger) before/as the new pops, or both are semi-visible for several frames. |
| **transcribe.py serves a STALE cached transcript after a re-cut** | The transcriber caches by output filename (`cached: cutF.json`). If you re-cut the same filename (new EDL, same `cutF.mp4`) — or a previous session worked in the same project folder — it silently returns the OLD cut's words: timings past EOF, wrong takes. Whenever ffmpeg re-writes a file you're about to transcribe, `rm` the cached `<name>.json` first; treat any `cached:` message after a re-cut as a bug. Symptom that catches it: transcript words ending later than the file's duration. |
| **`.fsedge` broke absolute layouts** | `FS_CSS` sets `.fsedge:not(.inner):not(.innerfull){position:relative}` and comes last, so an absolutely positioned card with the gradient edge (a window, a meter, a doc) dropped into the flow. Add class `abs` to it: `FS_CSS` now has `.fsedge.abs{position:absolute !important}`. |
| **Two files for one clip** | The .mp3 Codrin sends next to the .mov can be just the .mov's own audio. Cross-correlate the two envelopes (numpy, 10 ms) and compare `volumedetect`: corr 0.9999 + same level = identical, work from the .mov alone. Only a different mic needs muxing. |
| **Window card half empty** | A fixed-height window (top/bottom pinned) with 3 short lines leaves 300 px of empty card. Let the window size to its content (`bottom:auto`) and raise the text size (offer draft 48 px), and start a CTA box centred, then slide it up when its second element arrives. |
| **Fixed-height card overflowing onto the caption** | The CTA guide card had `height:370px` but title + 3 rows needed ~456 px: the third row hung out under the card edge and onto the caption (Codrin: "un pic nasol"). Never give a content card a fixed height: `height:auto`, then add up padding + rows + gaps and keep the bottom ≤ ~720 px (the caption starts at ~778). Check the frame where the card is FULL (last row in), not just its entrance. |
| **Stumble mid-sentence („m-am blocat”)** | Re-voice ONLY the broken phrase with Fish TTS, zero-shot clone from a clean 12 s slice of the same take: `scripts/fish_tts.py <ref.wav> "<ref text>" "<phrase>" out.wav s2.1-pro 3` (needs `ormsgpack` in the venv). Make 3 takes, check each with whisper AND Fish ASR, splice into the cut with -61 dB room tone, +1.5 dB to match the camera voice, and cover the whole phrase with a FULL card (no lips). Keep the real voice for the words around it: the TTS mangled „întâi” (î/â), so never re-voice more than the stumble. Send Codrin an in-context mp3 to pick a take. |
| **Whisper timings drift on a long RO file** | `hyperframes transcribe` on the full 51 s raw drifted up to 3 s by the end. Transcribe each cut SEGMENT separately (`edit/_segs/sNN`) and offset by the real segment video durations (concat pads audio to video): exact to the frame. |
| **GSAP in HyperFrames: `tl.call` and class swaps** | Seek-by-frame rendering does not fire `tl.call` reliably and GSAP 3 has no `className`. Swap states with two spans and `tl.set(display)`; ripples/bursts whose FROM state is visible need `immediateRender:false`. |
| **★ missing in Montserrat (PIL)** | Montserrat has no ★: PIL draws a box. Draw the star as a polygon. |
| **„Pauze scurte care se simt” (round 2 of the recenzii reel)** | Codrin feels 0,15–0,3 s gaps, even at sentence ends. Before v1, scan the cut for silent runs (< -42 dB, 10 ms RMS) ≥ 0,10 s and cut each to ~0,03 s of tail + 0,02 s before the onset, frame-aligned (`references/examples/tighten-recenzii.py`: maps words/EDL and writes every join). He says sentence-initial function words SOFTLY (~-38 dB: „și”, „La”, „Dacă”), so never treat a -34 dB plateau as a pause. Hide every face-visible join by alternating zoom 1,0 / 1,07, and apply the same zoom to the hook matte. |
| **Typed question breaking at a hyphen** | "n-am" wrapped as "n-" / "am". Put an explicit `\n` in the typed string (`white-space:pre-wrap`) at a natural break. |
| **The filming did not follow the script** | 13 Oct (ChatGPT reel): the live test put FlowStone on place 1 and Codrin improvised other 3 steps and another CTA promise. Transcribe FIRST, diff against the script, re-plan on the spoken words, and say which script parts no longer apply (here: variants A/B and the whole DM). Never build cards from the script table. |
| **Whisper text differs per pass („chat GPT”, „filmata”, „e-cogito”, „Te firma”)** | Don't patch each pass with a FIX map. Write the spoken text once (`CANON`) and take only the TIMES from whisper through a char-level `difflib` alignment of the normalized strings: `references/examples/make_words-canon.py`. Re-cuts and re-transcriptions then need no new fixes. |
| **Breaths between sentences survive the -42 dB scan** | A 0,3 s inhale before „Acum” sat at -37…-41 dB, so the < -42 dB silence scan kept it (pause felt like 0,5 s). Scan < -34 dB runs ≥ 0,18 s and read the 10 ms profile with the >4 kHz energy share: noisy (hf > 0,3) = breath, cut it; voiced (hf < 0,15) at -38 = a soft word („Al”), keep it. |
| **A later `fromTo` squashes an element from frame 0** | `fromTo` renders its FROM state at build time: a chip swap tween `{rotationX:80}` at 46 s showed the chip squashed from 44 s. Every `fromTo` that is not the element's first tween needs `immediateRender:false` (`ir=False`). |
| **Hidden inline elements still take space** | Chips hidden with `opacity:0` (inline-block) pushed the typed cursor far right before they popped. Hide inline pieces with `display:none` and `tl.set(display)` at the pop time. |
| **Caption in the wrong lane at a mode change** | A chunk allowed to run 0,05 s past its mode drew the split caption (y 858) on the forehead in face mode, and during face→split / split→full slides the caption sat over the moving face. End every chunk at its mode end, and hold captions for the first ~0,24 s of a split after face and ~0,22 s of a full after split (`compose-chatgpt-modes.py`). |
| **Card id that clashes with the background layer** | The invoice stack was `id="stk2"`; the background streaks are `#stk0-3` (also `#pt0-21`, `#grid`, `#glow`, `#bgz`), so the streak tween slid the whole stack across the screen (15 oct SPV reel). Never reuse those ids in a card; grep the generated index.html for duplicate ids before rendering. |
| **Deleting one spoken word mid-phrase** | Codrin asked to drop „când” from „ce am de plată, când și până când”. Whisper's word times and an eyeballed RMS read were both 0,3 s off (the „ce” affricate looked like a fricative). What worked: slice-transcribe the raw from several start points to bracket the word (`23.80→` still had „când”, `23.99→` started with „și”), then build 3-4 frame-aligned candidate splices and keep the one BOTH whisper and Fish read as the clean phrase. |
| **`hyperframes transcribe` output path** | `-o` only names an SRT/VTT sidecar; the word JSON goes to `<-d dir>/transcript.json`. Use `-d edit/hf_raw` (one dir per file/slice), never `-o`. |
| **Retake hidden by the full-pass whisper (19 oct, absență reel)** | The full 55 s pass printed one clean sentence, but Codrin had said „Eu, de exemplu, am scris: salutare”, stopped, said „Nu” and restarted; whisper merged both takes into shifted word times. Transcribing the RAW in chunks of ≤ 8 s split at sure silences (`references/examples/chunk_tr-absenta.py`) printed the phrase twice. Do this chunked pass on every raw BEFORE writing the EDL, not only slices of suspicious blobs. |
| **Face anchor guessed from a thumbnail** | FY (eyes y in the 1080x1920 cut) was guessed at 1000; the real value was ~930, so face mode sat higher than planned. Measure eyes / head top / chin on a full-res frame with a 100 px grid before setting FACE_S / FACE_AY / CROP and before placing wall graphics. |
| **Typing that ends after the mode switch** | The last typed character („.”) landed 0,07 s after the switch to face mode. Finish every typewriter at least 0,1 s before the beat ends; give the last word a short type time. |
| **Dashed SVG path that "draws itself" is visible from frame 1** | A path with `stroke-dasharray:18 12` (or `0.02 0.012`) ignores the `dashoffset 1→0` reveal: the dashes are already there. Keep the dashed path static and reveal it through a `<mask>` whose own path has `pathLength=1`, `stroke-dasharray:1` and the tweened `strokeDashoffset` (10 nov, REA reel, card 11). |
| **GSAP `scale` tween wipes an inline `transform:scale()`** | `enter()` (scale 0.97→1) on an element styled `transform:scale(0.86)` drops it back to full size. Tween straight to the intended scale (`0.84→0.86`) or wrap the element. |
| **Zoomed face looks soft** | Face/split zooms of 1,45–1,6 from the 1080 cut blur. Cut a second, video-only copy at 1440x2560 with the same EDL (`references/examples/cut_hq-rea.py`) and let the compositor read it (box coords × 1440/1080). Same frame count as cutF (1013/1013). |
| **Caption flashing 0,04 s in the wrong lane** | „Alegi” started 0,04 s before a mode switch snapped to a join, so its chunk lived 0,04 s in the full lane. The compositor now prints `WARN short caption` for any chunk < 0,2 s: fix that word's onset on the RMS map (or move the switch) before the full render. |
| **Firecrawl out of credits** | Public facts still come with plain `curl`: the GitHub API for stars/licence (`api.github.com/search/repositories?q=…`, `repos/<owner>/<name>`), raw README from `raw.githubusercontent.com`, and the price page HTML stripped with a regex. |
| **cutHQ shorter than cutF (lip drift)** | 16 nov, conectori reel: `cut_hq-rea.py` (video-only concat) gave 1895 frames, cutF 1899. The concat FILTER on video+audio pads video at joins where a segment's audio runs longer, so a video-only HQ concat drifts up to 4 frames by the end. Build cutHQ with each HQ segment's video + the matching `_segs` audio, then `anullsink` the audio: `references/examples/cut_hq-conectori.py`. Always compare `nb_read_packets` of both before composing (≤ 1 frame). |
| **Mode switch snapped AFTER the word started** | `snap(T(i)-0.04)` to a join up to 0,1 s away moved three switches past their word's onset, so „Și” / „Practic” flashed 0,05 s in the old lane. Use `min(snap(T(i) - 0.04), T(i) - 0.02)`: a switch may move earlier to a join, never later than the word. |
| **Firecrawl out of credits, need a real site in the reel** | Screenshot the live site with Chrome headless (`"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --hide-scrollbars --window-size=1440,2200 --screenshot=out.png URL`), crop nav + hero with PIL, and read the real colours / fonts from the page CSS with curl (`--font-display`, `--font-sans`, hex counts) and headings from the HTML. Logos: `unpkg.com/@lobehub/icons-static-svg@latest/icons/<name>-color.svg` (jsdelivr with a pinned old version returned 503) and the svgl API (`api.svgl.app?search=<brand>` → `svgl.app/library/<x>.svg`); recolour black parts to white for the navy plate and test them all on a dark sheet. |
| **Overlay chips on FACE mode** | Face mode hides the cards, so a „1 · Perplexity” pill must be drawn by compose.py. Render it as HTML with Chrome headless `--default-background-color=00000000` → transparent PNG, pop it in under the caption (y 1420), from „Numărul” to the end of that face mode (`edit/pills.json` written by gen.py). |

## Self-learning (MANDATORY at the end of a reel)
Lessons go into THIS copy (`<skill>`), not into the global famous-reel-editor.
The goal is to **one-shot** the reel. Every edit must make the skill better. When the reel is delivered and approved (or after the last feedback round):
1. **Honest retro in chat**: in brief, say **what went well** and **what went badly** in THIS reel (where you cut it, which bugs, how many rounds, what you should have anticipated). No self-praise: the useful part is the error.
2. **Distill the lesson into a rule**: if the error is repeatable, update this skill WITHOUT asking:
   - recurring technical error → a row in the **ERRORS NOT TO REPEAT** table + a fix in the right script (`silence_keep.py`, `captions.py`, `gen.py`, ...).
   - new technique/animation requested → an entry in `references/animation-library.md` (with the snippet) and in the **Schema vocabulary**.
   - a style/content preference → in the Style section or the notes.
3. **Update the examples**: add the new project's generator to `references/examples/` so the next reel starts from a better reference.
Over time the errors table + the animation-library get rich enough to do it all on the first try. Every feedback not repeated twice = a skill converging to one-shot.

## Notes
- `hyperframes render` outputs `yuv420p` (no alpha): that's why cards run on a black band and get cropped (0-864). Fine, because the top band is already black.
- yt-dlp for downloading YouTube audio/music needs **deno** + an up-to-date yt-dlp (else 403). For reference IG reels yt-dlp works directly.
- Reference reels (study these for the look): instagram DYu6wymj8Vu, DYBv913x2IV, DYZs9FiDIii, DZpZb6-jAYv (green/tech). DZ4sE1RlGT- (**orange Claude**: terminal, contribution-grid, versus, stopwatch count-up, command-bar).
- Working example generators are in `references/examples/`:
  - `gen-reel1-skills.py` (**green, 4 skills**: staged hook LOGO→stamp, count-up + 4 numbered blocks anchored with `find_after`, skilltitle 01-04, per-word pills with emoji + result, **TYPEWRITER terminal** messy→clean, bigstat pop "91,000+", colored-word CTA. **3 user B-roll clips in the top band** → `compose-broll.sh`. Example of the anti-clipping pipeline.).
  - `gen-c0886-website.py` (**orange, "bad→good website in 60s"**: hookswap card with two full HTML browser-frame website MOCKUPS — garish 2009 bad site visible from frame 1, sequential swap to dark linear-style good site on the second "this", 60-SECONDS stamp + Claude pill staged on their words; skilltitle, staged terminal `/frontend-design`, promptcard typewriter + LINEAR badge (#5e6ad2), DON'T STOP keyword, giant ENTER key with press-bounce, claudecard + FULL REDESIGN stamp, CTA pills→dim→COMMENT "SKILLS". 1 identity B-roll via Higgsfield seedance over "makeover" sentence. Lessons: slice-transcribe found a no-pause retake; -35dB silence pass; zero-width caption word repaired.).
  - `gen-recenzii-glass.py` + `compose-recenzii-modes.py` (**10 Oct 2026, „40 de proiecte, 3 recenzii”**, three modes face/split/full in one
    PIL compositor: hook text in Playfair Display Italic BEHIND Codrin via `hyperframes remove-background` matte, live Google review counter
    top-left, agent map with 5 nodes lighting per spoken step, WhatsApp phone with review link → Google sheet, 5★ review + typed owner reply,
    1★ review → „Așteaptă aprobarea” → lock-screen notification → chat buttons → call screen (Fish VO under it), n8n toggle Inactive→Active,
    calendar flipping 30 days, IG comment sheet typing the CTA, like + follow. Split seam y=910, captions 2–3 words at 858 / 1250 / 1395.)
  - `gen-chatgpt-glass.py` + `compose-chatgpt-modes.py` + `make_words-canon.py` (**13 Oct 2026, „Te recomandă ChatGPT?”**, 4K vertical
    source, 30 fps, face/split/full): hook = dark ChatGPT window typing the REAL question from frame 1 → send → „Searching the web” →
    blurred answer skeleton; the REAL screen recording painted by compose into a light browser window (sped up 6,6→12,8 s, panned to
    the list, progressive gradient ring drawn around „1. FlowStone Agency”); Google bar → ChatGPT bubble; numbered gradient badges 1-2-3
    over a stoneflow.ro hero with markers, real portfolio thumbnails + real Google review, real sitemap.xml lines with lastmod highlight,
    indexable-page checks + real robots.txt (OAI-SearchBot typed, Allow, ClaudeBot/PerplexityBot lighting on „alte AI”), Chrome incognito
    window with ChatGPT logged out + Search chip toggling, question template whose chips flip to [tipul firmei tale]/[orașul tău],
    dashed „? Firma ta” slot in the answer list, IG comment sheet typing CHATGPT → „1. Firma ta” row. Mode switches snap to jump cuts.)
  - `gen-spv-glass.py` + `compose-spv-modes.py` (**15 oct 2026, „Facturile din SPV”**, 4K vertical, 30 fps, face/split/full; the face
    mode is zoomed 1.15 with the eyes at y 840 so the chin clears the 1250 caption lane; captions broken by hand with a `BREAKS` index
    list): WhatsApp hook from frame 1 (3 bubbles at 0 / 0,5 / 1 s, red app badge 1→2→3 with a burst + window shake), alarm 07:00 ringing
    → mail notification landing, **split-flap counters** (stacked digit spans toggled with `tl.set(display)` + a scaleY flick and a
    dark top-half flash per step), **n8n canvas on two rows** (backward bezier connection, green node checks, flowing `pathLength=1`
    dash, „12 items” label, receipts flying out of the SPV node), **invoice scan** (gradient scan line, field boxes, AI badge) → mini
    invoices flying into Contabilitate / Achiziții folders with count badges, **summary mail table** (supplier + amount blurred,
    amount column marker, due-date chips lighting in gradient), chat closure + Fluent figure with steaming coffee, CTA mini system →
    „Firma ta” → IG comments typing SPV → DM notification with the real DM text.
  - `gen-absenta-glass.py` + `compose-absenta-modes.py` (**19 oct 2026, „Mesajul de absență din WhatsApp Business”, tutorial**, 4K vertical,
    30 fps, face/split/full). New: **wall layer behind Codrin on every face beat**: gen.py writes a second, transparent composition
    (`wall/index.html`, rendered `--format png-sequence`) and compose.py stacks plate → face video → wall PNG → the person again with the
    `hyperframes remove-background` matte of the whole cut (`seg/person.mov`, ~6 min on CoreML for 1465 frames), same geometry for
    video and matte; giant green unread badge „4” + „DE ASEARĂ” dipping behind the head, grey ticks, stopwatch stopping on 00:34, chat
    bubbles stacking on the wall. **Recreated iPhone WhatsApp Business screens** when no screen recording exists (home → Chaturi →
    Setări → Instrumente pentru afaceri → Mesaj de absență → iOS switch → Programează list → editor + keyboard), driven by a touch dot
    (`tapat`: glide, press, ripple, row flash) and iOS push transitions; **word-synced typewriter** (keyframes [time, chars] per spoken
    word, read with `tl.time()` in onUpdate); one stopwatch tween shared by both compositions; WhatsApp bot chat with blue ticks,
    reply buttons, day chips with a gradient overlay; CTA mini chat → IG comments typing BOT → DM.
  - `gen-rea-glass.py` + `compose-rea-modes.py` + `cut_hq-rea.py` + `plan_cut-rea.py` + `mix-rea.py` (**10 nov 2026, „Claude refuză REA”**,
    strict copy of @jackroberts___ DffCRViIf_V, 4K vertical, 30 fps, 16 modes split/full/face with hard cuts): Claude Code window
    refusing (progress bar turns red, refusal typed), **pixel-letter logo** helper `pixel_word()` (5x7 bitmaps, gradient by x, drop
    stagger + sparks) + GitHub stars odometer (real count via the GitHub API), generic app tiles + scan band, striped barrier with a
    gradient wire drawn in 4 word-anchored segments, OpenCode wordmark rebuilt from the site SVG + terminal + typed price/licence rows,
    model carousel behind a fixed gradient frame (lobehub icons), cartridge sliding into a device, booking-app window that
    **deconstructs** into rotated piece cards, `/models` highlight moving to DeepSeek + price chip, cursor + corner brackets + shield,
    dashed flow arc revealed through a mask + rule chips, code file with a highlight band, pixel-grid build → working widget,
    gradient wipe plain → branded, files flying to a DeepSeek server, client card blocked by a red ⊘, big gradient „REA” in face mode.
  - `gen-conectori-glass.py` + `compose-conectori-modes.py` + `cut_hq-conectori.py` (**16 nov 2026, „5 conectori Claude”**, after
    @david_knowsai DesH3mKRmC4: split on every explanation, face on „Numărul X” with a pill under the caption, 15 hard-cut modes, 63 s):
    **hub** (Claude tile + 5 numbered dashed slots on a pentagon, gradient spokes drawn per logo, slot 5 = „?” + lock with a spinning
    conic ring = the open loop, reused later to unlock Composio), Claude Settings › Connectors row with a toggle tapped by a cursor,
    search card with pulse rings, chat typing a question → tool row with spinner → skeleton answer → source chips, **real site scrape**
    (Chrome screenshot of stoneflow.ro + Firecrawl chip + scan line, window shrinks left, markdown of the real headings, real palette
    swatches + real font names, 3 site cards with checks), **PostHog replay** (cursor + yellow magnifier following it, rage-click ripples,
    shaking button, red error bar → funnel bars, last bar red + ↘), **Playwright** permission card („Allow once” tapped) → browser form
    filled field by field with the site's own placeholders + step list with checks, **Composio fan-out** (8 app tiles + curved spokes all
    at once) → „one by one” progress list vs one switch that checks every row, IG comment sheet typing the CTA word → DM banner.
  - `gen-claude10-glass.py` (**FlowStone navy, "Îl folosești la 10%", 10 beats, first reel built on fs_theme**: hook Claude logo
    + 10-cell meter filling to 10% with a synced counter, 1-2-3 blocks wired to a Claude tile, Gmail + Calendar tiles filling dashed
    slots with gradient connector lines, Claude chat window typing a question → 3 answer rows, folder "Firma mea" with PDF/XLS files
    bouncing in, offer draft with [client]/[preț] highlights, day schedule with a 07:00 task chip + weekday dots lighting up, analog
    clock spinning to 07:00 + report doc, CTA box centred → slides up for a guide card whose copy icons flip to ✓, final Claude +
    CRM + Facturi diagram → FlowStone tile with a DM badge. EXPECT index-guard; `@font-face` Montserrat. Companions:
    `compose-claude10.py` (B-roll window + 50 SFX cues in one pass) and `fix_words-claude10.py` (Fish zero-width repair + caption text).).
  - `gen-shortvid-15skills.py` (**orange, "15 skills in 60s" rapid-fire listicle**: hook logo+giant 15+stamp, 14 fast skill cards (numbadge 01-14 + name + 15-dot progress bar that fills), FAVORITE badge card, 3-line staged terminal ✗error→⟳fixing→✓fixed under an identity B-roll window, CTA pills→dim→COMMENT "SKILLS". EXPECT index-guard on all anchors; beats as short as 1.1s work with badge-pop + name-slide only.).
  - `gen-reel2-claude.py` (**orange Claude, "Claude Code tricks"**: 14 beats, landscape 4K source → raw9. New cards: claudehero, asciiwin, staged terminal + questions, staged terminal + vulnerability, mdfile, githubcard, risinggraph, triple-pulse hooks, twopill. Lesson: a dupe + a false-start hidden inside long RAW words, found only by re-transcribing the cut. caption font 84 for long words. crop_y=40 head-and-shoulders.).
