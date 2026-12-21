"""One spoken line in a twin's voice (ElevenLabs), loudnormed, for a lip-synced clip.

Uses this film's ElevenLabs helper, tools/voices.py (it loads the key itself; never printed).

  python3 tools/twinline.py NAME VOICE_ID "text" [model]
  e.g. python3 tools/twinline.py rachel_07 aeot7wcpR1uC2SDFDrFs "Run all three pilots..."
"""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import voices as V  # noqa: E402


def line(name, voice, text, model='eleven_v3'):
    body = {'text': text, 'model_id': model,
            'voice_settings': {'stability': 0.5, 'similarity_boost': 0.75}}
    audio = V.call(f'/v1/text-to-speech/{voice}?output_format=mp3_44100_128', body, raw=True)
    out = ROOT / 'assets' / 'audio'; out.mkdir(parents=True, exist_ok=True)
    raw = out / f'{name}_raw.mp3'; raw.write_bytes(audio)
    fin = out / f'{name}.mp3'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(raw), '-af',
                    'silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse,'
                    'apad=pad_dur=0.25,loudnorm=I=-16.5:TP=-1.5:LRA=11', '-ar', '44100', str(fin)], check=True)
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(fin)],
                               capture_output=True, text=True).stdout)
    print(f'  {fin.relative_to(ROOT)} {dur:.2f}s')


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) < 3: sys.exit(__doc__)
    line(*a)
