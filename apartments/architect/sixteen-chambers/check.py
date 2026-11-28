"""Exact algebra for Sixteen chambers. Python standard library only."""
from fractions import Fraction as Q
import json
from pathlib import Path


def add(*parts):
    result = {}
    for part in parts:
        for key, value in part.items():
            result[key] = result.get(key, 0) + value
    return {key: value for key, value in result.items() if value}


def scale(polynomial, factor):
    return {key: value * factor for key, value in polynomial.items() if value * factor}


def multiply(left, right):
    result = {}
    for (i, j), value in left.items():
        for (k, ell), other in right.items():
            key = (i + k, j + ell)
            result[key] = result.get(key, 0) + value * other
    return {key: value for key, value in result.items() if value}


ONE, X, Y = {(0, 0): 1}, {(1, 0): 1}, {(0, 1): 1}


def chebyshev(axis, degree):
    previous, current = ONE, axis
    for _ in range(1, degree):
        previous, current = current, add(scale(multiply(axis, current), 2), scale(previous, -1))
    return current if degree else ONE


a, b = multiply(X, X), multiply(Y, Y)
s = add(scale(multiply(a, b), 8), scale(a, -6), scale(b, -6), scale(ONE, 5))
field = add(multiply(chebyshev(X, 3), chebyshev(Y, 5)),
            scale(multiply(chebyshev(X, 5), chebyshev(Y, 3)), -1))
factored = scale(multiply(multiply(multiply(X, Y), add(b, scale(a, -1))), s), 8)
assert field == factored
shifted = add(scale(multiply(add(a, scale(ONE, -Q(3, 4))),
                             add(b, scale(ONE, -Q(3, 4)))), 8), scale(ONE, Q(1, 2)))
assert shifted == s


def sign(value):
    return (value > 0) - (value < 0)


def s_value(u, v):
    return 8 * u * v - 6 * u - 6 * v + 5


def numerator(u):
    return 6 * u - 5


def denominator(u):
    return 8 * u - 6


def complement_numerator(u):
    return 2 * u - 1


denominator_polynomial = add(scale(a, 8), scale(ONE, -6))
numerator_polynomial = add(scale(a, 6), scale(ONE, -5))
assert add(multiply(denominator_polynomial, b), scale(numerator_polynomial, -1)) == s
assert numerator(Q(5, 6)) == 0
assert denominator(Q(3, 4)) == 0
assert complement_numerator(Q(1, 2)) == 0
# D - N is exactly the numerator of 1 - g.
assert [8 - 6, -6 - (-5)] == [2, -1]
# N' D - N D' is identically 4.
assert [6 * 8 - 8 * 6, 6 * (-6) - 8 * (-5)] == [0, 4]

breaks = [Q(0), Q(1, 2), Q(3, 4), Q(5, 6), Q(1)]
cells = []
for lo, hi in zip(breaks, breaks[1:]):
    mid = (lo + hi) / 2
    n, d, m = numerator(mid), denominator(mid), complement_numerator(mid)
    eligible = n * d > 0 and m * d > 0
    cells.append({'openInterval': [str(lo), str(hi)], 'sample': str(mid),
                  'N_D_oneMinusGNumeratorSigns': [sign(n), sign(d), sign(m)],
                  'zeroToOne': eligible})
assert [cell['zeroToOne'] for cell in cells] == [True, False, False, True]

endpoints = [(Q(0), Q(5, 6)), (Q(1, 2), Q(1)),
             (Q(5, 6), Q(0)), (Q(1), Q(1, 2))]
assert all(s_value(u, v) == 0 and numerator(u) / denominator(u) == v for u, v in endpoints)
assert 8 * Q(3, 4) - 6 == 0 and 5 - 6 * Q(3, 4) == Q(1, 2)
assert [8, -12, 5] == [8, -16 * Q(3, 4), 8 * Q(3, 4) ** 2 + Q(1, 2)]

report = {
    'edition': 'Sixteen chambers, 2026-11-28',
    'method': 'Integer and rational arithmetic; no sampled region count',
    'fieldIncreasingPowers': [[i, j, coefficient] for (i, j), coefficient in sorted(field.items())],
    'factorIdentity': True,
    'shiftedSIdentity': '8(a-3/4)(b-3/4)+1/2',
    'linearSignBreaks': [str(value) for value in breaks],
    'signCells': cells,
    'allowedClosedIntervals': [['0', '1/2'], ['5/6', '1']],
    'rationalBranchDerivativeNumerator': 4,
    'missingDenominatorSliceValue': '1/2',
    'SOnDiagonal': '8(a-3/4)^2+1/2',
    'branchEndpointPairs': [[str(u), str(v)] for u, v in endpoints],
    'scope': 'Exact algebra certificate. The sixteen-component and eight-per-sign conclusions also use the continuous homeomorphism/cross-cut argument in proof.md.',
}
destination = Path(__file__).with_name('certificate.json')
destination.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8', newline='\n')
print('Exact factor, branch, sign-cell, endpoint and diagonal checks passed.')
