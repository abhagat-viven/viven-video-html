# Placement Spaces film: build plan

Locked 3 Dec 2026 from storyboard v2.8 (`spaces-film/storyboard.html`, published at the storyboard link). From here on, **this plan wins** where it differs from the storyboard, and the storyboard is frozen unless a scene is added (storyboard it first, then build).

## 1. What's locked

- **Audience:** the student. The narrator speaks to them as "you"; the college shares the film.
- **Message:** your placement Space is the one place for all of it: **Know · Learn · Ask · Practise**.
- **Structure (22 frames, ~2:45 with the conversational narration):** opening micro-dramas (1a–1d) → Spaces for every community (2) → into your Space (3) → Know (4) → Learn (5) → Ask, then private (6–7) → Practise from the chat (8–10a) → the case call with a fast-forward (11a–11d) → attempt page (12) → ask what to work on (13) → interview-day payoff (14) → end card (15).
- **UI:** the spaces-next design (the 3 Dec design recording) throughout. Space name **Placement Cohort 2026**. The call and attempt page come from the AAFT film.
- **Cast (fictional):** Kavya (student, "you"), Meera (placement team), Arnav (batchmate), Rohit (senior). Companies: Corvane Consulting, Halden Bank, Lumen Analytics.

## 2. Script (v2, conversational, recorded 4 Dec)

The narrator voices each typed question and says what came back. Recorded as one take per speaker; durations are the cut clips.

| ID | Beat | Speaker | TTS text (screen keeps CV, 8%, TwinCafe) | Clip |
|---|---|---|---|---|
| narr_01 | 1a–1c | NARR | Placement prep is all over the place. Group chats begging for the same file. Old casebooks from batches ago. And a senior who might reply... or might not. | 9.9s |
| narr_02 | 2–3 | NARR | Twin Cafe Spaces give every community its own Twin. This is your batch's placement Space: one place for all of it. | 8.0s |
| narr_03 | 4 | NARR | Know what's coming. Just ask, "When is Corvane coming?" The Space checks the placement calendar: the talk is on the fourteenth, and interviews are on the seventeenth. | 9.9s |
| narr_04 | 5 | NARR | Learn from what others faced. Ask, "What have people from our batch been asked in Corvane's case round?" It pulls from your batch's debriefs: market sizing first, then why consulting. Every answer shows its sources, and your placement team can chime in. | 16.5s |
| narr_05a | 6 | NARR | Some questions are just about you. For those, switch to private. | 4.3s |
| narr_05b | 7 | NARR | Only you and the Twin can read it. Share your C-V, and ask which interviews to try first. It ranks three for you, starting with Corvane's case round. | 9.5s |
| narr_06a | 8 | NARR | Then practise. Your Space has Twin Agents built in, so just ask, "Can I practice an interview?" | 6.3s |
| narr_06b | 9a | NARR | It gives you choices. Pick a role from your Space, or upload the job description, | 5.2s |
| narr_06c | 9b | NARR | choose how long, | 1.0s |
| narr_06d | 10a | NARR | and your interview is built around your C-V and that role. Change anything you like, then start. | 6.4s |
| int_11a | 11a | INT | Our client is a retail chain. Margins fell from eight percent to five in two years. Where would you start? | 7.7s |
| kav_11a | 11a | KAVYA | I'd split it into revenue and cost per store, and see which one moved. | 4.8s |
| int_11b | 11b | INT | Revenue is flat. Costs are up three points. What do you look at first? | 5.4s |
| kav_11b | 11b | KAVYA | Logistics. They opened forty stores but kept the same two warehouses. | 5.1s |
| narr_07 | 11b | NARR | It listens to your answer, and pushes back, like a real interviewer would. | 4.4s |
| narr_07b | 11c | NARR | Twenty minutes later. | 1.3s |
| int_11d | 11d | INT | That's all from my side. Thank you, Kavya. | 3.4s |
| narr_08a | 12 | NARR | Every attempt shows what went well, and what to improve. Your second try? Three out of four, up from two. | 7.1s |
| narr_08b | 13 | NARR | Then ask the Twin, "What should I work on before I retake it?" It points you to the casebook cases that fix your weak spots. So the next one is better. | 9.4s |
| narr_09 | 14 | NARR | Interview day. Every question answered. Every round practised. You walk in ready. | 5.9s |
| narr_10 | 15 | NARR | Know. Learn. Ask. Practise. Your placements, in one Space. | 6.0s |

`narr_06b`–`narr_06d` are one sentence read continuously in the take, then cut at the commas so each piece lands on its frame. The v1 script and take are kept in `assets/audio/takes/` (`narr_take_v1.mp3`, `clips_before_conversational.json`).

## 3. Voices

- **Auditions first** (`assets/audio/takes/audition/<role>/`, numbered files, same hero lines for every option). The producer picks by ear.
- **Picked 4 Dec:** narrator **Alok** (eleven_v3, the Twin Agents narrator), interviewer **Briggs** (multilingual_v2, as in AAFT), Kavya **Zara** (eleven_v3). Auditions are in `assets/audio/takes/audition/`.
- **4 Dec feedback round 1:** upbeat music bed on by default (`assets/music/bed_a.mp3`, ElevenLabs Music, indie-pop plucks ~116 BPM, −16 LUFS, ducked under every voice line; `?bed=b` marimba alternative, `?music=0` off, M toggles). Softer send sound (`send_2`; `?send=1|3` to compare, old one in `assets/sfx/takes/`). Fast-forward sound: three options (`ff_a` whoosh riser, default; `ff_b` speeding clock with a chime; `ff_c` tape whir), `?ff=a|b|c` to compare. The first try, sped-up interview chatter, was rejected and is kept in `assets/sfx/takes/`. QR removed from the end card; logo and link centred. Interview length stays 20 minutes everywhere (picked on the length screen, shown on the ready card, said in the VO).
- **Recording:** each speaker reads all their lines as one take, then `cut` splits it into clips and writes `assets/audio/clips.json` (durations and word timings). Normalised to −16 LUFS.

## 4. Engine (copied from legal-agents/index.html)

- One 1920×1080 stage scaled to fit, letterbox bars (`?bars=`), the Space gate with a sync flash and beep, keys to jump scenes, `?t=` to start anywhere, `?debug=1` timecode.
- `content/timeline.json` is the single timing source: beats with `start`, `clips`, `name`. Cues anchor to spoken words with `W(id, word)`.
- The HTML plays the voices only. Music goes on in the edit (`?music=1` for a preview bed later). SFX: fragments landing, the menu click, upload, the call connecting, the score dots, the payoff flips.
- Chrome from the storyboard (spaces-next nav, header, private bar, composer, Twin cards) is reused as components, not redrawn.

## 5. Placeholders that stay in the build (tagged in the storyboard)

Dates and the "Just ask" line (4), Learn answer and chime-in (5), the CV ranking (7), the case dialogue (11a–11d), scores and feedback (12–14), the three non-placement Space names (2), and the end-card link (15). Each lives in one `COPY` object in `index.html`, so swapping in real content is a one-place edit.

## 6. Order of work

1. Voice auditions → the producer picks.
2. One take per speaker → cut → `clips.json`.
3. `timeline.json` from real clip lengths.
4. Build `index.html` scene by scene (opening → Know/Learn/Ask → Practise → call → payoff/end), checking each in headless Chromium (`scripts/play.cjs`).
5. Publish the film as an Artifact; export captions, voices master and voiceover timestamps.
