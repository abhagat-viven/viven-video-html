"""ElevenLabs helper for the Placement Spaces film (adapted from legal-agents/tools/voices.py).

Reads ELEVENLABS_API_KEY from spaces-film/.env, falling back to legal-agents/.env and aaft-placements/.env
(all git-ignored). Never prints the key.

  python3 tools/voices.py check                  # which key file is used, and whether it looks right
  python3 tools/voices.py quota                  # characters used / left
  python3 tools/voices.py find "QUERY" [gender]  # search the shared library (Indian English)
  python3 tools/voices.py audition ROLE          # numbered auditions -> assets/audio/takes/audition/ROLE/
  python3 tools/voices.py onetake SPEAKER        # one take for NARR / INT / KAVYA, then cut into clips
  python3 tools/voices.py cut SPEAKER            # re-cut an existing take into clips + clips.json
  python3 tools/voices.py sfx NAME "PROMPT" SECS # sound effect -> assets/sfx/NAME.mp3
"""
import json, sys, base64, subprocess, urllib.request, urllib.error, urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = 'https://api.elevenlabs.io'
KEYFILES = [ROOT / '.env', ROOT.parent / 'legal-agents' / '.env', ROOT.parent / 'aaft-placements' / '.env']

V2 = 'eleven_multilingual_v2'
V3 = 'eleven_v3'
V2_SET = {'stability': .55, 'similarity_boost': .75, 'style': .08, 'use_speaker_boost': True}
V3_SET = {'stability': .5}   # v3 'Natural' (v3 takes 0 / .5 / 1 only)

# Picked voices per speaker (filled in after auditions). id, model, settings.
VOICES = {   # picked 4 Dec from auditions
    'NARR':  {'name': 'Alok', 'id': 'ojNjxYKrSUDwsRrANSYc', 'model': V3, 'settings': V3_SET},   # Twin Agents narrator
    'INT':   {'name': 'Briggs', 'id': 'uhfmGpskiOe0s3pNnkP6', 'model': V2, 'settings': V2_SET}, # AAFT interviewer (audition 1)
    'KAVYA': {'name': 'Zara', 'id': 'pPd9oF6dS3IEotr2Fmhq', 'model': V3, 'settings': V3_SET},   # audition 1 (zara_v3)
}

# (line id, speaker, TTS text). The screen keeps "CV", "8%", "TwinCafe"; TTS spells them for the ear.
LINES = [   # v2 (4 Dec): conversational; the narrator voices each typed question, then what came back
    ('narr_01',  'NARR',  'Placement prep is all over the place. Group chats begging for the same file. Old casebooks from batches ago. And a senior who might reply... or might not.'),
    ('narr_02',  'NARR',  "Twin Cafe Spaces give every community its own Twin. This is your batch's placement Space: one place for all of it."),
    ('narr_03',  'NARR',  "Know what's coming. Just ask, \"When is Corvane coming?\" The Space checks the placement calendar: the talk is on the fourteenth, and interviews are on the seventeenth."),
    ('narr_04',  'NARR',  "Learn from what others faced. Ask, \"What have people from our batch been asked in Corvane's case round?\" It pulls from your batch's debriefs: market sizing first, then why consulting. Every answer shows its sources, and your placement team can chime in."),
    ('narr_05a', 'NARR',  'Some questions are just about you. For those, switch to private.'),
    ('narr_05b', 'NARR',  "Only you and the Twin can read it. Share your C-V, and ask which interviews to try first. It ranks three for you, starting with Corvane's case round."),
    ('narr_06a', 'NARR',  'Then practise. Your Space has Twin Agents built in, so just ask, "Can I practice an interview?"'),
    ('narr_06b', 'NARR',  'It gives you choices. Pick a role from your Space, or upload the job description,'),
    ('narr_06c', 'NARR',  'choose how long,'),
    ('narr_06d', 'NARR',  'and your interview is built around your C-V and that role. Change anything you like, then start.'),
    ('int_11a',  'INT',   'Our client is a retail chain. Margins fell from eight percent to five in two years. Where would you start?'),
    ('kav_11a',  'KAVYA', "I'd split it into revenue and cost per store, and see which one moved."),
    ('int_11b',  'INT',   'Revenue is flat. Costs are up three points. What do you look at first?'),
    ('kav_11b',  'KAVYA', 'Logistics. They opened forty stores but kept the same two warehouses.'),
    ('narr_07',  'NARR',  'It listens to your answer, and pushes back, like a real interviewer would.'),
    ('narr_07b', 'NARR',  'Twenty minutes later.'),
    ('int_11d',  'INT',   "That's all from my side. Thank you, Kavya."),
    ('narr_08a', 'NARR',  'Every attempt shows what went well, and what to improve. Your second try? Three out of four, up from two.'),
    ('narr_08b', 'NARR',  'Then ask the Twin, "What should I work on before I retake it?" It points you to the casebook cases that fix your weak spots. So the next one is better.'),
    ('narr_09',  'NARR',  'Interview day. Every question answered. Every round practised. You walk in ready.'),
    ('narr_10',  'NARR',  'Know. Learn. Ask. Practise. Your placements, in one Space.'),
]

# Audition text per role: the same hero lines for every candidate, so they compare like for like.
AUD_TEXT = {
    'NARR':  ['narr_01', 'narr_06a', 'narr_09'],
    'INT':   ['int_11a', 'int_11b'],
    'KAVYA': ['kav_11a', 'kav_11b'],
}
# Candidates: (file label, voice id, model, settings). 'lib' = shared-library voice, added to the account first.
AUD = {
    'NARR': [
        ('alok_v3',   'ojNjxYKrSUDwsRrANSYc', V3, V3_SET),   # Twin Agents narrator
        ('ranbir_v2', '9PvnT6XRzlljoaDG6Knu', V2, {'stability': .6, 'similarity_boost': .75, 'style': .05, 'use_speaker_boost': True}),  # AAFT narrator
        ('ranbir_v3', '9PvnT6XRzlljoaDG6Knu', V3, V3_SET),
    ],
    'INT': [
        ('briggs_v2', 'uhfmGpskiOe0s3pNnkP6', V2, V2_SET),   # AAFT interviewer
        ('briggs_v3', 'uhfmGpskiOe0s3pNnkP6', V3, V3_SET),
    ],
    'KAVYA': [
        ('zara_v3',   'pPd9oF6dS3IEotr2Fmhq', V3, V3_SET),   # Riya in AAFT
        ('zara_v2',   'pPd9oF6dS3IEotr2Fmhq', V2, V2_SET),
    ],
}
AUD_EXTRA = ROOT / 'tools' / 'audition_extra.json'   # library finds appended here: {"NARR": [[label, id, owner, "v3"]], ...}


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
    p = {'search': q, 'page_size': 20, 'language': 'en', 'accent': 'indian'}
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
                        '-af', f'afade=t=in:d=0.01,afade=t=out:st={max(0, dur - 0.05):.3f}:d=0.05', '-ar', '44100', '-b:a', '192k', str(f)], check=True)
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
