"""Deliverables for the edit, from content/timeline.json + assets/audio/clips.json (the same timing the film uses).

  python3 tools/export.py   -> deliverables/voices_master.wav (48 kHz / 24-bit, from film time 0:00) + deliverables/captions.srt

Copied from legal-agents/tools/export.py. Applies the same rule as index.html's layoutVoice() (per-beat breath included): a line never starts until the previous one has
finished plus a breath; if it would, that beat and everything after it slide later.
"""
import json, re, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'deliverables'
TL = json.loads((ROOT / 'content/timeline.json').read_text())
CLIPS = json.loads((ROOT / 'assets/audio/clips.json').read_text())


def layout():
    out, shift, last_end = [], 0.0, float('-inf')
    for b in TL['beats']:
        breath = b.get('breath', TL.get('breath', 0.6))
        start = b['start'] + shift
        if b['clips'] and start + TL['lead'] < last_end + breath:
            d = last_end + breath - (start + TL['lead']); shift += d; start += d
        t = start + TL['lead']
        for cid in b['clips']:
            out.append({'id': cid, 't': t, 'dur': CLIPS[cid]['duration']})
            t += CLIPS[cid]['duration'] + TL['gap']; last_end = t - TL['gap']
    end = max(TL['end'] + shift, last_end + 2.5)
    return out, end


def voices_master(V, end):
    inputs, filt, labels = [], [], []
    for i, v in enumerate(V):
        inputs += ['-i', str(ROOT / CLIPS[v['id']]['file'])]
        ms = round(v['t'] * 1000)
        filt.append(f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[v{i}]')
        labels.append(f'[v{i}]')
    filt.append(f'{"".join(labels)}amix=inputs={len(V)}:normalize=0,apad=whole_dur={end},atrim=0:{end}[out]')
    f = OUT / 'voices_master.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(filt), '-map', '[out]',
                    '-ar', '48000', '-c:a', 'pcm_s24le', str(f)], check=True)
    o = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(f), '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    return f, re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1], re.findall(r'Peak:\s+(-?[\d.]+) dBFS', o)[-1]


# On-screen wording (CV, 8%, not C-V or "eight percent"), anchored to the spoken word each caption starts on: (text, first word index)
CAPS = {
 'narr_01': [('Your interview is six days away.', 0), ('The batch chat is full of the same prep questions.', 6), ('And the senior you asked for a mock… hasn\'t replied.', 16)],
 'narr_02s': [('TwinCafe Spaces give every community its own Twin.', 0), ("This is your batch's placement Space:\none place for all of it.", 9)],
 'narr_02': [('Its Twin knows what your placement team has shared.', 0)],
 'narr_02a': [('So skip the group chat, and just ask:', 0)],
 'narr_02b': [('"How do I prepare for consulting case rounds?"', 0), ('It answers in seconds,\nfrom what your placement team shared.', 8)],
 'narr_03a': [('For anything about you, switch to private.', 0)],
 'narr_03b': [('Only you and the Twin can read it,\nso share your CV.', 0)],
 'narr_06a': [('Then practise.', 0), ('Your Space has Twin Agents built in,\nso just ask, "Can I do a mock case interview?"', 2)],
 'narr_06b': [('It gives you choices.', 0), ('Pick a role from your Space,\nor upload the job description,', 4)],
 'narr_06c': [('choose how long,', 0)],
 'narr_06d': [('and your interview is built around your CV and that role.', 0), ('Change anything you like, then start.', 11)],
 'int_11a': [('Our client is a retail chain.', 0), ('Margins fell from 8% to 5% in two years.\nWhere would you start?', 6)],
 'kav_11a': [("I'd split it into revenue and cost per store,\nand see which one moved.", 0)],
 'int_11b': [('Revenue is flat. Costs are up three points.', 0), ('What do you look at first?', 8)],
 'kav_11b': [('Logistics. They opened forty stores\nbut kept the same two warehouses.', 0)],
 'narr_07': [('It listens to your answer, and pushes back,\nlike a real interviewer would.', 0)],
 'narr_07b': [('Twenty minutes later.', 0)],
 'int_11d': [("That's all from my side. Thank you, Kavya.", 0)],
 'narr_08a': [('Every attempt shows what went well,\nand what to improve.', 0), ('Your second try?\nThree out of four, up from two.', 10)],
 'narr_08b': [('Then ask the Twin,\n"What should I work on before I retake it?"', 0), ('It points you to the casebook cases\nthat fix your weak spots.', 13), ('So the next one is better.', 25)],
 'narr_09': [('Interview day.', 0), ('Every question answered. Every round practised.', 2), ('You walk in ready.', 8)],
 'narr_10': [('Ask. Practise. Improve.', 0), ('Your interview prep, in one Space.', 3)],
}


def srt_time(t):
    ms = round(t * 1000); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f'{h:02}:{m:02}:{s:02},{ms:03}'


def captions(V):
    cues = []
    for v in V:
        words = CLIPS[v['id']]['words']; caps = CAPS[v['id']]
        for k, (text, wi) in enumerate(caps):
            start = v['t'] + words[wi][1]
            end = v['t'] + (words[caps[k + 1][1]][1] - 0.05 if k + 1 < len(caps) else v['dur'] + 0.35)
            cues.append((start, end, text))
    cues.sort()
    cues = [(a, min(b, cues[i + 1][0] - 0.05) if i + 1 < len(cues) else b, t) for i, (a, b, t) in enumerate(cues)]   # never overlap the next line
    f = OUT / 'captions.srt'
    f.write_text('\n'.join(f'{i}\n{srt_time(a)} --> {srt_time(b)}\n{t}\n' for i, (a, b, t) in enumerate(cues, 1)))
    return f, len(cues)


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    V, end = layout()
    f, lufs, peak = voices_master(V, end)
    print(f'{f.relative_to(ROOT)}  {end:.1f}s  {lufs} LUFS  peak {peak} dBFS')
    c, n = captions(V)
    print(f'{c.relative_to(ROOT)}  {n} captions')
