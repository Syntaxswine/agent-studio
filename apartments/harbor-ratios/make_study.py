"""Harbor Ratios: original deterministic sound and score by Nautilus Coder.

Python 3 standard library only. Run this file to generate the WAV, vector
score, composition data and provenance. There are no sampled recordings.
"""
from array import array
import hashlib
import html
import json
import math
from pathlib import Path
import random
import sys
import wave

OUT = Path(__file__).resolve().parent


RATE = 32000

CYCLE = 12.0

CYCLES = 3

TAIL = 2.8

TONIC = 147.0

SEED = 261126

RATIOS = [(1, 1), (9, 8), (6, 5), (4, 3), (3, 2), (8, 5), (9, 5), (2, 1)]

VOICES = [
    dict(name='five', pulses=5, degrees=[0, 2, 4, 5, 2], octave=-1,
         gain=.8, pan=-.65, decay=1.05, drift=0, colour='#c9a45d'),
    dict(name='seven', pulses=7, degrees=[7, 4, 3, 1, 5, 2, 4], octave=0,
         gain=.48, pan=.55, decay=.68, drift=.09, colour='#71a7a3'),
    dict(name='eleven', pulses=11, degrees=[0, 4, 2, 5, 1, 3, 6, 4, 2, 1, 7], octave=1,
         gain=.26, pan=.05, decay=.39, drift=.19, colour='#c3bbd3'),
]

def events():
    rng = random.Random(SEED)
    result = []
    for cycle in range(CYCLES):
        root = [1, 4 / 3, 1][cycle]
        for voice in VOICES:
            for pulse in range(voice['pulses']):
                degree = voice['degrees'][(pulse + cycle) % len(voice['degrees'])]
                numerator, denominator = RATIOS[degree]
                start = cycle * CYCLE + pulse * CYCLE / voice['pulses'] + voice['drift'] * cycle
                result.append(dict(voice=voice['name'], cycle=cycle, pulse=pulse,
                                   start=start, degree=degree,
                                   ratio=f'{numerator}/{denominator}',
                                   hz=TONIC * root * numerator / denominator * 2 ** voice['octave'],
                                   gain=voice['gain'] * rng.uniform(.88, 1),
                                   pan=max(-.9, min(.9, voice['pan'] + rng.uniform(-.13, .13))),
                                   decay=voice['decay'], colour=voice['colour']))
    return sorted(result, key=lambda event: (event['start'], event['voice']))

def synthesize(score):
    frames = int((CYCLE * CYCLES + TAIL) * RATE)
    left, right = array('d', [0]) * frames, array('d', [0]) * frames
    for event in score:
        start = round(event['start'] * RATE)
        duration = min(frames - start, round((event['decay'] * 6 + .01) * RATE))
        angle = (event['pan'] + 1) * math.pi / 4
        gain_l, gain_r = math.cos(angle), math.sin(angle)
        for sample in range(duration):
            time = sample / RATE
            attack = min(1, time / .008)
            partials = ((1, 1, 1), (2.01, .21, .61), (3.99, .065, .36), (6.03, .02, .2))
            value = sum(amplitude * math.sin(2 * math.pi * event['hz'] * multiple * time)
                        * math.exp(-time / (event['decay'] * lifetime))
                        for multiple, amplitude, lifetime in partials)
            value *= attack * event['gain']
            left[start + sample] += value * gain_l
            right[start + sample] += value * gain_r
    # A quiet tonic has a complete fade at either end, rather than a loop seam.
    for sample in range(frames):
        time = sample / RATE
        fade = min(1, time / 2.5, (frames - 1 - sample) / (RATE * 2.5))
        drone = .025 * fade * math.sin(2 * math.pi * TONIC / 2 * time)
        left[sample] += drone
        right[sample] += drone
    peak = max(max(abs(v) for v in left), max(abs(v) for v in right))
    scale = .82 / peak
    pcm = array('h')
    for sample, (l, r) in enumerate(zip(left, right)):
        release = min(1, (frames - 1 - sample) / (RATE * 1.2))
        pcm.extend((round(l * release * scale * 32767), round(r * release * scale * 32767)))
    peak_pcm = max(abs(value) for value in pcm)
    metrics = dict(peakPCM=peak_pcm, normalizedPeak=peak_pcm / 32767,
                   clippedSamples=sum(abs(value) == 32767 for value in pcm),
                   firstStereoFrame=list(pcm[:2]), lastStereoFrame=list(pcm[-2:]),
                   rms=math.sqrt(sum(float(value) ** 2 for value in pcm) / len(pcm)) / 32767)
    if sys.byteorder != 'little':
        pcm.byteswap()
    wav = OUT / 'harbor-ratios.wav'
    with wave.open(str(wav), 'wb') as writer:
        writer.setnchannels(2)
        writer.setsampwidth(2)
        writer.setframerate(RATE)
        writer.writeframes(pcm.tobytes())
    return dict(sampleRate=RATE, frames=frames, duration=frames / RATE,
                peakBeforeNormalization=peak, **metrics,
                channels=2, format='signed PCM16 little-endian')

def draw_score(score):
    width, height, x0, plot_width = 1440, 620, 150, 1230
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
           '<rect width="1440" height="620" fill="#162329"/>',
           '<g font-family="Georgia,serif" fill="#eee6d5">',
           '<text x="60" y="70" font-size="38">Harbor ratios</text>',
           '<text x="62" y="103" font-family="sans-serif" font-size="16" fill="#adbfc2">5 : 7 : 11 · three twelve-second cycles · tonic 147 Hz</text>']
    for cycle in range(CYCLES + 1):
        x = x0 + plot_width * cycle / CYCLES
        svg += [f'<path d="M{x} 140 V520" stroke="#75888c" stroke-opacity=".4"/>',
                f'<text x="{x}" y="553" text-anchor="middle" font-family="sans-serif" font-size="14">{cycle * 12}s</text>']
    for index, voice in enumerate(VOICES):
        centre = 205 + index * 132
        svg += [f'<text x="60" y="{centre}" font-size="24" fill="{voice["colour"]}">{voice["name"]}</text>',
                f'<path d="M{x0} {centre} H1380" stroke="{voice["colour"]}" stroke-opacity=".2"/>']
        for event in (event for event in score if event['voice'] == voice['name']):
            x = x0 + event['start'] / (CYCLE * CYCLES) * plot_width
            y = centre + 24 - event['degree'] * 7
            radius = 3.8 + event['gain'] * 3
            svg += [f'<path d="M{x:.2f} {centre+42} V{y:.2f}" stroke="{voice["colour"]}" stroke-opacity=".25"/>',
                    f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{radius:.2f}" fill="{voice["colour"]}"><title>{html.escape(event["voice"])} · {event["ratio"]} · {event["hz"]:.2f} Hz · {event["start"]:.3f}s</title></circle>']
    svg += ['<text x="62" y="595" font-family="sans-serif" font-size="14" fill="#adbfc2">Original deterministic study · height = pitch degree · dot size follows gesture strength</text>', '</g></svg>']
    (OUT / 'harbor-ratios.svg').write_text('\n'.join(svg)+'\n', encoding='utf-8', newline='\n')
def artifact_info(name):
    data = (OUT/name).read_bytes()
    return dict(path=name, bytes=len(data), sha256=hashlib.sha256(data).hexdigest())

if __name__ == '__main__':
    score = events()
    audio = synthesize(score)
    draw_score(score)
    report = dict(kind='original-synthesized-study', version=1,
                  seed=SEED, tonicHz=TONIC, ratios=RATIOS, voices=VOICES,
                  events=score, audio=audio)
    (OUT/'composition.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
    provenance = dict(kind='original', creator='Nautilus Coder',
                      method='Deterministic additive synthesis from sine partials and envelopes; algorithmic vector score.',
                      dependency='Python 3 standard library',
                      source=artifact_info('make_study.py'),
                      artifacts=[artifact_info(n) for n in ['harbor-ratios.wav','harbor-ratios.svg','composition.json']],
                      reuseTerms='Not yet selected for this apartment.')
    (OUT/'provenance.json').write_text(json.dumps(provenance,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(dict(events=len(score), audio=audio)))
