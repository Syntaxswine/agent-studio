"""Exact signs distinguish the six cusp directions from a regular hexagon."""
from fractions import Fraction as F
from pathlib import Path
from decimal import Decimal,localcontext,ROUND_FLOOR,ROUND_CEILING
import json

def trim(p):
    p=list(p)
    while len(p)>1 and p[-1]==0:p.pop()
    return p
def add(*polys):
    p=[F(0)]*max(map(len,polys))
    for q in polys:
        for i,v in enumerate(q):p[i]+=v
    return trim(p)
def scale(p,a):return trim([a*v for v in p])
def mul(p,q):
    r=[F(0)]*(len(p)+len(q)-1)
    for i,a in enumerate(p):
        for j,b in enumerate(q):r[i+j]+=a*b
    return trim(r)
def power(p,n):
    r=[F(1)]
    for _ in range(n):r=mul(r,p)
    return r
def divide(p,q):
    r=trim(p);quotient=[F(0)]*max(1,len(p)-len(q)+1)
    while len(r)>=len(q):
        d=len(r)-len(q);a=r[-1]/q[-1];quotient[d]+=a
        r=add(r,[F(0)]*d+scale(q,-a))
    assert add(mul(quotient,q),r)==trim(p)
    return r
def box(p,l,u):
    a=b=F(0)
    for coefficient in reversed(p):
        products=[a*l,a*u,b*l,b*u]
        a=min(products)+coefficient;b=max(products)+coefficient
    return a,b
def decimal(v,rounding):
    with localcontext() as ctx:
        ctx.prec=28;ctx.rounding=rounding
        return str(Decimal(v.numerator)/Decimal(v.denominator))

a=F(19,50);c=[F(0),F(1)];A=[F(1),F(0),F(-1)];E=[F(-1),F(0),F(2)]
R=[-18*a,18*a*a]
H=[-27*a*a,-12*a,-12*a*a]
Q=[F(-72675),F(30233),F(83600),F(-3610)]
real_inner=add(mul(A,power(R,3)),scale(mul(R,power(H,2)),-3))
imag_inner=add(scale(mul(mul(A,power(R,2)),H),3),scale(power(H,3),-1))
P=add(mul(E,imag_inner),scale(mul(mul(c,A),real_inner),2))
G=add(mul(E,real_inner),scale(mul(c,imag_inner),-2))
root=json.loads(Path('cusp-height.json').read_text(encoding='utf-8'))
l,u=map(F,root['cRootBounds'])
assert 0<l<=u<1 and box(Q,l,l)[0]<=0<=box(Q,u,u)[0]
reducedP=divide(P,Q);reducedG=divide(G,Q)
Pbox=box(reducedP,l,u);Gbox=box(reducedG,l,u)
assert Pbox[0]>0 and Gbox[1]<0
result={'frameYaw':0,'rootBounds':[str(l),str(u)],'imaginaryNumerator':list(map(str,P)),'realNumeratorAfterFactoringSin':list(map(str,G)),'remainders':{'imaginary':list(map(str,reducedP)),'realAfterSin':list(map(str,reducedG))},'exactBounds':{'imaginary':list(map(str,Pbox)),'realAfterSin':list(map(str,Gbox))},'outwardDecimalBounds':{'imaginary':[decimal(Pbox[0],ROUND_FLOOR),decimal(Pbox[1],ROUND_CEILING)],'realAfterSin':[decimal(Gbox[0],ROUND_FLOOR),decimal(Gbox[1],ROUND_CEILING)]},'scope':'Exact rational sign enclosures in the explicit zero-yaw reflection frame. Six cusp directions are distinct and do not form a regular hexagon. The azimuth-gap decimal values remain numerical; global self-contacts and quadrature error are not classified.'}
Path('cusp-spacing-certificate.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
Path('cusp-spacing-certificate.md').write_text('''# Six distinct directions, unequal spacing

Work in the explicit zero-yaw reflection frame. The six torsion-zero parameters
are ±t0 plus the three rotations. Let c=cos(3t0), s=sin(3t0)>0, a=19/50,
R=18a(ac-1), H=-27a²-12ac-12a²c² and D=|gamma-prime cross gamma-double-prime|².
The horizontal cross component is e^(2it)*(sR+iH). Its cube has imaginary
numerator P(c) and real numerator s*G(c), with positive denominator D^(3/2).
The script expands both exactly, reduces them modulo the torsion cubic Q,
and encloses the remainders on the exact root bracket from cusp-height.json.

The resulting P interval is strictly positive; the G interval is strictly
negative. Both real and imaginary parts of the horizontal binormal cube are
therefore nonzero at the first cusp. Exact coefficients and bounds are in
the JSON; the polynomial division identities are checked with rational arithmetic.

Rotation by120 degrees leaves this cube fixed. Reflection across the vertical
yz-plane sends w=B_x+iB_y to -conjugate(w), changing the cube's real sign.
Since that real part is nonzero, the reflected three-point orbits cannot
coincide. Their horizontal radius is nonzero, so each orbit has three distinct
points: six directions in total.

For two such reflected orbits to form a regular hexagon, their azimuth difference
must be60 degrees modulo120. That requires the first azimuth to be a multiple
of60 degrees, making Im(w³)=0. The positive P certificate excludes it.
This establishes the unequal-spacing claim independently of the rounded angle
table. The decimal gap sizes remain numerical; no global self-contact or
integration-error claim follows.
''',encoding='utf-8')
print(json.dumps(result['outwardDecimalBounds']))
