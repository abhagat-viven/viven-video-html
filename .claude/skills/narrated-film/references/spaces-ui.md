# TwinCafe Spaces UI kit (spaces-next)

The film UI for anything set inside a TwinCafe Space. It was rebuilt from a screen recording of the
spaces-next design (3 Dec 2026), and the composer was matched to the live design prototype's
computed styles. **Start every new Spaces film by copying these builders from
`spaces-film/index.html`**, not by redrawing. They already carry the product's spacing, colours and
icons, and every note below came from a review round.

The film draws the product at **0.75 scale** inside a 1280-wide browser window on the 1920×1080
stage: real 16px text → 12px, 36px buttons → 27px. When you take numbers from the design site,
multiply by 0.75.

## Where the real design lives

- **The design prototype site.** Its URL is in the user's local memory, not in this public repo;
  ask if it's missing. Open it in the built-in browser and read the computed styles with
  `javascript_tool` (`getComputedStyle`, `getBoundingClientRect`, `svg.outerHTML`) before you
  build or fix a component. Guessing produced the "arrow is a little off" note.
- **Recordings and screenshots** go in `<film>/reference/` (git-ignored). Make contact sheets of
  the frames with python/PIL and match them.

## Components (builders in `spaces-film/index.html`)

| Builder / class | What it is | Notes from review |
|---|---|---|
| `NAV` → `RAIL` | Left nav, which collapses into a 44px icon rail | It is open on the Space when the film enters, then collapses on the first chapter. |
| `HEADER` (`.mh`) | Space header: back, avatar, "Placement Cohort 2026 ›", members line, Agents · search · ⋯ | |
| `PBAR` (`.nbar`) | Private chat bar: grey strip, "Private chat", a "Back to Everyone" pill on the right | Grows down (`scaleY`) when private mode opens. |
| `.nsys` | Centred system note: lock + "You're now in a private chat with …'s Twin. Only you see this." | The product's own wording. |
| `COMP(priv)` (`.ncomp`) | Composer | See the spec below. |
| `NME(text, [name, meta])` | The user's message: a right-aligned bubble, with an optional file chip above it | File chip: `.nfile` with `.pdf` (a document outline and "PDF" under it), a bold name, and a `.fs` grey meta line. Upload progress writes into `.fs`, never into the first `span`. |
| `TWIN(inner, priv)` | Twin reply: avatar + "Placement Cohort 2026's Twin", plus "🔒 Only you" when private, over a warm card (`.ncard`, #FAF9F6, radius 18) | The Twin speaks as the Space ("we", "your batch"). |
| `NMSG(...)` | A member's post (name, role tag, time) | Use it for the placement team chiming in. |
| `FOOT()` | "▤ 3 Sources" + "Chime in" under an answer | Every answer shows its sources. |
| `.nch` / `.nmore` / `.nstart` | Choice chips, "See all 7 →", the purple "Start interview" button | |
| `.nmenu` | Audience menu: Everyone / Private, each with a sub-line | Opens from the composer pill. |
| `CALL` (`.cx`) | Voice interview: role pill, Resources, orb, time left, live prompt, End + Mute | The prompt appears word by word as it is spoken (`promptWords`). The mic halo moves only while the student speaks (`--lvl`). The end call uses a real hang-up icon, never the ✆ character. |
| `ATP` (`.atp`) | Attempt results page | See below. |

### Composer spec (design site × 0.75)

- Box: `rgba(255,254,252,.94)`, inset 1px `rgba(38,38,37,.2)`, radius 15, padding 6.
- Placeholder 12px, `rgba(38,38,37,.5)`: public "Ask Placement Cohort 2026", private
  "Ask Placement Cohort 2026's Twin privately".
- Row: `+` circle on the left. On the right: the audience pill, mic circle, send circle.
  Circles are 27px, `rgba(38,38,37,.05)`, 13.5px glyphs.
- Pill: 27px tall, 10.5px/600. Public: "<span .7 alpha>To: </span>Everyone ⌄". Private:
  lock · the user's photo with a small purple group badge · "Private ⌄".
- Icons are the site's own 256-viewBox filled glyphs (`CG` in the film: add, mic, up, chev, lock,
  grp). **Never use text characters (↑ + ✆ ⌄) as icons.**
- Send turns purple (#4F2BD3) with a white arrow while text is typed.

### Practice from chat (the flow students see)

1. The student types "Can I practice an interview?" in private.
2. The Twin asks "Which job do you want to practice for?": Space interview chips, "See all 7 →",
   "Or use your own": **Upload a job description** · **Start without one**.
3. JD upload: the file chip counts "Uploading n%", then shows "PDF · 184 KB".
4. "Got it: Corvane Consulting · Associate Consultant. Only you and the Space admins can see it.
   How long do you want to practice?" with 20 / 10 / 45 minutes. The student taps 20.
5. Status lines: "Reading your resume" → "Setting the scoring criteria" (dots).
6. **"Your interview is ready."** card: Job, Interview type, Length, Resume, each with a
   Change link; "Scored on" with Edit, two criteria named and "3 more"; then **Start interview**.

Whatever is picked here (length, criteria) must match everything later: the call's clock, the VO
("Twenty minutes later"), the fast-forward label and the results page.

### Attempt results page

- Header: avatar, name, "Associate Consultant · Case interview · <date>".
- The CV chip, then "‹ Attempt n of N ›". Score n/4 with dots, "↑ from 2/4 on attempt 1",
  then a recording player.
- **What went well**, **Areas of improvement**, **By criteria** (rows: name · "Score: n/4" · dots · ›).
- **Each attempt has its own content.** A weaker attempt has more fixes (attempt 1: one strength,
  three fixes; attempt 2: two strengths, one fix). Criteria scores average to the headline score.
  The criteria are the five promised on the ready card. The weakest criteria carry into the next
  scene, where the Twin says what to work on.
- Switching attempts: the feedback fades out and back in. Criteria rows that changed update in
  place: the number, the dots popping, and a soft row highlight, staggered 90 ms.
- Give the first attempt's list at least ~3 s on screen before the switch: reveal it on earlier
  VO words.

### Spaces for every community (frame 2)

Tilted cards on the ground: the placement Space (Education) is the hero; Law (Spaces for Lawyers),
Health (Heart Care Circle) and Faith (Gita Study Circle) sit around it. The hero becomes the browser
window (shared-element push). Images: `spaces-film/assets/space/*_256.jpg`.

## Reusable assets

- **Space images:** `spaces-film/assets/space/` (placements, placements_b, health, faith,
  law) and `legal-agents/assets/space/`. Made with `tools/people.py` (Gemini image).
  Prompt rule: "Full-bleed square photograph with headroom (no circular crop, no white corners,
  no border)". A baked-in circle crop was the one failure.
- **Portraits:** `spaces-film/assets/people/avatar/` (Kavya, Meera, Arnav, Rohit) and
  `legal-agents/assets/people/`, all fictional. The `PHOTO` map plus a MutationObserver swaps
  initials (`.av`, `.mav`, …) for photos, so markup keeps writing initials.
- **Interview voice and student voice:** Briggs and Zara (see `references/voice.md`).
