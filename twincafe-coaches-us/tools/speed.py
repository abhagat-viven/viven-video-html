"""Speed up every voice clip without changing pitch, and lay out content/timeline.json to match.

All three voices (narrator, Ethan, Rachel's twin) run at the same speed (18 Dec: 1.15x, as fixed for the IIT Delhi
film). The 1x clips are kept in assets/audio/takes/clips_1x/ and are always the source, so running this again with
another factor never stacks speed-ups. Rachel's lip-sync clip must be made from her sped-up clip.

  python3 tools/speed.py 1.15
"""
import json, math, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AUD = ROOT / 'assets' / 'audio'
BASE = AUD / 'takes' / 'clips_1x'

# Beats: id, clips, name. Seconds each beat holds after its last line ends (visual needs).
BEATS = [
    ('1', ['narr_01'], 'One conversation', 1.6),
    ('2', ['narr_02'], 'Advice like yours', 0.9),
    ('3', ['narr_03'], 'A few minutes of your time', 1.6),
    ('4', ['narr_04'], "Meet Rachel's twin", 0.7),
    ('5', ['narr_05'], 'Built from her method', 0.9),
    ('6', ['narr_06', 'ethan_06', 'rachel_06'], 'Late one night, face to face', 0.8),
    ('7', ['narr_07'], 'Her expertise, as agents', 1.3),
    ('7a', ['narr_07a'], 'A taste first, then the full round', 3.0),
    ('7b', ['narr_07b'], 'Scored on her rubric', 1.6),
    ('8', ['narr_08'], 'The morning after', 0.8),
    ('9', ['narr_09'], 'A 1:1 with Rachel herself', 1.6),
    ('9b', ['narr_09b'], 'Her time, where it matters', 1.6),
    ('10', ['narr_10'], 'Your ladder', 1.2),
    ('11', ['narr_11'], 'End card', 0.0),
]
LEAD, GAP, BREATH = 0.3, 0.5, 0.6
END_HOLD = 2.6
BAR = 0.5      # one beat at 120 BPM: scene cuts land on the grid the music is generated to
# 18 Dec: the narrator (Vedant, v2) reads at its own speed setting (1.1); only Ethan and Rachel are sped up.
NATIVE = {}   # US cut: every voice reads at its own v2 speed 1.1; run with factor 1.0
CUT = 0.3      # scenes cut in this long before their beat start (cue at B(id) - .3)


def dur(p):
    return round(float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)],
                                      capture_output=True, text=True).stdout), 3)


def main(f):
    f0 = f
    clips = json.loads((AUD / 'clips.json').read_text())
    BASE.mkdir(parents=True, exist_ok=True)
    base = json.loads((BASE / 'clips.json').read_text()) if (BASE / 'clips.json').exists() else {}
    for k, v in clips.items():
        if k not in base:   # first run for this clip: its current file is the 1x source
            shutil.copy(AUD / f'{k}.mp3', BASE / f'{k}.mp3'); base[k] = v
    (BASE / 'clips.json').write_text(json.dumps(base, indent=1, ensure_ascii=False))
    for k, v in base.items():
        out = AUD / f'{k}.mp3'
        f = NATIVE.get(k.split('_')[0], f0)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(BASE / f'{k}.mp3'), '-af', f'atempo={f},aformat=sample_fmts=s16p',
                        '-ar', '44100', '-b:a', '192k', str(out)], check=True)
        clips[k] = dict(v, duration=dur(out), speed=f, words=[[w, round(s / f, 3), round(e / f, 3)] for w, s, e in v['words']])
    (AUD / 'clips.json').write_text(json.dumps(dict(sorted(clips.items())), indent=1, ensure_ascii=False))

    beats, t = [], 0.0
    for i, (bid, cl, name, hold) in enumerate(BEATS):
        start = 0.0 if i == 0 else math.ceil((t - CUT) / BAR - 1e-6) * BAR + CUT
        line = sum(clips[c]['duration'] for c in cl) + GAP * (len(cl) - 1)
        beats.append({'id': bid, 'start': round(start, 2), 'clips': cl, 'name': name})
        t = start + LEAD + line + hold
        print(f'beat {bid:>2} {start:6.2f}  line {line:5.2f}s')
    end = round(math.ceil((t + END_HOLD) / BAR) * BAR, 1)
    tl = {'_note': 'Single source of truth for timing, written by tools/speed.py (edit BEATS/holds there). Each beat starts its '
                   'first clip `lead` s in; clips in a beat are `gap` s apart; layoutVoice() slides later beats if a line runs '
                   f'long (`breath`). Ethan and Rachel at {f0}x; the narrator (Vedant) at v2 speed 1.1, not sped up. Scene cuts (start - 0.3 s) land on a 120 BPM grid from t=0.',
          'lead': LEAD, 'gap': GAP, 'breath': BREATH, 'end': end, 'bpm': 60 / BAR, 'speed': f0, 'beats': beats}
    (ROOT / 'content' / 'timeline.json').write_text(json.dumps(tl, indent=1, ensure_ascii=False))
    print('end', end)


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    main(float(sys.argv[1]))
