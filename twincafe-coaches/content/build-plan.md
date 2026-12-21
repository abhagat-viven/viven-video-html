# Build plan: TwinCafe for coaches and mentors (India, ₹)

The storyboard (`storyboard.html`, v1.4.3, 18 Dec) is frozen. Decisions that override it:

- **Engine and look**: the IIT Delhi film's (`twincafe-intro/`). The page copies the storyboard frames into `<template>`s; every scene is anchored to spoken words in `index.html`.
- **Voices**: narrator **Vedant** (ElevenLabs `2Pn556wLX4SxlaY4Bp5S`, multilingual v2 at its own speed 1.1, not sped up), picked by ear 18 Dec after Alok at 1.15× sounded robotic (old take in `assets/audio/takes/v1_alok/`). Shlok as Arjun and Kiran as Meera's twin stay at 1.15× (`tools/speed.py`). Meera's line had its long pauses cut to 0.3 s first (`tools/tighten.py`): 10.95 s → 8.34 s.
- **Timing**: `content/timeline.json`, written by `tools/speed.py` (120 BPM grid, cuts on the half bar). About 1:49.5 with Vedant (was 1:39).
- **Frame 6**: opens on Arjun at his desk (full bleed) for "Late one night, Arjun, an engineer in Bengaluru…", then a fast dip into the call on "finds her twin". His words and her reply appear on their spoken times.
- **Meera's talking video**: `assets/video/meera_06.mp4`, WaveSpeed Seedance talking avatar from `meera_wide.png` + `meera_06.mp3` (720p, 18 Dec, task in `assets/video/tasks.log`). Muted in the page and held to her voice line; the page falls back to her still if the file is missing.
- **Frame 7a**: the Razorpay sheet shows "Processing payment…" for about 0.8 s before "Payment successful", with a chime (`assets/sfx/chime.mp3`). The sample round is on screen from the start; its tick and "Done" pop on "few questions".
- **Frame 9 calendar**: December starts on a Sunday, so "Tuesday, 24 December" sits under T (the storyboard grid had no offset). The 24th lights on "Meera herself"; it is not pre-selected.
- **Frame 9b**: the week is drawn a little smaller (1.64×) so the booking notification sits beside it, not over Friday.
- **Meera's review is included with the agent** (round 2, 18 Dec): 7b "Meera reviews it herself · Request review", frame 8 "Included with ₹499 interview". No ₹1,499 review price anywhere (storyboard v1.4.4 too).
- **Frame 10 ladder** (round 2): four steps, answers → method → time → your twin, each rising on its own word ("time" is the second one in the line). "Your review" is no longer a step.
- **Storyboard tags** (the ILLUSTRATIVE notes) stay in the storyboard only.
- **Music**: an Electronic bed regenerated to the Vedant timeline (`tools/music.py electro`); the voices sit 8–17 dB over it (`stems.cjs`). The Alok-timed bed is in `assets/music/v1_alok/`.

Open: confirm Razorpay brand use and match the real checkout; confirm the paid booking flow end to end; prices are illustrative.
