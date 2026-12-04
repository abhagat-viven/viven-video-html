# Agents in Spaces for Lawyers: build plan

> **Status (1 Dec, late):** The film is built in `legal-agents/index.html`, with all nine keys, now about 1:43 at a calmer pace (90s isn't a hard limit).
> - **Brought back in line with the storyboard:** the window stays one size on the client side, info cards overlap it as in the storyboard, frame 4 opens with the full nav and Spaces for Lawyers selected, and frame 9 keeps the review in the same box.
> - **Opening (2 Dec, early):** the window opens on the TwinCafe home feed (greeting, TwinCafe assistant card, Adv. Neha's post announcing the NDA agent). The cursor clicks Spaces for Lawyers in the nav, and the space opens on an already lived-in thread (AAFT-style).
>   - The left "Set up by" card is gone. Its point now sits in the checklist as "Comparing with Adv. Neha's sample NDA and redlines".
>   - The space image is a brass scales of justice on plum (`assets/space/scales.png`), with a law-books alternative in the same folder.
> - **Photos:** Neha, Rohan and Ananya are AI-generated (`content/people.md`, `tools/people.py`). The space icon is `assets/space-icon.svg`.
> - **Run:** open `http://localhost:3457/legal-agents/index.html`, then press Space to start, P to pause, 1–9 to jump. Add `?debug=1` to show the timecode and `?t=SECONDS` to open at a given time.
> - **Timing:** `content/timeline.json` controls it. Cues follow spoken words.
> - **Voice not generated yet.** The ElevenLabs key is invalid, so timings use estimated word times and the film plays silent. Once a working key is in `legal-agents/.env`:
>   1. `python3 tools/voices.py add`
>   2. `python3 tools/voices.py generate`, which makes each line separately into `assets/audio/` plus `clips.json`
>   3. Adjust the beat starts in `timeline.json` to fit the real clip lengths.

Updated 1 Dec 2026. This plan turns storyboard v2 (`legal-agents/storyboard.html`) into the recordable HTML film. Where they differ, **this plan wins**. The storyboard isn't being edited any more.

All data is mocked, and the single source for it is `content/sample-nda.md`.

## 1. What changed since storyboard v2

| Change | Effect on the build |
|---|---|
| The advocate is **Adv. Neha** (not Priya Sharma) | Initials N, signature "Neha". The space admin in every scene. |
| **The full left nav appears only on first entry** | Scene 3 opens on the TwinCafe app with Spaces → Spaces for Lawyers selected. After the click, the nav collapses into the closed icon rail, which every later frame keeps (as the real app does). |
| **Images come later** | Avatars (space, Neha, Rohan) are initials or monograms for now. Real images are added in a later pass, the AAFT way (`tools/people.py`). |
| **I write the sample NDA and all the data** | See `content/sample-nda.md`: the NDA, the five built-in problems, the readout, the review, the receipt and the other agents. |
| **Voice: ElevenLabs "Alok - Professional Bank Advisor"** (English, Indian, conversational, male, middle-aged), picked 1 Dec | See section 6. An earlier brief asked for a female Indian voice to match the Spaces section, so flag that the narrator is male. |

## 2. Shape of the film

- **Structure:** S2, escalating demo. The product does the telling, and short serif headlines name each beat. It sits inside Shivaarti's larger Spaces story, which supplies the rhetoric.
- **Register:** R2, calm. Legal audience, on an event screen. Headline words come in at label speed (180ms per word). Holds last 1.5–2.5s, and nothing freezes on screen: the cursor drifts, the caret blinks, the coin spins.
- **One continuous cursor journey (P16).** Every product change is caused by a visible click or by typing.
- **One move between sides:** the 700ms window morph from AAFT. The client side is the window centred with the headline on top. The lawyer side is the window on the right with the headline on the left.
- **Length:** about 1:17, with nine jump keys.

## 3. Engine and files (copied from the AAFT film)

```
legal-agents/
  index.html            the film: one 1920×1080 stage, scales to fit, letterbox bars
  content/
    sample-nda.md       all mocked data (done)
    build-plan.md       this file
    timeline.json       the only timing file: beats, clip starts, keys
    voice-script.md     TTS text vs on-screen text, settings, takes
  assets/
    audio/              narr_*.mp3 + clips.json (durations and word timings)
    people/             avatars, added later
  tools/
    voices.py           copied from aaft-placements/tools, pointed at this folder
    export.py           voices_master.wav + captions.srt for the edit
  storyboard.html       v2, frozen
```

From AAFT, unchanged:
- The film clock, plus `cue()` and `ticker()`.
- `setHead` with the dim-trail, `morph()`, `swapBody()`, `typeInto()`, the streamed answer and the thinking lines.
- The Space gate with a sync flash and beep.
- `?debug=1` timecode, `?bars=`, and keys 1–9 to jump.
- The HTML plays the voice only. Music is added in the edit.

## 4. How a Space looks (the real Space screen, staging 1 Dec, plus the AAFT film)

The legal space copies the real Space screen (reference: the AAFT Placement Prep space on staging), so this film and the AAFT film look like one product:

- **Header:** space logo, **Spaces for Lawyers**, and "38 members · You're a member" underneath (the client is a member; Neha's view says "🛡 You're an admin"). On the right, an **∞ Agents** pill button and a round ⋮ button.
- **Thread:**
  - A date divider ("1 December").
  - **The client's message:** avatar and name above a white bubble. It starts with a lavender **@space** mention chip, with the time at the end. The client types "@space I need my NDA reviewed under Indian law".
  - **The space's reply:** the space avatar with a small purple group badge, the name **Spaces for Lawyers**, then a white answer card. The card runs thinking lines (spin → tick → fold, P7), then the streamed answer, then the time and a **Chime in** chip.
- **Composer:**
  - A **B I U** toolbar, then the placeholder "Message everyone in Spaces for Lawyers, or @space".
  - Below it: +, a **Public** dropdown chip with a dot, the mic and the send button.
  - The footer line reads "Spaces for Lawyers' twin is AI and may make mistakes. Please verify important information. Terms & Privacy". This also backs up the "preliminary" message.
- **Closed nav mode (proposed for every frame after first entry):** the real app keeps a slim icon rail when the sidebar is closed: toggle, search, home, connections, spaces (highlighted), my twin, train, explore, calls and rehearsal labs. The bell and avatar stay top right.
  - At first entry, the full nav **collapses into this rail** (width 186 → 40px, labels fade out first, 350ms ease-in-out). It doesn't slide away.
  - This is truer to the product than a bare window, and it's one continuous motion. It costs about 50px of width.
  - Lawyer-side frames use the same rail.
- **Agents panel** (slides in from the header button): NDA review · Power of attorney · Do I have a case?, each with "Agent · …". This gives the reveal and breadth beats a real UI to point at.
- **Left nav (key 3, first entry only):** matches the staging app as closely as possible (reference: the staging screenshot from 1 Dec). It uses lucide-style line icons, Geist 15px, and the pale lavender pill for the selected row.
  - **Top:** the TwinCafe logo with the sidebar-toggle icon. At the top right of the app, a bell with a purple **19** badge and the signed-in user's avatar (Rohan).
  - **Search** with ⌘K.
  - **Home** (house icon).
  - **Connections** (people icon, chevron up):
    - **Engaged** (chevron), avatar and name rows:
      - Adv. Neha
      - Dr. Ananya Iyer
    - **See all**
    - **Asked you** (chevron down): a stack of five avatars and **+12**
  - **Spaces** (2×2 grid icon, chevron up). Each row has a space avatar; a purple unread dot marks Spaces for Lawyers and Interview Practice Lab.
    - **Spaces for Lawyers** (selected by the cursor)
    - Interview Practice Lab (education)
    - (Trimmed 1 Dec: three people and two spaces, so the nav doesn't crowd the shot.)
  - **Bottom group:** My Twin (user-circle) · Train (graduation cap) · Explore (compass) · Calls (calendar) · Rehearsal Labs (shield).
  - **Motion:**
    - The cursor glides down from Home to Spaces for Lawyers (P16), and the row's hover tint fades in (150ms).
    - On click, the selected pill fills.
    - The nav then collapses into the closed icon rail (see above) as the space opens.
- **New pieces for legal:**
  - the intake form card
  - the readout card and the `NDA readout.pdf` side panel
  - the paid-review card
  - the Razorpay sheet
  - the one-box status
  - the lawyer's queue and review screen
  - the PDF viewer

## 5. Scenes

Times are estimates at about 150 wpm. The real times come from the voice clips (section 6).

### Key 1 · Hook and question (0:00–0:09)
- **Screen:** the gradient ground only.
- **VO 1:** And there's one more thing.
  - P1 spoken-word reveal at 450ms per word, with "thing." landing last after a beat.
- **VO 2:** What if your practice could start working… before you even open the file?
  - Line 1 dims (dim-trail) as line 2 arrives.
  - A closed-file icon fades in under the text and stays shut, with a slight 4px bob.

### Key 2 · The reveal (0:09–0:18)
- **Screen:** the file icon morphs into the **Spaces for Lawyers** space avatar (scale and crossfade, 600ms). The space card builds (P1 at label speed for the name), then the TwinCafe logo fades in top-right.
- **Agents clip on** one at a time, landing on "add agents to your space":
  - NDA review, then Power of attorney, then Do I have a case?
  - Each card slides 40px from its side with a slight overshoot (ease-out, 500ms, 120ms apart). A dashed connector draws in behind it (stroke-dashoffset, 400ms).
- **"+ Add agent":** the slot fades in last at 50% opacity.
  - Inside it, a dim placeholder cycles four ideas: Lease review → Legal notice → Will → Moot partner. Each crossfades in place, 450ms apart, at 40% opacity under the word "Add agent".
  - It's a seed, not a feature list. It pays off in key 8, where every idea flows into this same button.
- **Footer line:** "Agents work across TwinCafe. These are built for lawyers, in Spaces." rises at the end.
- **VO 3:** Introducing Agents in Spaces for Lawyers. Add agents to your space, and put your approach to work, with you always in charge.

### Key 3 · The client asks; the agent gathers and does the groundwork (0:18–0:30.5)
- **Push in:** the camera pushes into the space card (scale 1 → 1.6, 700ms ease-in-out), and the card dissolves into the twincafe.com window.
- **First entry (the only left-nav moment):**
  - The TwinCafe app opens with the left nav visible.
  - The cursor clicks **Spaces → Spaces for Lawyers**.
  - The nav collapses into the closed icon rail (350ms), and the space opens beside it.
- **Ask:**
  - The client types "@space I need my NDA reviewed under Indian law" (35ms per character). The @space mention becomes a lavender chip as it's typed.
  - Send, and the bubble rises.
- **Intake (VO "asks what it needs to know"):**
  - The space replies with the intake card. The three questions arrive 400ms apart.
  - The cursor picks **Receiving**, then **The other side's**; each chip fills with a 150ms press.
  - "The penalty clause and the non-compete" types into the box.
  - On Upload, the file chip drops in with a progress bar (0 → 100%, 600ms) and a green ✓.
- **Groundwork (VO 5):**
  - The form collapses to "✓ Your answers · 3 · NDA attached" (height to 0, 320ms).
  - The P7 checklist runs, with lines 500ms apart: Reading the document → Checking clauses under Indian law → Checking what's missing. Each spins, then ticks.
  - A card slides in at bottom left: "Set up by Adv. Neha": her brief and guardrails, a sample NDA with her redlines, and Indian law with her fee and turnaround.
- **VO 4:** Take an NDA. Your client shares it in your space, and the agent asks what it needs to know.
- **VO 5:** Then it does the groundwork, guided by your examples and the jurisdiction you set.

### Key 4 · The preliminary readout (0:30.5–0:35)
- "ⓘ NDA readout ready" fades in.
- The readout card rises, and its key-terms rows stream in 80ms apart. The **✦ AI-generated · Preliminary** tag pops in last (scale 0.9 → 1, 250ms).
- The cursor clicks **Open readout**. The main column slides left while the `NDA readout.pdf` panel slides in from the right (450ms ease-out).
- The panel scrolls gently from the key terms down to **Flagged for review · 5**. The five issue rows rise 90ms apart, with the severity chips colour-filling as each lands.
- **VO 6a:** Your client gets a clearly labelled preliminary readout, with the issues flagged.

### Key 5 · Paid for: offer, Razorpay, one box (0:35–0:44.5)
- **Offer:**
  - The panel closes, and the paid-review card rises under the readout.
  - The title types in at label speed, then the three bullets tick in 120ms apart.
  - The "Set by you" card enters from the right: your fee, your turnaround, paid to you in your space.
- **Pay:**
  - The cursor clicks **🔒 Pay ₹1,000.00**, with a press of scale 0.96 for 120ms.
- **Razorpay, 3.5s in all** (built from the recording, nda-full 1:24–1:38):
  1. The space dims (rgba(17,24,39,.45), 250ms). The sheet rises with a navy header and the TwinCafe tile: "Processing your payment" (0.5s, translateY 40 → 0).
  2. "Confirming Payment": the gold coin spins (scaleX 1 → 0.18 → 1 every 0.8s), and a blue speed-streak fans in from the left behind it (scaleX 0 → 1). This runs 1.2s.
  3. The green sheet takes over: "You will be redirected in 5 seconds / Payment Successful".
     - The check badge pops (scale 0.2 → 1.15 → 1, 300ms) and the tick draws (stroke-dashoffset, 280ms).
     - Eight lime sparks fly out and fade.
     - The receipt card rises: TwinCafe · ₹1,000 · pay_… · Visit razorpay.com/support.
     - This runs 1.8s.
  - A music hit lands on the green.
- **One box:**
  - The sheet drops away (translateY 40px, fade, 300ms).
  - The readout and offer cards **fold into one box** (FLIP: the offer card's height animates to 0 as its content crossfades into the box footer, 450ms).
  - The box shows the readout, then a divider, "Paid ₹1,000 · Sent to Adv. Neha" and a bold amber **● Pending review**. The pill's dot pulses at 1.6s.
- **VO 6b:** For your written review, they pay your fee, right inside your space.

### Key 6 · The lawyer reviews, refines and signs off (0:44.5–0:55.5)
- **Morph to the lawyer side** (700ms): the window slides right, and swapBody shows Neha's view of the same space.
- **Queue item:** the new review lands at the top with a 1.2s pale highlight sweep. The bold **● Pending review · Start** button pulses once.
- **Expanded issues:** clauses 3, 5 and 7 open one after another (height auto, 350ms, 200ms apart). Each shows its issue and a green "Draft: …" line.
- **Left column:** the headline "Everything captured, *structured*". The three items tick in on the VO nouns: the document, the key issues, a draft review.
- **"You review. Refine. Sign off."** Each word lights from dim as its action happens:
  - **Review:** the cursor clicks Start, and clause 3 opens with its Original and Proposed wording.
  - **Refine:** the caret goes into the proposed wording, and "and to the non-solicitation of employees for twelve months" types in, highlighted green.
  - **Sign off:** the cursor clicks **Approve and send**. The button fills, then shows a ✓ for 400ms.
- **VO 7:** And it reaches you with everything captured and structured: the document, the key issues, a draft review.
- **VO 8:** You review. Refine. Sign off.

### Key 7 · Back to the client, signed off (0:55.5–1:00.5)
- **Morph back** to centre, on the client's space.
- The one box flips its status: the amber **Pending review** crossfades to green **✓ Reviewed by Adv. Neha**, with a soft green glow ring (600ms).
- "My review of your NDA" streams in, then the PDF chip appears.
- The cursor clicks the chip. The PDF viewer slides in from the right, and its page scrolls slowly past Neha's letterhead, then the clause 3, 5 and 7 redlines (the struck text draws its strike line, 200ms each), to her sign-off. The signature writes on (stroke-dashoffset, 600ms).
- **VO 9:** Your signed-off review goes straight back to your client.

### Key 8 · Just the beginning (1:00.5–1:11)
Breadth runs at two speeds: the two real agents get the full card-and-screen treatment, then the ideas rush past.

- **Set up (0.8s):**
  - The window shrinks to the left (morph to 1040×700 at left 110), leaving the right third empty for the cards.
  - The headline becomes "NDA review is just the *beginning*".
- **Power of attorney (about 2.8s, on "Power of attorney drafts"):**
  - A card slides in from the right edge: **Power of attorney** · Agent · "Collects the facts, drafts the deed" (ease-out, 500ms, 40px overshoot).
  - As it lands, a soft glow runs from the card to the window, and the window swaps (swapBody, 260ms) to the POA screen:
    - the client's message "I need a POA to sell my flat in Pune, signing from Dubai"
    - the space's reply with the document summary
    - a "blanks to fill with your lawyer" counter that counts 0 → 25 (600ms)
- **Do I have a case? (about 2.8s, on "Do I have a case?"):**
  - The POA card slides up and settles dim (0.55 opacity, scale 0.94). The case card slides in under it: **Do I have a case?** · Agent · "Turns the client's story into a case brief".
  - The window swaps to the case screen: the client's story bubble ("My landlord kept my ₹1.2 lakh deposit"), then the first-view chips.
  - **Worth pursuing but act fast** fills, and a red deadline tag pops in beside it: "Send notice within 30 days".
- **The idea sweep (about 3.5s, on "And any agent your practice needs next"):**
  1. **Step back:** the window and both cards scale to 0.92 and fade to 35% (300ms). This is the anticipation before the big move.
  2. **Rows:** four rows of pills sweep across the whole stage in front of the faded window, alternating directions at different speeds (P17 marquee, linear, the one allowed exception). One row per category in the launch ideas list: **Review · Draft · Advise · Back office**. Each row's label sits fixed at the left edge in small caps.
  3. **Starred ideas** are filled pills (pink tint); the rest are outline pills. Up to three starred pills (Employment contract review, Rental and lease review, Legal intake and triage) slow and brighten for about 400ms as they cross the centre, so a viewer catches real names at speed.
  4. **Converge:** the rows slow, the window returns to full opacity, and every pill flies along a curved path into the **+ Add agent** button, which slides into the window's Agents panel (pills stagger 15ms apart and shrink to 0.2 as they arrive).
  5. **Payoff:** the button pulses once (scale 1 → 1.08 → 1) and its counter reads **+25**. A whoosh rises under the rows, with a soft hit on the pulse.
- **VO 10:** And NDA review is just the beginning. Power of attorney drafts. "Do I have a case?" And any agent your practice needs next.
- **Why it's framed as "Add agent":** none of the 25 ideas are built. Ending on the add button says lawyers *can build* them, not that we *ship* them. It's honest in front of media and the stronger message. The agent builder is still in review (Ishan's PR), so confirm the line with Shivaarti.
- **Rejected alternative:** a P21 rolodex ("An agent for… lease review / legal notices / wills…" cycling in one slot). It's tidier, but it reads as a list. The sweep reads as volume, and the funnel gives it a destination.

### Key 9 · End card (1:11–1:17)
- The window shrinks into the space avatar (scale to 0.08 at the avatar's position, 700ms), and the avatar fades.
- "Agents in *Spaces for Lawyers*" lands by P1 at label speed. "Your approach, put to work. Your judgment, *always yours.*" follows at 450ms per word.
- The TwinCafe logo settles with P10, a motion-blur settle (600ms, once).
- **VO 11:** Agents in Spaces for Lawyers. Your approach, put to work. Your judgment, always yours.

## 6. Voice, timing and modulation

**Voice:** ElevenLabs **Alok - Professional Bank Advisor**, ID `ojNjxYKrSUDwsRrANSYc`.
- The ID comes from a third-party mirror of the ElevenLabs library, so verify it through the API before generating.
- The AAFT key in `aaft-placements/.env` is now rejected as invalid. Put a fresh key in `legal-agents/.env` (git-ignored) as `ELEVENLABS_API_KEY=…`. Don't paste it in chat.
- The first API step adds Alok from the shared library to the account, which is needed before it can generate.

**How I'll handle timing and modulation:**
1. **Script → TTS text.** Numbers and abbreviations are written out for speaking: "NDA" → "N D A", "₹1,000" → "two thousand rupees", "DPDP" → "D P D P", "Adv." → "Advocate". On-screen text keeps ₹ and digits.
2. **Settings to start from:** Multilingual v2; stability 0.5, similarity 0.75, style 0.15, speaker boost on, speed 0.95. That gives a calm read, a touch slower than default.
3. **One continuous take** of all 11 lines, so the tone and pace stay consistent. I'll generate 3 takes and pick one by listening, then retake single lines only if one is wrong.
4. **Word timings** come from the `with-timestamps` endpoint. The take is cut into `narr_01…narr_11` at sentence ends. Durations and word times go into `assets/audio/clips.json`.
5. **Spacing** lives in `timeline.json`, as in AAFT:
   - each beat's clip starts 0.3s in
   - about 0.5s between clips within a beat
   - about 1s where the film changes idea (after the hook, before the lawyer side, before breadth)
   - the Razorpay sequence and the one-box fold sit in a 1.5s gap with no voice, so the payment gets its own moment
6. **Visual cues hang off spoken words, not seconds:**
   - agents clip on at "add agents"
   - the Pay click lands on "pay your fee"
   - Review, Refine and Sign off light on their words
   - the POA and case swaps land on their names

   Retiming means re-running the voice, not editing scenes.
7. **Deliverables for the edit:**
   - `voices_master.wav` (48 kHz, 24-bit, from film time 0:00)
   - `captions.srt` (from the word timings)
   - the music cue sheet, with hits on the green Payment Successful, Approve and send, and the end card

## 7. Build order

1. Engine shell: copy and trim AAFT's stage, clock, keys, gate, `setHead` and `morph`.
2. Static UI for every scene from the mocked data. Check each key against the storyboard frames.
3. Choreography per key, using placeholder timings in `timeline.json`.
4. Voice: verify the voice, generate takes, pick one, cut it, write `clips.json`, retime to the words.
5. Polish: the Razorpay sequence side by side with the recording, cursor paths, holds.
6. Avatars and images (later pass), then the recording in Screen Studio, then export.

## 8. Open items

- **Voice:** Alok is picked. It still needs a fresh ElevenLabs key, and the team should know the narrator is now male.
- **Name:** "Agents in Spaces for Lawyers". Confirm with Shivaarti.
- **NDA intake widget:** if engineering's screen lands, match it; otherwise the mocked form stands.
- **Space header subtitle:** "Adv. Neha, space admin · 38 members". Confirm the member count is fine.

## 9. Review pass (2 Dec, before voice)

Method: one real-time playthrough was recorded headless at 1920×1080 (no page errors, and the film clock tracked wall time with no drift), then read from 1-second overview sheets and 10fps motion strips.

**Fixed**
- **Voice overlap:** two lines ran into the next beat's line (7 into 8, and 10a into 10b). The engine now enforces a 0.6s breath between lines and slides later beats when a line runs long. This also protects the real voice.
- **Hook:** "thing." lost its pink (the word reveal overwrote the colour).
- **Reveal:** the hold after the agents clip on sat frozen for about 6s. The card and agents now drift gently (R2: holds never freeze).
- **Entry:** about 4s of silent home-feed time before the space opened. The cursor gets there 0.6s sooner, and the beat is 1.0s shorter.
- **Lawyer switch:** the window slid across blank for about 1.2s. Neha's queue now arrives with the new page.
- **After "Sign off.":** a 3.5s still with no voice and no motion is now 1.7s shorter.
- **Idea sweep:** the rows sat in the upper half, leaving the bottom third empty. They're now centred.

**Judgement calls (not changed)**
- "Set by you" (6b) and "Ready for your review" (7) are side cards of the same kind as the removed setup card.
- Length is about 1:48 on estimated VO. The real voice will likely be faster, and the overlap guard handles either.
- The push-in from the reveal card into the app crossfades for 2–3 frames (a zoom-through, P3). It's intentional, but could be a plain cut if you prefer.

## 10. Voice (2 Dec)

- **Voice:** ElevenLabs "Alok - Professional Bank Advisor" (`ojNjxYKrSUDwsRrANSYc`, confirmed through the library API). It's used directly by ID, because the key has no voice-write permission, so Alok isn't added to the account.
- **Generation:** 13 lines, one request each, with Multilingual v2, stability 0.5, similarity 0.75, style 0.15 and **speed 0.85**.
  - At speed 0.95 the read ran at about 190 wpm. At 0.85 it averages **151 wpm**, the calm R2 pace.
  - Scripted pauses are written into "You review. Refine. Sign off." (0.5s each) and into the end line.
- **Timing:** the film runs **1:44** on the real clips. Every word cue resolves to its word: agents on "Add", Pay on "pay your fee", and Review, Refine and Sign off on their words. No two lines come within 0.5s of each other.
- **For the edit:** `python3 tools/export.py` writes `deliverables/voices_master.wav` (48 kHz / 24-bit, −16.4 LUFS, from film time 0:00) and `deliverables/captions.srt` (27 captions, on-screen wording, timed to the spoken words).

## 11. Music and sound (2 Dec)

- **Line 2:** the "…" made the voice fill the pause with an "uh". It now has a scripted 0.5s pause, verified as clean silence. A more conversational take is saved for comparison at `assets/audio/takes/narr_02__B_conversational.mp3`.
- **Music:** ElevenLabs Music bed `assets/music/bed_a.mp3` (108s; felt piano, plucked arpeggios, airy pads, about 96 BPM, no drums). It plays in the film by default: it fades in, ducks under every voice line and rises in the gaps. `M` toggles it and `?music=0` turns it off.
- **Effects** (`assets/sfx/`, all quiet), each heard only in real playback, never while jumping:
  - typing on the client's question, the "worry" field and Neha's refine
  - send, upload done
  - the payment success "ting"
  - Neha's approve chime
  - the idea-sweep whoosh and the "+ Add agent" pop

  `?sfx=0` turns them off.
- **Fee:** ₹1,000 (was ₹2,000), everywhere on screen. The voiceover only says "your fee".
- **Idea sweep converge (2 Dec):** the steps now happen one at a time:
  1. The pills gather into a single "+ Add agent · +25 ideas" component on the empty stage.
  2. The app fades back in at full size (resized while invisible), with the Agents panel already open.
  3. The component flies into the panel's Add agent slot, which pulses.
  The old version brought the window back mid-flight at its smaller breadth size, which crushed the thread and the composer behind the panel.

## 12. Script, voice and music, round 2 (2 Dec)

- **Script** rewritten for continuity, keeping the "you / your client" rule:
  - "Here's how it works" links the reveal to the demo.
  - The groundwork line names exactly what the checklist shows.
  - "The request lands with you" replaces the vague "it".
  - "You review it, refine it, and sign it off" is one falling sentence.
  - The breadth line reads as full sentences.
  - "And you can add any agent…" sets up the add slot.
- **Voice:** one continuous Alok take (the AAFT approach) cut into lines, with his library defaults (stability 0.5, style 0) at speed 0.85.
  - Pace is 161 wpm. The AAFT narrator was 135; Alok's default speed is about 198.
  - Pitch check: sentence endings are now flat or falling. The line-by-line takes rose like questions on about half the endings.
  - A Ranbir (AAFT narrator) take of the same script is saved for comparison: `assets/audio/takes/ranbir_take.mp3`.
- **Card:** the gathered component now reads "Your next agent · 25+ ideas"; the panel slot stays "+ Add agent".
- **Music:** two upbeat options. `bed_b` (default: plucks, claps, 116 BPM, lands on a final hit) and `bed_c` (marimba, light four-on-the-floor kick, 120 BPM). Switch with `?bed=b|c`; the calm original is `?bed=a`.
- **Length:** about 1:51.
- **Narrator switched to Ranbir (2 Dec, later).** "Ranbir - Warm and Friendly" (`9PvnT6XRzlljoaDG6Knu`, the AAFT narrator), one continuous take with the AAFT settings (stability 0.6, style 0.05, default speed).
  - Pace is 155 wpm. Sentence endings fall or stay flat, and the filler scan is clean.
  - The "uh" came from words running together: "can **add any**" read as "can uh any", and "shares **an** NDA" reduced "an" to "uh". The lines now read "And you can **build** any agent your practice needs next." and "Your client shares **their** NDA in your space."
  - The card reads **"Build an agent · 25+ ideas"**, on one line and sized to its content.
