"""Lip-synced talking clips of the twin via WaveSpeed (ByteDance Seedance 2.5 Talking Avatar).

Portrait + our ElevenLabs audio in, MP4 out. Reads WAVESPEED_API_KEY from bhakti-donate/.env
(git-ignored). Never prints the key.

  python3 tools/lipsync.py check                         # key present? balance (no credit spent)
  python3 tools/lipsync.py run IMAGE AUDIO NAME [720p|480p] ["prompt"]
                                                         # upload, submit, poll, save assets/video/NAME.mp4
  python3 tools/lipsync.py result TASK_ID NAME           # fetch a finished task again (no new charge)

Pricing (WaveSpeed page, 12 Dec 2026): billed on audio seconds, 4 s minimum; 720p about $0.40/s.
The submit call is never retried automatically: a blind retry can create a second billed task.
"""
import json, sys, time, urllib.request, urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = 'https://api.wavespeed.ai/api/v3'
MODEL = 'bytedance/seedance-2.5/talking-avatar'
KEYFILE = ROOT.parent / 'bhakti-donate' / '.env'   # the shared WaveSpeed key lives there (git-ignored)
OUT = ROOT / 'assets' / 'video'


def key():
    if KEYFILE.exists():
        for line in KEYFILE.read_text().splitlines():
            if line.strip().startswith('WAVESPEED_API_KEY='):
                v = line.split('=', 1)[1].strip().strip('"\'')
                if v:
                    return v
    sys.exit('WAVESPEED_API_KEY is empty: paste it into bhakti-donate/.env')


def call(method, url, body=None, auth=True, raw=None, headers=None, timeout=120):
    h = dict(headers or {})
    if auth: h['Authorization'] = 'Bearer ' + key()
    data = raw
    if body is not None:
        data = json.dumps(body).encode(); h['Content-Type'] = 'application/json'
    req = urllib.request.Request(url, data=data, method=method, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        txt = r.read()
    return json.loads(txt) if txt[:1] in (b'{', b'[') else txt


def unwrap(res):
    return res.get('data', res) if isinstance(res, dict) else res


def check():
    k = key()
    print(f'key found in {KEYFILE.relative_to(ROOT.parent)}: {len(k)} characters')
    try:
        bal = unwrap(call('GET', f'{API}/balance'))
        print(f'key works · balance ${bal.get("balance")}')
    except urllib.error.HTTPError as e:
        msg = {401: 'the key is not valid (401)', 403: 'the key lacks permission to read the balance (403); it may still run models'}.get(e.code, f'HTTP {e.code}')
        sys.exit('check failed: ' + msg)


def upload(path):
    p = Path(path)
    ticket = unwrap(call('POST', f'{API}/media/uploads', {'filename': p.name, 'size': p.stat().st_size}))
    up = ticket['upload']
    call(up.get('method', 'PUT'), up['url'], raw=p.read_bytes(), auth=False, headers=up.get('headers') or {}, timeout=300)
    print(f'  uploaded {p.name}')
    return ticket['download_url']


def poll(task_id, name):
    t0 = time.time()
    while True:
        time.sleep(3)
        try:
            d = unwrap(call('GET', f'{API}/predictions/{task_id}/result'))
        except (urllib.error.HTTPError, urllib.error.URLError) as e:
            code = getattr(e, 'code', None)
            if code in (429, 500, 502, 503, 504) or code is None:
                print(f'  poll retry ({code or "network"})'); continue
            raise
        st = d.get('status')
        if st == 'completed':
            urls = [u for u in (d.get('outputs') or []) if isinstance(u, str)]
            if not urls: sys.exit('completed, but no output URL: ' + json.dumps(d)[:300])
            OUT.mkdir(parents=True, exist_ok=True)
            f = OUT / f'{name}.mp4'
            f.write_bytes(call('GET', urls[0], auth=False, timeout=300))
            print(f'  done in {time.time() - t0:.0f}s → {f.relative_to(ROOT)} ({f.stat().st_size // 1024} KB)')
            return f
        if st in ('failed', 'cancelled', 'timeout', 'deleted'):
            sys.exit(f'task {task_id} {st}: {d.get("error")}')
        print(f'  {st or "waiting"}… {time.time() - t0:.0f}s')


def run(image, audio, name, res='720p', prompt=''):
    body = {'image': upload(image), 'audio': upload(audio), 'resolution': res}
    if prompt: body['prompt'] = prompt
    d = unwrap(call('POST', f'{API}/{MODEL}', body))   # never retried automatically
    task = d.get('id')
    print(f'  submitted task {task} ({res})')
    (OUT / 'tasks.log').parent.mkdir(parents=True, exist_ok=True)
    with open(OUT / 'tasks.log', 'a') as fh:
        fh.write(f'{time.strftime("%Y-%m-%d %H:%M")} {name} {task} {res}\n')
    return poll(task, name)


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] == 'check': check()
    elif a[0] == 'run': run(a[1], a[2], a[3], *(a[4:6]))
    elif a[0] == 'result': poll(a[1], a[2])
    else: sys.exit(__doc__)
