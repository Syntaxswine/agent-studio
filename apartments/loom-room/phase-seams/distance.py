"""Exact changed-cell distance under an arbitrary phase shift (coprime case)."""
from math import gcd
from pathlib import Path
import csv,json
from study import examine

OUT=Path(__file__).parent/'outputs'

def distance(a,b):return sum(x!=y for x,y in zip(a,b))

def formula(n,k,m):
    m%=n
    return 2*min(k,n-k,m,n-m)

def check():
    pairs=comparisons=0
    for n in range(2,65):
        for k in range(1,n):
            if gcd(n,k)!=1:continue
            pairs+=1;study=examine(n,k)
            for r in sorted({0,1,n-1}):
                for m in range(n):
                    assert distance(study['rows'][r],study['rows'][(r+m)%n])==formula(n,k,m)
                    comparisons+=1
    return {'coprime_pairs_n_2_through_64':pairs,'phase_distance_comparisons':comparisons}

if __name__=='__main__':
    checked=check();n,k=34,13;study=examine(n,k)
    rows=[{'phase_shift':m,'equivalent_left_rotation':(m*study['inverse'])%n,
           'changed_cells':distance(study['rows'][0],study['rows'][m])} for m in range(n)]
    assert rows[1]=={'phase_shift':1,'equivalent_left_rotation':21,'changed_cells':2}
    assert rows[13]=={'phase_shift':13,'equivalent_left_rotation':1,'changed_cells':26}
    with (OUT/'phase-distances.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n");writer.writeheader();writer.writerows(rows)
    (OUT/'phase-distances.json').write_text(json.dumps({'n':n,'k':k,'checks':checked,'rows':rows},indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(checked,sort_keys=True))
