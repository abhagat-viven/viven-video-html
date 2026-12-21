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

### A bed shaped per scene (bhakti film, rounds 4–6)

- **Brief → bed.** "Presenting something revolutionary, not meditative" landed as a cinematic
  Indian build (temple bell, bansuri, tanpura drone, dhol/taiko, electronic pulse, choir). The team
  then asked for "a bit more soulful": the same arc with bansuri leading over harmonium, tabla and
  dholak at ~92 BPM, sarangi answering, lush strings, a soft choir hum, "warmth rather than force",
  a lift at 70–85 s, a held harmonium chord and a bell at the end (`bhakti-donate/assets/music/bed_f.mp3`,
  prompt in its build plan). ElevenLabs Music allows **2 requests at once**; a third gets HTTP 429.
- **You can't listen, so measure and offer a picker.** Put the candidate beds on the start gate as
  buttons ("Music: Soulful lift · Gentle bhajan · Soulful pulse · Earlier mix", `?bed=` too) and
  send the mp3s into the chat. When asked to recommend, measure the share of each bed's energy in
  the voice band (300–3400 Hz): a sarangi lead at 90% fights the narrator; ~50% sits under it.
  A bed with a flat energy arc reads as "meditative". Drop the picker once one is chosen.
- **Make it a voice-over bed.** Phrase entries in generated music (half a second of breath, then
  +15 dB) are too fast for any envelope. Compress gently before normalising:
  `acompressor=threshold=-26dB:ratio=3:attack=15:release=350:knee=6,loudnorm=I=-16:TP=-1.5:LRA=7`.
- **Follow the bed's own loudness.** Store a curve (`bed_f_curve.json`: 0.75 s RMS every 0.125 s)
  and set the gain as *target level − bed level*, so a swell in the bed never lands on a word.
  Compensate the same amount (85%) with or without a voice, or the level changes character at
  every line.
- **Per-scene targets** (`MUS_SEC`: open / under narrator / under softer voices): hushed opening, a
  little lift on the reveal, steady and low under the twin's answer, a lift on the emotional line,
  a swell between the two halves of the payoff. Softer voices (the devotee, the twin) get a
  deeper dip than the narrator.
- **Don't pump.** "It is noticeable up and down" came from a 6–9 dB rise between lines. Keep the
  open level only ~3 dB over the duck, hold the duck across gaps under 2.5 s, ease in over ~1 s
  before a line and out over ~1.3 s after (smoothstep, not linear), blend scenes over 1.5 s, and
  dip only 4 dB for a sound effect like the temple bell. The flag for "whose voice" comes from the
  line actually speaking, not from a merged span (a merged span gave the narrator the twin's
  deeper dip for 25 s).
- **Check with `scripts/stems.cjs <film>`**: aim for voice − music median 13–17 dB in every beat
  and gap − voice within ~2 dB. The envelope is scheduled at 0.125 s points; the offline mix in
  `render.cjs` uses the same `scheduleMusic`, so the MP4 sounds like the film.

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
