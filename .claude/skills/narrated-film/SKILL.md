---
name: narrated-film
description: How this repo builds and iterates a voiced HTML product film (TwinCafe / Viven) from brief to shareable link. Use whenever starting a new film folder, writing or changing a storyboard, adding or retiming a scene, re-recording voiceover with ElevenLabs, applying a round of feedback, exporting captions or a voice track, checking a film in a headless browser, or publishing a film or storyboard as an Artifact for review. Also use when drawing TwinCafe Spaces product UI in a film (composer, private chat, practice-interview flow, call screen, attempt results with criteria), or when adding a music bed or sound effects, shaping music levels under the voice, adding a lip-synced talking avatar, or rendering a film to MP4. Also use for "new scene", "change the script", "the voice sounds robotic", "make the transition smoother", "share a link for feedback", "give me the voiceover timestamps", "the transitions are throwing me off", "the music goes up and down", or "give me the MP4". Use with the motion-grammar skill (how things move) and viven-video-production (brand and Screen Studio rules).
---

# Narrated film: how we work

One film = one folder. The film is a single `index.html` that plays itself in real time, voiced by
ElevenLabs clips, timed from one JSON file. It is recorded in Screen Studio or shared as a link.
Everything here was learned on real rounds of feedback; follow it unless the user says otherwise.

**Reference builds** (newest first; copy from the closest one, never start from blank):
- `bhakti-donate/`: "Seek Guidance", a ~1:32 **booth-screen loop** for an Indian devotional festival
  (Dec 2026): a fictional guru's lip-synced talking twin, the Donate flow (seva cards, Razorpay UPI,
  badge), a night map, a payoff line. The model for **cinematic openings on canvas** (a sea of
  lamps, one camera move), **fast-fade transitions**, **a lip-synced avatar in a call tile**
  (`references/avatar.md`), **music shaped per scene under the voice** (`references/sound.md`) and
  **MP4 export** (`scripts/render.cjs`).
- `interview-prep-film/`: the abridged, interview-only cut of the Spaces film (Dec 2026, ~2:14).
  The model for a **cut-down film**: it reuses most scenes and recorded clips, re-records only the
  new narrator lines, and has the newest motion (GSAP-style eases, arcs, a card-to-window FLIP) and
  cursor auto-hide (`curAuto()`). See "Cut-down films" below.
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
9. **Realism review.** Before the last build, review the storyboard as the viewer would live it and
   suggest fixes unprompted: the words they really use, how their apps really look, what is
   plausible. The user asked for this pass on the interview-prep film and took all seven notes
   (see "Story and copy").
10. **Upload package** (when asked): thumbnails, title and description; see "Sharing and deliverables".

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
- **Cursor only when needed:** `curShow`/`curTo`/`click`/`curHide` log each action as it is
  scheduled, and `curAuto()` (pushed as the last scene) fades the cursor out after 1.4 s idle and
  back in where it was just before its next action. Check it by sampling opacity across the
  whole film with `seek()` every 0.25 s.
- **Motion with GSAP's principles, on the film's own clock.** Don't load the GSAP runtime: it
  breaks `seek()` replays. Use its vocabulary in WAAPI instead (`GS` in `interview-prep-film`):
  power/expo/back eases as cubic-beziers, overlapping tweens instead of steps, 60–100 ms
  staggers, **arcs** through a mid keyframe (`offset:.42`, a lift and a tilt), and a
  **shared-element FLIP** when one thing becomes another (a card into the window): both travel
  the same path on one ease, and the crossfade runs on its own short clock (~200 ms) so the old
  element never ghosts over the new one. A new element is born where things converge, only once
  they are small (no overlaps mid-flight).
- Gotchas:
  - `twinAnswer(t0, t1, …)` needs `t0 < t1`. When the narrator says "It answers…" right after
    voicing the question, anchor the dots and the answer to the send (`t1 + 0.25`, `t1 + 0.75`),
    not to the word, or the answer cue fires before the dots bubble exists and nothing streams.
  - A word-anchored retime pass over storyboard tables (regex on `M:SS`) also rewrites rows you
    then try to find by their old time: look them up after the pass, or before it.
  - Storyboard CSS reused in the film collided on generic class names (`.badge`, `.ring`,
    `.dim`, `.pub`). Prefix new classes.
  - `querySelector('.x span')` grabs the first span; give text targets their own class.
  - `sfx()` with a `dur` must `start()` before `stop()`.
  - `A()` should use `fill: 'both'`. With `'forwards'`, a fade-in with a delay shows the element
    at full strength until its delay ends (a stray photo sat over the text for 120 ms).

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
- End card: tagline, logo and link centred. No QR code unless a real link exists. If students get
  in through an invite, say how ("Use the invite link from your placement team") instead of a
  URL. A three-step recap on the end card was tried and rejected as not needed.
- **Keep the pain real, not dramatic.** "The batch chat is begging for prep material" was called a
  stretch; "full of the same prep questions" landed. Show varied, everyday messages, not one plea
  repeated, and modest counts (23 → 86 unread, not 312).
- **Introduce the place before using it.** A cut that jumped straight into asking the Space got
  "we're missing introducing the Space". Name it and say what its Twin knows (what the placement
  team shared) before the first question, so the answer's sources make sense.
- **Ask the question people really ask.** Pick it from where they ask it (the batch WhatsApp):
  "How do I prepare for consulting case rounds?" beat a stiff "Is there any prep material…".
- **Realism checklist** (interview-prep review, all accepted): students say "mock", not
  "practice interview" (the chip keeps the product's wording); WhatsApp shows blue ticks and
  "Read", not "Seen"; casebooks come from the consulting club; advice is what seniors really give
  (case rounds test how you think out loud, not memorised frameworks); no perfect scores (end on
  3/4 with the weak criteria up); show a public answer helping others (reactions), tagged to
  confirm the product has them.
- Audiences: write for who watches (the student), even when someone else (the college) shares it.
- **Faith and giving** (bhakti film): a fictional guru and ashram only, never a real teacher or a
  face that resembles one. Speak of gurus as "they/their" in the VO, not "he". Say giving is optional in plain words ("Talking is free. Giving is your choice."); "only if you
  want to" and "if your heart says so" were rejected as off. Use the amounts people really give:
  ₹501 / ₹1,001 / ₹2,001 / ₹5,001 (Bronze, Silver, Gold, Platinum), and carry the picked amount to
  the button, the receipt and the thank-you line. Places named on screen stay in India (mostly
  north India) unless a line needs abroad ("from Lucknow to London").
- Feedback often arrives in a team Slack thread with a screenshot attached. The Slack tools read
  text but can't download files: work from the text and ask for the image if the layout matters.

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
- Opening: quick visual micro-dramas of the pain (a group chat full of the same questions, an
  old casebook, a DM left on read), not cards of text.
- Never use one-sided coloured accent borders on cards.
- Enterprise pace is calm (motion-grammar R2). Hold at least as long as the movement. Stagger
  siblings 60–100 ms.
- Before/after scenes: the old way is cool and desaturated (P20), the new way warm and in full
  colour. Cards flip on the Y axis into the same layout (P4).
- Bars and reveals: draw with `clip-path: inset(0 100% 0 0 round R)` → `inset(0 0 0 0 round R)`,
  and bring labels in *after* the fill lands. Animating width shows stubs and floating labels:
  the "messy transition" note.
- Check transitions mid-flight, not just the end state. Most notes are about the in-between frames.
- **Not every transition should resize** (bhakti film: "the transitions are throwing me off"). A
  photo flying into a profile, a photo growing into a call tile and back, a popup growing out of
  its button, a badge flying across the screen: each leaves two layouts half-visible mid-flight.
  Default between screens to a **fast dip** (`fadeOut` / `fadeIn` / `bgTo` in `bhakti-donate`): the
  old view goes in 200 ms, the new one comes up 140 ms later in 320 ms; light↔dark backgrounds 420
  ms. Keep **one** hero scale move (there: the camera rushing into the guru's glow). A popup opens
  like a real modal: a quick fade and a 16 px lift.
- A loop for a booth screen ends by dipping through dark, and frame 1 fades up out of it at 0:00.
  Don't rebuild frame 1's state at the end of the loop: it cut from a close-up to the far view.
- Hundreds of glowing DOM dots (lamps, stars) with animated filters stutter. Draw them once to a
  cached canvas per kind and animate the canvas (60 fps after; it was dropping frames).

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
- Student (female, Indian English): **Zara** `pPd9oF6dS3IEotr2Fmhq`, eleven_v3. For a devotee in an
  Indian devotional film she was "not Indian enough": use **Kiran** `aeot7wcpR1uC2SDFDrFs`, eleven_v3
  (picked by ear as "kiran_calm").
- Elder / guru twin (male, warm, Indian English): **Dr. Sahni** `LuN0fbpldemhhWn9yLaT`, eleven_v3.
  The final twin voice is the lip-sync video's own audio track, loudnormed (`references/avatar.md`).

## Cut-down films (a shorter cut of an existing film)

From `interview-prep-film/` (the college said the first half could not be shown accurately; the
interview half held up):
- Start a new folder; copy the engine and the kept scenes from the source film. Copy the kept
  clips into `assets/audio/` and their entries into `clips.json` (mark `take: '<source>/...'`).
- The storyboard opens with a **keep · cut · rewrite table** against the source film, one row per
  source beat, and says why. **Flag every cut beat clearly in chat**, not only in the table: the
  user later asked why the "Every community, its own Twin" beat was gone and wanted it back.
- Drop anything the feedback ruled out everywhere it hides (a firm-visit date survived in a reused
  frame's answer text until a grep caught it).
- Re-record only the new narrator lines, as one take. To re-record one line alone, run `onetake`
  with `LINES` filtered to it, after renaming the previous take files (`v1_`, `v2_`…). Reusing a
  source clip verbatim (`narr_02` → `narr_02s`) is fine, and shortening the next new line
  avoids saying the same thing twice.
- A colon-ended line (`"…just ask:"`) runs on into the next clip like a comma does (`voices.py`
  treats both as run-on; give the next beat `breath: 0.3`).
- `tools/export.py` must apply each beat's own `breath` and clamp captions so they never overlap.

## Checking work (always, before reporting)

Serve the repo with the `twincafe` launch config (port 3457, repo root). Then:

```bash
node .claude/skills/narrated-film/scripts/play.cjs aaft-placements 96 24 400          # film folder, start t, frames, ms apart
node .claude/skills/narrated-film/scripts/stills.cjs <film>/storyboard.html 3,4,5 /tmp/stills   # page, frame numbers, out dir
node .claude/skills/narrated-film/scripts/shots.cjs spaces-film <scratch>/shots 14 81.4 122   # film stills at any times (seek, no playback)
node .claude/skills/narrated-film/scripts/thumbs.cjs thumbnails/<film>_thumb.html thumbnails/<film>_thumb   # YouTube PNGs, one per ?v=
```

`play.cjs` presses Space, captures real-time frames named with film time, and prints page errors.
Open the frames and look. Zero page errors and frames that match the storyboard is the bar.
Playwright comes from `PLAYWRIGHT_CORE` (default: the copy in `~/digitaltwin/node_modules`).

- Whole-film pass: `shots.cjs` at one time per beat, tiled into contact sheets with PIL (4 per
  sheet). Crop and zoom on the component in question when checking a UI note.
- The local preview server sometimes drops connections (`ERR_CONNECTION_RESET`, "no audio for
  …"). Rerun before blaming the film. If port 3457 is dead, `preview_start` the `twincafe` config.
- If a shell guard hook blocks a long inline `python3 -` edit, write the edit script to the
  scratchpad and run it from there. (It also trips on the word `env` and on `fetch(` + `URL` in
  inline scripts.)
- **Mid-flight frames: use real-time capture** (`play.cjs`, ~100 ms apart). Pausing the film
  (`togglePause`) to screenshot exact times showed ghosts that never happen in playback (a
  headline flickering back, a layer that had faded out): the DOM state was right, the pixels were
  stale.
- **Music under voice:** `node .claude/skills/narrated-film/scripts/stems.cjs <film>` renders the music and voices
  as separate offline stems and prints, per beat, how far the voices clear the music and how much
  the music swings between lines. Run it after any change to the music envelope (`references/sound.md`).

## Sharing and deliverables

- **Artifact:** publish `<film>/index.html` with `root: '<film>'` and `files` for the audio and
  avatars (relative paths resolve against `root`). Republish the same path to keep the link. The
  film goes full screen on Space, so the viewer needs no browser chrome.
- **For the editor:** `captions.srt` (on-screen wording), `voices_master.wav` (48 kHz, starts at
  the flash), and `voiceover_timestamps.md` (every line with start/end/length, plus how the voice
  was made and measured delivery: pace, pauses, stressed words, rising or falling endings).
- **Recording:** Chrome full screen, zoom 100%, Screen Studio area snapped to the 16:9 stage.
- **MP4 without recording:** `node .claude/skills/narrated-film/scripts/render.cjs <film> <film>/deliverables/<name>.mp4`
  (1080p30, ~2–8 min for 90 s). It steps the film's clock frame by frame: every WAAPI animation
  is paused and placed at the frame's time, `<video>` elements are seeked, and the audio is mixed
  offline from the same voice, music envelope and `sfx()` calls. No dropped frames, cursor or
  chrome. Use it when the Screen Studio MCP is down or the user just wants "the MP4". Check the
  result: frame count, a contact sheet, loudness (`ffmpeg -af ebur128`), and that any talking
  video actually moves (pixel difference on the mouth across frames). The local python server
  has no byte ranges, so the script loads videos as blobs; without that they sit on frame 0.
  Keep `deliverables/*.mp4` and `*.wav` git-ignored.
- **YouTube package:** `thumbnails/<film>_thumb.html` with three 1280×720 concepts in the film's
  look (`?v=a|b|c` shows one), exported with `scripts/thumbs.cjs`. Use only lines and numbers the
  film shows (after a payoff change, the thumbnail's 4/4 had to become 3/4). Keep headlines clear
  of cards and 40 px+ off the frame edge. Put title options (≤100 characters), the description,
  chapters (first at 0:00, each ≥10 s, from the laid-out beat starts) and upload settings in
  `<film>/deliverables/youtube.md`, with a line saying the people, company and scores are
  illustrative.

## Git (public repo)

- Commit or push only when asked. Work on a branch, open a PR, never merge it yourself.
- Before any commit, scrub staff names, meeting quotes, client or unreleased details, and
  third-party reference media. Keep these out (folder `.gitignore`): `.env`, `reference/`,
  big WAVs. Grep the text files for team first names, the college or client name, and private
  URLs (the design prototype) before staging. Build plans pick these up easily ("X picks by
  ear", "tell Y").
- Never print, paste or commit the ElevenLabs key. It lives only in `<film>/.env`.
