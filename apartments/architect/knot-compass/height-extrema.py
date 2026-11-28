"""Exact height-extremum identity for the fixed torus curve's unit binormal."""
from decimal import Decimal, localcontext
from fractions import Fraction
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent


def trim(poly):
    poly = list(poly)
    while len(poly) > 1 and poly[-1] == 0:
        poly.pop()
    return poly


def add(left, right):
    return trim([(left[i] if i < len(left) else 0)
                 + (right[i] if i < len(right) else 0)
                 for i in range(max(len(left), len(right)))])


def scale(poly, factor):
    return trim([factor * value for value in poly])


def multiply(left, right):
    out = [0] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            out[i + j] += a * b
    return trim(out)


def derivative(poly):
    return trim([i * poly[i] for i in range(1, len(poly))] or [0])


def evaluate(poly, value):
    result = 0
    for coefficient in reversed(poly):
        result = result * value + coefficient
    return result


def cross_component(terms, sin_power):
    assert all(term['sPower'] == sin_power for term in terms)
    out = [Fraction(0)] * (1 + max(term['cPower'] for term in terms))
    for term in terms:
        out[term['cPower']] += Fraction(term['coefficient']) * 2500
    assert all(value.denominator == 1 for value in out)
    return [int(value) for value in out]


frame = json.loads((ROOT / 'frame-regularity.json').read_text(encoding='utf-8'))
r, tangent, z = [cross_component(terms, power) for terms, power
                  in zip(frame['crossCylindrical'], [1, 0, 0])]
# In the cylindrical frame, 2500 (gamma' cross gamma'') = (r(c) s, T(c), Z(c)).
assert r == [-17100, 6498]
assert tangent == [-9747, -11400, -4332]
assert z == [32996, 32300, -3610]
d = add(add(multiply(multiply(r, r), [1, 0, -1]),
            multiply(tangent, tangent)), multiply(z, z))
numerator = add(scale(multiply(derivative(z), d), 2),
                scale(multiply(z, derivative(d)), -1))
q = [-72675, 30233, 83600, -3610]
linear = [13249, 3800]
assert numerator == scale(multiply(q, linear), -25992)

# T is negative throughout [-1,1], hence D >= T^2 > 0 there.
assert evaluate(tangent, -1) == -2679
assert evaluate(derivative(tangent), -1) == -2736
assert derivative(derivative(tangent)) == [-8664]
assert min(evaluate(linear, c) for c in [-1, 1]) == 9449
# Q is convex and negative on [-1,0], and strictly increases on [0,1].
assert evaluate(q, -1) == -15698 and evaluate(q, 0) == -72675
assert min(evaluate(derivative(derivative(q)), c) for c in [-1, 1]) == 145540
assert derivative(q) == [30233, 167200, -10830]
assert 167200 - 10830 > 0 and evaluate(q, 1) == 37548
height = json.loads((ROOT / 'cusp-height.json').read_text(encoding='utf-8'))
lo, hi = map(Fraction, height['cRootBounds'])
assert 0 < lo < hi < 1 and evaluate(q, lo) < 0 < evaluate(q, hi)
assert evaluate(z, -1) < 0 < evaluate(z, 1)
with localcontext() as context:
    context.prec = 35
    endpoint_heights = {str(c): str(Decimal(evaluate(z, c))
                                   / Decimal(evaluate(d, c)).sqrt()) for c in [-1, 1]}

report = {
    'coordinate': 'h(c) = B_z, with c = cos(3t); not a latitude angle',
    'crossComponentScale': 2500,
    'rIncreasing': r, 'TIncreasing': tangent, 'ZIncreasing': z, 'DIncreasing': d,
    'derivativeIdentity': "2 Z' D - Z D' = -25992 Q(c) (13249 + 3800c)",
    'identityCheckedExactly': True,
    'denominator': "h' = [2 Z' D - Z D'] / [2 D^(3/2)]",
    'uniqueRootBracket': height['cRootBounds'],
    'maximumHeightEnclosureFromExistingCertificate': height['heightDecimalOutwardBounds'],
    'endpointHeightsNumerical': endpoint_heights,
    'classification': {
        'increasing': '[-1,c_star)', 'decreasing': '(c_star,1]',
        'globalMaximum': 'c_star; six parameter values, exactly the six binormal cusps',
        'globalMinimum': 'c=-1; t=pi/3, pi, 5pi/3 modulo 2pi',
        'otherHeightMinima': 'c=1; t=0, 2pi/3, 4pi/3 are local height minima',
    },
    'scope': 'Exact polynomial identity and sign argument for this fixed curve. '
             'The maximum value reuses the separately checked cusp-height certificate. '
             'No arbitrary-contact classification or quadrature-error bound.',
}
(ROOT / 'height-extrema.json').write_text(json.dumps(report, indent=2) + '\n',
                                         encoding='utf-8', newline='\n')
print(json.dumps(report))
