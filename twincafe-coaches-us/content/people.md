# People and images: AI-generated (all fictional) · US cut

No photos of real people. Rachel and Ethan are fictional and must not resemble anyone famous.
Output: `assets/people/<id>.png` (1K square) and `assets/people/avatar/<id>.jpg` (256 px).
`python3 tools/people.py widen rachel` makes `rachel_wide.png/.jpg` (16:9) for the call tile;
`python3 tools/people.py scene <id> <name> "<prompt>"` makes a 16:9 photo of the same person in a scene.

## Shared style (prepended to every portrait prompt)

> Photorealistic head-and-shoulders portrait for a professional profile photo. Subject centred, looking at camera with a relaxed, confident, warm expression, shoulders slightly angled. Soft natural window light from the left, gentle fill, shallow depth of field, 85mm lens look. Background softly blurred, warm neutral tones. Natural skin texture, no retouching gloss. Full-bleed square photograph with headroom (no circular crop, no border). No text, no logos, no watermark.

## People

| ID | Who | Person prompt |
|---|---|---|
| `rachel` | **Rachel**, US career coach who moves engineers into product roles (15 years in product), the coach whose twin we follow. | Black American woman, about 42, warm brown skin, shoulder-length natural curly hair, small gold hoop earrings, a thin gold chain, an unstructured charcoal blazer over a cream silk top, a composed, kind, slightly amused smile that suggests she gives good advice. An ordinary face that does not resemble any famous person. Blurred background: a bright modern home office with a bookshelf and a plant, warm afternoon light. |
| `ethan` | **Ethan**, backend engineer in Austin, five years in, moving into product. | White American man, about 28, short tousled light-brown hair, light stubble, rimless glasses, an olive overshirt over a white tee, an eager, slightly tired smile. An ordinary face that does not resemble any famous person. Blurred background: a small startup office at night, a whiteboard with sticky notes and a desk lamp. |
| `switch` | Frame 2 card: career switcher (engineer to PM). | Latino man, about 31, short dark hair, a charcoal hoodie, friendly focused look, sitting at a laptop. An ordinary face that does not resemble any famous person. Blurred background: a modern open-plan tech office. |
| `manager` | Frame 2 card: first-time manager. | Asian American woman, about 33, black hair in a low ponytail, a navy knit top, a confident, open smile. An ordinary face that does not resemble any famous person. Blurred background: a glass-walled meeting room with a whiteboard. |
| `break` | Frame 2 card: back after a break. | White woman, about 38, wavy auburn hair, an oatmeal cardigan, a warm, hopeful smile. An ordinary face that does not resemble any famous person. Blurred background: a calm home office with a window and plants. |
| `promo` | Frame 2 card: up for promotion. | Black American man, about 35, short cropped hair and a neat beard, a light blue button-down shirt, a quietly determined smile. An ordinary face that does not resemble any famous person. Blurred background: a modern office corridor. |
| `mid` | Frame 2 card: mid-career. | South Asian American man, about 46, greying temples, a dark green quarter-zip sweater, a thoughtful, warm expression. An ordinary face that does not resemble any famous person. Blurred background: a bright living room with bookshelves. |

## Scene photos (same person, `people.py scene`)

- `ethan_night`: Ethan at his desk at 11 pm in Austin (frames 6, 7a, 7b).
- `rachel_morning`: Rachel at her kitchen table with coffee and a laptop, morning light (frame 8).
- `who/*.jpg`: frame 2's cards; `grad_obj` and `mba_obj` are object photos kept from the India cut; the analyst and designer cards are inline SVG drawings in `index.html` (`ART`).
