# Voiceover with ElevenLabs

`tools/voices.py` in each film folder wraps the API. It reads `ELEVENLABS_API_KEY` from
`<film>/.env` and never prints it. `python3 tools/voices.py check` shows whether the key looks
right (starts with `sk_`, length). A key *ID* is not the secret, and this mix-up has happened.

| Command | What it does |
|---|---|
| `quota` | Characters used and left. Check before a full re-record. |
| `find "<name>"` / `add` | Search the shared library / add a library voice to the account. |
| `take <line> <name> <stability> <style> <speed>` | One line with given settings, for auditions. |
| `onetake <name>` | Whole script as one request with timestamps → `takes/<name>_take.*`, then `cut`. |
| `cut <name>` | Splits the take into `narr_*.mp3` at line boundaries and writes `clips.json`. |
| `generate [ids]` | Line by line (fallback; delivery drifts between lines). |
| `sfx <name> "<prompt>" <secs>` | Sound effect. |
| `music <name> "<prompt>" <secs>` | Music bed (ElevenLabs Music) → `assets/music/`. See `sound.md`. |
| `audition ROLE` / `onetake SPK` / `cut SPK` | Spaces film variant: several speakers (NARR, INT, KAVYA), one take each. |

## Choosing a voice

- Make an audition folder (`assets/audio/takes/audition/`) with the same hero line in every
  option: different voices, the same voice with library defaults, slower, and on another model.
  Number the files (`1_…mp3` … `9_…mp3`) so the user can answer with a number.
- Robotic-sounding? Try `eleven_v3` before tweaking settings. v3 takes `stability` only as
  0 / 0.5 / 1 (0.5 = "Natural"). It has no `<break>` tags, so separate lines with blank lines (`\n\n`).
- `eleven_multilingual_v2` takes the full settings (stability, similarity_boost, style,
  speaker boost) and `<break time="…"/>` tags.

## One take, then cut

- Record the whole script in one request, so pace and tone stay consistent across lines.
- Cut using the with-timestamps character alignment. v3 alignments have **no gaps** between
  words, so find real pauses from audio energy (an RMS dip) near each line boundary, not from the
  timings.
- Normalise each clip to −16 LUFS with short fades. Back up `clips.json` before a re-cut
  (`takes/clips_before_<change>.json`).
- After any re-record, rerun the film check: new durations move every later beat.

## Writing for the ear

- Spell what TTS gets wrong: "N-D-A", amounts in words. Captions and the screen keep "NDA", "₹".
- Avoid vowel-joined pairs that blur into "uh" ("add any", "an NDA").
- Short sentences. One idea per line. The line ID matches the beat (`narr_06a` → beat `6a`).
- A rising ending on a statement sounds unsure. Check endings with a pitch track (YIN over the
  last ~0.6 s) and re-record any line that rises when it should fall.

## Measured delivery (for voiceover_timestamps.md)

ElevenLabs offers no pitch or stress controls. Report what was *measured*, not what was asked for:
- words per minute per line
- pauses longer than 250 ms (from energy)
- stressed words (loudest content words; filter stopwords out)
- ending direction (rise / fall / level)
