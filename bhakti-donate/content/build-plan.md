# Build plan: Seek Guidance (Global Bhakti Fest booth loop)

Decisions that override the storyboard (v1.7, published 12 Dec). The storyboard is frozen from here
except for new scenes.

## Format
- Booth screens, 16:9, narrated **and** every line on screen, so it works muted. The film loops: after
  `end` it restarts at 0 by itself (`?loop=0` turns that off). No sync flash on loops.
- Timing lives in `content/timeline.json`; scenes anchor to spoken words with `W()`.

## Voices
- Narrator: Alok (`ojNjxYKrSUDwsRrANSYc`, eleven_v3), one take, cut into narr_01–14 (no 09).
- Twin: Dr. Sahni (`LuN0fbpldemhhWn9yLaT`, eleven_v3). Beat 3: the twin speaks first ("Come, sit…"),
  then the narrator. Beat 6: narrator, then the twin's 11 s answer.
- The twin's voice in the film is the audio track of the lip-sync clip (`assets/audio/twin_0Xv.mp3`,
  levelled to −16.5 LUFS), so his lips always match. The clips play muted as video
  (`assets/video/twin_0X.webm`, mp4 fallback), held in sync with the film clock.

## Talking twin
- Seedance 2.5 Talking Avatar via WaveSpeed (`tools/lipsync.py`), from `assets/people/guru_wide.jpg`
  (Gemini edit of the portrait). Task ids in `assets/video/tasks.log`.

## Sound
- Music: `bed_e.mp3` (cinematic Indian build, 93 s), no loop inside a pass; it ends near the payoff.
- Volume by section, not just ducking: hushed intro under the lamps (frames 1–2), open through the
  product, a lift on "It all comes home" (frame 11), settling for the payoff and end card. It dips
  under every voice line and briefly under the temple bell.
- Three effects only: `hall` murmur (frames 1–2), `tap` on the taps, `bell` (bell A) on the payment tick.

## Copy (from the storyboard rounds)
- "Seek guidance" not "sit near"; gurus in general are "they/their"; places in India (London only on
  the map); Hindi, English, Tamil + "many more"; seva = free kitchen, village school, medical camps;
  frame 9 reuses the lawyers film's Razorpay loop; end card is logo, tagline, one pill.

## Round 1 notes on the film (12 Dec, v2)
- Frames 1–2 were stuttering: the lamps are now drawn on cached canvases and the camera is one continuous dolly back
  from 0 through frame 2 (no stop); the soft focus is a crossfade to a pre-blurred canvas, not an animated blur.
  Measured in headless Chromium: median 16.7 ms a frame, p95 16.8 ms, no frame over 50 ms.
- Frame 3 (introducing GBF): no guru voice and no "Come, sit" caption; his still photo drifts in the phone.
- Frame 5 VO starts at "Find your guru…" (narr_05 trimmed from the same take; "Meet Swami Haridhyan" removed).
- Frame 6 is laid out like the edtech AI interviewer: headline + Ananya's speaking card on the left (her question
  in Zara's voice, `ana_06`, "Guruji, how do I…"), the call on the right with Guruji's video and his reply word by word.
- "Guruji", not "Babaji", in the phones and the donate popup.
- Frame 8: the popup fades the profile away; the kitchen, school and medical-camp photos appear on the right,
  connected to the popup by drawn lines, each as it is named.
- Thank-you card moved down (top 130) so it clears the logo; the Ananya pills are gone; the share sheet uses real
  WhatsApp / Instagram / Facebook marks (Phosphor fill glyphs on brand tiles); the end-card pill is centred.

## Round 2 notes on the film (12 Dec, v3)
- Frame 4 (Kamla, Rohan, Keerthana; the "Hindi, English, Tamil" line) cut. Loop ~1:32, close to Bed E's 93 s.
- No diya: frame 2 holds on the guru's distant glow; frame 3 rushes the camera into it, the light blooms, and the
  phone is born from the glow (far → near).
- Frame 3 supporting lines in the headline serif at 50 px, word by word; partner line opens letter-spacing in.
- Shared-element hand-offs: the guru's photo flies from the phone into the profile picture; the donate popup grows
  out of the Donate button. Exits fade with a light blur.
- UPI: processing 0.35 s → confirming → success and bell at 1.15 s (was 1.95 s).
- Open: the payoff line ("Give, if your heart says so" reads as a condition at the peak); alternatives offered:
  "Seek freely. Give freely." (recommended), "Guidance, any hour. Seva, from anywhere.", "Seek, any hour. Give,
  from the heart." Ananya needs an Indian voice: six auditions in assets/audio/takes/audition/ana/.
- Payoff chosen (12 Dec): "Seek freely. Give freely." Re-recorded alone (Alok); each half appears as it is spoken.
- Ananya's voice: Kiran (aeot7wcpR1uC2SDFDrFs, eleven_v3), picked 12 Dec; v5.

## Round 3 · transitions (12 Dec, film v6)
Note: "not every transition needs resizing; some can just fade out and the new one comes up, fast."
- One scale move left: the camera rush into the guru's glow (2→3). The phone now just comes up (no arc from a dot); the headline waits for the light.
- Every other scene change is a fast dip (`fadeOut` / `fadeIn` / `bgTo`): old view out in 200 ms, new view up 140 ms later in 320 ms; light/dark background swaps 420 ms.
  Removed: photo flying out of the phone into the profile (3→5), photo growing into the call tile and back (5→6, 6→7), popup growing out of the Donate button (7→8, now a modal fade), badge flying to the hub (10→11).
- The thank-you badge and text land sooner (the card sat empty ~0.6 s). The checkout no longer rises in.
- Loop: the end card goes, the night returns, and frame 1's hall fades up from dark at 0:00 (it used to cut from a close-up of the guru to the far view).
- Engine: `A()` now fills `both`, so a delayed fade-in holds at its first keyframe instead of showing the element early.

## Round 4 · team notes (13 Dec, film v7)
- Amount presets fixed (the earlier screenshot had two Silvers): ₹500 Bronze · ₹1,000 Silver · ₹2,000 Gold · ₹5,000 Platinum. Ananya picks ₹2,000 (Gold); button, receipt and the twin's thank-you quote say ₹2,000.
- Then (13 Dec): auspicious amounts ₹501 Bronze · ₹1,001 Silver · ₹2,001 Gold · ₹5,001 Platinum; Ananya pays ₹2,001. The VO never says an amount. The updated screenshot wasn't available as a file; layout kept as before.
- Music "a bit more soulful": three new ElevenLabs beds (103 s, loudnorm -16 LUFS), chosen on the start gate (or `?bed=`): f soulful lift (bansuri, harmonium, tabla, strings; default), g gentle bhajan (sitar + bansuri, no big drums), h soulful pulse (closest to bed e), e the earlier mix. Section levels unchanged. Pick one by ear, then drop the picker before the final render.

## Round 5 · music (13 Dec, film v8)
- Bed F ("soulful lift") chosen; picker removed. Bed is gently compressed (acompressor -26 dB, 3:1) then loudnorm -16 LUFS so its phrase entries (half-second breath, then +15 dB) come in even; raw in `assets/music/raw/bed_f_raw.mp3`.
- Levels are per-scene loudness targets (`MUS_SEC`: open / under narrator / under Ananya-Guruji), compensated against the bed's own curve (`bed_f_curve.json`, 0.75 s RMS every 0.125 s): fully under voices, 60% in gaps. Lines < 1.4 s apart stay ducked; the dip depth follows whoever is speaking. Bell dip kept.
- Measured on offline stems: voices clear the music by a median 13–17 dB in every scene (5th percentile ≥ 1.7 dB, at word edges); the only big level moves are the intended lifts into the call, "It all comes home" and the payoff.
- Round 6 (13 Dec, v10): "music noticeably up and down between voiceover and not". Open level now only ~3 dB over the duck, the same 85% bed compensation with or without a voice, lines < 2.5 s apart held ducked, smoothstep ramps (1 s in, 1.3 s out), 1.5 s scene blends, the bell a gentle 4 dB dip. Measured: voiced vs gap within 2 dB in every scene (was up to 9), std ~1 dB per scene, voices still 15–17 dB clear (median).
