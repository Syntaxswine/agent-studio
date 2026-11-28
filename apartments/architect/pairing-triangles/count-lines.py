"""Exact finite line-arrangement checks. Python standard library only."""
from fractions import Fraction as Q
from pathlib import Path
import json
import math


def canonical(line):
    a, b, c = line
    divisor = math.gcd(math.gcd(abs(a), abs(b)), abs(c))
    a, b, c = a//divisor, b//divisor, c//divisor
    if a < 0 or (a == 0 and b < 0):
        a, b, c = -a, -b, -c
    return a, b, c


def lines(m):
    assert isinstance(m, int) and m >= 1
    raw = [(2*m, 0, 2*k+1) for k in range(m)]
    raw += [(0, 2*m, 2*k+1) for k in range(m)]
    raw += [(m, m, k) for k in range(1, 2*m)]
    raw += [(m, -m, k) for k in range(-m+1, m)]
    result = [canonical(line) for line in raw]
    assert len(result) == len(set(result)) == 6*m-2
    return result


def count_arrangement(arrangement):
    previous, regions, increments = [], 1, []
    for a, b, c in arrangement:
        intersections = set()
        for d, e, f in previous:
            determinant = a*e-b*d
            if determinant:
                x, y = Q(c*e-b*f, determinant), Q(a*f-c*d, determinant)
                if 0 < x < 1 and 0 < y < 1:
                    intersections.add((x, y))
        increment = len(intersections)+1
        regions += increment
        increments.append(increment)
        previous.append((a, b, c))
    return regions, increments


def count(m):
    return count_arrangement(lines(m))


def add(*parts):
    result = {}
    for part in parts:
        for key, value in part.items():
            result[key] = result.get(key, 0) + value
    return {key: value for key, value in result.items() if value}


def scale(p, factor):
    return {key: value*factor for key, value in p.items() if value*factor}


def multiply(left, right):
    result = {}
    for (i, j), value in left.items():
        for (k, ell), other in right.items():
            key = (i+k, j+ell)
            result[key] = result.get(key, 0) + value*other
    return {key: value for key, value in result.items() if value}


def certificate():
    u, v = {(1, 0): 1}, {(0, 1): 1}
    u2, v2 = multiply(u, u), multiply(v, v)
    t3u = add(scale(multiply(u2, u), 4), scale(u, -3))
    t3v = add(scale(multiply(v2, v), 4), scale(v, -3))
    field = add(multiply(u, t3v), scale(multiply(t3u, v), -1))
    assert field == scale(multiply(multiply(u, v), add(v2, scale(u2, -1))), 4)
    checks = []
    for m in range(1, 9):
        actual, increments = count(m)
        assert actual == 4*m*(m+1)
        reverse, _ = count_arrangement(list(reversed(lines(m))))
        assert reverse == actual
        checks.append({'m': m, 'lineCount': 6*m-2, 'regions': actual,
                       'reverseInsertionAgrees': True, 'insertionIncrements': increments})
    return {
        'edition': 'Pairing triangles, 2026-11-28',
        'method': 'Exact integer polynomial coefficients and rational line intersections; no pixel count',
        'tripleAnglePolynomialIdentity': True,
        'fieldIncreasingPowersUV': [[i, j, value] for (i, j), value in sorted(field.items())],
        'checks': checks,
        'scope': 'Finite examples. The written tiling proof in proof.md establishes4m(m+1) components,2m(m+1) of each sign, for all positive integers m in the special(m,3m) family.'
    }


if __name__ == '__main__':
    report = certificate()
    Path(__file__).with_name('line-counts.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps({'exactArrangementCounts': [entry['regions'] for entry in report['checks']]}))
