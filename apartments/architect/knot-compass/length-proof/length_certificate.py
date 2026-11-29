"""Exact fixed-curve binormal spherical arclength enclosure; see README.md."""
from fractions import Fraction as F
from pathlib import Path
from math import factorial,isqrt
from decimal import Decimal,localcontext,ROUND_FLOOR,ROUND_CEILING
import argparse,hashlib,json,time
from curve_laurent import derive,plus,times,scalar,diff

def require(condition,message):
 if not condition:raise ArithmeticError(message)
parser=argparse.ArgumentParser();parser.add_argument('--cells',type=int,choices=[64,256,4096],default=4096)
args=parser.parse_args();started=time.monotonic();SCALE=1<<160
def down(x):return F(x.numerator*SCALE//x.denominator,SCALE)
def up(x):return -down(-x)
def interval(lo,hi):require(lo<=hi,'Invalid interval');return down(lo),up(hi)
def constant(x):return F(x),F(x)
def add(a,b):return interval(a[0]+b[0],a[1]+b[1])
def negative(a):return -a[1],-a[0]
def sub(a,b):return add(a,negative(b))
def mul(a,b):
 terms=[x*y for x in a for y in b];return interval(min(terms),max(terms))
def div(a,b):
 require(b[0]>0,'Nonpositive denominator');terms=[x/y for x in a for y in b];return interval(min(terms),max(terms))
def square(a):
 return interval(F(0) if a[0]<=0<=a[1] else min(x*x for x in a),max(x*x for x in a))
def power(a,n):
 out=constant(1)
 for _ in range(n):out=mul(out,a)
 return out
def absolute(a):return interval(F(0) if a[0]<=0<=a[1] else min(abs(x) for x in a),max(abs(x) for x in a))
def root(a):
 require(a[0]>=0,'Negative radicand')
 def floor_root(x):return F(isqrt((x.numerator*SCALE*SCALE)//x.denominator),SCALE)
 lo=floor_root(a[0]);hi=floor_root(a[1])
 if hi*hi!=a[1]:hi+=F(1,SCALE)
 require(lo*lo<=a[0]<=a[1]<=hi*hi,'Square-root enclosure failure')
 return lo,hi
def polynomial(p,c):
 out=constant(0)
 for x in reversed(p):out=add(mul(out,c),constant(x))
 return out
def atan_inverse(q):
 x=F(1,q);term=x;value=F(0)
 for k in range(40):value+=term*F((-1)**k,2*k+1);term*=x*x
 return value,value+term/81
def cosine(x):
 require(0<=x<4,'Cosine tail domain');value=F(0);xx=x*x
 for k in range(30,-1,-1):value=value*xx+F((-1)**k,factorial(2*k))
 return max(F(-1),value-x**62/factorial(62)),min(F(1),value)

P,V,D=derive();N=[P]
for n in range(4):N.append(plus(scalar(times(D,V,diff(N[-1])),2),scalar(times(diff(D),V,N[-1]),-2*(n+1)),scalar(times(D,diff(V),N[-1]),1-2*n)))
a,b=atan_inverse(5),atan_inverse(239);PI=interval(16*a[0]-4*b[1],16*a[1]-4*b[0])
require(F(314,100)<PI[0]<PI[1]<F(315,100),'Pi branch bounds')
cache={}
def cosine_at(s):
 if s==0:return constant(1)
 if s==1:return constant(-1)
 if s not in cache:
  lo,hi=PI[0]*s,PI[1]*s;require(0<=lo<=hi<PI[0],'Cosine monotone branch')
  cache[s]=interval(cosine(hi)[0],cosine(lo)[1])
 return cache[s]
def c_range(lo,hi):return cosine_at(hi)[0],cosine_at(lo)[1]
def even(c,order):
 v,d=polynomial(V,c),polynomial(D,c);require(v[0]>0 and d[0]>0,'Derivative denominator')
 ratios=[div(polynomial(p,c),mul(constant(2**n),mul(power(d,n+1),power(v,n)))) for n,p in enumerate(N)]
 c2=square(c);s2=sub(constant(1),c2);s2=(max(F(0),s2[0]),min(F(1),s2[1]))
 if order==2:return mul(root(v),sub(mul(s2,ratios[2]),mul(c,ratios[1])))
 require(order==4,'Unsupported derivative')
 expr=add(sub(mul(square(s2),ratios[4]),mul(constant(6),mul(c,mul(s2,ratios[3])))),add(mul(sub(mul(constant(7),c2),constant(4)),ratios[2]),mul(c,ratios[1])))
 return mul(root(v),expr)

stats=dict(smoothCells=0,rootRectangleCells=0,refinements=0,maximumDepth=0,workCalls=0)
def cell(lo,hi,depth=0):
 stats['workCalls']+=1
 require(stats['workCalls']<=args.cells*200 and time.monotonic()-started<120,'Calculation work/deadline bound')
 c=c_range(lo,hi);pv,v,d=polynomial(P,c),polynomial(V,c),polynomial(D,c)
 require(v[0]>0 and d[0]>0,'Leaf denominator positivity');h=hi-lo
 stats['maximumDepth']=max(stats['maximumDepth'],depth)
 sign=1 if pv[0]>0 else -1 if pv[1]<0 else 0
 if not sign:
  if depth<40:
   stats['refinements']+=1;mid=(lo+hi)/2;return add(cell(lo,mid,depth+1),cell(mid,hi,depth+1))
  stats['rootRectangleCells']+=1;return mul(constant(h),div(mul(absolute(pv),root(v)),d))
 stats['smoothCells']+=1;mid=cosine_at((lo+hi)/2);vm,dm=polynomial(V,mid),polynomial(D,mid)
 value=div(mul(absolute(polynomial(P,mid)),root(vm)),dm)
 second=mul(constant(sign),mul(power(PI,2),even(mid,2)))
 main=add(mul(constant(h),value),mul(constant(h**3/F(24)),second))
 fourth=even(c,4);error=max(abs(x) for x in fourth)*PI[1]**4*h**5/F(1920)
 return interval(max(F(0),main[0]-error),main[1]+error)

total=constant(0)
for j in range(args.cells):total=add(total,cell(F(j,args.cells),F(j+1,args.cells)))
length=mul(mul(constant(2),PI),total)
def decimal(x,rounding):
 with localcontext() as context:
  context.prec=36;context.rounding=rounding;return str(Decimal(x.numerator)/Decimal(x.denominator))
here=Path(__file__).resolve().parent
report=dict(profile='binormal-spherical-length-certificate-v1',curve=dict(R='1',a='19/50',majorMode=2,minorMode=3),
 cells=args.cells,arithmetic='Fraction with outward dyadic160 interval operations',
 exactLaurentDerivation=True,fullCrossDerivativeIdentity=True,fullGramIdentity=True,
 PVD=[[str(x) for x in p] for p in [P,V,D]],piRationalBounds=[str(x) for x in PI],
 rationalBounds=[str(x) for x in length],decimalOutwardBounds=[decimal(length[0],ROUND_FLOOR),decimal(length[1],ROUND_CEILING)],
 stats=stats,allLeavesIncluded=True,sourceFiles=[dict(name=name,sha256=hashlib.sha256((here/name).read_bytes()).hexdigest()) for name in ['curve_laurent.py','length_certificate.py']],
 globalIntegrationCertificateComplete=True,publicReleaseSelected=True,retainedHelpers=[])
(here/('certificate.json' if args.cells==4096 else f'certificate-{args.cells}.json')).write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
print(json.dumps(dict(cells=args.cells,bounds=report['decimalOutwardBounds'],stats=stats,exactLaurentDerivation=True,certificateComplete=True)))
