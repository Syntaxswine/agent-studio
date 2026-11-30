"""Independent polynomial-division and literal-leg audit. Imports no constructor."""
from fractions import Fraction as F
from math import gcd,isqrt
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent

def divide(coefficients,root):
    c=list(coefficients);q=[F(0)]*(len(c)-1)
    for j in range(len(c)-1,0,-1):q[j-1]=c[j];c[j-1]+=root*c[j]
    assert c[0]==0
    return q

def certify(cert,value):
    s=isqrt(value)
    assert cert=={'value':value,'floorRoot':s,'lowerSquare':s*s,'upperSquare':(s+1)**2}
    assert s*s<value<(s+1)**2

def run():
    row=json.loads((ROOT/'witness.json').read_text(encoding='utf-8'))
    x,y=F(37,3),F(6161,9);trace=[{'t':str(x),'z':str(y)}]
    for command in row['recipe']:
        a=command['leadingCoefficient'];w=command['fixedOrdinate'];assert a in [-4,4] and w in [-2,2]
        b=(y-a*x*x-w)/x;c=F(w)
        cubic=[c*c-4,2*b*c-24,b*b+2*a*c-53,2*a*b-48]
        linear=divide(divide(cubic,F(0)),x);assert linear[1]
        x=-linear[0]/linear[1];y=a*x*x+b*x+c
        assert y*y==16*x**4+48*x**3+53*x*x+24*x+4
        trace.append({'t':str(x),'z':str(y)})
    assert trace==row['trace'] and len(row['recipe'])==8
    assert (x.numerator,x.denominator)==(row['n'],row['q']) and row['n']%2==row['q']%2==1
    triangles=[row['firstTriangle'],row['secondTriangle']];choices=[]
    for tri in triangles:
        D,B,C=tri['oddLeg'],tri['evenLeg'],tri['hypotenuse']
        assert all(type(v) is int and v>0 for v in [D,B,C])
        assert D%2==1 and B%2==0 and gcd(D,B)==1 and D*D+B*B==C*C
        assert D*B//2==row['area'] and D*B%2==0
        p,r=(D+B+C)//2,(D+B-C)//2
        assert p==tri['semiperimeter'] and r==tri['inradius'] and p*r==row['area']
        choices.append((p,'P') if p%2 else (r,'R'))
    component=row['component'];D,E,F3=component['vertices'];T=row['area']
    assert triangles[0]['oddLeg']==D and triangles[1]['oddLeg']==E
    assert choices==[(E,'R'),(F3,'P')] and component['labels']==['R','P']
    assert row['areaDigits']==len(str(T))==174 and (T&-T)==2 and row['areaValuationTwo']==1
    assert F3>2*D and T%D==T%E==T%F3==0
    k=D+T//D;certify(component['predecessorDiscriminant'],k*k-8*T)
    B3=2*T//F3;assert B3==component['successorCandidateEvenLeg'] and gcd(F3,B3)==1
    certify(component['successorHypotenuseSquare'],F3*F3+B3*B3)
    assert component['bothEndsRefused'] is True
    # Recover a second, independent Euclid description of the second triangle.
    C2=triangles[1]['hypotenuse'];M2=isqrt((C2+E)//2);N2=isqrt((C2-E)//2)
    assert M2*M2==(C2+E)//2 and N2*N2==(C2-E)//2
    assert M2%2==1 and N2%2==0 and gcd(M2,N2)==1 and 2*M2*N2==triangles[1]['evenLeg']
    return {'ok':True,'recipeStages':8,'areaDigits':174,'labels':['R','P'],'completeComponentVertices':3,
      'independentPolynomialDivision':True,'literalPrimitiveTriangles':True,'bothEndpointsCertified':True}

if __name__=='__main__':print(json.dumps(run(),sort_keys=True))
