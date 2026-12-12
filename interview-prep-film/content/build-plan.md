# Interview Prep in Spaces film: build plan

Locked 10 Dec 2026 from storyboard v1.6 (`interview-prep-film/storyboard.html`). From here on, **this plan wins** where it differs from the storyboard, and the storyboard is frozen unless a scene is added (storyboard it first, then build).

## 1. What's locked

- **Why this cut exists:** the college's feedback on the full Placement Spaces film. The Know and Learn half depends on firm-visit dates and batch debriefs that can't be shown accurately for every college; the interview half held up. This is the tactical, interview-only version. It is shared by the placement team as a link or MP4, not necessarily on YouTube.
- **Audience:** the student ("you"). The narrator never names a firm's visit date.
- **Message:** **Ask · Practise · Improve**, "Your interview prep, in one Space." The end card adds "Use the invite link from your placement team".
- **Structure (20 frames, ~2:14):** the batch chat (1) → the pull (1d) → every community, its own Twin (1e, the full film's beat, restored) → what its Twin knows (2) → skip the group chat, ask (2a–2b) → switch to private and share the CV (2c–2d) → ask for a mock (8) → the full film's setup, call, attempt page and "what to work on" (9a–13) → payoff (14) → end card (15).
- **Step strip** (top-left): 1 · Ask lights on the answer (2b), 2 · Practise on the call (11a), 3 · Improve on the attempt page (12).
- **The question (2a–2b):** "@space How do I prepare for consulting case rounds?", the question in the batch chat in frame 1. The answer is a short plan built only from what the placement team shared in frame 2 (the Case Club casebook 2026, a guesstimate pack, a frameworks sheet). A 👍 count climbs 1 → 14 on the answer (only if the product has reactions).
- **Realism (review, 10 Dec):** "mock", the word students use, in frame 8 and the end card; the casebook is the Case Club's; Rohit's DM shows WhatsApp's blue ticks and "Read · 2 days ago"; the payoff ends on 3/4 with the two weakest criteria up from 1 to 3 (no perfect score).

## 2. Script

Narrator take v2 was recorded 10 Dec as one take in Alok's voice (`tools/voices.py onetake NARR`). The v1 take is kept as `assets/audio/takes/v1_narr_take.*`. Everything else is the full film's clips, copied as is from `spaces-film/assets/audio/`.

| ID | Beat | Speaker | Line | Clip | Source |
|---|---|---|---|---|---|
| narr_01 | 1 | NARR | Your interview is six days away. The batch chat is full of the same prep questions. And the senior you asked for a mock... hasn't replied. | 8.6s | take v2 |
| narr_02s | 1e | NARR | Twin Cafe Spaces give every community its own Twin. This is your batch's placement Space: one place for all of it. | 8.0s | spaces-film (narr_02) |
| narr_02 | 2 | NARR | Its Twin knows what your placement team has shared. | 2.8s | take v3 (alone) |
| narr_02a | 2a | NARR | So skip the group chat, and just ask: | 2.3s | take v2 |
| narr_02b | 2b | NARR | "How do I prepare for consulting case rounds?" It answers in seconds, from what your placement team shared. | 5.8s | take v2 |
| narr_03a | 2c | NARR | For anything about you, switch to private. | 2.4s | take v2 |
| narr_03b | 2d | NARR | Only you and the Twin can read it, so share your C-V. | 3.5s | take v2 |
| narr_06a | 8 | NARR | Then practise. Your Space has Twin Agents built in, so just ask, "Can I do a mock case interview?" | 6.3s | take v2 |
| narr_06b–d | 9a–10a | NARR | It gives you choices… Change anything you like, then start. | 5.2 + 1.0 + 6.4s | spaces-film |
| int_11a, kav_11a, int_11b, kav_11b | 11a–11b | INT, KAVYA | The case and the pushback | | spaces-film |
| narr_07, narr_07b | 11b–11c | NARR | It listens to your answer… · Twenty minutes later. | | spaces-film |
| int_11d | 11d | INT | That's all from my side. Thank you, Kavya. | | spaces-film |
| narr_08a, narr_08b | 12–13 | NARR | Every attempt shows… · Then ask the Twin… | | spaces-film |
| narr_09 | 14 | NARR | Interview day. Every question answered. Every round practised. You walk in ready. | 5.9s | spaces-film |
| narr_10 | 15 | NARR | Ask. Practise. Improve. Your interview prep, in one Space. | 4.8s | take v2 |

`narr_02a` runs on into `narr_02b` (a colon, read as one sentence, cut at the pause; 0.3 s breath).

## 3. Changes in the reused scenes

- Motion into Placement Cohort (1d, 1e) follows GSAP principles on the film's own WAAPI clock (so seeking still works): GSAP eases as cubic-beziers (`GS`), arcs via keyframe offsets, overlapping tweens, 90 ms staggers, and a shared-element FLIP from the card into the window (one path and ease for both; the crossfade on its own short clock).
- The cursor shows only while it moves or clicks (`curAuto()`: hidden after 1.4 s idle, back just before its next action).
- Frame 8: no ranked answer behind (the private chat is fresh). Kavya types "Can I do a mock case interview?" and sends the CV chip from 2d with it; the suggestion chip keeps the product's wording and sits above the taller composer.
- Frame 13: "from the Case Club casebook 2026" and "retake… this week" (no firm-visit date).
- Frame 14: the first card is the case-prep answer; attempts 2/4 → 3/4 → 3/4 with "Data fluency 1 → 3 · Synthesis 1 → 3 since attempt 1"; the third caption is "Any time you ask."
- Frame 15: "Ask. Practise. Improve. / Your interview prep, in one Space.", then the logo and "Use the invite link from your placement team". No URL, no QR.

## 4. Engine

Copied from `spaces-film/index.html` (music bed on by default, send and fast-forward sounds, start-gate options). Timing is in `content/timeline.json`: frames 9a–14 keep the full film's spacing. Keys 1–9 jump to the batch chat, the Space, private, the mock, the call, the attempt page, what to work on, the payoff and the end card. The start gate's "Play from the fast-forward" follows the timeline.

## 5. Placeholders (tagged in the storyboard)

The prep-material file names and counts (2, 2b, 13, 14), the 👍 count (2b), Meera's posts (2), the case dialogue (11a–11d), scores and feedback (12–14) and how students join (15).

## 6. Open with product and the college

- Does every placement Space have prep material uploaded, and does the placement team share it as files in a post (frame 2)?
- Do answers in a Space show reactions (the 👍 in 2b)?
- Do placement teams set up practice interviews in the Space (2, 9a)?
- Can the Twin read attempt scores in private chat (13)?
- Do students join by an invite link from the placement team (15)?
