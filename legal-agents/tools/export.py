"""Deliverables for the edit, from content/timeline.json + assets/audio/clips.json (the same timing the film uses).

  python3 tools/export.py   -> deliverables/voices_master.wav (48 kHz / 24-bit, from film time 0:00) + deliverables/captions.srt

Applies the same rule as index.html's layoutVoice(): a line never starts until the previous one has
finished plus a breath; if it would, that beat and everything after it slide later.
"""
import json, re, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'deliverables'
TL = json.loads((ROOT / 'content/timeline.json').read_text())
CLIPS = json.loads((ROOT / 'assets/audio/clips.json').read_text())


def layout():
    out, shift, last_end, breath = [], 0.0, float('-inf'), TL.get('breath', 0.6)
    for b in TL['beats']:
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


# On-screen wording (NDA, not N-D-A), anchored to the spoken word each caption starts on: (text, first word index)
CAPS = {
 'narr_01': [("And there's one more thing.", 0)],
 'narr_02': [('What if your practice could start working', 0), ('before you even open the file?', 7)],
 'narr_03': [('Introducing Twin Agents.', 0), ('You add agents to your space,\nand they put your approach to work,', 3), ('while you stay in charge.', 16)],
 'narr_04': [("Here's how it works.", 0), ('Your client shares their NDA in your space,', 4), ('and the agent asks the questions you would ask.', 12)],
 'narr_05': [('Then it reads the NDA, checks every clause\nunder Indian law,', 0), ('and compares it with your own sample redlines.', 11)],
 'narr_06a': [('Your client gets a preliminary readout straight away,', 0), ('clearly labelled, with the key issues flagged.', 8)],
 'narr_06b': [('When they want your written review,', 0), ('they pay your fee, right there in the space.', 6)],
 'narr_07': [('The request lands with you,\nalready captured and structured:', 0), ('the document, the key issues,\nand a draft review.', 9)],
 'narr_08': [('You review it, refine it, and sign it off.', 0)],
 'narr_09': [('Your signed review goes straight back to your client.', 0)],
 'narr_09b': [('Before, an NDA took days.', 0), ('Your client sends it over, you ask about scope,', 5), ('you redline it, and the redlines go back and forth\nbefore the final review.', 14)],
 'narr_09c': [('With Twin Agents, the questions and the first pass\nare done before it reaches you,', 0), ('and your client already knows the issues.', 15), ('You do the final review.', 22)],
 'narr_09d': [('The same expert review, in a fraction of the time.', 0)],
 'narr_10a': [('NDA review is just the start.', 0), ('The same space can draft a power of attorney,', 6), ('or help a client see whether they have a case.', 15)],
 'narr_10b': [('And you can build any agent your practice needs next.', 0)],
 'narr_11': [('Twin Agents.', 0), ('Your approach, put to work.', 2), ('Your judgment, always yours.', 7)],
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
