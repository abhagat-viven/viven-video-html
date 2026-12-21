"""Generate the coaches film's music bed with an ElevenLabs composition plan, built to content/timeline.json.

120 BPM, a beat at t=0, so the scene cuts (beat start - 0.3 s, snapped to 0.5 s by tools/speed.py) land on beats.
Sections follow the scenes. Uses the shared ElevenLabs helper in tools/voices.py (key never printed).

  python3 tools/music.py STYLE    # keynote | india | electro -> assets/music/bed_STYLE.mp3 (raw + plan in assets/music/raw/)
"""
import json, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import voices as V

ROOT = Path(__file__).resolve().parent.parent
CUT = 0.3

# Global sound per style. "Original" (bed_beat) used the first style; the user found it childish (plucky synths, claps).
NEG = ['vocals', 'lyrics', 'choir', 'childish', 'cartoonish', 'playful', 'ukulele', 'glockenspiel', 'whistling', 'claps',
       'plucky toy synths', 'tempo changes', 'EDM drop', 'dubstep', 'Bollywood film song']
STYLES = {
    'keynote': ['premium cinematic tech keynote score', 'sophisticated and confident', 'felt piano and warm analog synth pads',
                'pulsing low synth bass', 'tight modern drums with a deep kick, subtle rim and shaker', 'airy strings',
                'emotional and inspiring', 'minor-to-major lift', '120 BPM steady 4/4'],
    'india': ['modern cinematic score with refined Indian colour', 'cello and string ostinato', 'bansuri flute melody used sparingly',
              'deep tabla and frame-drum percussion with a modern kick', 'warm piano', 'grand, proud and heartfelt',
              'sophisticated and adult', '120 BPM steady 4/4'],
    'electro': ['modern minimal electronic score', 'deep pulsing bass', 'evolving arpeggiated analog synths, dark to bright',
                'crisp minimal drums with a 4/4 kick', 'sleek, premium and cinematic', 'confident and forward-moving', '120 BPM steady 4/4'],
}

# (section name, first beat id it covers, local styles: energy only, the sound comes from the style)
SECTIONS = [   # coaches film (18 Dec): the IIT Delhi film's sections, moved to this story's beats
    ('opening', '1', ['soft, spacious and warm', 'no drums', 'a gentle swell into the next section']),
    ('in demand', '3', ['drums enter on the first downbeat', 'driving, focused momentum', 'building energy']),
    ('her twin', '4', ['groove continues', 'warmer and more open', 'a melodic lead enters']),
    ('the call', '6', ['breakdown: drums drop to a soft pulse', 'intimate and airy, leave room for two speaking voices', 'builds back in the last bar']),
    ('her agents', '7', ['full groove returns', 'wider and bigger', 'shimmering high textures']),
    ('morning', '8', ['lighter, warm and hopeful', 'softer groove']),
    ('her time', '9', ['groove lifts again', 'confident and bright']),
    ('your turn', '10', ['biggest section', 'full and celebratory']),
    ('end', '11', ['one final big hit on the first downbeat', 'then a sustained resolving chord that rings out', 'no drums after the hit']),
]


def plan():
    tl = json.loads((ROOT / 'content' / 'timeline.json').read_text())
    R = tl.get('stretch', 1.0)   # the timeline is stretched (slower) after the music is made: generate at 120 BPM in the unstretched domain
    cut = {b['id']: (0.0 if b['start'] == 0 else (b['start'] - CUT) / R) for b in tl['beats']}
    starts = [cut[i] for _, i, _ in SECTIONS] + [tl['end'] / R]
    secs = []
    for n, (name, _, styles) in enumerate(SECTIONS):
        ms = int(round((starts[n + 1] - starts[n]) * 1000))
        secs.append({'section_name': name, 'positive_local_styles': styles,
                     'negative_local_styles': ['vocals'] + ([] if name in ('opening', 'end') else ['silence', 'fade out', 'music stopping']),
                     'duration_ms': ms, 'lines': []})
        print(f'{name:10} {starts[n]:6.2f}s  {ms / 1000:5.2f}s')
    return secs


def main(style):
    name = f'bed_{style}'
    body = {'composition_plan': {'positive_global_styles': STYLES[style], 'negative_global_styles': NEG, 'sections': plan()},
            'model_id': 'music_v1'}
    audio = V.call('/v1/music?output_format=mp3_44100_192', body, raw=True, timeout=600)
    raw = ROOT / 'assets' / 'music' / 'raw'; raw.mkdir(parents=True, exist_ok=True)
    (raw / f'{name}.mp3').write_bytes(audio)
    (raw / f'{name}.plan.json').write_text(json.dumps(body['composition_plan'], indent=1))
    out = ROOT / 'assets' / 'music' / f'{name}.mp3'
    R = json.loads((ROOT / 'content' / 'timeline.json').read_text()).get('stretch', 1.0)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(raw / f'{name}.mp3'), '-af', f'atempo={1 / R:.6f},loudnorm=I=-16:TP=-1.5:LRA=11,aformat=sample_fmts=s16p',
                    '-ar', '44100', '-b:a', '192k', str(out)], check=True)
    print('saved', out.relative_to(ROOT), V.duration(out), 's')


if __name__ == '__main__':
    if len(sys.argv) != 2 or sys.argv[1] not in STYLES: sys.exit(__doc__)
    main(sys.argv[1])
