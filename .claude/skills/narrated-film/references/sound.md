# Music and sound effects

## Music bed

- **Decide per film.** The lawyers film shipped voice-only (music added in the edit). The Spaces
  film plays an upbeat bed by default because the reviewer asked for it.
- Generate with `python3 tools/voices.py music <name> "<prompt>" <seconds>` (ElevenLabs Music,
  `music_v1`). Ask for a length about 3 s longer than `TL.end`. Make two options with different
  instruments, save the raw files in `assets/music/raw/`, and normalise:
  `ffmpeg -i raw.mp3 -af loudnorm=I=-16:TP=-1.5:LRA=11 bed_a.mp3`.
- Prompt that landed as "upbeat": *modern indie-pop, clean plucked synths, light claps, warm bass,
  steady four-on-the-floor at 116 BPM, C major, feel-good campus energy, no vocals, even energy,
  unobtrusive under voiceover, gentle 2 s intro, clean ending.* (`spaces-film/assets/music/bed_a.mp3`)
  The alternative was marimba and plucked guitar at 120 BPM (`bed_b`).
- Engine (`scheduleMusic`): one buffer source through `S.musicOut`, with a gain envelope that sits at
  `open` 0.42 in gaps and ducks to 0.15 from 0.35 s before each voice line until 0.25 s after it.
  It fades in over 1.5 s and out over the last 3 s. Scheduled in `start()` and after every `seek()`.
  `stopAudio()` kills it with the voices. `src.loop` only when the bed is shorter than the film.
  `?music=0` turns it off, `?bed=b` picks the other bed, and M toggles it live.

## Sound effects

`python3 tools/voices.py sfx <name> "<prompt>" <secs>` → `assets/sfx/`. Keep rejected takes in
`assets/sfx/takes/`. Levels (the `gain` passed to `sfx()`), for voices at −16 LUFS:

| Sound | Use | Gain | Note |
|---|---|---|---|
| `type` | composer typing, capped at 2.4 s | .28 | |
| `send_2` | message sent | .2 | A **soft muted pop**. The first send sound was rejected ("didn't like it"). `send_1` (airy swoosh) and `send_3` (tap) are the alternatives. |
| `pop` | chips, list items landing | .18–.3 | |
| `upload` | file chip appears | .35 | |
| `paper`, `whoosh` | opening fragments, the push into the Space | .35 | |
| `connect` | interview call connects | .35 | |
| `ff_a` | fast-forward through the interview | .5, dur 3.6 | **Whoosh riser.** Picked over a speeding clock (`ff_b`) and a tape whir (`ff_c`). Sped-up "chipmunk" interview voices were rejected: they read as comic. |

- `sfx()` must call `src.start()` **before** `src.stop()` when a `dur` is set. The reverse throws
  `InvalidStateError` and the sound never plays.
- SFX play only in real playback, never while `seek()` replays cues.
- When the user is choosing between sounds, **send the mp3s straight into the chat**
  (SendUserFile) so they can play them. Query params on an Artifact link may not reach the page,
  so put any in-film switch on the start gate as buttons (the Spaces film's "Fast-forward sound:
  Whoosh · Clock · Tape · ▶ Play from the fast-forward").
