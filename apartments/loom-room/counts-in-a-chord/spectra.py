"""Original finite-map census and input definitions for Counts in a Chord."""
from math import sqrt
from pathlib import Path

BASE = Path(__file__).resolve().parent
SOURCES = [
    ('mul-180-2', 'Multiplication: 180 / 2', 180, 2, 0),
    ('mul-181-2', 'Multiplication: 181 / 2', 181, 2, 0),
    ('odd-offset', 'Threefold map / odd offset', 180, 3, 1),
    ('even-offset', 'Threefold map / even offset', 180, 3, 2),
    ('prime-offset', 'Prime-sized affine map', 181, 3, 1),
    ('translation', 'One long translation cycle', 180, 1, 1),
]


def cycle_spectrum(modulus: int, multiplier: int, offset: int) -> dict[int, int]:
    """Count cycles of i -> multiplier*i + offset (mod modulus); omit tails."""
    if type(modulus) is not int or not 1 <= modulus <= 10000:
        raise ValueError('Bound this study to 1..10000 vertices.')
    if type(multiplier) is not int or type(offset) is not int:
        raise ValueError('Multiplier and offset must be integers.')
    complete, histogram = set(), {}
    for start in range(modulus):
        if start in complete:
            continue
        trail, local = [], {}
        vertex = start
        while vertex not in complete and vertex not in local:
            local[vertex] = len(trail)
            trail.append(vertex)
            vertex = (multiplier * vertex + offset) % modulus
        if vertex in local:
            period = len(trail) - local[vertex]
            histogram[period] = histogram.get(period, 0) + 1
        complete.update(trail)
    assert len(complete) == modulus
    return dict(sorted(histogram.items()))


def voices(histogram: dict) -> list[dict]:
    """Only the old normalized weight rule, for the proportional-collision check."""
    pairs = sorted((int(period), count) for period, count in histogram.items())
    total = sum(sqrt(count) for _, count in pairs)
    return [{'period': period, 'weight': sqrt(count) / total} for period, count in pairs]
