"""Exact rational enclosure for the common unit-binormal cusp height."""
from fractions import Fraction as F
from decimal import Decimal, localcontext, ROUND_FLOOR, ROUND_CEILING
from math import isqrt
from pathlib import Path
import json

a=F(19,50)
def Q(c): return -72675+30233*c+83600*c*c-3610*c**3
lo,hi=F(0),F(1)
for _ in range(64):
    mid=(lo+hi)/2
    if Q(mid)<0: lo=mid
    elif Q(mid)>0: hi=mid
    else: lo=hi=mid;break
assert 0<lo<=hi<1 and Q(lo)<=0<=Q(hi)
def radial_square(c): return (18*a)**2*(1-c*c)*(1-a*c)**2
def theta_magnitude(c): return 27*a*a+12*a*c+12*a*a*c*c
def vertical(c): return 8+36*a*a+34*a*c-10*a*a*c*c
# On [0,1], radial_square decreases and the other two quantities increase.
Dlo=radial_square(hi)+theta_magnitude(lo)**2+vertical(lo)**2
Dhi=radial_square(lo)+theta_magnitude(hi)**2+vertical(hi)**2
scale=2**100
def sqrt_box(v):
    n=isqrt(v.numerator*scale*scale//v.denominator)
    return F(n,scale),F(n+1,scale)
den_lo=sqrt_box(Dlo)[0];den_hi=sqrt_box(Dhi)[1]
height_lo=vertical(lo)/den_hi;height_hi=vertical(hi)/den_lo
assert 0<height_lo<height_hi<1
def decimal_bound(v,rounding):
    with localcontext() as ctx:
        ctx.prec=35;ctx.rounding=rounding
        return str(Decimal(v.numerator)/Decimal(v.denominator))
record={'parameterRadius':str(a),'cRootBounds':[str(lo),str(hi)],'rootSignChecks':[str(Q(lo)),str(Q(hi))],'heightBounds':[str(height_lo),str(height_hi)],'heightDecimalOutwardBounds':[decimal_bound(height_lo,ROUND_FLOOR),decimal_bound(height_hi,ROUND_CEILING)],'heightIntervalWidth':str(height_hi-height_lo),'coordinate':'B_z on the unit sphere; height, not latitude angle','scope':'Exact rational and integer-square-root enclosure using the previously derived cylindrical cross product. Common to all six simple torsion-zero cusps. No global self-contact or quadrature-error claim.'}
Path('cusp-height.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
Path('cusp-height.md').write_text(f'''# A common height for six cusps

The six torsion-zero parameters share one value c=cos(3t), the unique
root of Q in (0,1). Their s=sin(3t) values have opposite signs, but the
squared cylindrical cross components depend only on c. Horizontal rotations
preserve the vertical component. All six unit-binormal cusps therefore lie
on the same horizontal circle of the unit sphere.

Using a=19/50, the cross components from frame-regularity.py give

    C_r² = (18a)²(1-c²)(1-ac)²
    |C_theta| = 27a²+12ac+12a²c²
    C_z = 8+36a²+34ac-10a²c²
    B_z = C_z / sqrt(C_r²+C_theta²+C_z²)

On (0,1), C_r² decreases, |C_theta| increases, and C_z is positive
and increasing. Sixty-four exact rational bisections isolate c. Summed
component bounds enclose the squared denominator. Integer square-root
bounds at scale2^100 then enclose the normalization.

Outward-rounded decimal bounds for B_z are

    {record['heightDecimalOutwardBounds'][0]}
    {record['heightDecimalOutwardBounds'][1]}

The JSON retains the exact rational endpoints and root signs. This is a
height certificate for these six points. It does not assert a regular
hexagon, classify other points at that height, or certify numerical path
integration error.
''',encoding='utf-8')
print(json.dumps({'heightBounds':record['heightDecimalOutwardBounds'],'widthApprox':float(height_hi-height_lo)}))
