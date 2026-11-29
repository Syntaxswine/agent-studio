"""Exact Laurent derivation for r(t)=((1+a*cos(3t))*cos(2t), ...), a=19/50.

Coefficients are Gaussian rationals, never Python complex floats.
"""
from fractions import Fraction as F

Z=(F(0),F(0))
def addz(a,b):return a[0]+b[0],a[1]+b[1]
def mulz(a,b):return a[0]*b[0]-a[1]*b[1],a[0]*b[1]+a[1]*b[0]
def clean(p):return {k:v for k,v in p.items() if v!=Z}
def add(*terms):
 out={}
 for p in terms:
  for k,v in p.items():out[k]=addz(out.get(k,Z),v)
 return clean(out)
def scale(p,s):return clean({k:mulz(v,s) for k,v in p.items()})
def sub(a,b):return add(a,scale(b,(F(-1),F(0))))
def mul(a,b):
 out={}
 for k,x in a.items():
  for j,y in b.items():out[k+j]=addz(out.get(k+j,Z),mulz(x,y))
 return clean(out)
def derivative(p):return clean({k:mulz(v,(F(0),F(k))) for k,v in p.items()})
def dot(a,b):return add(*(mul(x,y) for x,y in zip(a,b)))
def cross(a,b):return [sub(mul(a[(i+1)%3],b[(i+2)%3]),mul(a[(i+2)%3],b[(i+1)%3])) for i in range(3)]
def differentiate(v):return [derivative(p) for p in v]

def trim(p):
 while len(p)>1 and p[-1]==0:p.pop()
 return p
def plus(*terms):
 out=[F(0)]*max(map(len,terms))
 for p in terms:
  for k,v in enumerate(p):out[k]+=v
 return trim(out)
def times(*terms):
 out=[F(1)]
 for p in terms:
  new=[F(0)]*(len(out)+len(p)-1)
  for i,x in enumerate(out):
   for j,y in enumerate(p):new[i+j]+=x*y
  out=trim(new)
 return out
def scalar(p,a):return trim([x*a for x in p])
def diff(p):return trim([F(i)*p[i] for i in range(1,len(p))] or [F(0)])

def cosine_polynomial(p):
 if any(k%3 or imag for k,(real,imag) in p.items()):raise ArithmeticError('Expected real multiples of mode3')
 if any(p.get(-k,Z)!=v for k,v in p.items()):raise ArithmeticError('Expected cosine symmetry')
 count=max((abs(k)//3 for k in p),default=0);T=[[F(1)],[F(0),F(1)]]
 while len(T)<=count:T.append(plus(times([F(0),F(2)],T[-1]),scalar(T[-2],F(-1))))
 out=[p.get(0,Z)[0]]
 for k in range(1,count+1):out=plus(out,scalar(T[k],2*p.get(3*k,Z)[0]))
 return out

def derive():
 a=F(19,50)
 cos2={2:(F(1,2),F(0)),-2:(F(1,2),F(0))}
 sin2={2:(F(0),F(-1,2)),-2:(F(0),F(1,2))}
 cos3={3:(F(1,2),F(0)),-3:(F(1,2),F(0))}
 sin3={3:(F(0),F(-1,2)),-3:(F(0),F(1,2))}
 radial=add({0:(F(1),F(0))},scale(cos3,(a,F(0))))
 r=[mul(radial,cos2),mul(radial,sin2),scale(sin3,(a,F(0)))]
 v=differentiate(r);acc=differentiate(v);jerk=differentiate(acc)
 C=cross(v,acc);Cp=differentiate(C)
 if Cp!=cross(v,jerk):raise ArithmeticError('Cross derivative identity failed')
 P=dot(C,jerk);V=dot(v,v);D=dot(C,C);H=dot(Cp,Cp);S=dot(C,Cp)
 if cross(C,Cp)!=[mul(P,x) for x in v]:raise ArithmeticError('Cross-determinant identity failed')
 if sub(mul(D,H),mul(S,S))!=mul(mul(P,P),V):raise ArithmeticError('Gram identity failed')
 result=[cosine_polynomial(p) for p in [P,V,D]]
 expected=[
  [F(-165699,1250),F(1723281,31250),F(95304,625),F(-20577,3125)],
  [F(13249,2500),F(76,25),F(361,625)],
  [F(59046001,250000),F(5328854,15625),F(192320223,1562500),F(219488,15625),F(-130321,78125)]]
 if result!=expected:raise ArithmeticError('Derived integrand coefficients changed')
 return result

if __name__=='__main__':
 import json
 print(json.dumps(dict(curve='R1,a19/50,m2,n3',PVD=[[str(x) for x in p] for p in derive()],exactLaurentIdentities=True)))
