# Build plan: TwinCafe intro film (IIT Delhi Alumni Day)

Decisions that override the storyboard (`storyboard.html`, v3.1). The storyboard is frozen from here, except for new scenes.

## Delivery
- Plays at the venue **with sound**: narrator (Alok), Meera's twin (lip-synced clip), sound effects, music bed.
- The film is an Artifact first. The user records it with **Screen Studio** (zoom-ins added there), so keep the
  cursor only where a click happens and leave room around the UI a zoom will frame. No `render.cjs` MP4 for now.
- Space starts the film and goes full screen; sync flash at 0:00 (`?flash=0` turns it off).

## Story (v3.1)
- Meera is a fictional alum from the **2005 batch** (her portrait reads about 40); Arjun is a fictional founder from
  the **2019 batch**. First names only.
- Frame 9 is Meera's morning (`assets/people/meera_morning.jpg`), not Arjun's.
- Frame 10: five cards — Ashutosh, Sandesh, Chetan Bhagat (all three TwinCafe people, OK given), the IITD Alumni
  Association's twin, then the dashed "Your twin" card.
- Frame 11: the B2 line and the IITDAA × TwinCafe lockup only. No button, link or QR code.
- Frames 8–9 (agents) are shown as available, as drawn.
- "Sixty years of IIT Delhi alumni": the first batch graduated in 1966. The alumni office's site does not list a
  "Diamond Jubilee Alumni Day" for 2026, so frame 1 says "Alumni Day" until the team confirms the event name.

## Voice
- Narrator: Alok, eleven_v3, one take (`assets/audio/takes/narr_take.mp3`), cut into `narr_01`–`narr_11`.
- Meera's twin: **Kiran** (`aeot7wcpR1uC2SDFDrFs`, eleven_multilingual_v2), picked by ear on 17 Dec from five
  auditions (`assets/audio/takes/audition/meera/`). The existing `meera_07` line and lip-sync clip already use her,
  so nothing is re-rendered.

## Pace (17 Dec, after the first cut)
- Narration: re-recorded as ONE take (17 Dec; lines recorded alone sounded different), then 1.15× (`tools/speed.py 1.15 --keep`;
  1x clips in `assets/audio/takes/clips_1x/`). 1.25× on the new take felt too fast. Meera's line stays 1x.
- Take 3 (17 Dec, for the new frame 10 line "Fellow alumni are already making their twins. Find your batchmates,
  and make your own.") read ~6% slower, so it runs at 1.2× to keep the same pace; starts unchanged (--keep).
- All images are fetched and decoded before Start (`window.PRELOADED`), so no scene waits on the network.
- The timeline was built at 1.25× on a 120 BPM grid, then stretched by 1.25/1.15 together with the beds (atempo 0.92 →
  110.4 BPM, 1:41), so cuts stay on the beat. To change pace again: stretch starts and beds by the same ratio.
- Every scene cut (`B(id) - 0.3`) lands on a beat of a 120 BPM grid from t=0 (`speed.py` snaps beat starts).
- v3.2–3.3: new beat 8b "While she slept" (`narr_06b`, recorded alone); 10b (Chetan's real answer) tried and cut;
  10 flows into 11 (cards shrink into the end card's faces). Frame 3 keeps moving: continuous notifications with a
  soft `ting`. Push into "@Meera?"; Meera's twin fills the screen as she speaks.

## Sound
- Music: `assets/music/bed_electro.mp3` is the default (picked 17 Dec over keynote and india, all from `tools/music.py`; the first bed `bed_beat.mp3` was "childish").
  Earlier default: `bed_beat.mp3` ( `tools/music.py`, a composition plan built to the timeline: soft
  opening, drums on the frame 3 cut, breakdown under the call, lift for 8b, anthem for the alumni ending). The
  Spaces film's `bed_a.mp3` stays as option B.
- Effects in `assets/sfx/`: `tick`-style `pop` for notifications and knowledge items, `whoosh` for the profile move,
  `send_1` for Arjun's question, `connect` for the call, `upload` for the deck, `tap` for clicks.

## Round of 17 Dec evening
- Palette: the house look of the Spaces and interview-prep films. Headline accent pink `#E44D86`; grounds peach/pink/
  periwinkle/rose on `#F6E6E0`. The product's purple `#5F3DCC` stays only inside real UI (buttons, twin ring).
- Frame 7 follows the donation film's ask layout: headline + Arjun's speaker card (SPEAKING waveform, words as he
  says `arjun_07`) on the left, the call window with her twin's video on the right, her reply word by word under it. Voice auditions in
  `assets/audio/takes/audition/arjun/` (Shlok, picked by ear on 17 Dec). One bar of the call's
  breakdown repeated in every bed (`assets/music/pre_arjun/` has the beds before), later beats shifted by that bar.
- Frame 8: the chat panel stays hidden until just before Arjun uploads the deck.
- 18 Dec: card order is Chetan, Ashutosh, Sandesh, IITDAA, Your twin (frame 10 and the end card). Frame 10 holds one more
  bar for a real chat with Chetan's twin (question asked from the user's account; the reply is excerpted in his words,
  full text in `reference/chetan_answer.md`, git-ignored). Beds before that bar: `assets/music/pre_chetan/`.
- 18 Dec, v3.4: new frame 9b. Chetan Bhagat's real twin, before the alumni page: "IIT Delhi alumni are already making
  their twins, too. Chetan Bhagat, bestselling author and class of '95, is one. Ask his twin what he'd tell his
  first-year self." (asker labelled "An alum": we asked from our account). Frame 10 is only the ask ("Find your
  batchmates, and make your own."; headline "Now, your turn"). Whole narration re-recorded as one take, at 1.15x.
  The Electronic bed was regenerated to this timeline (`tools/music.py electro`, generated at 120 BPM then slowed by the
  timeline's stretch); the other beds no longer fit and are off the start gate. Film 1:58.5.
- 18 Dec, later: back to the earlier Electronic bed (user preferred it), +4 alumni bars; 9b shows only his first sentence; 10 and 11 tightened (no lingering). Film 1:51.
