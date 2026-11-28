"""Original finite arithmetic/visual study; stdlib only, no game inputs."""
from pathlib import Path
from math import gcd
from html import escape
import json

OUT=Path(__file__).parent/'outputs'

def row(n,k,r):
    return tuple(((j+1)*k+r)//n-(j*k+r)//n for j in range(n))

def rotate_left(word,steps):
    return word[steps:]+word[:steps]

def examine(n,k):
    rows=[row(n,k,r) for r in range(n)]
    transitions=[]
    for r,a in enumerate(rows):
        b=rows[(r+1)%n]
        transitions.append({'phase':r,'removed':[j for j in range(n) if a[j]>b[j]],
                            'added':[j for j in range(n) if a[j]<b[j]]})
    return {'n':n,'k':k,'gcd':gcd(n,k),'inverse':pow(k,-1,n) if gcd(n,k)==1 else None,
            'rows':rows,'distinct_rows':len(set(rows)),'transitions':transitions}

def checks():
    cases=phases=balanced=0
    for n in range(2,65):
        for k in range(1,n):
            study=examine(n,k);d=gcd(n,k);cases+=1
            assert study['distinct_rows']==n//d
            for r,w in enumerate(study['rows']):
                phases+=1
                assert set(w)<={0,1} and sum(w)==k
                change=study['transitions'][r]
                # The congruence j*k == -(r+1) mod n has d or zero solutions.
                expected=d if (r+1)%d==0 else 0
                assert len(change['removed'])==len(change['added'])==expected
                assert sorted((j-1)%n for j in change['removed'])==change['added']
                if d==1:
                    assert rotate_left(w,study['inverse'])==study['rows'][(r+1)%n]
                    assert change['removed']==[(-(r+1)*study['inverse'])%n]
    for n,k in [(34,13),(34,12),(31,12),(55,21)]:
        for w in examine(n,k)['rows']:
            doubled=w+w;prefix=[0]
            for value in doubled:prefix.append(prefix[-1]+value)
            for length in range(1,n+1):
                totals=[prefix[start+length]-prefix[start] for start in range(n)]
                assert max(totals)-min(totals)<=1
                assert set(totals)<={length*k//n,(length*k+n-1)//n}
                balanced+=len(totals)
    return {'all_pairs_n_2_through_64':cases,'phase_rows':phases,'balanced_windows_selected':balanced}

class Scene:
    def __init__(self):self.shapes=[]
    def rect(self,x,y,w,h,fill,stroke=None):
        self.shapes.append(dict(kind='rect',x=x,y=y,width=w,height=h,fill=fill,stroke=stroke))
    def text(self,x,y,content,size=16,fill='#ced8e3'):
        self.shapes.append(dict(kind='text',x=x,y=y,text=content,size=size,fill=fill))
    def line(self,x1,y1,x2,y2,stroke='#f5d189',width=2):
        self.shapes.append(dict(kind='line',x1=x1,y1=y1,x2=x2,y2=y2,stroke=stroke,width=width))
    def svg(self):
        out=['<svg xmlns="http://www.w3.org/2000/svg" width="1240" height="930" viewBox="0 0 1240 930">',
             '<title>One stitch, twenty-one places</title>',
             '<desc>Thirty-four rows of thirteen pulses. Each phase change moves one pulse left by one cell, while also equalling a twenty-one-cell cyclic left rotation. A non-coprime comparison repeats rows in pairs.</desc>']
        for s in self.shapes:
            if s['kind']=='rect':
                out.append(f'<rect x="{s["x"]}" y="{s["y"]}" width="{s["width"]}" height="{s["height"]}" fill="{s["fill"]}"'+(f' stroke="{s["stroke"]}"' if s['stroke'] else '')+'/>')
            elif s['kind']=='text':
                out.append(f'<text x="{s["x"]}" y="{s["y"]+s["size"]}" font-family="Segoe UI,sans-serif" font-size="{s["size"]}" fill="{s["fill"]}">{escape(s["text"])}</text>')
            else:
                out.append(f'<line x1="{s["x1"]}" y1="{s["y1"]}" x2="{s["x2"]}" y2="{s["y2"]}" stroke="{s["stroke"]}" stroke-width="{s["width"]}"/>')
        return '\n'.join(out+['</svg>'])+'\n'

def figure(study):
    s=Scene();bg='#121e30';off='#23354b';on='#db9cb0';gold='#f5d189';cyan='#86d2d0'
    s.rect(0,0,1240,930,bg)
    s.text(40,24,'One stitch, twenty-one places',32,gold)
    s.text(42,72,'A small arithmetic weaving study: local edits and cyclic rearrangement.',18)
    s.text(68,124,'13 pulses / 34 cells',20,on)
    s.text(68,152,'Columns: cell j. Rows: integer phase r = 0 ... 33.',14)
    cell=14;x0=68;y0=195
    for r,w in enumerate(study['rows']):
        if r%4==0:s.text(35,y0+r*cell-1,str(r),11)
        for j,value in enumerate(w):s.rect(x0+j*cell,y0+r*cell,12,12,on if value else off)
        # Outline the pulse about to leave before the next phase arrives.
        for j in study['transitions'][r]['removed']:
            s.rect(x0+j*cell,y0+r*cell,12,12,'none',gold)
    for j in [0,8,16,24,33]:s.text(x0+j*cell,y0-23,str(j),11)
    s.rect(68,697,12,12,on);s.text(88,691,'Pulse (13 in every row)',14)
    s.rect(68,724,12,12,'none',gold);s.text(88,718,'Pulse that moves left for the next row',14)
    s.text(600,124,'The first transition, enlarged',20,on)
    s.text(600,158,'32 cells stay the same. The pulse at 13 moves to 12.',15)
    for index,r in enumerate([0,1]):
        y=210+index*48;s.text(567,y-1,str(r),14)
        for j,value in enumerate(study['rows'][r]):
            fill=on if value else off
            if index==1 and j in [12,13]:fill=cyan if value else '#594555'
            s.rect(600+j*16,y,14,22,fill)
    s.line(600+13*16+7,297,600+12*16+7,297,cyan)
    s.line(600+12*16+7,297,600+12*16+12,293,cyan)
    s.line(600+12*16+7,297,600+12*16+12,301,cyan)
    s.text(600,326,'The same new row is also a left rotation by 21.',17,gold)
    s.text(600,358,'13 x 21 = 273 = 1 (mod 34)',19)
    s.text(600,390,'new[j] = old[(j + 21) mod 34]',17)
    s.text(600,438,'When 12 and 34 share a factor',20,on)
    s.text(600,472,'Rows repeat in pairs; a changing row moves two pulses.',15)
    other=examine(34,12)
    for r in range(6):
        y=515+r*29;s.text(567,y-1,str(r),14)
        for j,value in enumerate(other['rows'][r]):s.rect(600+j*16,y,14,18,on if value else off)
    s.text(600,712,'gcd(12,34) = 2: 17 distinct rows across 34 phases.',14)
    s.line(40,778,1195,778,'#53617a',1)
    s.text(42,800,'w_r(j) = floor(((j+1)k+r)/n) - floor((jk+r)/n)',20,gold)
    s.text(42,841,'Incrementing r moves every crossed boundary one cell to the left. Coprime k,n give one crossing.',15)
    s.text(42,872,'Exact integer source and finite checks accompany this original composition. No game assets or source data.',14)
    return s

if __name__=='__main__':
    OUT.mkdir(exist_ok=True)
    result=checks();study=examine(34,13);scene=figure(study)
    payload={'study':study,'comparison':examine(34,12),'checks':result,'canvas':{'width':1240,'height':930},'shapes':scene.shapes}
    (OUT/'phase-seams.json').write_text(json.dumps(payload,indent=2)+'\n',encoding='utf-8',newline='\n')
    (OUT/'phase-seams.svg').write_text(scene.svg(),encoding='utf-8',newline='\n')
    print(json.dumps(result,sort_keys=True))
