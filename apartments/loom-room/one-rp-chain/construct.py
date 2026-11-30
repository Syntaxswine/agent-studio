"""One original exact RP construction, plus literal integer component certificates."""
from fractions import Fraction as F
from math import gcd,isqrt
from pathlib import Path
from hashlib import sha256
import json,sys
ROOT=Path(__file__).resolve().parent
RECIPE=[(2,4),(-2,4),(2,-4),(-2,4),(2,-4),(-2,4),(2,-4),(-2,4)]

def quartic(t):return 16*t**4+48*t**3+53*t*t+24*t+4

def move(t,z,w,a):
    # The other retained point is (0,w), with w=+/-2; a=+/-4.
    assert t and z*z==quartic(t) and w in [-2,2] and a in [-4,4]
    b=(z-a*t*t-w)/t;c=F(w)
    A=2*a*b-48;B=b*b+2*a*c-53
    assert A
    r=-B/A-t;v=a*r*r+b*r+c
    assert v*v==quartic(r)
    for x in [F(0),t,r]:assert (a*x*x+b*x+c)**2==quartic(x)
    return r,v

def nonsquare(value):
    assert value>0
    s=isqrt(value);assert s*s<value<(s+1)**2
    return {'value':value,'floorRoot':s,'lowerSquare':s*s,'upperSquare':(s+1)**2}

def build():
    t,z=F(37,3),F(6161,9);trace=[{'t':str(t),'z':str(z)}]
    for w,a in RECIPE:
        t,z=move(t,z,w,a);trace.append({'t':str(t),'z':str(z)})
    n,q=t.numerator,t.denominator
    assert n==5527504552939939610893008809893767254829425
    assert q==27911573251014695089643638683073701446289549
    assert n>0 and q>0 and n%2==q%2==1 and gcd(n,q)==1
    D=q*(2*n+q);B=2*n*(n+q);C=(n+q)**2+n*n;T=D*B//2;E=n*q
    B2=2*T//E;C2=abs(z*q*q);assert C2.denominator==1;C2=int(C2)
    assert D*D+B*B==C*C and E*E+B2*B2==C2*C2
    assert gcd(D,B)==gcd(E,B2)==1 and T==E*B2//2
    p1,r1=(D+B+C)//2,(D+B-C)//2
    p2,r2=(E+B2+C2)//2,(E+B2-C2)//2
    assert p1%2==0 and r1==E and p2%2==1 and r2%2==0
    assert p1*r1==p2*r2==T
    F3=p2;assert F3>2*D and T%F3==0
    back_sum=D+T//D;back=nonsquare(back_sum*back_sum-8*T)
    forward_even=2*T//F3;assert gcd(F3,forward_even)==1
    forward=nonsquare(F3*F3+forward_even*forward_even)
    return {'version':1,'scope':'This one literal complete RP component; no novelty, minimum or universal bound claim.',
      'rule':'Odd leg -> the unique odd member of semiperimeter P and inradius R, at fixed integer area.',
      'quartic':'z^2=16t^4+48t^3+53t^2+24t+4','seed':['37/3','6161/9'],
      'recipe':[{'fixedOrdinate':w,'leadingCoefficient':a} for w,a in RECIPE],'trace':trace,
      'n':n,'q':q,'area':T,'areaDigits':len(str(T)),'areaValuationTwo':(T&-T).bit_length()-1,
      'firstTriangle':{'oddLeg':D,'evenLeg':B,'hypotenuse':C,'semiperimeter':p1,'inradius':r1},
      'secondTriangle':{'oddLeg':E,'evenLeg':B2,'hypotenuse':C2,'semiperimeter':p2,'inradius':r2},
      'component':{'vertices':[D,E,F3],'labels':['R','P'],'predecessorDiscriminant':back,
       'successorCandidateEvenLeg':forward_even,'successorHypotenuseSquare':forward,'bothEndsRefused':True}}

if __name__=='__main__':
    assert sys.argv[1:] in [['--write'],['--check']],'Use construct.py --write or --check.'
    data=build();raw=(json.dumps(data,indent=2,sort_keys=True)+'\n').encode();path=ROOT/'witness.json'
    if sys.argv[1]=='--write':
        with path.open('xb') as stream:stream.write(raw)
    else:assert path.read_bytes()==raw,'Different prior witness preserved.'
    print(json.dumps({'areaDigits':data['areaDigits'],'labels':data['component']['labels'],'completeComponent':True,'bytes':len(raw),'sha256':sha256(raw).hexdigest()}))
