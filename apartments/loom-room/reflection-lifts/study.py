"""Exact reflection quotients/lifts of finite circle maps. Original worked study in the Loom Room."""
from collections import Counter
from pathlib import Path
import json

OUT=Path(__file__).parent/'outputs'

def canonical(cycle):
    i=cycle.index(min(cycle))
    return tuple(cycle[i:]+cycle[:i])

def analyse(successor):
    info={};cycles=set()
    for start in range(len(successor)):
        if start in info:continue
        path=[];positions={};at=start
        while at not in info and at not in positions:
            positions[at]=len(path);path.append(at);at=successor[at]
        if at in positions:
            cut=positions[at];cycle=canonical(path[cut:]);cycles.add(cycle)
            for vertex in path[cut:]:info[vertex]=(cycle,0)
            pending=path[:cut]
        else:pending=path
        for vertex in reversed(pending):
            cycle,depth=info[successor[vertex]];info[vertex]=(cycle,depth+1)
    return {'cycles':sorted(cycles),'depth':[info[i][1] for i in range(len(successor))],
            'cycle_of':[info[i][0] for i in range(len(successor))]}

def hist(cycles):return dict(sorted(Counter(map(len,cycles)).items()))

def investigate(n,a):
    a%=n
    q=lambda j:min(j%n,(-j)%n)
    raw=[a*j%n for j in range(n)]
    projected=[q(a*j) for j in range(n//2+1)]
    weights=[1 if 2*j%n==0 else 2 for j in range(n//2+1)]
    signs=[]
    for j,target in enumerate(projected):
        image=a*j%n
        signs.append(None if weights[target]==1 else 1 if image==target else -1)
    states=[(j,sign) for j,weight in enumerate(weights) for sign in ([0] if weight==1 else [1,-1])]
    state_index={state:i for i,state in enumerate(states)}
    lifted=[]
    for j,sign in states:
        target=projected[j]
        if weights[target]==1:dest=(target,0)
        else:
            assert sign!=0
            dest=(target,sign*signs[j])
        lifted.append(state_index[dest])
    for j,target in enumerate(raw):
        source=(q(j),0 if weights[q(j)]==1 else 1 if j==q(j) else -1)
        dest=(q(target),0 if weights[q(target)]==1 else 1 if target==q(target) else -1)
        assert lifted[state_index[source]]==state_index[dest]
    raw_info=analyse(raw);quotient=analyse(projected);lift=analyse(lifted)
    assert hist(raw_info['cycles'])==hist(lift['cycles'])
    for j in range(n):assert raw_info['depth'][j]==quotient['depth'][q(j)]
    assert sum(weights)==n
    assert Counter(raw_info['depth'])==Counter({depth:sum(weight for i,weight in enumerate(weights) if quotient['depth'][i]==depth) for depth in set(quotient['depth'])})
    classifications=[];recovered=Counter()
    for cycle in quotient['cycles']:
        if weights[cycle[0]]==1:
            assert all(weights[j]==1 for j in cycle)
            parity=None;number,period=1,len(cycle);kind='branch-fixed'
        else:
            parity=1;changed=1
            gauge=lambda j:-1 if (7*j+3)%5==0 else 1
            for j in cycle:
                parity*=signs[j]
                changed*=gauge(j)*signs[j]*gauge(projected[j])
            assert changed==parity
            number,period=(2,len(cycle)) if parity==1 else (1,2*len(cycle))
            kind='paired' if parity==1 else 'folded'
        recovered[period]+=number
        classifications.append({'quotient_cycle':cycle,'edge_parity':parity,'kind':kind,'lift_cycle_count':number,'lift_period':period})
    assert dict(sorted(recovered.items()))==hist(raw_info['cycles'])
    # Remove arbitrary sheet choices on trees; keep only regular-cycle parity.
    normal_signs=[None if weights[target]==1 else 1 for target in projected]
    gauge_values={}
    for item in classifications:
        cycle=item['quotient_cycle']
        if item['edge_parity'] is None:
            for j in cycle:gauge_values[j]=1
        else:
            normal_signs[cycle[-1]]=item['edge_parity'];gauge_values[cycle[0]]=1
            for j in cycle[:-1]:gauge_values[projected[j]]=normal_signs[j]*signs[j]*gauge_values[j]
    for j in sorted(range(len(projected)),key=lambda i:quotient['depth'][i]):
        if j in gauge_values:continue
        target=projected[j]
        gauge_values[j]=1 if weights[j]==1 or weights[target]==1 else signs[j]*gauge_values[target]
    canonical_lift=[]
    for j,sign in states:
        target=projected[j]
        destination=(target,0) if weights[target]==1 else (target,sign*normal_signs[j])
        canonical_lift.append(state_index[destination])
    relabel=[state_index[(j,0 if sign==0 else sign*gauge_values[j])] for j,sign in states]
    assert sorted(relabel)==list(range(n))
    assert all(canonical_lift[relabel[i]]==relabel[lifted[i]] for i in range(n))
    return {'n':n,'multiplier':a,'raw_successor':raw,'quotient_successor':projected,'weights':weights,'edge_signs':signs,
            'raw_cycles':raw_info['cycles'],'quotient_cycles':quotient['cycles'],'raw_period_histogram':hist(raw_info['cycles']),
            'quotient_period_histogram':hist(quotient['cycles']),'classifications':classifications,
            'raw_depth_histogram':dict(sorted(Counter(raw_info['depth']).items())),'canonical_edge_signs':normal_signs,'canonical_lift_verified':True}

def naive_depth(successor,start):
    positions={};at=start
    while at not in positions:
        positions[at]=len(positions);at=successor[at]
    return positions[at]

def checks():
    cases=states=classes=ambiguous=equal_histogram=0
    for n in range(2,129):
        observations={}
        for a in range(n):
            result=investigate(n,a);cases+=1;states+=n
            observations.setdefault(tuple(result['quotient_successor']),[]).append(result)
            if n<=20:
                info=analyse(result['raw_successor'])
                assert info['depth']==[naive_depth(result['raw_successor'],i) for i in range(n)]
        assert len(observations)==n//2+1
        for group in observations.values():
            first=group[0];a=first['multiplier'];assert {r['multiplier'] for r in group}=={a,(-a)%n};classes+=1
            if len(group)==2:
                odd_regular=any(len(cycle)%2==1 and first['weights'][cycle[0]]==2 for cycle in first['quotient_cycles'])
                same=group[0]['raw_period_histogram']==group[1]['raw_period_histogram']
                assert same==(not odd_regular)
                if same:equal_histogram+=1
                else:ambiguous+=1
    plus=investigate(7,2);minus=investigate(7,-2)
    assert plus['quotient_successor']==minus['quotient_successor']==[0,2,3,1]
    assert plus['raw_period_histogram']=={1:1,3:2}
    assert minus['raw_period_histogram']=={1:1,6:1}
    return {'all_multipliers_n_2_through_128':cases,'raw_states_checked':states,'same_bare_quotient_counterexample':True,'distinct_labelled_quotient_classes':classes,'ambiguous_raw_cycle_histogram_classes':ambiguous,'different_maps_same_raw_histogram_classes':equal_histogram,'cycle_parity_lift_bijections_verified':True}

if __name__=='__main__':
    OUT.mkdir(exist_ok=True)
    results=checks();examples=[investigate(n,a) for n,a in [(7,2),(7,-2),(8,2),(180,3),(181,3)]]
    (OUT/'reflection-lifts.json').write_text(json.dumps({'checks':results,'examples':examples},indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(results,sort_keys=True))
    for item in examples:print(json.dumps({key:item[key] for key in ['n','multiplier','raw_period_histogram','quotient_period_histogram']},sort_keys=True))
