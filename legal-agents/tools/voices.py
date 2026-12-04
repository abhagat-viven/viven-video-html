"""ElevenLabs helper for the Agents in Spaces for Lawyers film (adapted from aaft-placements/tools/voices.py).

Reads ELEVENLABS_API_KEY from legal-agents/.env (git-ignored). Never prints the key.

  python3 tools/voices.py quota                 # characters used / left
  python3 tools/voices.py find "Alok"           # search the shared voice library (Indian English)
  python3 tools/voices.py add                   # add the narrator voice from the library to this account
  python3 tools/voices.py generate [LINE_ID ..] # each line separately -> assets/audio/*.mp3 + clips.json (durations, word timings)
"""
import json, sys, base64, hashlib, subprocess, urllib.request, urllib.error, urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = 'https://api.elevenlabs.io'
MODEL = 'eleven_v3'   # 2 Dec: v3 sounds far less robotic (multilingual_v2 before)
# Calm, a touch slower than default (build plan section 6).
SETTINGS = {'stability': .5}   # v3 'Natural' (v3 takes 0 / .5 / 1 only). Ranbir on v2 used {'stability': .6, 'similarity_boost': .75, 'style': .05, 'use_speaker_boost': True}
VOICE = {'name': 'Alok - Professional Bank Advisor', 'id': 'ojNjxYKrSUDwsRrANSYc'}   # 2 Dec, picked from auditions (Alok on v3); Ranbir 9PvnT6XRzlljoaDG6Knu before

# (line id, TTS text). On-screen text keeps ₹ and digits; TTS spells things out.
LINES = [
    ('narr_01', "And there's one more thing."),
    ('narr_02', 'What if your practice could start working before you even open the file?'),
    ('narr_03', 'Introducing Twin Agents. You add agents to your space, and they put your approach to work, while you stay in charge.'),
    ('narr_04', "Here's how it works. Your client shares their N-D-A in your space, and the agent asks the questions you would ask."),
    ('narr_05', 'Then it reads the N-D-A, checks every clause under Indian law, and compares it with your own sample redlines.'),
    ('narr_06a', 'Your client gets a preliminary readout straight away, clearly labelled, with the key issues flagged.'),
    ('narr_06b', 'When they want your written review, they pay your fee, right there in the space.'),
    ('narr_07', 'The request lands with you, already captured and structured: the document, the key issues, and a draft review.'),
    ('narr_08', 'You review it, refine it, and sign it off.'),
    ('narr_09', 'Your signed review goes straight back to your client.'),
    ('narr_09b', 'Before, an N-D-A took days. Your client sends it over, you ask about scope, you redline it, and the redlines go back and forth before the final review.'),
    ('narr_09c', 'With Twin Agents, the questions and the first pass are done before it reaches you, and your client already knows the issues. You do the final review.'),
    ('narr_09d', 'The same expert review, in a fraction of the time.'),
    ('narr_10a', 'N-D-A review is just the start. The same space can draft a power of attorney, or help a client see whether they have a case.'),
    ('narr_10b', 'And you can build any agent your practice needs next.'),
    ('narr_11', 'Twin Agents. Your approach, put to work. Your judgment, always yours.'),
]


def key():
    for p in (ROOT / '.env', ROOT.parent / 'aaft-placements' / '.env'):
        if p.exists():
            for line in reversed(p.read_text().splitlines()):
                line = line.strip()
                if line.startswith('ELEVENLABS_API_KEY='):
                    v = line.split('=', 1)[1].strip().strip('"\'')
                    if v:
                        return v
    sys.exit('ELEVENLABS_API_KEY missing: add it to legal-agents/.env')


def check():
    """Which key file is used and whether the value looks right. Never prints the key."""
    for p in (ROOT / '.env', ROOT.parent / 'aaft-placements' / '.env'):
        if not p.exists():
            print(f'{p.relative_to(ROOT.parent)}: missing'); continue
        vals = [l.split('=', 1)[1].strip().strip('"\'') for l in p.read_text().splitlines() if l.strip().startswith('ELEVENLABS_API_KEY=')]
        print(f'{p.relative_to(ROOT.parent)}: ' + (', '.join(f'value {i+1}: empty' if not v else f'value {i+1}: starts with sk_={v.startswith("sk_")}, length {len(v)}' for i, v in enumerate(vals)) or 'no ELEVENLABS_API_KEY line'))


def call(path, body=None, raw=False, timeout=120, method=None):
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


def find(q):
    p = urllib.parse.urlencode({'search': q, 'page_size': 15, 'language': 'en', 'accent': 'indian'})
    for v in call('/v1/shared-voices?' + p).get('voices', []):
        print(' | '.join(str(v.get(k, '')) for k in ('name', 'voice_id', 'public_owner_id', 'gender', 'age', 'use_case')))


def add():
    mine = {v['voice_id'] for v in call('/v2/voices?page_size=100').get('voices', [])}
    if VOICE['id'] in mine:
        print('already in account:', VOICE['name']); return
    p = urllib.parse.urlencode({'search': VOICE['name'].split(' - ')[0], 'page_size': 30, 'language': 'en', 'accent': 'indian'})
    hit = [v for v in call('/v1/shared-voices?' + p).get('voices', []) if v['voice_id'] == VOICE['id']]
    if not hit:
        sys.exit(f"{VOICE['id']} not found in the shared library; run `find Alok` and update VOICE")
    v = hit[0]
    call(f"/v1/voices/add/{v['public_owner_id']}/{v['voice_id']}", {'new_name': v['name']})
    print('added', v['name'], v['voice_id'])


def duration(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(path)],
                         capture_output=True, text=True).stdout.strip()
    return round(float(out), 3)


def normalize(f, target=-16):
    raw = f.parent / 'raw'
    raw.mkdir(exist_ok=True)
    src = raw / f.name
    src.write_bytes(f.read_bytes())
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(src), '-af', f'loudnorm=I={target}:TP=-1.5:LRA=11',
                    '-ar', '44100', '-b:a', '192k', str(f)], check=True)


def _words(chars, starts, ends):
    return [w for w in _words_raw(chars, starts, ends) if not (w[0].startswith('<') or 'time=' in w[0] or w[0] in ('/>', '/'))]


def _words_raw(chars, starts, ends):
    words, cur, t0, prev = [], '', None, 0
    for c, s, e in zip(chars, starts, ends):
        if c.isspace():
            if cur: words.append([cur, round(t0, 3), round(prev, 3)]); cur = ''
            continue
        if not cur: t0 = s
        cur += c; prev = e
    if cur: words.append([cur, round(t0, 3), round(prev, 3)])
    return words


def generate(only=None):
    out = ROOT / 'assets' / 'audio'
    out.mkdir(parents=True, exist_ok=True)
    mpath = out / 'clips.json'
    m = json.loads(mpath.read_text()) if mpath.exists() else {}
    for lid, text in LINES:
        if only and lid not in only:
            continue
        h = hashlib.sha1(f"{VOICE['id']}|{MODEL}|{json.dumps(SETTINGS)}|{text}".encode()).hexdigest()[:12]
        f = out / f'{lid}.mp3'
        if f.exists() and m.get(lid, {}).get('hash') == h and not only:
            print('unchanged', lid); continue
        res = call(f"/v1/text-to-speech/{VOICE['id']}/with-timestamps?output_format=mp3_44100_128",
                   {'text': text, 'model_id': MODEL, 'voice_settings': SETTINGS})
        f.write_bytes(base64.b64decode(res['audio_base64']))
        al = res.get('alignment') or {}
        words = _words(al.get('characters', []), al.get('character_start_times_seconds', []),
                       al.get('character_end_times_seconds', []))
        normalize(f)
        m[lid] = {'speaker': 'NARR', 'text': text, 'file': f'assets/audio/{lid}.mp3',
                  'duration': duration(f), 'hash': h, 'words': words}
        print(f"{lid:9} {m[lid]['duration']:5.2f}s  {len(words)} words")
        mpath.write_text(json.dumps(m, indent=1, ensure_ascii=False))
    print('wrote', mpath.relative_to(ROOT))


def take(lid, name, stability, style, speed):
    text = dict(LINES)[lid]
    st = dict(SETTINGS, stability=float(stability), style=float(style), speed=float(speed))
    out = ROOT / 'assets' / 'audio' / 'takes'; out.mkdir(parents=True, exist_ok=True)
    audio = call(f"/v1/text-to-speech/{VOICE['id']}?output_format=mp3_44100_128", {'text': text, 'model_id': MODEL, 'voice_settings': st}, raw=True)
    f = out / f'{lid}__{name}.mp3'; f.write_bytes(audio); normalize(f)
    print('take', f.relative_to(ROOT), duration(f), 's', st)


def music(name, prompt, ms):
    out = ROOT / 'assets' / 'music'; out.mkdir(parents=True, exist_ok=True)
    audio = call('/v1/music?output_format=mp3_44100_192', {'prompt': prompt, 'music_length_ms': int(ms), 'model_id': 'music_v1'}, raw=True, timeout=400)
    f = out / f'{name}.mp3'; f.write_bytes(audio)
    print('saved', f.relative_to(ROOT), duration(f), 's')


def sfx(name, prompt, secs):
    out = ROOT / 'assets' / 'sfx'; out.mkdir(parents=True, exist_ok=True)
    audio = call('/v1/sound-generation?output_format=mp3_44100_128', {'text': prompt, 'duration_seconds': float(secs), 'prompt_influence': 0.6}, raw=True, timeout=200)
    f = out / f'{name}.mp3'; f.write_bytes(audio)
    print('saved', f.relative_to(ROOT), duration(f), 's')


# ---------------------------------------------------------------- one-take (AAFT approach)
# The whole script read as ONE performance, so sentences end where a narrator lands them (no question-like
# up-turns from isolated lines) and tone stays even; then cut into the usual per-line clips.
BREAK = ' <break time="1.0s" /> '
RANBIR = '9PvnT6XRzlljoaDG6Knu'   # AAFT narrator, for comparison


def onetake(name='alok', voice_id=None, cut_it=True, settings=None):
    voice_id = voice_id or VOICE['id']; settings = settings or SETTINGS
    script = ('\n\n' if MODEL == 'eleven_v3' else BREAK).join(t for _, t in LINES)   # v3 has no <break> tags; paragraph breaks give the pause
    res = call(f"/v1/text-to-speech/{voice_id}/with-timestamps?output_format=mp3_44100_128",
               {'text': script, 'model_id': MODEL, 'voice_settings': settings}, timeout=600)
    out = ROOT / 'assets' / 'audio' / 'takes'; out.mkdir(parents=True, exist_ok=True)
    raw = out / f'{name}_take.raw.mp3'; raw.write_bytes(base64.b64decode(res['audio_base64']))
    (out / f'{name}_take.json').write_text(json.dumps({'lines': LINES, 'alignment': res.get('alignment')}, ensure_ascii=False))
    take = out / f'{name}_take.mp3'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(raw), '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '44100', '-b:a', '192k', str(take)], check=True)
    print('take', take.relative_to(ROOT), duration(take), 's', len(script), 'chars')
    if cut_it: cut(name)


def cut(name='alok'):
    out = ROOT / 'assets' / 'audio'
    d = json.loads((out / 'takes' / f'{name}_take.json').read_text()); al = d['alignment']
    chars, st, en = al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']
    joined = ''.join(chars); pos = 0; spans = []
    for lid, text in d['lines']:
        i = joined.find(text, pos)
        if i < 0: sys.exit(f'{lid}: text not found in alignment')
        j = i + len(text); spans.append((lid, text, st[i], en[j - 1], _words(chars[i:j], st[i:j], en[i:j]))); pos = j
    src = out / 'takes' / f'{name}_take.mp3'
    mpath = out / 'clips.json'; m = json.loads(mpath.read_text()) if mpath.exists() else {}
    for n, (lid, text, t0, t1, words) in enumerate(spans):
        a = max(0.0, t0 - 0.06); nxt = spans[n + 1][2] if n + 1 < len(spans) else t1 + 1
        b = min(t1 + 0.3, nxt - 0.1); dur = b - a; f = out / f'{lid}.mp3'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.3f}', '-t', f'{dur:.3f}', '-i', str(src),
                        '-af', f'afade=t=in:d=0.01,afade=t=out:st={dur - 0.04:.3f}:d=0.04', '-ar', '44100', '-b:a', '192k', str(f)], check=True)
        m[lid] = {'speaker': 'NARR', 'text': text, 'file': f'assets/audio/{lid}.mp3', 'duration': duration(f), 'hash': f'onetake-{name}',
                  'words': [[w, round(s0 - a, 3), round(e0 - a, 3)] for w, s0, e0 in words]}
        print(f"{lid:9} {m[lid]['duration']:5.2f}s  {len(words) / max(0.1, t1 - t0) * 60:4.0f} wpm")
    mpath.write_text(json.dumps(m, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'quota': quota()
    elif cmd == 'check': check()
    elif cmd == 'onetake': onetake(*(sys.argv[2:3] or ['alok']))
    elif cmd == 'ranbir': onetake('ranbir', RANBIR, cut_it=False, settings={'stability': .6, 'similarity_boost': .75, 'style': .05, 'use_speaker_boost': True})   # AAFT one-take settings
    elif cmd == 'cut': cut(*(sys.argv[2:3] or ['alok']))
    elif cmd == 'music': music(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == 'sfx': sfx(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == 'take': take(*sys.argv[2:7])
    elif cmd == 'find': find(' '.join(sys.argv[2:]))
    elif cmd == 'add': add()
    elif cmd == 'generate': generate(sys.argv[2:] or None)
    else: print(__doc__)
