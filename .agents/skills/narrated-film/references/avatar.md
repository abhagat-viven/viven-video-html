# A lip-synced talking twin (from `bhakti-donate/`)

The film needed a fictional guru answering on a video call, mouth moving with his words. Veo was
not available on our Gemini key (404 on every model name) and the Higgsfield MCP only browses, so
the route that worked is **portrait (Gemini) → line (ElevenLabs) → talking clip (WaveSpeed)**.

## 1 · The portrait
- `tools/people.py` (Gemini `gemini-3-pro-image`, "Nano Banana Pro") makes every face from
  `content/people.md`: fictional people only, never a real teacher or staff member. It reads
  `GEMINI_API_KEY` from `<film>/.env`.
- The call tile is 16:9, so make a **wide frame** of the same person with an image *edit* of the
  portrait (same face, extended background, shoulders in frame): `assets/people/guru_wide.jpg`.
  It is also the `<video>` poster, so the tile is never empty while the clip loads.

## 2 · The line
- Record the twin's lines with ElevenLabs like any voice (`tools/voices.py`, speaker TWIN). Pick
  the voice by ear from an audition folder (the user chose Dr. Sahni). Speak *as* the expert
  ("beti", "I"), not about them.

## 3 · The talking clip
- `python3 tools/lipsync.py check` shows that the key is present and the balance (no credit spent).
- `python3 tools/lipsync.py run assets/people/guru_wide.jpg assets/audio/twin_06.mp3 twin_06 720p`
  uploads both, submits to WaveSpeed's ByteDance **Seedance 2.5 Talking Avatar**, polls, and
  saves `assets/video/twin_06.mp4`. Task ids go to `assets/video/tasks.log`. `result TASK NAME`
  fetches a finished task again without a new charge.
- Billing is on audio seconds (4 s minimum; 720p about $0.40/s in Dec 2026). The submit is
  **never retried automatically**: a blind retry can create a second billed task.
- The key (`WAVESPEED_API_KEY`) lives only in `<film>/.env`; the user creates the account and
  pastes it there. Never print it.

## 4 · In the film
- Encode a `.webm` (VP9) with an `.mp4` fallback; Chromium-based headless builds play only webm.
- The twin's **voice is the clip's own audio**, extracted and loudnormed to −16.5 LUFS
  (`assets/audio/twin_06v.mp3`) and scheduled like any voice line, so lips and words can't drift.
  The `<video>` stays muted.
- `vidSync(video, t0, dur)` holds the muted video to the film clock: paused at 0 before `t0`,
  playing (re-seeked if it drifts > 150 ms) during, held on the last frame after; seeked frame by
  frame while paused, seeking, or rendering.
- Size the tile with `object-fit: cover` (an unsized video showed only its top-left corner).
- Show the reply as words appearing in time under the tile, like the interviewer's prompt in the
  Spaces call screen, and keep it clear of the End / Mute buttons.

## Checking
- Real-time `play.cjs` frames through the answer: the mouth moves, words fill in time, nothing
  overlaps the buttons.
- In a rendered MP4, measure that the mouth region changes from frame to frame (a frozen face is
  the symptom of an unseekable video, see `render.cjs`).
