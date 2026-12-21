"""Generate the music bed from content/barmap.json with an ElevenLabs composition plan.

Each barmap section becomes a music section of exactly (bars x 4 beats) at the map's BPM, so the
music's structure lands where the film's cues are. Reads ELEVENLABS_API_KEY from spaces-launch/.env,
falling back to legal-agents/.env and aaft-placements/.env (git-ignored). Never prints the key.

  python3 tools/music.py STYLE NAME    # STYLE in STYLES below -> assets/music/raw/NAME.mp3
"""
import json, sys, urllib.request, urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEYFILES = [ROOT / '.env', ROOT.parent / 'legal-agents' / '.env', ROOT.parent / 'aaft-placements' / '.env']

STYLES = {
    'synth': {
        'pos': ['upbeat bright electronic pop', 'plucky arpeggiated synths', 'clean punchy drums', 'warm round bass',
                'major key', 'optimistic and playful', 'crisp short staccato notes', 'instrumental', '128 BPM steady four-on-the-floor'],
        'neg': ['vocals', 'lyrics', 'tempo changes', 'dark mood', 'epic orchestral', 'heavy distortion', 'dubstep wobble', 'long reverb wash'],
    },
    # Boom-bap (barmap.json at 90 BPM). Describe the sound; artist names get refused.
    'dusty': {
        'pos': ['dusty lo-fi boom bap hip hop instrumental', 'sampled jazzy soul loop feel', 'warm Rhodes chords', 'muted horn stabs',
                'vinyl crackle', 'hard swung drums with a crunchy snare', 'deep warm bass', 'underground early-2000s production',
                'quirky and playful swagger', '90 BPM steady'],
        'neg': ['vocals', 'rap', 'lyrics', 'trap hi-hat rolls', '808 glide bass', 'EDM', 'glossy modern pop', 'tempo changes', 'dark horror mood'],
    },
    'cartoon': {
        'pos': ['quirky lo-fi boom bap hip hop instrumental', 'vintage cartoon and library music sample feel', 'flute and vibraphone loop',
                'chopped sample stabs', 'vinyl crackle', 'swung dusty drums with a crunchy snare', 'round upright bass',
                'playful mischievous villain swagger', 'underground early-2000s production', '90 BPM steady'],
        'neg': ['vocals', 'rap', 'lyrics', 'trap hi-hat rolls', '808 glide bass', 'EDM', 'glossy modern pop', 'tempo changes', 'dark horror mood'],
    },
    'mallet': {
        'pos': ['bright modern electro-acoustic pop', 'marimba and plucked mallets', 'light claps and tight kick', 'warm bass',
                'major key', 'friendly and optimistic', 'crisp short notes', 'instrumental', '128 BPM steady groove'],
        'neg': ['vocals', 'lyrics', 'tempo changes', 'dark mood', 'epic orchestral', 'heavy distortion', 'guitar solo', 'long reverb wash'],
    },
}


def key():
    for p in KEYFILES:
        if p.exists():
            for line in reversed(p.read_text().splitlines()):
                line = line.strip()
                if line.startswith('ELEVENLABS_API_KEY='):
                    v = line.split('=', 1)[1].strip().strip('"\'')
                    if v:
                        return v
    sys.exit('ELEVENLABS_API_KEY missing')


def plan(style):
    bm = json.loads((ROOT / 'content' / 'barmap.json').read_text())
    bar_ms = 60000 / bm['bpm'] * bm['beats_per_bar']
    sections = []
    for s in bm['sections']:
        a, b = s['bars']
        sections.append({
            'section_name': s['id'],
            'positive_local_styles': [x.strip() for x in s['music'].split('.') if x.strip()],
            # the first plan went silent where it said "drop" and "build": forbid gaps outside intro and button
            'negative_local_styles': ['vocals'] + ([] if s['id'] in ('intro', 'button', 'end') else ['silence', 'fade out', 'music stopping']),
            'duration_ms': int(round((b - a + 1) * bar_ms)),
            'lines': [],
        })
    st = STYLES[style]
    return {'positive_global_styles': st['pos'], 'negative_global_styles': st['neg'], 'sections': sections}


def main(style, name):
    body = {'composition_plan': plan(style), 'model_id': 'music_v1'}
    req = urllib.request.Request('https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192', method='POST',
                                 data=json.dumps(body).encode(),
                                 headers={'xi-api-key': key(), 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=500) as r:
            audio = r.read()
    except urllib.error.HTTPError as e:
        sys.exit(f'HTTP {e.code}: {e.read().decode()[:400]}')
    out = ROOT / 'assets' / 'music' / 'raw' / f'{name}.mp3'
    out.write_bytes(audio)
    (ROOT / 'assets' / 'music' / 'raw' / f'{name}.plan.json').write_text(json.dumps(body['composition_plan'], indent=1))
    print('saved', out.relative_to(ROOT))


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] not in STYLES:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
