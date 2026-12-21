# Spaces launch film: build plan

Text-led, no voiceover, in the style of the Rehearsal Labs films: kinetic type, pen line drawings,
floating product cards, one end card. About 60 s.

## Music first

- `content/barmap.json` is the single source of timing: 128 BPM, 4/4, 32 bars = 60.0 s
  (beat 0.46875 s, bar 1.875 s). Every visual cue is written as `bar.beat` and converted to
  seconds in the film from the map, so a different bed or tempo retimes everything at once.
- Beds are generated from the map with an ElevenLabs composition plan (`tools/music.py`), one
  music section per barmap section, each a whole number of bars long.
- `tools/edit_bed.py` fits a take to the map: the generator lands its final hit on 29.1, so bars
  27–28 are repeated once to move the hit to 31.1 (56.25 s). Loudness is one gain change to
  −16 LUFS (no dynamic loudnorm), so the quiet intro and the bar-9 lift keep their contrast.
- Generator notes: words like "drop", "build" and "breakdown" made takes go silent; describe
  sections by what plays and how loud. Negative styles "silence, fade out" outside intro and
  button. The "lighter" private section did not come through in any take; carry that moment
  visually instead. Max 2 concurrent music requests on our plan.

| Bed | Source | Character | Notes |
|---|---|---|---|
| `bed_a` | `raw/bed_synth_2` | plucky synth, drums | Quiet open (−34 dB), +12 dB lift on bar 9, peak through the payoff. Widest arc. |
| `bed_b` | `raw/bed_mallet_3` | marimba / mallets | Even level from bar 9 on, softer arc. |

Both measure 128.0 BPM, within 10 ms of the grid in every section, final hit on 31.1, silence by 32.4.

### Boom-bap version (current `barmap.json`)

The user asked for a hip hop, MF DOOM-ish feel. The map moved to 90 BPM, 24 bars = 64.0 s
(the 128 BPM map is kept as `barmap_128.json` for beds A and B). Styles `dusty` and `cartoon` in
`tools/music.py` describe the sound (dusty boom bap, jazzy or cartoon sample-loop feel, vinyl
crackle, crunchy snare); no artist names in prompts. Fitted with `tools/fit_bed.py`.

| Bed | Source | Character | Notes |
|---|---|---|---|
| `bed_c` | `raw/hh_cartoon_1` | flute/vibes loop, cartoon-sample feel | Follows the whole map by itself: drums in on 5.1 (+7 dB), dead stop on 24.1 leaving crackle. |
| `bed_d` | `raw/hh_dusty_1` | Rhodes and horn stabs, jazzier | Loops to the end, so `--tapestop 24.1` spins it down on the final hit. |

Both measure 90.0 BPM within 15 ms of the grid. The swing check reads near-straight 16ths, so
time reveals on beats and 8ths. The muffled private section did not come through in any take.

## Sync rules for the build

- Scene changes on section downbeats (bars 1, 5, 9, 13, 17, 21, 25, 29), the logo lockup on 9.1,
  the "Say instead" card on 25.1, the CTA pill on 31.1.
- Pops and reveals start on the beat; drops and stamps end on it. Word-by-word text: one word per
  half-beat. Typing and counters run freely but start and end on beats.
- Drive every cue from the AudioContext clock. Debug mode flashes and clicks on beats; the
  measurement check should show structural cues within ±40 ms.
