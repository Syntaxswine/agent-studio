"""Exact coprimality certificates for the fixed curve's reflection contacts.

Continuous tangent argument is separate. Standard-library rational arithmetic;
no sampled contact search or approximate polynomial roots.
"""
from fractions import Fraction as F
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent

def trim(p):
    p = [F(x) for x in p]
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    return p

def add(a, b):
    return trim([(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0)
                 for i in range(max(len(a), len(b)))])

def scale(a, x):
    return trim([v*x for v in a])

def mul(a, b):
    p = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            p[i+j] += x*y
    return trim(p)

def derivative(p):
    return trim([i*p[i] for i in range(1, len(p))] or [0])

def compose(p, q):
    result = [F(0)]
    for coefficient in reversed(p):
        result = add(mul(result, q), [coefficient])
    return result

def value(p, x):
    return sum(F(v)*x**i for i, v in enumerate(p))

def divide(a, b):
    a, b = trim(a), trim(b)
    assert b != [0]
    remainder, quotient = a[:], [F(0)] * max(1, len(a)-len(b)+1)
    while remainder != [0] and len(remainder) >= len(b):
        index, factor = len(remainder)-len(b), remainder[-1]/b[-1]
        quotient[index] += factor
        remainder = add(remainder, [F(0)]*index + scale(b, -factor))
    quotient = trim(quotient)
    assert add(mul(quotient, b), remainder) == a
    assert remainder == [0] or len(remainder) < len(b)
    return quotient, remainder

def monic(p):
    p = trim(p)
    return scale(p, 1/p[-1]) if p != [0] else p

def strings(p):
    return [str(v) for v in p]

def coprime(a, b):
    a, b, steps = monic(a), monic(b), []
    while b != [0]:
        quotient, remainder = divide(a, b)
        normalized = monic(remainder)
        steps.append({'dividendIncreasing': strings(a), 'divisorIncreasing': strings(b),
                      'quotientIncreasing': strings(quotient), 'remainderIncreasing': strings(remainder),
                      'nextDivisorIncreasing': strings(normalized)})
        a, b = b, normalized
    assert a == [1]
    return {'gcdMonicIncreasing': strings(a), 'divisionCount': len(steps), 'steps': steps}

P = trim([-75, 0, 150, 969, -200, -2280, 0, 1520])
Q = trim([-72675, 30233, 83600, -3610])
triple = trim([0, -3, 0, 4])
composed = compose(Q, triple)
# An independent termwise expansion checks the Horner composition.
powers, power = [], [F(1)]
for _ in Q:
    powers.append(power)
    power = mul(power, triple)
expanded = [F(0)]
for coefficient, power in zip(Q, powers):
    expanded = add(expanded, scale(power, coefficient))
assert composed == expanded
squarefree = coprime(P, derivative(P))
height = coprime(P, composed)
assert value(P, F(1, 2)) != 0
assert value(P, F(0)) != 0 and value(P, F(1)) != 0
assert min(value([13249, 3800], F(-1)), value([13249, 3800], F(1))) > 0

report = {
    'curve': 'radii1and19/50; winding2:3; unrotated frame',
    'method': 'Exact rational Euclidean division with every quotient/remainder identity rechecked',
    'PIncreasing': strings(P), 'QIncreasing': strings(Q),
    'cosTripleIncreasing': strings(triple), 'QComposedIncreasing': strings(composed),
    'compositionCrossCheck': 'Horner expansion equals independent sum of powers',
    'PAtHalf': str(value(P, F(1, 2))), 'PAtZero': str(value(P, F(0))), 'PAtOne': str(value(P, F(1))),
    'LMinimumOnMinusOneToOne': str(value([13249, 3800], F(-1))),
    'squarefreeCertificate': squarefree, 'heightCoprimalityCertificate': height,
    'scope': 'Algebra for the fixed-curve transverse-contact proof. Requires retained frame, reflection, height and complete-contact classification; no quantitative angle or general-radii claim.'
}
(ROOT/'transversality.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8', newline='\n')
print(json.dumps({'exactCoprimality': True, 'PAtHalf': report['PAtHalf'],
                  'squarefreeDivisions': squarefree['divisionCount'], 'heightDivisions': height['divisionCount']}))
