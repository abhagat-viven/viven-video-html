"""Shorten long pauses inside a clip (keeps the words untouched), and remap its word timings in clips.json.

The original is kept in assets/audio/takes/clips_untightened/ and is always the source, so it never stacks.

  python3 tools/tighten.py CLIP [KEEP_SECS=0.3] [MIN_PAUSE=0.4]
"""
import json, re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AUD = ROOT / 'assets' / 'audio'
BASE = AUD / 'takes' / 'clips_untightened'


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)],
                                capture_output=True, text=True).stdout)


def main(clip, keep=0.3, minp=0.4):
    BASE.mkdir(parents=True, exist_ok=True)
    clips = json.loads((AUD / 'clips.json').read_text())
    src = BASE / f'{clip}.mp3'
    if not src.exists():
        shutil.copy(AUD / f'{clip}.mp3', src)
        (BASE / f'{clip}.json').write_text(json.dumps(clips[clip], ensure_ascii=False))
    meta = json.loads((BASE / f'{clip}.json').read_text())
    log = subprocess.run(['ffmpeg', '-v', 'info', '-i', str(src), '-af', 'silencedetect=n=-40dB:d=0.15', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', log)]
    en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', log)]
    total = dur(src)
    cuts = []   # (from, to) removed
    for a, b in zip(st, en):
        if a > 0.05 and b < total - 0.05 and b - a > minp:
            m = (a + b) / 2
            cuts.append((m - (b - a - keep) / 2, m + (b - a - keep) / 2))
    keepsegs, t = [], 0.0
    for a, b in cuts:
        keepsegs.append((t, a)); t = b
    keepsegs.append((t, total))
    parts = ''.join(f'[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS[s{i}];' for i, (a, b) in enumerate(keepsegs))
    fc = parts + ''.join(f'[s{i}]' for i in range(len(keepsegs))) + f'concat=n={len(keepsegs)}:v=0:a=1[o]'
    out = AUD / f'{clip}.mp3'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(src), '-filter_complex', fc, '-map', '[o]', '-ar', '44100', '-b:a', '192k', str(out)], check=True)

    def remap(x):
        shift = 0.0
        for a, b in cuts:
            if x >= b: shift += b - a
            elif x > a: return round(a - shift, 3)
        return round(x - shift, 3)
    clips[clip] = dict(meta, duration=round(dur(out), 3), tightened=keep,
                       words=[[w, remap(s), remap(e)] for w, s, e in meta['words']])
    (AUD / 'clips.json').write_text(json.dumps(dict(sorted(clips.items())), indent=1, ensure_ascii=False))
    print(f'{clip}: {total:.2f}s -> {clips[clip]["duration"]:.2f}s ({len(cuts)} pauses shortened to {keep}s)')


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    main(a[0], *(float(x) for x in a[1:3]))
