"""Period photos for frame 2's batch cards (WaveSpeed nano-banana-pro, shared key via lipsync.py, never printed).

Scenes and objects only: no face that could pass for a real alum. Illustrative, not archive photos of IIT Delhi.
The '95 and '97 cards use the real TwinCafe photos in assets/real/ instead.

  python3 tools/decades.py [id ...]     # -> assets/decades/<id>.jpg
"""
import subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import wsimage as W

ROOT = Path(__file__).resolve().parent.parent
STYLE = (' Candid documentary photograph, shallow depth of field. No readable text, no logos, no watermark. '
         'Any people are seen from behind, in silhouette or out of focus, with no clear face.')
SHOTS = {
    '66': 'Black-and-white 1960s photograph, grainy film: young engineering students in a sunlit drafting hall in India bent over drawing boards with T-squares and set squares, seen from behind.',
    '74': 'Faded 1970s colour film photograph: a physics lab bench in India with a green oscilloscope, valve radios and a soldering iron, a hand adjusting a dial.',
    '83': 'Faded 1980s colour film photograph: a government office desk in India stacked with cloth-bound files tied with red tape, a fountain pen and a steel tumbler of tea.',
    '04': 'Mid-2000s digital photograph: a glass-walled boardroom in Gurugram, India at dusk, new glass towers outside, an Indian executive seen in silhouette presenting to a table.',
    '12': '2010s photograph: a startup pitch on a laptop screen with growth charts, a cappuccino and a notebook on a cafe table, hands mid-gesture.',
    '19': 'Late-2010s photograph: a designer\'s desk with a sketchbook of app wireframes, a tablet and stylus, sticky notes on the wall behind.',
    '26': 'Bright modern photograph: young Indian graduates at an Indian convocation wearing cream kurtas and maroon-and-gold stoles, arms raised in celebration under a blue winter sky, seen from behind.',
}


def make(k):
    data = W.submit(W.T2I, {'prompt': SHOTS[k] + STYLE, 'aspect_ratio': '4:3', 'resolution': '1k', 'output_format': 'png'})
    out = ROOT / 'assets' / 'decades'; out.mkdir(parents=True, exist_ok=True)
    png = out / f'{k}.png'; png.write_bytes(data)
    subprocess.run(['sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', '82', '-Z', '640', str(png), '--out', str(out / f'{k}.jpg')], capture_output=True)
    png.unlink(); print('  saved', f'assets/decades/{k}.jpg')


if __name__ == '__main__':
    for k in (sys.argv[1:] or SHOTS): make(k)
