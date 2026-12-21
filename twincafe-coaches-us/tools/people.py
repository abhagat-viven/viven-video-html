"""Generate the AI portraits and Space images listed in content/people.md with Nano Banana Pro (gemini-3-pro-image).
Adapted from bhakti-donate/tools/people.py (keys come from sibling film folders; never printed).

GEMINI_API_KEY from spaces-film/.env, falling back to legal-agents/.env and aaft-placements/.env. Never prints keys.

  python3 tools/people.py              # everything
  python3 tools/people.py kavya meera  # just these ids
"""
import base64, json, os, re, subprocess, sys, urllib.request, urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODEL = os.environ.get('PEOPLE_MODEL', 'gemini-3-pro-image')
KEYFILES = [ROOT / '.env', ROOT.parent / 'bhakti-donate' / '.env', ROOT.parent / 'spaces-film' / '.env', ROOT.parent / 'aaft-placements' / '.env', ROOT.parent / 'legal-agents' / '.env']
if os.environ.get('PEOPLE_KEY_FROM'): KEYFILES = [ROOT.parent / os.environ['PEOPLE_KEY_FROM'] / '.env']


def gemini_key():
    for p in KEYFILES:
        if p.exists():
            for line in p.read_text().splitlines():
                if line.strip().startswith('GEMINI_API_KEY='):
                    v = line.split('=', 1)[1].strip().strip('"\'')
                    if v:
                        return v
    sys.exit('GEMINI_API_KEY missing: add it to spaces-film/.env')


def generate(prompt):
    body = {'contents': [{'parts': [{'text': prompt}]}],
            'generationConfig': {'responseModalities': ['IMAGE'], 'imageConfig': {'aspectRatio': '1:1', 'imageSize': '1K'}}}
    req = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent',
                                 data=json.dumps(body).encode(), method='POST',
                                 headers={'x-goog-api-key': gemini_key(), 'Content-Type': 'application/json'})
    try:
        res = json.loads(urllib.request.urlopen(req, timeout=240).read())
    except urllib.error.HTTPError as e:
        sys.exit(f'HTTP {e.code}: {e.read().decode()[:400]}')
    for part in res['candidates'][0]['content']['parts']:
        d = part.get('inlineData') or part.get('inline_data')
        if d:
            return base64.b64decode(d['data'])
    sys.exit('no image in response: ' + json.dumps(res)[:400])


def section(md, heading):
    style = re.search(rf'## {heading}.*?\n> (.+?)\n', md, re.S).group(1).strip()
    return style


def rows(md, heading):
    block = md.split(f'## {heading}\n', 1)[1].split('\n## ', 1)[0]
    return re.findall(r'^\| `(\w+)` \| (.+?) \| (.+?) \|$', block, re.M)


def main(only):
    md = (ROOT / 'content' / 'people.md').read_text()
    jobs = [('people', section(md, 'Shared style \\(prepended'), r, 'Person') for r in rows(md, 'People')]
    if '## Spaces\n' in md:
        jobs += [('space', section(md, 'Shared style for Space'), r, 'Subject') for r in rows(md, 'Spaces')]
    for kind, style, (pid, who, prompt), label in jobs:
        if only and pid not in only:
            continue
        print('generating', kind, pid, '…', flush=True)
        data = generate(f'{style} {label}: {prompt}')
        out = ROOT / 'assets' / kind; out.mkdir(parents=True, exist_ok=True)
        f = out / f'{pid}.png'; f.write_bytes(data)
        small = (out / 'avatar' / f'{pid}.jpg') if kind == 'people' else (out / f'{pid}_256.jpg')
        small.parent.mkdir(exist_ok=True)
        subprocess.run(['sips', '-s', 'format', 'jpeg', '-Z', '256', str(f), '--out', str(small)], capture_output=True)
        print('  saved', f.relative_to(ROOT), len(data) // 1024, 'KB')


def scene(pid, name, prompt):
    """A 16:9 photo of the same fictional person in a scene, made by editing their square portrait (Gemini)."""
    return widen(pid, 'The same person as in this reference photo (same face, hair, glasses and build). ' + prompt +
                 ' Photorealistic candid photograph, natural light, shallow depth of field, wide 16:9 frame. No text, no logos, no watermark.', name)


def widen(pid, prompt=None, name=None):
    """A 16:9 frame of the same person (for a call tile), made by editing the square portrait."""
    src = ROOT / 'assets' / 'people' / f'{pid}.png'
    body = {'contents': [{'parts': [
        {'inlineData': {'mimeType': 'image/png', 'data': base64.b64encode(src.read_bytes()).decode()}},
        {'text': prompt or ('Recompose this exact photograph as a wide 16:9 frame for a video call: keep the same person, '
                            'face, hair, clothes, light and expression unchanged, framed from mid-chest up, centred, looking '
                            'into the camera, with the softly blurred background extended naturally on both sides. '
                            'Photorealistic. No text, no logos, no border.')}]}],
        'generationConfig': {'responseModalities': ['IMAGE'], 'imageConfig': {'aspectRatio': '16:9', 'imageSize': '2K'}}}
    req = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent',
                                 data=json.dumps(body).encode(), method='POST',
                                 headers={'x-goog-api-key': gemini_key(), 'Content-Type': 'application/json'})
    res = json.loads(urllib.request.urlopen(req, timeout=300).read())
    for part in res['candidates'][0]['content']['parts']:
        d = part.get('inlineData') or part.get('inline_data')
        if d:
            out = ROOT / 'assets' / 'people' / f'{name or pid + "_wide"}.png'
            out.write_bytes(base64.b64decode(d['data']))
            subprocess.run(['sips', '-s', 'format', 'jpeg', '-Z', '1280', str(out), '--out', str(out.with_suffix('.jpg'))], capture_output=True)
            print('  saved', out.relative_to(ROOT))
            return out
    sys.exit('no image in response')


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'widen':
        widen(a[1])
    elif a and a[0] == 'scene':
        scene(a[1], a[2], a[3])
    else:
        main(a)
