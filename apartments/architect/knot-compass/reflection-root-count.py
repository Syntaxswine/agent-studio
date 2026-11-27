"""Exact Sturm count for the chosen curve's reflection polynomial.

This counts reflection coincidences only, not every possible binormal contact.
All polynomial coefficients and isolating endpoints remain rational.
"""
from fractions import Fraction as F
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
P = [F(x) for x in [-75, 0, 150, 969, -200, -2280, 0, 1520]]

def trim(p):
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    return p

def remainder(a, b):
    a = a[:]
    while len(a) >= len(b) and a != [0]:
        k = len(a) - len(b)
        scale = a[-1] / b[-1]
        for i, coefficient in enumerate(b):
            a[i+k] -= scale * coefficient
        trim(a)
    return a

def evaluate(p, x):
    value = F(0)
    for coefficient in reversed(p):
        value = value * x + coefficient
    return value

chain = [P, [i*P[i] for i in range(1, len(P))]]
while len(chain[-1]) > 1:
    row = [-x for x in remainder(chain[-2], chain[-1])]
    if row == [0]:
        raise ValueError('Repeated polynomial factor: account for multiplicity first')
    scale = abs(row[-1])
    chain.append([x/scale for x in row])

def signs(x):
    return [1 if value > 0 else -1 for p in chain if (value := evaluate(p,x)) != 0]

def variations(x):
    row = signs(x)
    return sum(a != b for a,b in zip(row,row[1:]))

def count(a,b):
    assert evaluate(P,a) != 0 and evaluate(P,b) != 0
    return variations(a)-variations(b)

def isolate(a,b,bits=42):
    n = count(a,b)
    if not n:
        return []
    if n == 1 and b-a < F(1,2**bits):
        return [(a,b)]
    mid = (a+b)/2
    assert evaluate(P,mid) != 0, 'Handle exact dyadic root explicitly'
    return isolate(a,mid,bits)+isolate(mid,b,bits)

intervals = isolate(F(-1),F(1))
result = {
    'polynomialIncreasing': list(map(int,P)),
    'method': 'Exact rational Sturm chain; positive rescaling of each remainder only',
    'chainDegrees': [len(p)-1 for p in chain],
    'signsAtMinusOne': signs(F(-1)),
    'signsAtZero': signs(F(0)),
    'signsAtOne': signs(F(1)),
    'negativeRootCount': count(F(-1),F(0)),
    'positiveRootCount': count(F(0),F(1)),
    'rootCountOnMinusOneToOne': count(F(-1),F(1)),
    'isolatingIntervals': [
        {'lo':str(a),'hi':str(b),'midpoint':float((a+b)/2),'rootCount':count(a,b)}
        for a,b in intervals
    ],
    'scope': 'All roots of this reflection polynomial on [-1,1]. General non-reflection binormal coincidences are not classified.'
}
(ROOT/'reflection-root-count.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k not in ['isolatingIntervals','method','scope']}))
print(json.dumps([row['midpoint'] for row in result['isolatingIntervals']]))
