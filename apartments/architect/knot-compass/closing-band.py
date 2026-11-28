"""Exact algebra for closing the contact band of the fixed 2:3 torus curve.

The continuous angle/branch argument is in closing-band.md. This certificate
uses rational polynomial arithmetic, not a sampled search for contacts.
"""
from fractions import Fraction as F
from math import comb
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
data = json.loads((ROOT / 'height-extrema.json').read_text(encoding='utf-8'))

def trim(p):
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    return p

def add(a, b):
    return trim([(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0)
                 for i in range(max(len(a), len(b)))])

def scale(a, value):
    return trim([x * value for x in a])

def mul(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i+j] += x*y
    return trim(out)

def derivative(a):
    return trim([i * a[i] for i in range(1, len(a))] or [0])

def value(a, c):
    return sum(F(x) * c**i for i, x in enumerate(a))

r, T, Z, D = [data[key] for key in
               ['rIncreasing', 'TIncreasing', 'ZIncreasing', 'DIncreasing']]
assert r == [-17100, 6498]
assert T == [-9747, -11400, -4332]
assert Z == [32996, 32300, -3610]
Q, L, c, square = [-72675, 30233, 83600, -3610], [13249, 3800], [0, 1], [1, 0, -1]
H = add(mul(mul(r, r), square), mul(T, T))
assert D == add(H, mul(Z, Z))
assert add(scale(mul(derivative(Z), D), 2), scale(mul(Z, derivative(D)), -1)) == scale(mul(Q, L), -25992)

# beta' has denominator 3*sqrt(1-c*c)*H. Check its numerator exactly.
beta_numerator = add(add(scale(H, -2),
    scale(mul(square, add(mul(r, derivative(T)), scale(mul(T, derivative(r)), -1))), 3)),
    scale(mul(mul(T, r), c), 3))
assert beta_numerator == scale(mul(c, Q), -12996)

DLH = mul(mul(D, L), H)
P = add(scale(DLH, 2), mul(mul(c, square), add(add(
    scale(mul(mul(derivative(D), L), H), 3),
    scale(mul(mul(D, derivative(L)), H), -2)),
    scale(mul(mul(D, L), derivative(H)), -2))))
# Independently clear the five terms of W'/W before collecting terms.
log_numerator = add(add(add(add(
    scale(mul(square, DLH), 2),
    scale(mul(mul(c, square), mul(mul(derivative(D), L), H)), 3)),
    scale(mul(mul(c, c), DLH), 2)),
    scale(mul(mul(c, square), mul(mul(D, derivative(L)), H)), -2)),
    scale(mul(mul(c, square), mul(mul(D, L), derivative(H))), -2))
assert log_numerator == P

# c=(1+x)/2, x in[0,1]. Convert power coefficients to Bernstein form,
# then expand that form back to the same rational polynomial.
n = len(P) - 1
power = [sum(F(P[i]) * F(1, 2)**i * comb(i, k) for i in range(k, n+1))
         for k in range(n+1)]
bernstein = [sum(power[i] * F(comb(k, i), comb(n, i)) for i in range(k+1))
             for k in range(n+1)]
back = [F(0)] * (n+1)
for k, coefficient in enumerate(bernstein):
    for j in range(n-k+1):
        back[k+j] += coefficient * comb(n, k) * comb(n-k, j) * (-1)**j
assert back == power and all(coefficient > 0 for coefficient in bernstein)

half = F(1, 2)
assert value(Q, half) < 0 and value(Z, half) > 0 and value(Z, F(1)) > 0
height_margin = value(Z, F(1))**2 * value(D, half) - value(Z, half)**2 * value(D, F(1))
assert height_margin > 0
u = value(r, half)**2 * (1-half*half) / value(T, half)**2
angle_margin = (1+u)**3 - 4*(1-3*u)**2
assert F(1, 3) < u < 1 and angle_margin > 0
assert value(r, F(1)) < 0 and value(T, F(-1)) < 0
assert max(value(derivative(T), F(-1)), value(derivative(T), F(1))) < 0

report = {
    'curve': 'radii1and19/50; winding2:3; unrotated frame',
    'method': 'Exact rational identities and positive Bernstein coefficients; continuous proof in closing-band.md',
    'betaDerivative': '-4332*c*Q/(sqrt(1-c*c)*H)',
    'heightDerivative': '-12996*Q*L/D^(3/2)',
    'W': 'c*D^(3/2)/(3*sqrt(1-c*c)*L*H)',
    'WLogDerivativeDenominator': '2*c*(1-c*c)*D*L*H',
    'PIncreasing': [str(x) for x in P],
    'interval': ['1/2', '1'],
    'BernsteinDegree': n,
    'BernsteinCoefficients': [str(x) for x in bernstein],
    'minimumBernsteinCoefficient': str(min(bernstein)),
    'exactBasisRoundtrip': True,
    'QAtHalf': str(value(Q, half)),
    'positiveSquaredHeightMargin': str(height_margin),
    'atanHalfArgumentSquared': str(u),
    'positiveTripleAngleMargin': str(angle_margin),
    'scope': 'Algebra certificate for the fixed curve. Nine-contact conclusion also uses the linked exact height/reflection arguments. No general-radii or quadrature-error claim.'
}
(ROOT / 'closing-band.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8', newline='\n')
print(json.dumps({'exactAlgebra': True, 'degree': n, 'positiveBernsteinCoefficients': len(bernstein),
                  'minimumCoefficient': str(min(bernstein)), 'halfHeightAndAngleMargins': 'positive'}))
