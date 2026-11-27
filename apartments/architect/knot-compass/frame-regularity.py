"""Exact cylindrical-frame derivation for the fixed 2:3 torus curve."""
from fractions import Fraction as F
from pathlib import Path
import json

def add(*polys):
    out={}
    for p in polys:
        for key,val in p.items(): out[key]=out.get(key,F(0))+val
    return {k:v for k,v in out.items() if v}
def scale(p,a): return {k:v*a for k,v in p.items() if v*a}
def mul(p,q):
    out={}
    for (i,j),a in p.items():
        for (k,l),b in q.items(): out[(i+k,j+l)]=out.get((i+k,j+l),F(0))+a*b
    return {k:v for k,v in out.items() if v}
def deriv(p):
    terms=[]
    for (i,j),a in p.items():
        if i: terms.append({(i-1,j+1):-3*i*a})
        if j: terms.append({(i+1,j-1):3*j*a})
    return add(*terms)
def reduce_circle(p):
    out={}
    for (i,j),v in p.items():
        if j<2: out=add(out,{(i,j):v})
        else: out=add(out,reduce_circle({(i,j-2):v,(i+2,j-2):-v}))
    return out
def moving_deriv(v):
    return [add(deriv(v[0]),scale(v[1],-2)),add(deriv(v[1]),scale(v[0],2)),deriv(v[2])]
def cross(v,w):
    return [reduce_circle(add(mul(v[j],w[k]),scale(mul(v[k],w[j]),-1))) for j,k in [(1,2),(2,0),(0,1)]]
def at(p,c,s): return sum(v*c**i*s**j for (i,j),v in p.items())
def serial(p): return [{'cPower':i,'sPower':j,'coefficient':str(v)} for (i,j),v in sorted(p.items())]

a=F(19,50);one={(0,0):F(1)};c={(1,0):F(1)};s={(0,1):F(1)}
position=[add(one,scale(c,a)),{},scale(s,a)]
velocity=moving_deriv(position);acceleration=moving_deriv(velocity)
C=cross(velocity,acceleration)
radial_factor=scale(mul(s,add(scale(c,a),scale(one,-1))),18*a)
assert C[0]==radial_factor
theta_at_ends={str(x):str(at(C[1],F(x),F(0))) for x in [-1,1]}
assert theta_at_ends=={'-1':'-2679/2500','1':'-25479/2500'}
result={'a':str(a),'variables':{'c':'cos(3t)','s':'sin(3t)'},'velocityCylindrical':list(map(serial,velocity)),'crossCylindrical':list(map(serial,C)),'radialCrossFactor':'18*a*s*(a*c-1)','thetaCrossAtEndpoints':theta_at_ends,'minimumAzimuthalVelocity':str(2*(1-a)),'proof':'Velocity azimuthal component is at least31/25. Cross radial component is nonzero when s is nonzero; when s=0, c is plus or minus1 and the cross azimuthal component is nonzero. Hence the Frenet frame is defined throughout.','symmetry':'Adding2pi/3 preserves c,s and rotates the position through4pi/3 about the vertical axis. Proper rotation commutes with derivatives and cross products, so unit-binormal speed and torsion have period2pi/3.','scope':'Exact rational algebra for this fixed curve. This does not bound quadrature error or classify all self-contacts.'}
Path('frame-regularity.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
Path('frame-regularity.md').write_text('''# A frame all the way around

For the chosen curve, write a=19/50, c=cos(3t), s=sin(3t), with
cylindrical angle 2t and radius 1+a*c. Its azimuthal velocity is at
least 31/25, so the curve is regular.

The exact moving-frame derivative and cross product give radial component
18*a*s*(a*c-1) for gamma-prime cross gamma-double-prime. Since a<1,
this component is nonzero whenever s is nonzero. At s=0, c is either
-1 or +1; the azimuthal cross components are respectively -2679/2500
and -25479/2500. The cross product therefore never vanishes. The unit
binormal used in the previous distance calculation is defined everywhere.

Adding 2pi/3 to the parameter preserves c and s and rotates horizontal
coordinates through 4pi/3. This is a proper rigid rotation. Differentiation,
cross products and norms preserve that relation: torsion and unit-binormal
speed repeat after 2pi/3. The three equal long negative-torsion contributions
in the numerical account follow this symmetry.

The script derives the vector components with exact rational polynomial
operations and reduces s squared to 1-c squared. This establishes frame
regularity and the rotational relation, not a quadrature error certificate
or a completeness claim for binormal self-contacts.
''',encoding='utf-8')
print(json.dumps({'cross':result['crossCylindrical'],'thetaAtEnds':theta_at_ends,'frameRegular':True}))
