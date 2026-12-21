# People and images: AI-generated (all fictional)

No photos of real people. Meera and Arjun are fictional and must not resemble anyone famous.
Output: `assets/people/<id>.png` (1K square) and `assets/people/avatar/<id>.jpg` (256 px).
`python3 tools/people.py widen meera` makes `meera_wide.png/.jpg` (16:9) for the call tile.

## Shared style (prepended to every portrait prompt)

> Photorealistic head-and-shoulders portrait for a professional profile photo. Subject centred, looking at camera with a relaxed, confident, warm expression, shoulders slightly angled. Soft natural window light from the left, gentle fill, shallow depth of field, 85mm lens look. Background softly blurred, warm neutral tones. Natural skin texture, no retouching gloss. Full-bleed square photograph with headroom (no circular crop, no border). No text, no logos, no watermark.

## People

| ID | Who | Person prompt |
|---|---|---|
| `meera` | **Meera**, career coach who moves engineers into product roles (15 years in product), the coach whose twin we follow. Same portrait as the IIT Delhi film. | Indian woman, about 40, warm medium-brown skin, shoulder-length dark hair with a soft wave, small gold hoop earrings, a thin gold chain, an unstructured charcoal blazer over a cream silk top, a composed, kind, slightly amused smile that suggests she gives good advice. An ordinary face that does not resemble any famous person. Blurred background: a bright modern office with a bookshelf and a plant, warm afternoon light. |
| `arjun` | **Arjun**, backend engineer in Bengaluru, five years in, moving into product. Same portrait as the IIT Delhi film. | Indian man, about 28, short wavy black hair, light stubble, rimless glasses, an olive overshirt over a white tee, an eager, slightly tired smile. An ordinary face that does not resemble any famous person. Blurred background: a small startup office at night, a whiteboard with sticky notes and a desk lamp. |

## Scene photos (same person, `wsimage.py scene`)

- `arjun_night`: Arjun at his desk at 11 pm (frame 6). `arjun_morning`: kept, no longer used.
- `meera_morning`: Meera at her kitchen table with chai and a laptop, morning light (frame 8).
- `who/*.jpg`: frame 2's cards (people and object photos reused from earlier films); the analyst and designer cards are inline SVG drawings in `index.html` (`ART`).
