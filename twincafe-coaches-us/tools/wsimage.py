"""Portraits via WaveSpeed image models, for when the Gemini key is out of credit.

Uses the shared WaveSpeed key through tools/lipsync.py (never printed). Prompts come from content/people.md.

  python3 tools/wsimage.py person meera [model]          # 1:1 portrait → assets/people/meera.png (+ avatar jpg)
  python3 tools/wsimage.py wide meera [model]            # 16:9 edit of the portrait → assets/people/meera_wide.png
  python3 tools/wsimage.py scene arjun arjun_night "…"   # a new photo of the same person in a scene
"""
import json, re, subprocess, sys, time, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lipsync as L

ROOT = Path(__file__).resolve().parent.parent
T2I = 'google/nano-banana-pro/text-to-image'
EDIT = 'google/nano-banana-pro/edit'


def prompt_for(pid):
    md = (ROOT / 'content' / 'people.md').read_text()
    style = re.search(r'## Shared style \(prepended.*?\n> (.+?)\n', md, re.S).group(1).strip()
    row = re.search(rf'^\| `{pid}` \| (.+?) \| (.+?) \|$', md, re.M)
    return f'{style} Person: {row.group(2)}'


def submit(model, body):
    d = L.unwrap(L.call('POST', f'{L.API}/{model}', body))   # never retried automatically
    tid = d.get('id'); print('  submitted', model, tid, flush=True)
    t0 = time.time()
    while True:
        time.sleep(3)
        r = L.unwrap(L.call('GET', f'{L.API}/predictions/{tid}/result'))
        st = r.get('status')
        if st == 'completed':
            return L.call('GET', r['outputs'][0], auth=False, timeout=300)
        if st in ('failed', 'cancelled', 'timeout'):
            sys.exit(f'{st}: {r.get("error")}')
        if time.time() - t0 > 400: sys.exit('timed out')


def person(pid, model=T2I):
    data = submit(model, {'prompt': prompt_for(pid), 'aspect_ratio': '1:1', 'resolution': '2k', 'output_format': 'png'})
    out = ROOT / 'assets' / 'people' / f'{pid}.png'; out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    small = out.parent / 'avatar' / f'{pid}.jpg'; small.parent.mkdir(exist_ok=True)
    subprocess.run(['sips', '-s', 'format', 'jpeg', '-Z', '512', str(out), '--out', str(small)], capture_output=True)
    print('  saved', out.relative_to(ROOT), len(data) // 1024, 'KB')


def wide(pid, model=EDIT):
    src = ROOT / 'assets' / 'people' / f'{pid}.png'
    url = L.upload(src)
    data = submit(model, {'images': [url], 'aspect_ratio': '16:9', 'resolution': '2k', 'output_format': 'png',
                          'prompt': ('Recompose this exact photograph as a wide 16:9 frame for a video call: the same person, face, hair, '
                                     'clothes, light and expression unchanged, framed from mid-chest up, centred, looking into the camera, '
                                     'with the softly blurred background extended naturally on both sides. Photorealistic. No text, no border.')})
    out = ROOT / 'assets' / 'people' / f'{pid}_wide.png'; out.write_bytes(data)
    subprocess.run(['sips', '-s', 'format', 'jpeg', '-Z', '1280', str(out), '--out', str(out.with_suffix('.jpg'))], capture_output=True)
    print('  saved', out.relative_to(ROOT), len(data) // 1024, 'KB')




def scene(pid, name, prompt, ratio='16:9', model=EDIT):
    """A new photo of the same fictional person in a scene, from their portrait."""
    url = L.upload(ROOT / 'assets' / 'people' / f'{pid}.png')
    data = submit(model, {'images': [url], 'aspect_ratio': ratio, 'resolution': '2k', 'output_format': 'png',
                          'prompt': 'The same person as in the reference photo (same face, hair, glasses and build). ' + prompt +
                                    ' Photorealistic candid photograph, natural light, shallow depth of field. No text, no logos, no watermark.'})
    out = ROOT / 'assets' / 'people' / f'{name}.png'; out.write_bytes(data)
    subprocess.run(['sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', '82', '-Z', '1400', str(out), '--out', str(out.with_suffix('.jpg'))], capture_output=True)
    print('  saved', out.relative_to(ROOT), len(data) // 1024, 'KB')


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == 'person': person(a[1], *(a[2:3]))
    elif len(a) >= 2 and a[0] == 'wide': wide(a[1], *(a[2:3]))
    elif len(a) >= 4 and a[0] == 'scene': scene(a[1], a[2], a[3], *(a[4:5]))
    else: sys.exit(__doc__)
