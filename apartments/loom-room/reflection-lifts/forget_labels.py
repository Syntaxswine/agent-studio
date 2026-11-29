"""When cycle histograms forget labels: exact cyclic-multiplier graph study.

Original independent continuation of Reflection lifts. Selected public edition.
Standard library; no external reference payload or runtime.
"""
from collections import Counter, defaultdict
from math import gcd
from itertools import product, permutations
from pathlib import Path
import json
from study import analyse, hist

OUT=Path(__file__).parent/'outputs'

def graph_signature(successor):
    """Canonical unlabelled functional graph, including complete incoming trees."""
    info=analyse(successor)
    incoming=[[] for _ in successor]
    for node,target in enumerate(successor):incoming[target].append(node)
    trees={}
    def tree(node):
        if node not in trees:
            trees[node]=tuple(sorted(tree(child) for child in incoming[node] if info['depth'][child]>0))
        return trees[node]
    components=[]
    for cycle in info['cycles']:
        sequence=tuple(tree(node) for node in cycle)
        components.append(min(sequence[k:]+sequence[:k] for k in range(len(sequence))))
    return tuple(sorted(components))

def describe(n,a):
    a%=n;successor=[a*j%n for j in range(n)];info=analyse(successor)
    periods=hist(info['cycles']);periodic=sum(period*count for period,count in periods.items())
    depths=Counter(info['depth']);one_step=depths[1]
    assert (periodic+one_step)%periodic==0
    inferred_kernel=(periodic+one_step)//periodic
    assert inferred_kernel==gcd(n,a)
    nil=n//periodic;expected_depths={0:periodic};previous=1;power=inferred_kernel;k=1
    while previous<nil:
        killed=gcd(power,nil);expected_depths[k]=periodic*(killed-previous)
        assert killed>previous
        previous=killed;power*=inferred_kernel;k+=1
    assert dict(sorted(depths.items()))==expected_depths
    return {'n':n,'multiplier':a,'successor':successor,'periods':periods,
            'periodic_states':periodic,'depths':dict(sorted(depths.items())),
            'one_step_states':one_step,'kernel_size':inferred_kernel,
            'signature':graph_signature(successor)}

def conjugacy(n,a,b):
    """Explicit whole-graph relabelling for matching (N, periods, D1)."""
    left,right=describe(n,a),describe(n,b)
    assert left['periods']==right['periods']
    assert left['one_step_states']==right['one_step_states']
    d=left['kernel_size'];assert d==right['kernel_size']
    periodic=left['periodic_states'];nil=n//periodic
    assert nil*periodic==n and gcd(nil,periodic)==1
    if nil==1:
        nil_map=[0]
    else:
        # gcd(a,nil)=d guarantees a=d*u mod nil for a unit u; same for b.
        unit_a=next(u for u in range(1,nil+1) if gcd(u,nil)==1 and d*u%nil==a%nil)
        unit_b=next(u for u in range(1,nil+1) if gcd(u,nil)==1 and d*u%nil==b%nil)
        ratio=unit_b*pow(unit_a,-1,nil)%nil
        depth=analyse([a*j%nil for j in range(nil)])['depth']
        nil_map=[pow(ratio,-depth[j],nil)*j%nil for j in range(nil)]
        assert sorted(nil_map)==list(range(nil))
        assert all(nil_map[a*j%nil]==b*nil_map[j]%nil for j in range(nil))
    unit_maps=[]
    for multiplier in [a,b]:
        cycles=analyse([multiplier*j%periodic for j in range(periodic)])['cycles']
        grouped=defaultdict(list)
        for cycle in cycles:grouped[len(cycle)].append(cycle)
        unit_maps.append(grouped)
    periodic_map={}
    for length,cycles in unit_maps[0].items():
        assert len(cycles)==len(unit_maps[1][length])
        for old,new in zip(cycles,unit_maps[1][length]):periodic_map.update(zip(old,new))
    def crt(v0,vm):
        if periodic==1:return v0
        return (v0+nil*((vm-v0)*pow(nil,-1,periodic)%periodic))%n
    mapping=[crt(nil_map[j%nil],periodic_map[j%periodic]) for j in range(n)]
    assert sorted(mapping)==list(range(n))
    assert all(mapping[a*j%n]==b*mapping[j]%n for j in range(n))
    return {'n':n,'from_multiplier':a%n,'to_multiplier':b%n,'nilpotent_modulus':nil,
            'periodic_modulus':periodic,'mapping':mapping,'all_edges_verified':True}

def check_graph_canonicalizer():
    cases=0;classes={}
    for n in range(1,5):
        forward={};backward={}
        for successor in product(range(n),repeat=n):
            candidates=[]
            for mapping in permutations(range(n)):
                renamed=[None]*n
                for j in range(n):renamed[mapping[j]]=mapping[successor[j]]
                candidates.append(tuple(renamed))
            brute=min(candidates);signature=graph_signature(successor)
            if signature in forward:assert forward[signature]==brute
            if brute in backward:assert backward[brute]==signature
            forward[signature]=brute;backward[brute]=signature;cases+=1
        classes[n]=len(forward)
    return {'all_functional_maps_through_n4':cases,'unlabelled_classes':classes,
            'independent_permutation_enumeration_agrees':True}

def noncyclic_boundary():
    # Linear maps on the SAME four-bit vector space, not cyclic multiplication.
    first=[(j&7)>>1 for j in range(16)]             # nilpotent blocks 3+1
    second=[((j&2)>>1)|((j&8)>>1) for j in range(16)] # blocks 2+2
    rows=[]
    for successor in [first,second]:
        info=analyse(successor)
        rows.append({'successor':successor,'periods':hist(info['cycles']),
                     'depths':dict(sorted(Counter(info['depth']).items()))})
    assert rows[0]['periods']==rows[1]['periods']=={1:1}
    assert rows[0]['depths'][1]==rows[1]['depths'][1]==3
    assert rows[0]['depths']!=rows[1]['depths']
    assert graph_signature(first)!=graph_signature(second)
    return {'group':'four-bit vector space over the two-element field',
            'linear_nilpotent_block_sizes':[[3,1],[2,2]],'maps':rows,
            'same_period_histogram_and_depth_one_but_different_graphs':True}

def checks(limit=192):
    cases=states=classes=ambiguous_histograms=bijections=0
    first_ambiguity=None
    for n in range(2,limit+1):
        complete={};histograms=defaultdict(list);signatures=set()
        for a in range(n):
            result=describe(n,a);cases+=1;states+=n
            periods=tuple(result['periods'].items());key=(periods,result['one_step_states'])
            signature=result['signature'];signatures.add(signature)
            if key in complete:
                original=complete[key]
                assert original['signature']==signature
                conjugacy(n,original['multiplier'],a);bijections+=1
            else:complete[key]=result
            histograms[periods].append(result)
        assert len(signatures)==len(complete);classes+=len(complete)
        for group in histograms.values():
            shapes={r['signature'] for r in group}
            if len(shapes)>1:
                ambiguous_histograms+=1
                if first_ambiguity is None:
                    left=group[0];right=next(r for r in group if r['signature']!=left['signature'])
                    first_ambiguity={'n':n,'multipliers':[left['multiplier'],right['multiplier']],
                                     'periods':left['periods'],'one_step_counts':[left['one_step_states'],right['one_step_states']]}
    return {'maximum_n':limit,'maps_checked':cases,'states_checked':states,
            'complete_unlabelled_graph_classes':classes,'histogram_classes_hiding_different_graphs':ambiguous_histograms,
            'explicit_nonidentity_parameter_conjugacies':bijections,'first_histogram_ambiguity':first_ambiguity,
            'classification_by_n_period_histogram_and_depth_one_verified':True}

if __name__=='__main__':
    OUT.mkdir(exist_ok=True)
    result=checks();examples=[describe(8,a) for a in [2,4,6]]
    # Signatures are retained exactly as nested JSON arrays; no hash substitutes for them.
    payload={'checks':result,'canonicalizer_check':check_graph_canonicalizer(),'noncyclic_boundary':noncyclic_boundary(),'examples':examples,'bijections':[conjugacy(8,2,6),conjugacy(24,2,14),conjugacy(35,2,18)]}
    (OUT/'forget-labels.json').write_text(json.dumps(payload,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(result,sort_keys=True))
    for entry in payload['bijections']:print(json.dumps(entry,sort_keys=True))
