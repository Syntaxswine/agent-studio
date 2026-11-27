"""Independent bounded count-preserving tone experiment, a finite mathematical sound study.

Outputs original finite PCM studies and a numerical decoding/quantization report.
No playback, external dependencies, network, service or retained worker.
"""
from __future__ import annotations
from array import array
from hashlib import sha256
import json
from math import sin, cos, pi, sqrt
from pathlib import Path
import random
import sys
import wave
from spectra import BASE, SOURCES, voices, cycle_spectrum

BANK = {period: round(523.25 / period ** (1 / 3)) for period in [1, 2, 4, 6, 12, 45, 180]}
GAIN = 0.025
RATE = 22050
DURATION = 4
assert len(set(BANK.values())) == len(BANK)


def checked_histogram(histogram: dict) -> dict[int, int]:
    pairs = {int(period): count for period, count in histogram.items()}
    if not pairs or any(period not in BANK or type(count) is not int or not 1 <= count <= 24 for period, count in pairs.items()):
        raise ValueError('Use positive integer counts for the seven declared periods.')
    if sum(pairs.values()) > 24:
        raise ValueError('The fixed gain bounds this experiment to 24 cycles total.')
    return pairs


def encode(path: Path, histogram: dict) -> dict:
    histogram = checked_histogram(histogram)
    samples = array('h')
    frames = RATE * DURATION
    for frame in range(frames):
        t = frame / RATE
        ramp = min(1.0, t / 0.06, (frames - 1 - frame) / RATE / 0.35)
        envelope = sin(pi / 2 * max(0.0, ramp)) ** 2
        value = GAIN * envelope * sum(count * sin(2 * pi * BANK[period] * t) for period, count in histogram.items())
        assert abs(value) <= 0.6000000001
        samples.append(round(value * 32767))
    assert samples[0] == samples[-1] == 0
    pcm = array('h', samples)
    if sys.byteorder != 'little':
        pcm.byteswap()
    with wave.open(str(path), 'wb') as output:
        output.setparams((1, 2, RATE, 0, 'NONE', 'not compressed'))
        output.writeframes(pcm.tobytes())
    return {'sha256': sha256(path.read_bytes()).hexdigest(), 'frames': frames,
            'peak': max(abs(value) for value in samples) / 32767,
            'rms': sqrt(sum((value / 32767) ** 2 for value in samples) / frames)}


def decode(path: Path, start_seconds: float = 1.137) -> dict:
    with wave.open(str(path), 'rb') as source:
        assert source.getnchannels() == 1 and source.getsampwidth() == 2
        rate = source.getframerate()
        source.setpos(round(start_seconds * rate))
        pcm = array('h', source.readframes(rate))
        if sys.byteorder != 'little':
            pcm.byteswap()
        assert len(pcm) == rate
    samples = [value / 32767 for value in pcm]
    recovered, estimates = {}, {}
    for period, frequency in BANK.items():
        in_phase = 2 / rate * sum(value * sin(2 * pi * frequency * index / rate) for index, value in enumerate(samples))
        quadrature = 2 / rate * sum(value * cos(2 * pi * frequency * index / rate) for index, value in enumerate(samples))
        estimate = sqrt(in_phase ** 2 + quadrature ** 2) / GAIN
        count = round(estimate)
        estimates[period] = estimate
        if count:
            recovered[period] = count
    return {'histogram': recovered, 'estimates': estimates,
            'max_integer_residual': max(abs(value - round(value)) for value in estimates.values()),
            'sample_offset': round(start_seconds * rate)}


def quantization_sweep() -> list[dict]:
    # A known-phase, one-second numerical block. The file decoder above also
    # handles unknown start phase via its sine/cosine pair.
    rate = 8000
    periods = list(BANK)
    basis = [[sin(2 * pi * BANK[period] * index / rate) for index in range(rate)] for period in periods]
    rng = random.Random(7253)
    histograms = []
    while len(histograms) < 64:
        vector = [rng.randrange(5) for _ in periods]
        if 0 < sum(vector) <= 24:
            histograms.append(vector)
    signals = [[GAIN * sum(count * basis[voice][index] for voice, count in enumerate(counts))
                for index in range(rate)] for counts in histograms]
    rows = []
    for bits in [2, 4, 6, 7, 8, 12, 16]:
        scale = 2 ** (bits - 1) - 1
        exact, max_error, square_error, values = 0, 0.0, 0.0, 0
        worst = None; failures = []
        for counts, signal in zip(histograms, signals):
            quantized = [round(value * scale) / scale for value in signal]
            estimates = [2 / rate / GAIN * sum(sample * sine for sample, sine in zip(quantized, voice)) for voice in basis]
            rounded = [round(value) for value in estimates]
            exact += rounded == counts
            if rounded != counts:
                failures.append({'counts': dict(zip(periods, counts)), 'decoded': dict(zip(periods, rounded))})
            for expected, actual in zip(counts, estimates):
                error = abs(actual - expected)
                if error > max_error:
                    max_error = error
                    worst = {'counts': dict(zip(periods, counts)), 'estimated': dict(zip(periods, estimates))}
                square_error += error ** 2
                values += 1
        rows.append({'bits': bits, 'histograms': len(histograms), 'exact_histogram_roundtrips': exact,
                     'max_count_error': max_error, 'rms_count_error': sqrt(square_error / values),
                     'uniform_quantization_count_bound': 1 / (scale * GAIN),
                     'ideal_model_rounding_guaranteed': 1 / (scale * GAIN) < 0.5,
                     'worst_case': worst, 'failed_cases': failures})
    assert rows[-1]['exact_histogram_roundtrips'] == 64
    return rows


def main() -> None:
    output = BASE / 'results'
    output.mkdir(parents=True, exist_ok=True)
    cases = []
    for case_id, label, modulus, multiplier, offset in SOURCES:
        histogram = cycle_spectrum(modulus, multiplier, offset)
        cases.append({'id': case_id, 'label': label, 'histogram': checked_histogram(histogram),
                      'map': {'modulus': modulus, 'multiplier': multiplier, 'offset': offset}})
    cases.extend([
        {'id': 'proportion-a', 'label': 'One fixed point and one long cycle', 'histogram': {1: 1, 180: 1}},
        {'id': 'proportion-b', 'label': 'Two fixed points and two long cycles', 'histogram': {1: 2, 180: 2}},
    ])
    for case in cases:
        path = output / (case['id'] + '.wav')
        case['audio'] = encode(path, case['histogram'])
        case['decoded'] = decode(path)
        assert case['decoded']['histogram'] == case['histogram']
        assert case['decoded']['max_integer_residual'] < 0.002
    weights_a = [voice['weight'] for voice in voices(cases[-2]['histogram'])]
    weights_b = [voice['weight'] for voice in voices(cases[-1]['histogram'])]
    normalized_difference = max(abs(a - b) for a, b in zip(weights_a, weights_b))
    assert normalized_difference < 1e-14
    sweep = quantization_sweep()
    report = {'version': 1, 'purpose': 'Personal known-bank histogram encoding experiment; not a complete graph/audio codec',
              'bank_hz': BANK, 'gain_per_cycle': GAIN, 'rate': RATE, 'duration_seconds': DURATION,
              'max_total_cycles': 24, 'cases': cases, 'quantization_sweep': sweep,
              'sweep_seed': 7253, 'normalized_weight_proportional_collision': normalized_difference,
              'auditioned': False,
              'limitations': ['Known seven-period bank and fixed gain only; frequency rounding may collide outside this bank.',
                              'Cycle periods/counts only; no transient trees, labels, geometry, identities or graph reconstruction.',
                              'No resampling, compression, noise robustness, loudness matching or auditory quality claim.',
                              'Quantization sweep uses a known phase and coherent one-second block.']}
    (output / 'report.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps({'roundtrips': len(cases), 'max_residual': max(c['decoded']['max_integer_residual'] for c in cases),
                      'normalized_collision': normalized_difference, 'sweep': [{key: row[key] for key in ['bits', 'exact_histogram_roundtrips', 'max_count_error', 'uniform_quantization_count_bound']} for row in sweep]}))


if __name__ == '__main__':
    main()
