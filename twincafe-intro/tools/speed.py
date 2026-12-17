"""Speed up the narrator clips without changing pitch, and retime the film to match.

The 1x clips (as cut from the one take) are kept in assets/audio/takes/clips_1x/ and are always the source,
so running this again with another factor never stacks speed-ups. Meera's twin line is left at 1x: her
lip-sync video was made from it.

  python3 tools/speed.py 1.25 [--keep]   # --keep: hold the current beat starts (music is built to them)
"""
import json, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AUD = ROOT / 'assets' / 'audio'
BASE = AUD / 'takes' / 'clips_1x'

# Seconds each beat holds after its last line ends, before the next beat (visual needs, from the build).
HOLD = {'1': 1.8, '2': 0.6, '3': 0.5, '4': 0.6, '5': 0.6, '6': 2.4, '7': 0.6, '8': 1.8, '8b': 1.0, '9': 0.6, '10': 0.9}
END_HOLD = 4.0
BAR = 0.5 * 1.25 / 1.15   # one beat of the beds as slowed to 110.4 BPM (17 Dec): fallback grid when --keep can't hold a start
CUT = 0.3      # scenes cut in this long before their beat start (cue at B(id) - .3)


def dur(p):
    return round(float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)],
                                      capture_output=True, text=True).stdout), 3)


def main(f):
    clips = json.loads((AUD / 'clips.json').read_text())
    if not BASE.exists():
        BASE.mkdir(parents=True)
        for k, v in clips.items():
            if v['speaker'] == 'NARR': shutil.copy(AUD / f'{k}.mp3', BASE / f'{k}.mp3')
        (BASE / 'clips.json').write_text(json.dumps(clips, indent=1, ensure_ascii=False))
    base = json.loads((BASE / 'clips.json').read_text())
    for k, v in base.items():
        if v['speaker'] != 'NARR': continue
        out = AUD / f'{k}.mp3'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(BASE / f'{k}.mp3'), '-af', f'atempo={f},aformat=sample_fmts=s16p',
                        '-ar', '44100', '-b:a', '192k', str(out)], check=True)
        clips[k] = dict(v, duration=dur(out), speed=f,
                        words=[[w, round(s / f, 3), round(e / f, 3)] for w, s, e in v['words']])
    (AUD / 'clips.json').write_text(json.dumps(dict(sorted(clips.items())), indent=1, ensure_ascii=False))

    tl = json.loads((ROOT / 'content' / 'timeline.json').read_text())
    import math
    keep = '--keep' in sys.argv   # keep the current beat starts (the music bed is built to them) unless a line no longer fits
    old = {b['id']: b['start'] for b in tl['beats']}
    t = 0.0
    for i, b in enumerate(tl['beats']):
        start = 0.0 if i == 0 else math.ceil((t - CUT) / BAR - 1e-6) * BAR + CUT
        if keep and b['id'] in old and old[b['id']] >= start: start = old[b['id']]
        elif keep and b['id'] in old and start != old[b['id']]: print(f"  beat {b['id']} moved {old[b['id']]} -> {start} (line ran long)")
        b['start'] = round(start, 2)
        line = sum(clips[c]['duration'] for c in b['clips']) + tl['gap'] * (len(b['clips']) - 1)
        t = start + tl['lead'] + line + HOLD.get(b['id'], 0)
        print(f"beat {b['id']:>2} {b['start']:6.2f}  cut at {b['start'] - CUT:6.2f}s  line {line:5.2f}s")
    tl['end'] = round(math.ceil((t + END_HOLD) / BAR) * BAR, 1)
    if keep: tl['end'] = max(tl['end'], 105.44)   # 101.09 + a bar for Arjun's question + a bar for the Chetan chat
    tl['bpm'] = 60 / BAR
    tl['speed'] = f
    tl['_note'] = tl['_note'].split(' Speed:')[0] + f' Speed: narrator at {f}x (tools/speed.py); beat starts = previous line end + its hold.'
    (ROOT / 'content' / 'timeline.json').write_text(json.dumps(tl, indent=1, ensure_ascii=False))
    print('end', tl['end'])


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    main(float(sys.argv[1]))
