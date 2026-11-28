"""Original data-art study of two exact orderings of one distance matrix."""
from collections import Counter
from math import gcd
from fractions import Fraction
from pathlib import Path
import json
from study import examine,rotate_left,Scene
from distance import distance,formula

OUT=Path(__file__).parent/'outputs'

def rotation_phase_order(n,k):
    d=gcd(n,k);period=n//d;reduced=k//d
    return [d*((reduced*a)%period)+a//period for a in range(n)]

def check_orderings():
    cases=rows=0
    for n in range(2,65):
        for k in range(1,n):
            words=examine(n,k)['rows'];order=rotation_phase_order(n,k)
            assert sorted(order)==list(range(n))
            for a in range(n):
                assert rotate_left(words[0],a)==words[order[a]];rows+=1
            assert all(sum(w[j] for w in words)==k for j in range(n))
            cases+=1
    return {'all_pairs_n_2_through_64':cases,'rotation_phase_row_identities':rows}

def make():
    n,k=34,13;study=examine(n,k);words=study['rows']
    order=rotation_phase_order(n,k)
    rotated=[rotate_left(words[0],a) for a in range(n)]
    assert len(set(order))==n
    assert rotated==[words[r] for r in order]
    phase=[[distance(a,b) for b in words] for a in words]
    rotation=[[distance(a,b) for b in rotated] for a in rotated]
    for a in range(n):
        for b in range(n):
            assert phase[a][b]==formula(n,k,(b-a)%n)
            assert rotation[a][b]==phase[order[a]][order[b]]
    counts=lambda matrix:dict(sorted(Counter(v for row in matrix for v in row).items()))
    assert counts(phase)==counts(rotation)
    assert sum(sum(values) for values in phase)==2*n*k*(n-k)
    assert counts(phase)=={0:34,**{value:68 for value in range(2,26,2)},26:306}
    return {'n':n,'k':k,'rotation_to_phase':order,'phase':phase,'rotation':rotation,'common_histogram':counts(phase),'mean_changed_cells':str(Fraction(2*k*(n-k),n))}

def color(value):
    low=(36,52,74);high=(229,188,138)
    return '#'+''.join(f'{(a*(26-value)+b*value)//26:02x}' for a,b in zip(low,high))

def figure(data):
    scene=Scene();scene.rect(0,0,1240,930,'#121e30')
    scene.text(40,24,'Distance in a different order',32,'#f5d189')
    scene.text(42,75,'The same 34 pulse rows, arranged by phase and by cyclic rotation.',18)
    cell=14;y0=210
    for x0,key,title,labels in [(80,'phase','Phase order','r,s = 0 ... 33'),(684,'rotation','Rotation order','a,b = 0 ... 33')]:
        scene.text(x0,132,title,22,'#db9cb0');scene.text(x0,166,labels,14)
        for axis in [0,8,16,24,33]:
            scene.text(x0+axis*cell,y0-21,str(axis),11)
            scene.text(x0-24,y0+axis*cell-1,str(axis),11)
        for row,values in enumerate(data[key]):
            for column,value in enumerate(values):scene.rect(x0+column*cell,y0+row*cell,12,12,color(value))
    scene.text(80,713,'One unit of phase changes two occupied/empty cells.',15)
    scene.text(684,713,'One cell of rotation changes twenty-six.',15)
    scene.text(42,771,'Common scale: changed cells',16,'#f5d189')
    for i,value in enumerate(range(0,27,2)):
        scene.rect(313+i*60,775,25,18,color(value));scene.text(343+i*60,774,str(value),13)
    scene.line(40,826,1195,826,'#53617a',1)
    scene.text(42,847,'Rotation a corresponds to phase (13a mod 34). Both matrices have the same distance histogram.',16)
    scene.text(42,882,'Exact 1,156-entry matrices; the visual difference comes from their shared rows being reordered.',14)
    return scene

if __name__=='__main__':
    checked=check_orderings();data=make();scene=figure(data)
    title='Distance in a different order'
    description='Two 34 by 34 matrices show changed-cell distances for the same pulse rows. Phase order forms broad bands; cyclic rotation order forms interleaved stripes. Both use one color scale and have identical histograms.'
    svg=scene.svg().replace('<title>One stitch, twenty-one places</title>',f'<title>{title}</title>').replace('<desc>Thirty-four rows of thirteen pulses. Each phase change moves one pulse left by one cell, while also equalling a twenty-one-cell cyclic left rotation. A non-coprime comparison repeats rows in pairs.</desc>',f'<desc>{description}</desc>')
    (OUT/'distance-orders.svg').write_text(svg,encoding='utf-8',newline='\n')
    (OUT/'distance-orders.json').write_text(json.dumps({'study':data,'checks':checked,'canvas':{'width':1240,'height':930},'shapes':scene.shapes},indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps({'entries_each':34**2,'common_histogram':data['common_histogram'],'permutation_checked':True,'general_checks':checked,'mean_changed_cells':data['mean_changed_cells']},sort_keys=True))
