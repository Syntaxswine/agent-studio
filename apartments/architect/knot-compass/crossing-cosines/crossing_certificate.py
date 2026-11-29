"""Exact reflection-crossing cosines for the fixed R1,a19/50,m2,n3 curve.

Every Laurent and interval operation is rational; no floating-point angle is a premise.
"""
from pathlib import Path
from fractions import Fraction as Q
import hashlib,json
from decimal import Decimal,localcontext,ROUND_FLOOR,ROUND_CEILING
import curve_laurent as L

def need(ok,why):
    if not ok: raise ArithmeticError(why)
def constant(x):return {0:(Q(x),Q(0))}
def cos(n):return {n:(Q(1,2),Q(0)),-n:(Q(1,2),Q(0))}
def sin(n):return {n:(Q(0),Q(-1,2)),-n:(Q(0),Q(1,2))}
def compose(p,x):
    out={}
    for a in reversed(p):out=L.add(L.mul(out,x),constant(a))
    return out
def flip(p):return L.clean({-i:v for i,v in p.items()})
def scale(p,a):return L.scale(p,(Q(a),Q(0)))
def divrem(a,b):
    a=L.trim(a[:]);b=L.trim(b[:]);q=[Q(0)]*max(1,len(a)-len(b)+1)
    need(any(b),'Zero polynomial divisor')
    while any(a) and len(a)>=len(b):
        k=len(a)-len(b);c=a[-1]/b[-1];q[k]+=c
        for i,x in enumerate(b):a[i+k]-=c*x
        L.trim(a)
    return L.trim(q),L.trim(a)
def value(p,x):
    result=Q(0)
    for a in reversed(p):result=result*x+a
    return result
def variations(chain,x):
    signs=[(v>0)-(v<0) for p in chain if (v:=value(p,x))]
    return sum(a!=b for a,b in zip(signs,signs[1:]))
def mul(a,b):
    values=[x*y for x in a for y in b];return min(values),max(values)
def add(a,b):return a[0]+b[0],a[1]+b[1]
def sq(a):return (Q(0) if a[0]<=0<=a[1] else min(x*x for x in a),max(x*x for x in a))
def interval(p,x):
    out=(Q(0),Q(0))
    for a in reversed(p):out=add(mul(out,x),(a,a))
    return out
def divide(a,b):
    need(b[0]>0,'Interval denominator not positive')
    values=[x/y for x in a for y in b];return min(values),max(values)

def decimal_out(x,rounding):
    with localcontext() as ctx:
        ctx.prec=22;ctx.rounding=rounding;return str(Decimal(x.numerator)/Decimal(x.denominator))
def record(v):return dict(rational=list(map(str,v)),outwardDecimal=[decimal_out(v[0],ROUND_FLOOR),decimal_out(v[1],ROUND_CEILING)])

here=Path(__file__).resolve().parent
raw=(here/'reflection-roots.input.json').read_bytes();need(len(raw)<32768,'Root input byte bound');need(hashlib.sha256(raw).hexdigest()=='038052e655bdd03f10edf3e3507f2f9346aee8be53b58b646144ce48715d16fd','Changed root input bytes');root_input=json.loads(raw)
F=list(map(Q,root_input['polynomialIncreasing']));need(F==list(map(Q,[-75,0,150,969,-200,-2280,0,1520])),'Changed reflection input')
a=Q(19,50);radial=L.add(constant(1),scale(cos(3),a))
curve=[L.mul(radial,cos(2)),L.mul(radial,sin(2)),scale(sin(3),a)]
v=L.differentiate(curve);acc=L.differentiate(v);jerk=L.differentiate(acc)
C=L.cross(v,acc);D=L.dot(C,C);Dp=L.derivative(D);Cp=L.differentiate(C)
E=[L.sub(scale(L.mul(D,p),2),L.mul(c,Dp)) for p,c in zip(Cp,C)]
triple=L.dot(C,jerk);speed=L.dot(v,v)
need(L.dot(E,E)==scale(L.mul(D,L.mul(L.mul(triple,triple),speed)),4),'Full normalized derivative/Gram identity')
k=Q(57,625);u=cos(1);fu=compose(F,u);fp=compose(L.diff(F),u)
need(C[0]==scale(L.mul(sin(1),fu),k),'Reflection numerator from original curve')
root_nxprime=scale(L.mul(L.mul(sin(1),sin(1)),fp),-k)
need(L.sub(Cp[0],root_nxprime)==scale(L.mul(cos(1),fu),k),'Exact derivative before reducing at root')
factor=L.sub(scale(L.mul(D,cos(1)),2*k),scale(L.mul(sin(1),Dp),k))
need(L.sub(E[0],scale(L.mul(D,root_nxprime),2))==L.mul(factor,fu),'Full derivative numerator modulo reflection polynomial')
need([flip(p) for p in C]==[scale(C[0],-1),C[1],C[2]],'Binormal reflection parity')
need([flip(p) for p in E]==[E[0],scale(E[1],-1),scale(E[2],-1)],'Velocity reflection parity')
T,V,den=L.derive();need([L.cosine_polynomial(p) for p in [triple,speed,D]]==[T,V,den],'Independent scalar reductions')

chain=[F,L.diff(F)]
while any(chain[-1]):
    _,r=divrem(chain[-2],chain[-1])
    if not any(r):break
    chain.append([-x for x in r])
need(len(chain[-1])==1 and chain[-1][0]!=0,'Squarefree reflection polynomial')
need(variations(chain,Q(-1))-variations(chain,Q(0))==0,'No negative contact roots')
need(variations(chain,Q(0))-variations(chain,Q(1))==3,'Exactly three positive contact roots')
rows=[];last=Q(0)
for r in root_input['isolatingIntervals']:
    lo,hi=Q(r['lo']),Q(r['hi']);need(last<lo<hi<1,'Disjoint ordered root boxes');last=hi
    need(value(F,lo)!=0 and value(F,hi)!=0,'Root-box endpoints must not be roots');need(variations(chain,lo)-variations(chain,hi)==1,'Exact root count in box')
    x=(lo,hi);vv=interval([0,-3,0,4],x);td=interval(T,vv);vd=interval(V,vv);dd=interval(den,vv)
    need(dd[0]>0 and vd[0]>0 and sq(td)[0]>0,'Regular contact and nonzero speed')
    one_minus=(1-sq(x)[1],1-sq(x)[0])
    q=divide(mul((k*k,k*k),mul(sq(one_minus),mul(sq(interval(L.diff(F),x)),dd))),mul(sq(td),vd))
    need(0<q[0]<=q[1]<1,'Strict transverse velocity fraction')
    oriented=(2*q[0]-1,2*q[1]-1)
    acute=(Q(0) if oriented[0]<=0<=oriented[1] else min(map(abs,oriented)),max(map(abs,oriented)))
    sine2=mul((Q(4),Q(4)),mul(q,(1-q[1],1-q[0])))
    need(sine2[0]>0 and acute[1]<1,'Quantitative crossing separation')
    rows.append(dict(rootBox=record(x),normalVelocityFractionSquared=record(q),orientedVelocityCosine=record(oriented),acuteLineCosine=record(acute),sineSquared=record(sine2)))
report=dict(profile='knot-compass-reflection-crossing-cosines-v1',curve='R1,a19/50,m2,n3',exactLaurentIdentities=7,independentlyRecomputedSturmCounts=True,baseFamilies=rows,properRotationCopiesPerFamily=3,classificationPrerequisite='../closing-band.md',degreeValuesComputed=False,sourceFiles=[dict(name=n,sha256=hashlib.sha256((here/n).read_bytes()).hexdigest()) for n in ['curve_laurent.py','reflection-roots.input.json','crossing_certificate.py']])
(here/'certificate.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
print(json.dumps(dict(baseFamilies=len(rows),acuteCosineBounds=[r['acuteLineCosine']['outwardDecimal'] for r in rows],positiveSineSquaredBounds=True)))
