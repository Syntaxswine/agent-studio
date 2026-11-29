"""Read-only independent root/CRT checks plus exact original-data reproduction."""
from itertools import product
from math import gcd, isqrt
from pathlib import Path
from hashlib import sha256
import json
import involution_fibres as study

root=Path(__file__).resolve().parent


def prime_powers(n):
    result=[]
    p=2
    while p*p<=n:
        if n%p==0:
            power=1
            while n%p==0:
                n//=p
                power*=p
            result.append((p,power))
        p+=1
    if n>1:
        result.append((n,n))
    return result


def all_involutions(n):
    factors=prime_powers(n)
    choices=[]
    for p,power in factors:
        if p!=2:
            choices.append([1,power-1])
        elif power==2:
            choices.append([1])
        elif power==4:
            choices.append([1,3])
        else:
            choices.append([1,power-1,1+power//2,power//2-1])
    roots=[]
    for residues in product(*choices):
        # Direct CRT basis, distinct from the study's incremental solver.
        value=sum(r*(n//power)*pow(n//power,-1,power)
                  for r,(_,power) in zip(residues,factors))%n
        assert value*value%n==1 and gcd(value,n)==1
        roots.append(value)
    assert len(roots)==len(set(roots))
    return sorted(roots)


def run():
    original=(root/'outputs'/'involution-fibres.json').read_text(encoding='utf-8')
    assert study.serialized()==original
    packet=json.loads(original)
    count=0
    for n in range(2,1025):
        roots=all_involutions(n)
        assert roots==[a for a in range(n) if a*a%n==1]
        for a in roots:
            u,v=gcd(a-1,n),gcd(a+1,n)
            products=[n] if n%2 else [2*n] if n%8 else [n,2*n]
            assert u*v in products
            possible=set()
            for p in products:
                discriminant=(u+v)**2-4*p
                if discriminant<0:
                    continue
                d=isqrt(discriminant)
                if d*d==discriminant:
                    possible.update(((u+v-d)//2,(u+v+d)//2))
            assert u in possible and len(possible)<=4
        count+=len(roots)
    assert count==packet['exhaustive']['maps']
    actual_sharp=[]
    for n in range(2,1025):
        classes={}
        for a in all_involutions(n):
            classes.setdefault(gcd(a-1,n)+gcd(a+1,n),[]).append(a)
        for total,values in classes.items():
            if len({gcd(a-1,n) for a in values})==4:
                actual_sharp.append((n,total,values))
    selected_sharp=sorted((r['modulus'],r['fixed_sum'],sorted(x['a'] for x in r['multipliers'])) for r in packet['sharp_classes_through_1024'])
    assert selected_sharp==sorted(actual_sharp) and len(selected_sharp)==7
    constructed={}
    for m in range(3,32,2):
        for k in range(1,(m-1)//2+1):
            if gcd(m,k)!=1:continue
            n=4*m*k*(m-k)*(m-2*k)
            pairs=[(2*k*(m-2*k),2*m*(m-k)),(2*m*(m-2*k),4*k*(m-k))]
            values=[]
            for u,v in pairs:
                assert u+v==2*(m*m-2*k*k) and gcd(u,v)==2
                values.extend([study.involution_for(n,u,v),study.involution_for(n,v,u)])
            assert len(set(values))==4
            if n<=1024:constructed[(n,2*(m*m-2*k*k))]=sorted(values)
    assert sorted((n,total,values) for (n,total),values in constructed.items())==selected_sharp
    for row in packet['family']:
        n,s=row['modulus'],row['fixed_sum']
        actual=[a for a in all_involutions(n) if gcd(a-1,n)+gcd(a+1,n)==s]
        selected=sorted(r['a'] for r in row['multipliers'])
        assert actual==selected and len(actual)==4
    hashes=0
    for line in (root/'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines():
        digest,path=line.split('  ',1)
        assert sha256((root/path).read_bytes()).hexdigest()==digest,path
        hashes+=1
    print(json.dumps({'scope':'read-only original study verification','exhaustive_maps':count,
                      'family_classes':len(packet['family']),'sharp_small_classes':len(selected_sharp),'selected_hashes':hashes,
                      'direct_states':packet['exhaustive']['states']+packet['family_states']},sort_keys=True))


if __name__=='__main__':
    run()
