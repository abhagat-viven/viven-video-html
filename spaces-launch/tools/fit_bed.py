"""Fit a generated bed to content/barmap.json: optional tape stop, trim to the map length, set loudness.

  uv run --with numpy python tools/fit_bed.py RAW.mp3 OUT.mp3 [--tapestop BAR.BEAT] [--stop 0.7]

--tapestop  slows the music to a halt starting on that beat (a record or tape spinning down),
            then silence. Use it when a take loops to the end instead of stopping on the map's hit.
Loudness is one gain change to -16 LUFS plus a peak limiter, so the quiet intro keeps its contrast.
"""
import argparse, json, subprocess
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SR = 48000


def load(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()


def tapestop(x, at, secs):
    """From sample `at`, play back with the rate falling from 1 to 0 over `secs` (ease-in), then silence."""
    n = int(secs * SR)
    u = np.linspace(0, 1, n)
    rate = (1 - u) ** 1.6                      # slows gently at first, then drops away
    pos = at + np.concatenate([[0], np.cumsum(rate[:-1])])
    out = np.stack([np.interp(pos, np.arange(len(x)), x[:, c]) for c in (0, 1)], axis=1)
    out *= np.linspace(1, 0, n)[:, None] ** 0.5  # a little quieter as it slows
    y = x.copy()
    y[at:at + n] = out[:len(y) - at]
    y[at + n:] = 0
    return y


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('dst')
    ap.add_argument('--tapestop'); ap.add_argument('--stop', type=float, default=0.7)
    a = ap.parse_args()
    bm = json.loads((ROOT / 'content' / 'barmap.json').read_text())
    beat = 60 / bm['bpm']; bar = beat * bm['beats_per_bar']; end = bm['bars'] * bar
    x = load(a.src)
    if a.tapestop:
        b, k = (int(v) for v in a.tapestop.split('.'))
        x = tapestop(x, int(round(((b - 1) * bar + (k - 1) * beat) * SR)), a.stop)
    x = x[:int(round(end * SR))]
    x[-int(0.3 * SR):] *= np.linspace(1, 0, int(0.3 * SR))[:, None]
    tmp = Path(a.dst).with_suffix('.tmp.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', str(tmp)],
                   input=x.astype(np.float32).tobytes(), check=True)
    m = subprocess.run(['ffmpeg', '-i', str(tmp), '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    meas = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
    gain = -16.0 - float(meas['input_i'])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(tmp), '-af', f'volume={gain:.2f}dB,alimiter=limit=0.84:level=false',
                    '-ar', '44100', '-b:a', '192k', a.dst], check=True)
    tmp.unlink()
    print(f'saved {a.dst}: {end:.2f} s, gain {gain:+.1f} dB' + (f', tape stop on {a.tapestop}' if a.tapestop else ''))


if __name__ == '__main__':
    main()
