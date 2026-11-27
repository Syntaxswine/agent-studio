"""Verify the reflection identity exactly in Q(i)[q,q^-1], q=exp(it)."""
from fractions import Fraction as F
from pathlib import Path
import json

def cadd(a,b):return (a[0]+b[0],a[1]+b[1])
def cmul(a,b):return (a[0]*b[0]-a[1]*b[1],a[0]*b[1]+a[1]*b[0])
def clean(a):return {k:v for k,v in a.items() if v!=(0,0)}
def add(a,b):
    out=dict(a)
    for k,v in b.items():out[k]=cadd(out.get(k,(F(0),F(0))),v)
    return clean(out)
def scale(a,s):return clean({k:(v[0]*s,v[1]*s) for k,v in a.items()})
def mul(a,b):
    out={}
    for i,v in a.items():
        for j,w in b.items():out[i+j]=cadd(out.get(i+j,(F(0),F(0))),cmul(v,w))
    return clean(out)
def derivative(a):return clean({k:cmul((F(0),F(k)),v) for k,v in a.items()})
def cosine(n):return {n:(F(1,2),F(0)),-n:(F(1,2),F(0))}
def sine(n):return {n:(F(0),F(-1,2)),-n:(F(0),F(1,2))}
one={0:(F(1),F(0))}
a=F(19,50)
radius=add(one,scale(cosine(3),a))
position=[mul(radius,cosine(2)),mul(radius,sine(2)),scale(sine(3),a)]
d=list(map(derivative,position));dd=list(map(derivative,d))
actual=add(mul(d[1],dd[2]),scale(mul(d[2],dd[1]),-1))
cy=add(mul(d[2],dd[0]),scale(mul(d[0],dd[2]),-1))
cz=add(mul(d[0],dd[1]),scale(mul(d[1],dd[0]),-1))
assert {-k:v for k,v in actual.items()}==scale(actual,-1)
assert {-k:v for k,v in cy.items()}==cy
assert {-k:v for k,v in cz.items()}==cz
coefficients=[-75,0,150,969,-200,-2280,0,1520]
polynomial={}
for c in reversed(coefficients):polynomial=add(mul(polynomial,cosine(1)),scale(one,c))
expected=scale(mul(sine(1),polynomial),F(57,625))
assert actual==expected
record={'status':'exact-coefficient-identity','method':'Laurent polynomials with rational complex coefficients; time derivative multiplies coefficient k by i*k','curveRadii':['1','19/50'],'winding':[2,3],'identity':'(p_prime cross p_second)_x = (57/625) sin(t) P(cos(t))','reflectionParity':['odd','even','even'],'polynomialIncreasing':coefficients,'matchedNonzeroLaurentCoefficients':len(actual),'coefficientSupport':sorted(actual),'scope':'Exact numerator identity and reflection parity. Root isolation and nonzero-curvature argument are recorded separately.'}
(Path(__file__).resolve().parent/'reflection-identity.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record))
