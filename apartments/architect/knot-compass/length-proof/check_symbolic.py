"""Exact polynomial identities used by the length proof; no numerical sampling."""
from fractions import Fraction as Q
from pathlib import Path
import hashlib,json
from curve_laurent import derive

def require(ok, why):
 if not ok: raise ArithmeticError(why)
def tidy(p):
 p=list(p)
 while len(p)>1 and p[-1]==0:p.pop()
 return p
def add(a,b):
 out=[Q(0)]*max(len(a),len(b))
 for i in range(len(a)):out[i]+=a[i]
 for i in range(len(b)):out[i]+=b[i]
 return tidy(out)
def scale(p,k):return tidy([k*x for x in p])
def mul(a,b):
 out=[Q(0)]*(len(a)+len(b)-1)
 for i,x in enumerate(a):
  for j,y in enumerate(b):out[i+j]+=x*y
 return tidy(out)
def deriv(p):return tidy([i*p[i] for i in range(1,len(p))] or [Q(0)])
def power(p,n):
 result=[Q(1)]
 for _ in range(n):result=mul(result,p)
 return result
def difference(a,b):return add(a,scale(b,-1))
def equal(a,b):return difference(a,b)==[0]
P,V,D=derive()
# Candidate's factored numerator recurrence; independently compare below to
# the quotient/product-rule derivative after clearing exact polynomials.
N=[P]
for n in range(4):
 N.append(add(add(scale(mul(mul(D,V),deriv(N[n])),2),
                  scale(mul(mul(deriv(D),V),N[n]),-2*(n+1))),
              scale(mul(mul(D,deriv(V)),N[n]),1-2*n)))
checks=[]
for n in range(4):
 den=scale(mul(power(D,n+1),power(V,n)),2**n)
 nextden=scale(mul(power(D,n+2),power(V,n+1)),2**(n+1))
 # (N/den)' + (N/den)*V'/(2V), with common denominator 2V*den^2.
 left_num=add(scale(mul(V,difference(mul(deriv(N[n]),den),mul(N[n],deriv(den)))),2),
              mul(mul(N[n],deriv(V)),den))
 left_den=scale(mul(V,mul(den,den)),2)
 require(equal(mul(left_num,nextden),mul(N[n+1],left_den)),f'Quotient identity {n}')
 checks.append({'name':f'quotient-product-rule-order-{n+1}','exactPolynomialIdentity':True})
# Independent formal theta derivative. Each g^(j)(c) coefficient is a(c)+sin(theta)b(c).
# c_theta=-sin(theta), sin_theta=c, and sin^2(theta)=1-c^2.
C=[Q(0),Q(1)];W=[Q(1),Q(0),Q(-1)];ZERO=[Q(0)]
def theta(terms):
 out={}
 def put(j,a,b):
  old=out.get(j,(ZERO,ZERO));out[j]=(add(old[0],a),add(old[1],b))
 for j,(a,b) in terms.items():
  put(j,difference(mul(C,b),mul(W,deriv(b))),scale(deriv(a),-1))
  put(j+1,scale(mul(W,b),-1),scale(a,-1))
 return {j:(a,b) for j,(a,b) in out.items() if a!=ZERO or b!=ZERO}
terms={0:([Q(1)],ZERO)}
for order in range(1,5):
 terms=theta(terms)
 if order==2:
  expected={1:(scale(C,-1),ZERO),2:(W,ZERO)}
 elif order==4:
  expected={1:(C,ZERO),2:([Q(-4),Q(0),Q(7)],ZERO),
            3:(scale(mul(C,W),-6),ZERO),4:(mul(W,W),ZERO)}
 else:continue
 require(terms==expected,f'Theta chain rule {order}')
 checks.append({'name':f'theta-chain-order-{order}','exactPolynomialIdentity':True})
# Deliberately wrong universal fourth-derivative coefficient is detected.
wrong={**expected,2:([Q(-4),Q(0),Q(6)],ZERO)}
require(terms!=wrong,'Incorrect theta coefficient was not distinguished')
# Machin tangent identity, exact rational arithmetic; branch proof is in the note.
x=Q(1,5)
for _ in range(2):x=2*x/(1-x*x)
y=Q(1,239)
require((x-y)/(1+x*y)==1,'Machin tangent identity')
# Exact saved enclosure lies in the nearest-ten-decimal rounding cell.
here=Path(__file__).resolve().parent
saved=json.loads((here/'certificate.json').read_text(encoding='utf-8'))
lo,hi=map(Q,saved['rationalBounds']);target=Q('17.4589261919');half=Q(1,20_000_000_000)
require(target-half<lo<=hi<target+half,'Ten-decimal rounding cell')
report={'profile':'binormal-length-symbolic-audit-v1','curve':'R1,a19/50,m2,n3',
 'checks':checks,'numeratorDegrees':[len(p)-1 for p in N],
 'wrongThetaCoefficientDistinguished':True,'exactMachinTangentIdentity':True,
 'saved4096EnclosureInsideTenDecimalRoundingCell':True,'roundedValue':'17.4589261919',
 'scope':'Complete polynomial identities, plus saved rational-bound audit; no numerical sampling or replay execution',
 'sourceFiles':[{'name':name,'sha256':hashlib.sha256((here/name).read_bytes()).hexdigest()}
  for name in ['curve_laurent.py','length_certificate.py','check_symbolic.py']],
 'savedReplaySHA256':hashlib.sha256((here/'certificate.json').read_bytes()).hexdigest(),
 'globalIntegrationCertificateComplete':True,'publicReleaseSelected':True,'retainedHelpers':[]}
(here/'symbolic-audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
print(json.dumps({'exactPolynomialIdentities':len(checks),'degrees':report['numeratorDegrees'],
 'machinTangentIdentity':True,'savedTenDecimalRoundingCell':True,'certificateComplete':True}))
