"""Rational interval bounds for the three reflection-family binormal heights."""
from pathlib import Path
from fractions import Fraction as F
from math import isqrt
import contextlib,io,json,runpy

ROOT=Path(__file__).resolve().parent
with contextlib.redirect_stdout(io.StringIO()):
    state=runpy.run_path(str(ROOT/'reflection-identity.py'))

def padd(a,b):
    out=[F(0)]*max(len(a),len(b))
    for i,v in enumerate(a):out[i]+=v
    for i,v in enumerate(b):out[i]+=v
    return out
def pscale(a,k):return [x*k for x in a]
def cosine_polynomial(laurent):
    degree=max(abs(k) for k in laurent)
    cheby=[[F(1)],[F(0),F(1)]]
    for n in range(2,degree+1):
        cheby.append(padd([F(0)]+pscale(cheby[-1],2),pscale(cheby[-2],-1)))
    out=[laurent.get(0,(F(0),F(0)))[0]]
    assert all(v[1]==0 for v in laurent.values())
    for n in range(1,degree+1):
        assert laurent.get(n,(F(0),F(0)))==laurent.get(-n,(F(0),F(0)))
        out=padd(out,pscale(cheby[n],2*laurent.get(n,(F(0),F(0)))[0]))
    return out
Y=cosine_polynomial(state['cy']);Z=cosine_polynomial(state['cz'])
def interval_mul(a,b):
    values=[x*y for x in a for y in b]
    return (min(values),max(values))
def interval_eval(coefficients,u):
    out=(F(0),F(0))
    for c in reversed(coefficients):
        lo,hi=interval_mul(out,u);out=(lo+c,hi+c)
    return out
def interval_square(a):
    values=[x*x for x in a]
    return (F(0) if a[0]<=0<=a[1] else min(values),max(values))
def sqrt_bound(q,bits=80):
    assert q>=0
    scaled=(q.numerator*2**(2*bits))//q.denominator
    n=isqrt(scaled)
    return (F(n,2**bits),F(n+1,2**bits))

roots=json.loads((ROOT/'reflection-root-count.json').read_text())
records=[]
for row in roots['isolatingIntervals']:
    u=(F(row['lo']),F(row['hi']))
    y=interval_eval(Y,u);z=interval_eval(Z,u)
    yy=interval_square(y);zz=interval_square(z)
    length2=(yy[0]+zz[0],yy[1]+zz[1]);assert length2[0]>0
    length=(sqrt_bound(length2[0])[0],sqrt_bound(length2[1])[1])
    heights=interval_mul(z,(1/length[1],1/length[0]))
    records.append({'cosineRootInterval':[str(x) for x in u],'heightIntervalExact':[str(x) for x in heights],
        'heightIntervalFloat':[float(x) for x in heights],'width':float(heights[1]-heights[0])})
result={'status':'certified-reflection-height-intervals','method':'Exact rational interval Horner evaluation, even Laurent-to-Chebyshev conversion, integer square-root enclosure at80 bits','crossYPolynomialIncreasing':list(map(str,Y)),'crossZPolynomialIncreasing':list(map(str,Z)),'records':records,'scope':'Bounds for the three isolated reflection roots. Other non-reflection binormal contacts remain unclassified.'}
(ROOT/'reflection-height-bounds.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'heights':[r['heightIntervalFloat'] for r in records],'maximumWidth':max(r['width'] for r in records)}))
