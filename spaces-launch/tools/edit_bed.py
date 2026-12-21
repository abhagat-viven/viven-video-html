"""Fit a generated bed to the bar map with bar-accurate edits.

The generator plays the hook through bar 28 and lands its final hit on 29.1, two bars early.
This repeats bars 27-28 once, so the final hit moves to 31.1 (56.25 s), then trims to 32 bars
(60.0 s) and sets loudness with a plain gain change, so the quiet intro and the bar-9 lift keep
their contrast.

  python3 tools/edit_bed.py assets/music/raw/bed_synth_2.mp3 assets/music/bed_a.mp3
"""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
bm = json.loads((ROOT / 'content' / 'barmap.json').read_text())
BAR = 60 / bm['bpm'] * bm['beats_per_bar']
END = bm['bars'] * BAR
SR = 48000  # 1.875 s bars are a whole number of samples at 48 kHz (90000)


def seg(a_bar, b_bar):
    """Bars a..b inclusive, 1-based, as sample ranges."""
    return int(round((a_bar - 1) * BAR * SR)), int(round(b_bar * BAR * SR))


def main(src, dst, target_lufs=-16.0):
    a0, a1 = seg(1, 28)          # original bars 1-28
    b0, b1 = seg(27, 28)         # bars 27-28 again
    c0 = seg(29, 29)[0]          # original 29.1 onward: the final hit and ring-out
    end = int(round(END * SR))
    f = (f"[0:a]aresample={SR},asplit=3[x][y][z];"
         f"[x]atrim=start_sample={a0}:end_sample={a1},asetpts=N/SR/TB,afade=t=out:st={(a1-a0)/SR-0.004}:d=0.004[A];"
         f"[y]atrim=start_sample={b0}:end_sample={b1},asetpts=N/SR/TB,afade=t=in:d=0.004,afade=t=out:st={(b1-b0)/SR-0.004}:d=0.004[B];"
         f"[z]atrim=start_sample={c0},asetpts=N/SR/TB,afade=t=in:d=0.004[C];"
         f"[A][B][C]concat=n=3:v=0:a=1,atrim=end_sample={end},afade=t=out:st={END-0.5}:d=0.5[o]")
    tmp = Path(dst).with_suffix('.tmp.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-filter_complex', f, '-map', '[o]', '-ar', str(SR), str(tmp)], check=True)
    # measure integrated loudness, apply one gain change, catch peaks with a limiter
    m = subprocess.run(['ffmpeg', '-i', str(tmp), '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    meas = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
    gain = target_lufs - float(meas['input_i'])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(tmp), '-af', f'volume={gain:.2f}dB,alimiter=limit=0.84:level=false',
                    '-ar', '44100', '-b:a', '192k', dst], check=True)
    tmp.unlink()
    print(f'saved {dst}: input {float(meas["input_i"]):.1f} LUFS, gain {gain:+.1f} dB, final hit at {28*BAR + 2*BAR:.2f} s')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
