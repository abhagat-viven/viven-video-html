"""ElevenLabs helper for the TwinCafe coaches film, copied from twincafe-intro/tools/voices.py.

Reads ELEVENLABS_API_KEY from twincafe-coaches/ then twincafe-intro/.env, falling back to bhakti-donate/.env, legal-agents/.env and
aaft-placements/.env (all git-ignored). Never prints the key.

  python3 tools/voices.py check                  # which key file is used, and whether it looks right
  python3 tools/voices.py quota                  # characters used / left
  python3 tools/voices.py find "QUERY" [gender]  # search the shared library (Indian English)
  python3 tools/voices.py audition RACHEL         # numbered auditions -> assets/audio/takes/audition/rachel/
  python3 tools/voices.py onetake NARR           # one take for the narrator, then cut into clips
  python3 tools/voices.py cut NARR               # re-cut an existing take into clips + clips.json
  python3 tools/voices.py sfx NAME "PROMPT" SECS # sound effect -> assets/sfx/NAME.mp3
"""
import json, sys, base64, subprocess, urllib.request, urllib.error, urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = 'https://api.elevenlabs.io'
KEYFILES = [ROOT / '.env', ROOT.parent / 'twincafe-intro' / '.env', ROOT.parent / 'bhakti-donate' / '.env', ROOT.parent / 'legal-agents' / '.env', ROOT.parent / 'aaft-placements' / '.env']

V2 = 'eleven_multilingual_v2'
V3 = 'eleven_v3'
V2_SET = {'stability': .55, 'similarity_boost': .75, 'style': .08, 'use_speaker_boost': True}
V3_SET = {'stability': .5}   # v3 'Natural' (v3 takes 0 / .5 / 1 only)

# 18 Dec: "the narrator voice is very robotic". v2 reads with its own speed setting (1.1) instead of an atempo speed-up afterwards.
NARR_V2 = {'stability': .45, 'similarity_boost': .8, 'style': .15, 'use_speaker_boost': True, 'speed': 1.1}

# Picked voices per speaker (US cut, by ear 18 Dec): Wren narrates, Jennifer is Rachel's twin, Micah is Ethan.
DIA_V2 = {'stability': .45, 'similarity_boost': .8, 'style': .2, 'use_speaker_boost': True, 'speed': 1.1}
VOICES = {
    'NARR':  {'name': 'Wren', 'id': 'bw7U2BkuPkNT7YOsif4t', 'model': V2, 'settings': NARR_V2},   # US cut, picked by ear 18 Dec
    'ETHAN': {'name': 'Micah', 'id': 'hiprxSq58Ak2ya40kHTN', 'model': V2, 'settings': DIA_V2},
    'RACHEL': {'name': 'Jennifer', 'id': 'ktKyGIhgZlWuw9Scb5cF', 'model': V2, 'settings': DIA_V2},
}

# (line id, speaker, TTS text). Storyboard v1.4 (18 Dec). The screen keeps "TwinCafe", "résumé", "1:1"; TTS spells for the ear.
LINES = [
    ('narr_01', 'NARR', 'One conversation with you can change a career.'),
    ('narr_02', 'NARR', 'The new grad. The career switcher. The first-time manager. All looking for advice like yours.'),
    ('narr_03', 'NARR', "Everyone wants a few minutes of your time, and there's one of you."),
    ('narr_04', 'NARR', 'Rachel coaches engineers into product roles. So she made a digital twin on Twin Cafe, an AI that answers from her experience.'),
    ('narr_05', 'NARR', 'She trained it on her interview rubric, her playbooks, her posts, and the stories she tells her clients.'),
    ('narr_06', 'NARR', 'Late one night, Ethan, an engineer in Austin, finds her twin on LinkedIn and talks it through, face to face.'),
    ('narr_07', 'NARR', 'Rachel also built agents on her expertise. A mock interview. A résumé review. A salary negotiation rehearsal.'),
    ('narr_07a', 'NARR', 'Ethan tries a few questions, then unlocks the full round.'),
    ('narr_07b', 'NARR', 'Scored on her rubric, the same night.'),
    ('narr_08', 'NARR', 'Next morning, Rachel reviews his scorecard herself. Her twin answered fifty-eight more overnight.'),
    ('narr_09', 'NARR', 'And when he wants a one-on-one with Rachel herself, he books it.'),
    ('narr_09b', 'NARR', 'Her twin handled the rest, so her time goes where it matters.'),
    ('narr_10', 'NARR', 'Your answers, any time. Your method, as agents. Your time, for the people ready for it.'),
    ('narr_11', 'NARR', 'One conversation can change a career. Now, everyone can start one with you.'),
    ('ethan_06', 'ETHAN', "I'm a backend engineer, five years in. I want to move into product. Can you help me?"),
    ('rachel_06', 'RACHEL', 'Yes. Your engineering years already count, if you tell them as product decisions. Start with my mock interview. Try a few questions and see how it feels.'),
]

# Audition text per role: the same lines for every candidate, so they compare like for like.
AUD_TEXT = {
    'NARR': ['narr_01', 'narr_04', 'narr_11'],
    'RACHEL': ['rachel_06'],
    'ETHAN': ['ethan_06'],
}
# US cut (18 Dec): American voices, all v2 at their own speed 1.1 (no atempo speed-up afterwards).
def _c(rows, st): return [(l, v, V2, st, o) for l, v, o in rows]
AUD = {
    'NARR': _c([('brian', 'dxYv57kZn9HoZi5Xcslm', '0ad229dcdfbb89485f02a23c0ef67c1a28a54245d2196ff5981e853ffc7625ac'),
                ('james', 'fmw7mkozgSaRNelICZS5', 'ba679b04ff4b979dc2f2e5891b9809896d36cd2a7653df2e93d583accb9e9bc1'),
                ('wade', '7vpHuImRrAohCnXor07P', 'ae76bab1ad70d7b8e0bf582257cd9ad4383940ef4902a9a4ef399cd0adb89b91'),
                ('wren', 'bw7U2BkuPkNT7YOsif4t', '42d5ece46a758e2edea7673de8efcaad3a9363de6a8a3f9ce05684440a339ca1')], NARR_V2),
    'RACHEL': _c([('teresa', '97MUwI5fHRUgXQsT9gD2', 'dac980a3127cee1685761280c020dfe058eaedf6a70eb2f76dba2f98222272b5'),
                  ('katherine', 'CaJGGnGTRWSly2yoC75U', '87307cfad2ba8e0277c3bf6a961d810afddd9f9391e37c0439ff9a2edfbef9fa'),
                  ('jennifer', 'ktKyGIhgZlWuw9Scb5cF', 'c5cfa45a5a93df884e255740642bfb70cbb34710ab598ee3d6a1482579434b87'),
                  ('bella', 'dsigZNN9uZvzbZVKvb6a', '64cbc624eb5aab4e95a968e1f41d75402277cca6e549036ed17e56ea33bbbc9e')], DIA_V2),
    'ETHAN': _c([('eric', 'fFTWtnfNJV661LpjMrzv', 'fd4a7917a74bd2384165b55fc473ede6b505ed4b564e664e961d3ce0cb08ba73'),
                 ('micah', 'hiprxSq58Ak2ya40kHTN', 'ee285f0a82642733a28bd453000c79aa4544a6bbc3871264b9726f6b434452a1'),
                 ('mark', 'kQtWvTDFsaa3rvevi1cB', '024c9393c6380665357f60b1062c863cd635d79791f13d6f0a834a319d5ff56c')], DIA_V2),
}
AUD_EXTRA = ROOT / 'tools' / 'audition_extra_unused.json'   # library finds appended here: {"NARR": [[label, id, owner, "v3"]], ...}


def key():
    for p in KEYFILES:
        if p.exists():
            for line in reversed(p.read_text().splitlines()):
                line = line.strip()
                if line.startswith('ELEVENLABS_API_KEY='):
                    v = line.split('=', 1)[1].strip().strip('"\'')
                    if v:
                        return v
    sys.exit('ELEVENLABS_API_KEY missing: add it to spaces-film/.env')


def check():
    for p in KEYFILES:
        if not p.exists():
            print(f'{p.relative_to(ROOT.parent)}: missing'); continue
        vals = [l.split('=', 1)[1].strip().strip('"\'') for l in p.read_text().splitlines() if l.strip().startswith('ELEVENLABS_API_KEY=')]
        print(f'{p.relative_to(ROOT.parent)}: ' + (', '.join(f'value {i+1}: starts with sk_={v.startswith("sk_")}, length {len(v)}' for i, v in enumerate(vals)) or 'no key line'))


def call(path, body=None, raw=False, timeout=180, method=None):
    req = urllib.request.Request(API + path, method=method or ('POST' if body is not None else 'GET'),
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={'xi-api-key': key(), 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = r.read()
    except urllib.error.HTTPError as e:
        sys.exit(f'HTTP {e.code} on {path.split("?")[0]}: {e.read().decode()[:300]}')
    return data if raw else json.loads(data)


def quota():
    s = call('/v1/user/subscription')
    used, limit = s.get('character_count', 0), s.get('character_limit', 0)
    print(f"tier={s.get('tier')}  characters used {used:,} of {limit:,}  ({limit-used:,} left)")


def find(q, gender=''):
    p = {'search': q, 'page_size': 20, 'language': 'en', 'accent': 'american'}
    if gender: p['gender'] = gender
    for v in call('/v1/shared-voices?' + urllib.parse.urlencode(p)).get('voices', []):
        print(' | '.join(str(v.get(k, '')) for k in ('name', 'voice_id', 'public_owner_id', 'gender', 'age', 'use_case', 'descriptive', 'cloned_by_count')))


def ensure(voice_id, owner=None, name=None):
    mine = {v['voice_id'] for v in call('/v2/voices?page_size=100').get('voices', [])}
    if voice_id in mine or not owner:
        return
    call(f'/v1/voices/add/{owner}/{voice_id}', {'new_name': name or voice_id})
    print('  added to account:', name or voice_id)


def duration(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(path)],
                         capture_output=True, text=True).stdout.strip()
    return round(float(out), 3)


def loudnorm(src, dst):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(src), '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11',
                    '-ar', '44100', '-b:a', '192k', str(dst)], check=True)


def script_for(ids, model):
    """Join lines for one read. Lines ending in a comma run on with a space (one sentence); others get a paragraph pause."""
    text = dict((i, t) for i, _, t in LINES)
    sep_pause = '\n\n' if model == V3 else ' <break time="0.9s" /> '
    out = ''
    for n, i in enumerate(ids):
        if n: out += ' ' if text[ids[n - 1]].endswith(',') else sep_pause
        out += text[i]
    return out


def audition(role):
    cands = list(AUD[role])
    if AUD_EXTRA.exists():
        for label, vid, owner, m in json.loads(AUD_EXTRA.read_text()).get(role, []):
            cands.append((label, vid, V3 if m == 'v3' else V2, V3_SET if m == 'v3' else V2_SET, owner))
    out = ROOT / 'assets' / 'audio' / 'takes' / 'audition' / role.lower(); out.mkdir(parents=True, exist_ok=True)
    index = []
    for n, c in enumerate(cands, 1):
        label, vid, model, st = c[:4]; owner = c[4] if len(c) > 4 else None
        ensure(vid, owner, label)
        text = script_for(AUD_TEXT[role], model)
        audio = call(f'/v1/text-to-speech/{vid}?output_format=mp3_44100_128', {'text': text, 'model_id': model, 'voice_settings': st}, raw=True)
        raw = out / f'_{n}.raw.mp3'; raw.write_bytes(audio)
        f = out / f'{n}_{label}.mp3'; loudnorm(raw, f); raw.unlink()
        index.append({'n': n, 'label': label, 'voice_id': vid, 'model': model, 'file': f.name, 'secs': duration(f)})
        print(f'{n}. {label:14} {model:24} {index[-1]["secs"]:5.1f}s')
    (out / 'index.json').write_text(json.dumps({'role': role, 'text': script_for(AUD_TEXT[role], V3), 'takes': index}, indent=1))


def _words(chars, starts, ends):
    words, cur, t0, prev = [], '', None, 0
    for c, s, e in zip(chars, starts, ends):
        if c.isspace():
            if cur: words.append([cur, round(t0, 3), round(prev, 3)]); cur = ''
            continue
        if not cur: t0 = s
        cur += c; prev = e
    if cur: words.append([cur, round(t0, 3), round(prev, 3)])
    return [w for w in words if not (w[0].startswith('<') or 'time=' in w[0] or w[0] in ('/>', '/'))]


TAIL = 'That is the end of the take.'   # throwaway closing line: v3 can stop audio mid-decay on the last word


def onetake(spk):
    v = VOICES[spk]
    if not v: sys.exit(f'pick a {spk} voice first (VOICES in tools/voices.py)')
    ids = [i for i, s, _ in LINES if s == spk]
    script = script_for(ids, v['model']) + ('\n\n' if v['model'] == V3 else ' <break time="0.9s" /> ') + TAIL
    res = call(f"/v1/text-to-speech/{v['id']}/with-timestamps?output_format=mp3_44100_128",
               {'text': script, 'model_id': v['model'], 'voice_settings': v['settings']}, timeout=600)
    out = ROOT / 'assets' / 'audio' / 'takes'; out.mkdir(parents=True, exist_ok=True)
    raw = out / f'{spk.lower()}_take.raw.mp3'; raw.write_bytes(base64.b64decode(res['audio_base64']))
    (out / f'{spk.lower()}_take.json').write_text(json.dumps({'ids': ids, 'tail': TAIL, 'alignment': res.get('alignment')}, ensure_ascii=False))
    loudnorm(raw, out / f'{spk.lower()}_take.mp3')
    print('take', spk, duration(out / f'{spk.lower()}_take.mp3'), 's')
    cut(spk)


def _env(src, sr=16000, hop=0.01):
    """RMS envelope in dB, one value per 10 ms."""
    import numpy as np
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(src), '-f', 'f32le', '-ac', '1', '-ar', str(sr), '-'], capture_output=True).stdout
    x = np.frombuffer(b, dtype=np.float32); h = int(sr * hop); n = len(x) // h
    r = np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9
    return 20 * np.log10(r), hop


def _quiet_run(env, hop, t_from, t_to, min_len, thr=-50.0):
    """First run of >= min_len seconds below thr between t_from and t_to: (start, end) in seconds, or None."""
    i0, i1 = max(0, int(t_from / hop)), min(len(env), int(t_to / hop)); need = max(1, int(min_len / hop)); run = 0
    for i in range(i0, i1):
        run = run + 1 if env[i] < thr else 0
        if run >= need:
            j = i
            while j + 1 < len(env) and env[j + 1] < thr: j += 1
            return ((i - run + 1) * hop, (j + 1) * hop)
    return None


def cut(spk):
    """Cut a take into per-line clips. v3 alignments have no gaps, so boundaries come from real pauses (RMS dips) near each line edge."""
    out = ROOT / 'assets' / 'audio'
    d = json.loads((out / 'takes' / f'{spk.lower()}_take.json').read_text()); al = d['alignment']
    text = dict((i, t) for i, _, t in LINES)
    chars, st, en = al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']
    joined = ''.join(chars); pos = 0; spans = []
    for lid in d['ids']:
        t = text[lid]; i = joined.find(t, pos)
        if i < 0: sys.exit(f'{lid}: text not found in alignment')
        j = i + len(t); spans.append((lid, t, st[i], en[j - 1], _words(chars[i:j], st[i:j], en[i:j]))); pos = j
    if d.get('tail'):
        i = joined.find(d['tail'], pos)
        if i >= 0: spans.append(('_tail', d['tail'], st[i], en[i + len(d['tail']) - 1], []))
    src = out / 'takes' / f'{spk.lower()}_take.mp3'
    env, hop = _env(src); total = len(env) * hop
    # boundary between line n and n+1: the first real pause after line n's aligned end
    cuts = []
    for n in range(len(spans) - 1):
        t1, nxt = spans[n][3], spans[n + 1][2]
        runon = text[spans[n][0]].endswith(',')
        q = _quiet_run(env, hop, t1 - 0.15, max(nxt, t1) + 1.2, 0.05 if runon else 0.12)
        cuts.append(q if q else (t1 + 0.05, t1 + 0.05))
    mpath = out / 'clips.json'; m = json.loads(mpath.read_text()) if mpath.exists() else {}
    for n, (lid, t, t0, t1, words) in enumerate(spans):
        if lid == '_tail': continue
        if n == 0:
            q = _quiet_run(env[::-1], hop, total - t0, total, 0.05)
            a = max(0.0, t0 - 0.08)
        else:
            a = max(cuts[n - 1][0], cuts[n - 1][1] - 0.09)
        if n < len(spans) - 1:
            b = min(cuts[n][0] + 0.15, cuts[n][1] - 0.02)
        else:
            q = _quiet_run(env, hop, t1 - 0.15, total, 0.25)
            b = min(total, (q[0] if q else t1) + 0.25)
        dur = b - a; f = out / f'{lid}.mp3'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.3f}', '-t', f'{dur:.3f}', '-i', str(src),
                        '-af', f'afade=t=in:d=0.01,afade=t=out:st={max(0, dur - 0.05):.3f}:d=0.05,aformat=sample_fmts=s16p', '-ar', '44100', '-b:a', '192k', str(f)], check=True)
        m[lid] = {'speaker': spk, 'text': t, 'file': f'assets/audio/{lid}.mp3', 'duration': duration(f), 'take': spk.lower(),
                  'words': [[w, round(max(0, s0 - a), 3), round(e0 - a, 3)] for w, s0, e0 in words]}
        print(f"{lid:9} {m[lid]['duration']:5.2f}s  {len(words) / max(0.1, t1 - t0) * 60:4.0f} wpm")
    mpath.write_text(json.dumps(dict(sorted(m.items())), indent=1, ensure_ascii=False))


def sfx(name, prompt, secs):
    out = ROOT / 'assets' / 'sfx'; out.mkdir(parents=True, exist_ok=True)
    audio = call('/v1/sound-generation?output_format=mp3_44100_128', {'text': prompt, 'duration_seconds': float(secs), 'prompt_influence': 0.6}, raw=True, timeout=200)
    f = out / f'{name}.mp3'; f.write_bytes(audio)
    print('saved', f.relative_to(ROOT), duration(f), 's')


def music(name, prompt, secs):
    out = ROOT / 'assets' / 'music'; out.mkdir(parents=True, exist_ok=True)
    audio = call('/v1/music?output_format=mp3_44100_192', {'prompt': prompt, 'music_length_ms': int(float(secs) * 1000), 'model_id': 'music_v1'}, raw=True, timeout=400)
    f = out / f'{name}.mp3'; f.write_bytes(audio)
    print('saved', f.relative_to(ROOT), duration(f), 's')


if __name__ == '__main__':
    a = sys.argv[1:]
    cmd = a[0] if a else ''
    if cmd == 'check': check()
    elif cmd == 'quota': quota()
    elif cmd == 'find': find(a[1], a[2] if len(a) > 2 else '')
    elif cmd == 'audition': audition(a[1].upper())
    elif cmd == 'onetake': onetake(a[1].upper())
    elif cmd == 'cut': cut(a[1].upper())
    elif cmd == 'sfx': sfx(a[1], a[2], a[3])
    elif cmd == 'music': music(a[1], a[2], a[3])
    else: print(__doc__)
