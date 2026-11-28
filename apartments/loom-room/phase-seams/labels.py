"""Follow distinguishable pulses through exact adjacent left moves."""
from pathlib import Path
from collections import Counter
import json,csv
from study import row,examine,Scene

OUT=Path(__file__).parent/'outputs'

def follow(n,k,cycles=1):
    study=examine(n,k)
    starts=[j for j,value in enumerate(study['rows'][0]) if value]
    cells={cell:label for label,cell in enumerate(starts)}
    steps=[0]*k
    trace=[{'phase_step':0,'phase_mod_n':0,'positions':starts.copy(),'steps':steps.copy()}]
    for tick in range(n*cycles):
        change=study['transitions'][tick%n]
        departing={j:cells[j] for j in change['removed']}
        assert all((j-1)%n not in cells for j in departing)
        for j in departing:del cells[j]
        for j,label in departing.items():
            cells[(j-1)%n]=label;steps[label]+=1
        positions=[None]*k
        for j,label in cells.items():positions[label]=j
        assert tuple(int(j in cells) for j in range(n))==row(n,k,(tick+1)%n)
        trace.append({'phase_step':tick+1,'phase_mod_n':(tick+1)%n,'positions':positions,'steps':steps.copy()})
    return {'n':n,'k':k,'cycles':cycles,'starts':starts,'trace':trace}

def checks():
    pairs=0
    for n in range(2,65):
        for k in range(1,n):
            track=follow(n,k);starts=track['starts'];last=track['trace'][-1]
            assert last['positions']==[starts[(label-1)%k] for label in range(k)]
            gaps=[(starts[label]-starts[(label-1)%k])%n for label in range(k)]
            # k=1 makes modular gap zero, but that one pulse circles n cells.
            if k==1:gaps=[n]
            assert last['steps']==gaps and sum(gaps)==n
            assert set(gaps)<={n//k,(n+k-1)//k}
            pairs+=1
    periods=[]
    for n,k in [(34,13),(34,12),(31,12),(55,21),(8,7),(8,1)]:
        track=follow(n,k,k);seen=set()
        for frame in track['trace'][:-1]:
            identity=(frame['phase_mod_n'],tuple(frame['positions']))
            assert identity not in seen;seen.add(identity)
        assert track['trace'][-1]['positions']==track['starts']
        periods.append({'n':n,'k':k,'augmented_label_period':len(seen)})
    return {'one_cycle_label_cases':pairs,'full_label_periods':periods}

def figure(track):
    s=Scene();s.rect(0,0,1240,930,'#121e30')
    s.text(40,24,'Following the stitches',32,'#f5d189')
    s.text(42,74,'One phase orbit restores the pattern and shifts every label to its previous neighbour.',18)
    palette=['#f5d189','#cb94c2','#8dbcc6','#e6a28a','#9bb6dc','#9cccab','#d4a4ad','#a2abd7','#c0bc8a','#dcaaa0','#b6a9d0','#87c4c0','#daa6bb']
    x0,y0,cell=68,175,14
    s.text(68,128,'Same 34 cells; thirteen distinguishable pulses',18,'#db9cb0')
    for j in [0,8,16,24,33]:s.text(x0+j*cell,151,str(j),11)
    for index,frame in enumerate(track['trace']):
        if index%5==0 or index==34:s.text(32,y0+index*cell-2,str(index),11)
        occupant={j:label for label,j in enumerate(frame['positions'])}
        for j in range(34):s.rect(x0+j*cell,y0+index*cell,12,12,palette[occupant[j]] if j in occupant else '#23354b')
    s.text(68,692,'Rows: phase steps 0 through 34. Color follows a pulse.',14)
    s.text(600,128,'Label 0 crosses the seam',20,'#db9cb0')
    chosen=0;changes=[];previous=None
    for frame in track['trace']:
        p=frame['positions'][chosen]
        if p!=previous:changes.append((frame['phase_step'],p));previous=p
    for i,(tick,position) in enumerate(changes):
        y=183+i*77
        s.text(600,y,f'phase {tick:2}: cell {position:2}',20,'#f5d189')
        if i<len(changes)-1:s.text(627,y+30,'one cell left',14)
    s.text(600,515,'Every pulse takes a short journey',20,'#db9cb0')
    counts=Counter(track['trace'][-1]['steps'])
    s.text(600,556,f'{counts[2]} pulses move 2 cells; {counts[3]} pulses move 3 cells.',17)
    s.text(600,593,'Total: 34 adjacent moves in 34 phase steps.',17)
    s.text(600,630,'Each label enters its previous neighbour\'s old cell.',16)
    s.text(600,665,'13 full phase orbits restore all original labels.',17,'#f5d189')
    s.text(600,702,'Augmented period (phase + labels): 34 x 13 = 442.',15)
    s.line(40,778,1195,778,'#53617a',1)
    s.text(42,802,'Label paths preserve order: each move goes into an empty neighbouring cell.',19,'#f5d189')
    s.text(42,843,'After one phase orbit, every cell boundary has carried exactly one pulse to its left.',16)
    s.text(42,877,'Exact cell/label traces accompany the figure. Original independent arithmetic composition.',14)
    return s

if __name__=='__main__':
    result=checks();track=follow(34,13);scene=figure(track)
    payload={'study':track,'checks':result,'canvas':{'width':1240,'height':930},'shapes':scene.shapes}
    (OUT/'label-paths.json').write_text(json.dumps(payload,indent=2)+'\n',encoding='utf-8',newline='\n')
    (OUT/'label-paths.svg').write_text(scene.svg().replace('<title>One stitch, twenty-one places</title>','<title>Following the stitches</title>').replace('<desc>Thirty-four rows of thirteen pulses. Each phase change moves one pulse left by one cell, while also equalling a twenty-one-cell cyclic left rotation. A non-coprime comparison repeats rows in pairs.</desc>','<desc>Color follows thirteen labels through one 34-step phase orbit. The pattern returns while every label moves to its previous neighbour\'s initial position.</desc>'),encoding='utf-8',newline='\n')
    with (OUT/'label-paths.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.writer(f,lineterminator="\n");writer.writerow(['phase_step','label','cell','left_steps'])
        for frame in track['trace']:
            for label,position in enumerate(frame['positions']):writer.writerow([frame['phase_step'],label,position,frame['steps'][label]])
    print(json.dumps(result,sort_keys=True))
