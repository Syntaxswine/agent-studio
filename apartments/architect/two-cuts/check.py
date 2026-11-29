"""Exact algebra and Bernstein certificate for one fixed crossed-cosine case."""
from fractions import Fraction as Q
from math import comb
import json
from pathlib import Path

def add(*parts):
    result = {}
    for part in parts:
        for key, value in part.items():
            result[key] = result.get(key, 0) + value
    return {key: value for key, value in result.items() if value}

def scale(p, factor):
    return {key: value * factor for key, value in p.items() if value * factor}

def mul(left, right):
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
        previous, current = current, add(scale(mul(axis, current), 2), scale(previous, -1))
    return current if degree else ONE

def polynomial(coefficients):
    return {(degree, 0): coefficient for degree, coefficient in enumerate(coefficients) if coefficient}

def derivative(p):
    assert all(j == 0 for i, j in p)
    return {(i-1, 0): i * value for (i, j), value in p.items() if i}

def evaluate(p, u, v=0):
    return sum((coefficient * u**i * v**j for (i, j), coefficient in p.items()), Q(0))

a, b = mul(X, X), mul(Y, Y)
R = add(scale(mul(mul(a, b), add(a, b)), 64),
        scale(add(mul(a, a), mul(b, b)), -48), scale(mul(a, b), -160),
        scale(add(a, b), 84), scale(ONE, -35))
field = add(mul(chebyshev(X, 3), chebyshev(Y, 7)), scale(mul(chebyshev(X, 7), chebyshev(Y, 3)), -1))
assert field == scale(mul(mul(mul(X, Y), add(b, scale(a, -1))), R), 4)

# The univariate variable below represents a = X^2, rather than X.
N, D = polynomial([-7, 56, -112, 64]), polynomial([-3, 4])
quotient = polynomial([2, -16, 16])
assert add(mul(D, quotient), scale(ONE, -1)) == N
p = polynomial([-35, 168, -256, 128])
diag = {}
for (i, j), coefficient in R.items():
    assert i % 2 == 0 and j % 2 == 0
    key = ((i+j)//2, 0)
    diag[key] = diag.get(key, 0) + coefficient
diag = {key: coefficient for key, coefficient in diag.items() if coefficient}
assert diag == p
assert add(mul(derivative(N), D), scale(mul(N, derivative(D)), -1)) == scale(p, 4)
assert derivative(p) == scale(mul(polynomial([-Q(7, 12), 1]), polynomial([-Q(3, 4), 1])), 384)
assert evaluate(p, Q(7, 12)) == Q(35, 27) and evaluate(p, Q(3, 4)) == 1
assert evaluate(p, Q(2, 5)) == -Q(71, 125) and evaluate(p, Q(9, 20)) == Q(53, 125)
assert evaluate(p, 0) == -35

# R(3/4,b) has no zero: every b coefficient vanishes except the constant1.
pole_slice = {}
for (i, j), coefficient in R.items():
    pole_slice[j//2] = pole_slice.get(j//2, 0) + coefficient * Q(3, 4)**(i//2)
assert {k: v for k, v in pole_slice.items() if v} == {0: 1}

q = polynomial([1, -12, 16])
h = polynomial([35, -84, 48])
assert add(N, scale(D, -1)) == scale(mul(polynomial([-1, 1]), q), 4)
assert add(scale(N, 3), scale(D, -7)) == scale(mul(X, h), 4)
assert evaluate(N, 0) / evaluate(D, 0) == Q(7, 3)
assert evaluate(N, 1) / evaluate(D, 1) == 1
assert evaluate(N, Q(1, 2)) / evaluate(D, Q(1, 2)) == -1
assert evaluate(h, Q(1)) == -1 and evaluate(h, Q(2)) == 59

brackets = [('t_minus', q, Q(1, 16), Q(1, 8)),
            ('t_plus', q, Q(5, 8), Q(2, 3)),
            ('r', h, Q(2, 3), Q(11, 16))]
assert all(evaluate(poly, lo) * evaluate(poly, hi) < 0 for name, poly, lo, hi in brackets)

R_native=R
R = {(i//2,j//2):v for (i,j),v in R.items()}
transpose = lambda p:{(j,i):v for (i,j),v in p.items()}
assert transpose(R) == R
cross = add(mul(N,transpose(D)), scale(mul(transpose(N),D),-1))
assert cross == scale(mul(add(X,scale(Y,-1)),R),4)
f = lambda t:evaluate(N,t)/evaluate(D,t)
assert f(Q(2,5)) < -1 and f(Q(1,2)) == -1
assert f(Q(7,8)) == -Q(7,4)
points = [('below-inner',Q(1,10),Q(1,5),-1),
          ('between-cuts',Q(1,100),Q(18,25),1),
          ('above-outer',Q(2,5),Q(99,100),-1)]
signs = []
for name,a,b,sign in points:
    value = evaluate(R,a,b)
    assert value*sign > 0
    assert value == (4*a-3)*(4*b-3)*(f(a)-f(b))/(4*(a-b))
    signs.append({'region':name,'a':str(a),'b':str(b),'R':str(value),'sign':sign})

def power(poly,n):
    result=ONE
    for _ in range(n):result=mul(result,poly)
    return result

# a=b*s, b=11/16+(3/16)t maps the unit square into the closed triangular strip.
b=add(scale(ONE,Q(11,16)),scale(Y,Q(3,16)))
a=mul(b,X)
poly={}
for (i,j),value in R_native.items():
    poly=add(poly,scale(mul(power(a,i//2),power(b,j//2)),value))
degrees=(max(i for i,j in poly),max(j for i,j in poly))
assert degrees==(2,3)
coefficients=[]
for i in range(3):
    row=[]
    for j in range(4):
        beta=sum((value*Q(comb(i,k),comb(2,k))*Q(comb(j,l),comb(3,l))
                  for (k,l),value in poly.items() if k<=i and l<=j),Q(0))
        row.append(beta)
    coefficients.append(row)
def split_s(rows):
    # Exact degree-two de Casteljau at s=1/2, for each t coefficient.
    first=[rows[0],[],[]]
    second=[[],[],rows[2]]
    for j in range(4):
        lo=(rows[0][j]+rows[1][j])/2
        hi=(rows[1][j]+rows[2][j])/2
        middle=(lo+hi)/2
        first[1].append(lo);first[2].append(middle)
        second[0].append(middle);second[1].append(hi)
    return first,second

# One unsplit patch has a negative control coefficient, so it is insufficient.
# Two half-width patches have strictly positive coefficients.
assert min(v for row in coefficients for v in row) < 0
patches=split_s(coefficients)
assert all(v>0 for patch in patches for row in patch for v in row), patches
for (lo,width),patch in zip([(Q(0),Q(1,2)),(Q(1,2),Q(1,2))],patches):
    local_s=add(scale(ONE,lo),scale(X,width))
    direct={}
    for (i,j),value in poly.items():
        direct=add(direct,scale(mul(power(local_s,i),power(Y,j)),value))
    rebuilt={}
    for i in range(3):
        sx=scale(mul(power(X,i),power(add(ONE,scale(X,-1)),2-i)),comb(2,i))
        for j in range(4):
            ty=scale(mul(power(Y,j),power(add(ONE,scale(Y,-1)),3-j)),comb(3,j))
            rebuilt=add(rebuilt,scale(mul(sx,ty),patch[i][j]))
    assert rebuilt==direct
assert Q(-9,7)>Q(-7,4)


report={
    'field':'cos(3*pi*x)cos(7*pi*y)-cos(7*pi*x)cos(3*pi*y)',
    'exactFactor':'4XY(b-a)R(a,b), a=X^2,b=Y^2',
    'ratioIdentity':'N(a)D(b)-N(b)D(a)=4(a-b)R(a,b)',
    'criticalNumerator':[-35,168,-256,128],
    'criticalRootBracket':['2/5','9/20'],
    'criticalExtremaValues':['35/27','1'],
    'poleSliceOfR':1,
    'endpointBrackets':[[name,str(lo),str(hi)] for name,poly,lo,hi in brackets],
    'signWitnesses':signs,
    'band':{
        'domain':'0<=a<=b;11/16<=b<=7/8',
        'substitution':'a=b*s,b=11/16+(3/16)t;0<=s,t<=1',
        'degrees':[2,3],
        'patches':[{'sInterval':interval,'coefficients':[[str(v) for v in row] for row in patch]}
                   for interval,patch in zip([['0','1/2'],['1/2','1']],patches)],
        'lowerBound':str(min(v for patch in patches for row in patch for v in row)),
        'bothPatchPowerReconstructionsExact':True,
    },
    'scope':'Exact coefficient identities, rational brackets and strip positivity. The complete 24-region count uses the continuous inverse-branch/cross-cut argument in proof.md; finite sign witnesses and drawings do not count topology.'
}
Path(__file__).with_name('certificate.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
print('Exact factor, inverse-branch algebra and two-patch Bernstein identities passed.')
