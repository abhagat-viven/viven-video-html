---
name: narrated-film
description: How this repo builds and iterates a voiced HTML product film (TwinCafe / Viven) from brief to shareable link. Use whenever starting a new film folder, writing or changing a storyboard, adding or retiming a scene, re-recording voiceover with ElevenLabs, applying a round of feedback, exporting captions or a voice track, checking a film in a headless browser, or publishing a film or storyboard as an Artifact for review. Also use when drawing TwinCafe Spaces product UI in a film (composer, private chat, practice-interview flow, call screen, attempt results with criteria), or when adding a music bed or sound effects. Also use for "new scene", "change the script", "the voice sounds robotic", "make the transition smoother", "share a link for feedback", or "give me the voiceover timestamps". Use with the motion-grammar skill (how things move) and viven-video-production (brand and Screen Studio rules).
---

# Narrated film: how we work

One film = one folder. The film is a single `index.html` that plays itself in real time, voiced by
ElevenLabs clips, timed from one JSON file. It is recorded in Screen Studio or shared as a link.
Everything here was learned on real rounds of feedback; follow it unless the user says otherwise.

**Reference builds** (newest first; copy from the closest one, never start from blank):
- `spaces-film/`: Placement Spaces for students (Dec 2026, ~2:45). It is the latest engine:
  music bed, per-beat breath, start-gate options. It has the **spaces-next UI kit** (composer, private
  chat, practice-from-chat flow, call, attempt page with criteria); see `references/spaces-ui.md`.
- `legal-agents/`: Spaces for Lawyers / NDA agents reveal (two sides, window morph, marquee).
- `aaft-placements/`: the first build. The orb call screen and the scorecard came from here.

## The loop

1. **Brief → storyboard first.** Before any film code, build `storyboard.html`: one 16:9 frame per
   beat, the VO line under each, a short note on motion (name motion-grammar patterns, e.g. "P4
   flip, 90ms stagger"), and a timing table. Publish it and get a yes. When the user says "I can't
   picture it", that means more storyboard frames, not code.
2. **Build plan.** Decisions that override the storyboard go in `content/build-plan.md`. Once it
   exists the storyboard is frozen, except when a new scene is added (storyboard it first, then build).
3. **Script → voice.** Lines live in `tools/voices.py` (`LINES`). Record, cut into clips, write
   `assets/audio/clips.json` (durations plus word timings). See `references/voice.md`.
4. **Timing.** `content/timeline.json` is the single source of truth: beats with `start`, `clips`,
   `name`, plus `lead`, `gap`, `end`. The engine's `layoutVoice()` pushes later beats if a line runs
   long (0.6 s breath), so the film can end later than `end`. Retime here, not in code.
5. **Build the scene** in `index.html` (engine notes below). Anchor every visual moment to a
   spoken word with `W('narr_05', 'clause')`, never a bare number of seconds.
6. **Check it yourself** in headless Chromium: real-time frames through the change, plus stills.
   Look at the frames before saying it works (`scripts/play.cjs`, `scripts/stills.cjs`).
7. **Export and share.** Run `python3 tools/export.py` to write `deliverables/captions.srt` and
   `voices_master.wav`. Then republish the Artifact from the same file path, so the link survives.
8. **Feedback round.** Apply each note everywhere it lands, in one pass: script, on-screen copy,
   labels, storyboard, captions, VO, timeline. A rename touches all of them. Then repeat 6–7.

## Folder layout

```
<film>/
  index.html            the film (inline CSS/JS, one 1920×1080 stage)
  storyboard.html       frames + VO + timing table (also published)
  content/timeline.json beats and timing (single source of truth)
  content/build-plan.md decisions that override the storyboard
  content/people.md     cast: fictional names, roles, avatar files
  tools/voices.py       ElevenLabs: lines, auditions, one take, cut, sfx, music
  tools/people.py       Gemini portraits and Space images (fictional people only)
  tools/export.py       captions.srt, voices_master.wav, from the same timing
  assets/audio/         narr_*.mp3, clips.json, takes/ (raw takes, auditions/<role>/)
  assets/music/         bed_*.mp3 (−16 LUFS), raw/ (as generated)
  assets/sfx/           the sounds in use; takes/ for rejected options
  assets/people/, assets/space/   avatars and Space images (256 px jpgs for the film)
  reference/            recordings and screenshots (git-ignored)
  deliverables/         what the editor or reviewers get
  .gitignore            .env, deliverables/*.wav, reference/, __pycache__/
```

## Engine essentials (index.html)

- **Stage:** a fixed 1920×1080 stage, scaled by `fit()` to the window, always 16:9.
  `?bars=black|white|ground` sets the bar colour. Cursor, debug and the start gate live inside the stage.
- **Clock:** `cue(t, fn)` schedules on the AudioContext clock and `tick()` fires the cues.
  `seek(t)` replays every earlier cue instantly (`S.instant` makes durations 0), so any `?t=` lands
  on the correct frame. Every animation must survive an instant replay: use the helpers, not
  ad-hoc timers.
- **Helpers:**
  - `A(el, keyframes, ms, {delay, ease})`: WAAPI animation with fill forwards. Ease-out to enter,
    ease-in to leave.
  - `W(id, word, occ)` / `WI(id, i)`: absolute time of a spoken word.
  - `setHead(html)` / `clearHead()`: the headline. `<em>` gets the accent colour.
  - `morph(rect)`: moves the main window. `setPov(k)`: the "whose screen" pill.
  - `sfx(name, t)`: a sound effect.
- **URL params:**
  - `t`: start time.
  - `fs=0`: no auto full screen. Space starts the film and requests full screen; F toggles it.
  - `flash=0`: no sync flash. At 0:00 the film shows a white flash and plays a beep, for lining up in the edit.
  - Music: per film (see `references/sound.md`). Voice-only films use `music=1` to preview a
    bed. The Spaces film plays its bed by default: `music=0` turns it off, `bed=b` picks the
    other bed, and M toggles it.
  - `sfx=0`: no sound effects.
  - `debug=1`: timecode overlay.
- Hints and debug hide when the film starts, because the recording must be clean.
- Artifact links may not pass query params through to the page. Put anything a reviewer must
  choose (a sound option, "play from scene X") on the start gate as buttons.
- `layoutVoice()` takes a per-beat `breath` in `timeline.json`, so one sentence cut across
  several beats (`narr_06b–d`) can run on with a short 0.3 s breath.
- Speech-driven UI: `promptWords(id)` shows an on-screen line word by word as it is spoken, and a
  ticker reads `S.voice` to drive levels (orb rotation, the mic halo only while the student talks).
- When one line replaces another (a new interviewer question), clear the old text first. Fading
  the old line back in for a moment reads as a glitch.
- Gotchas:
  - Storyboard CSS reused in the film collided on generic class names (`.badge`, `.ring`,
    `.dim`, `.pub`). Prefix new classes.
  - `querySelector('.x span')` grabs the first span; give text targets their own class.
  - `sfx()` with a `dur` must `start()` before `stop()`.

## Rules that came from feedback

**Story and copy**
- The narrator speaks only to the viewer persona ("you") and calls the other party "your client"
  (or the equivalent). A top-left pill shows whose screen is on view.
- Use the product's plain name; cut mouthfuls (a long "X in Y for Z" name became two words).
- Fictional people with first names only, and real-sounding fictional companies. Never use real
  practitioners or staff. Never generate faces of real people.
- Any invented figure (days, hours, prices, counts) is a placeholder. Mark it in the storyboard
  with a visible "ILLUSTRATIVE · CONFIRM WITH THE TEAM" tag, and never present it as real data.
  If no real number exists, use words ("Days" vs "Hours").
- Don't claim things the product doesn't do yet (training on sign-offs, live payments, and so on).
- **Conversational narration** (Spaces film): when a question is typed on screen, the narrator
  says it ("Just ask, 'When is Corvane coming?'") and then what the answer gives. Name the
  feature plainly ("your Space has Twin Agents built in, so just ask…").
- Lead with one message and repeat it at the end (Know · Learn · Ask · Practise → "Your
  placements, in one Space."). End on a payoff frame that shows what the viewer gained, then
  the end card.
- **One fact, everywhere:** a choice made on screen (20 minutes, the criteria, the role) must
  match the VO, the labels, the clocks and the results page. Check this before every publish.
- Results and feedback screens: each attempt shows different content, scores add up, and the weak
  spots carry into the next scene.
- End card: tagline, logo and link centred. No QR code unless a real link exists.
- Audiences: write for who watches (the student), even when someone else (the college) shares it.

**Layout and motion**
- Cards never overlap the product window. Move the window aside into a "room" layout and leave
  breathing room.
- Invented UI matches the real product's components (from staging recordings), not new designs.
  For Spaces, copy the kit in `references/spaces-ui.md`. Measure the live design prototype
  (computed styles and its own SVG icons) instead of eyeballing a screenshot. Text characters
  standing in for icons (↑ ✆ +) were caught every time.
- Time skips: a "▶▶ 20 minutes later" pill, the past turns stacking faded on the left, the clock
  racing, and a whoosh. Never sped-up voices.
- Give any list the viewer should read enough time on screen (~1 s per line, 3 s minimum).
  Reveal it on an earlier word if the VO moves on fast.
- Opening: quick visual micro-dramas of the pain (a group chat begging for a file, an old
  casebook, an unanswered DM), not cards of text.
- Never use one-sided coloured accent borders on cards.
- Enterprise pace is calm (motion-grammar R2). Hold at least as long as the movement. Stagger
  siblings 60–100 ms.
- Before/after scenes: the old way is cool and desaturated (P20), the new way warm and in full
  colour. Cards flip on the Y axis into the same layout (P4).
- Bars and reveals: draw with `clip-path: inset(0 100% 0 0 round R)` → `inset(0 0 0 0 round R)`,
  and bring labels in *after* the fill lands. Animating width shows stubs and floating labels:
  the "messy transition" note.
- Check transitions mid-flight, not just the end state. Most notes are about the in-between frames.

**Voice** (details in `references/voice.md`)
- Audition 3–9 options into `assets/audio/takes/audition/` and let the user pick by ear. Don't
  pick the voice for them.
- Record the whole script as one take for a consistent delivery, then cut it into clips.
- Spell for speech (N-D-A, rupee amounts in words) while the screen keeps symbols and digits.
- Avoid word pairs that slur ("add any", "an NDA").
- v3 takes can stop mid-word: append a throwaway tail line ("That is the end of the take.") and
  cut at real pauses (RMS), skipping the tail.
- Music and SFX: see `references/sound.md`. Offer sound options as files in the chat and let the
  user pick by ear.

**Picked voices** (ElevenLabs, reuse for continuity):
- Narrator: **Alok** `ojNjxYKrSUDwsRrANSYc`, eleven_v3, stability 0.5 (Spaces film and lawyers film).
- Interviewer: **Briggs** `uhfmGpskiOe0s3pNnkP6`, eleven_multilingual_v2
  `{stability:.55, similarity_boost:.75, style:.08, use_speaker_boost:true}` (AAFT and Spaces).
- Student (female, Indian English): **Zara** `pPd9oF6dS3IEotr2Fmhq`, eleven_v3.

## Checking work (always, before reporting)

Serve the repo with the `twincafe` launch config (port 3457, repo root). Then:

```bash
node .claude/skills/narrated-film/scripts/play.cjs aaft-placements 96 24 400          # film folder, start t, frames, ms apart
node .claude/skills/narrated-film/scripts/stills.cjs <film>/storyboard.html 3,4,5 /tmp/stills   # page, frame numbers, out dir
node .claude/skills/narrated-film/scripts/shots.cjs spaces-film <scratch>/shots 14 81.4 122   # film stills at any times (seek, no playback)
```

`play.cjs` presses Space, captures real-time frames named with film time, and prints page errors.
Open the frames and look. Zero page errors and frames that match the storyboard is the bar.
Playwright comes from `PLAYWRIGHT_CORE` (default: the copy in `~/digitaltwin/node_modules`).

- Whole-film pass: `shots.cjs` at one time per beat, tiled into contact sheets with PIL (4 per
  sheet). Crop and zoom on the component in question when checking a UI note.
- The local preview server sometimes drops connections (`ERR_CONNECTION_RESET`, "no audio for
  …"). Rerun before blaming the film. If port 3457 is dead, `preview_start` the `twincafe` config.
- If a shell guard hook blocks a long inline `python3 -` edit, write the edit script to the
  scratchpad and run it from there.

## Sharing and deliverables

- **Artifact:** publish `<film>/index.html` with `root: '<film>'` and `files` for the audio and
  avatars (relative paths resolve against `root`). Republish the same path to keep the link. The
  film goes full screen on Space, so the viewer needs no browser chrome.
- **For the editor:** `captions.srt` (on-screen wording), `voices_master.wav` (48 kHz, starts at
  the flash), and `voiceover_timestamps.md` (every line with start/end/length, plus how the voice
  was made and measured delivery: pace, pauses, stressed words, rising or falling endings).
- **Recording:** Chrome full screen, zoom 100%, Screen Studio area snapped to the 16:9 stage.

## Git (public repo)

- Commit or push only when asked. Work on a branch, open a PR, never merge it yourself.
- Before any commit, scrub staff names, meeting quotes, client or unreleased details, and
  third-party reference media. Keep these out (folder `.gitignore`): `.env`, `reference/`,
  big WAVs. Grep the text files for team first names, the college or client name, and private
  URLs (the design prototype) before staging. Build plans pick these up easily ("X picks by
  ear", "tell Y").
- Never print, paste or commit the ElevenLabs key. It lives only in `<film>/.env`.
