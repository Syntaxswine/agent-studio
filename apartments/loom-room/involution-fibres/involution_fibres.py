"""Original finite computations for reflection folds of modular involutions.
No external dependencies, network, game payload or random source.
"""
from collections import Counter, defaultdict
from math import gcd
from pathlib import Path
import json
import sys


def crt(parts):
    value, modulus = 0, 1
    for residue, mod in parts:
        if mod == 1:
            continue
        assert gcd(modulus, mod) == 1
        step = ((residue - value) * pow(modulus, -1, mod)) % mod
        value += modulus * step
        modulus *= mod
    return value % modulus


def involution_for(n, u, v):
    """Construct an involution with gcd(a-1,n)=u and gcd(a+1,n)=v."""
    power = n & -n
    assert power >= 8 and gcd(u, v) == 2
    up, vp = u & -u, v & -v
    if up == power:
        residue = 1
    elif vp == power:
        residue = power - 1
    elif up == power // 2:
        residue = 1 + power // 2
    else:
        assert vp == power // 2
        residue = power // 2 - 1
    a = crt([(residue, power), (1, u // up), (-1, v // vp)])
    assert 0 <= a < n and gcd(a, n) == 1 and a*a % n == 1
    assert (gcd(a-1, n), gcd(a+1, n)) == (u, v)
    return a


def cycle_table(successor, weights=None):
    """Direct complete cycle enumeration, independent of the gcd formula."""
    seen = bytearray(len(successor))
    counts = Counter()
    for start in range(len(successor)):
        if seen[start]:
            continue
        current, length = start, 0
        weight = weights[start] if weights is not None else 1
        while not seen[current]:
            seen[current] = 1
            if weights is not None:
                assert weights[current] == weight
            length += 1
            current = successor[current]
        assert current == start  # every map checked here is a permutation
        counts[(weight, length)] += 1
    return tuple((weight, length, count) for (weight, length), count in sorted(counts.items()))


def direct(n, a):
    raw = [(a*j) % n for j in range(n)]
    folded = [min(raw[j], (-raw[j]) % n) for j in range(n//2+1)]
    weights = [1 if 2*j % n == 0 else 2 for j in range(n//2+1)]
    return cycle_table(raw), cycle_table(folded, weights)


def formula(n, a):
    assert gcd(a, n) == 1 and a*a % n == 1
    t, u, v = gcd(2, n), gcd(a-1, n), gcd(a+1, n)
    quotient = [(1, 1, t), (2, 1, (u+v-2*t)//2), (2, 2, (n-u-v+t)//4)]
    raw = [(1, 1, u), (1, 2, (n-u)//2)]
    return tuple(x for x in raw if x[2]), tuple(x for x in quotient if x[2])


def compute():
    checked, states, max_lifts, first_four = 0, 0, 0, None
    sharp_classes = []
    histogram = Counter()
    for n in range(2, 1025):
        groups = defaultdict(set)
        witnesses = defaultdict(list)
        for a in range(n):
            if a*a % n != 1:
                continue
            assert gcd(a, n) == 1
            got, expected = direct(n, a), formula(n, a)
            assert got == expected
            raw, quotient = got
            groups[quotient].add(raw)
            witnesses[quotient].append({'a':a,'gcd_minus':gcd(a-1,n),'gcd_plus':gcd(a+1,n)})
            checked += 1
            states += n + n//2 + 1
        for quotient, lifts in groups.items():
            amount = len(lifts)
            assert amount <= 4
            if n % 8 != 0:
                assert amount <= 2
            histogram[amount] += 1
            max_lifts = max(max_lifts, amount)
            if amount == 4:
                sharp_classes.append({'modulus':n,'weighted_quotient_cycles':quotient,'fixed_sum':sum((witnesses[quotient][0][k] for k in ['gcd_minus','gcd_plus'])),'multipliers':witnesses[quotient]})
                if first_four is None:
                    first_four = n
    family = []
    family_states = 0
    for m in range(3, 32, 2):
        n = 4*m*(m-1)*(m-2)
        pairs = [(2*(m-2), 2*m*(m-1)), (2*m*(m-2), 4*(m-1))]
        rows = []
        for u, v in pairs:
            for u, v in [(u, v), (v, u)]:
                a = involution_for(n, u, v)
                raw, quotient = direct(n, a)
                assert (raw, quotient) == formula(n, a)
                rows.append({'a':a, 'fixed_states':u, 'raw_cycles':raw, 'weighted_quotient_cycles':quotient})
                family_states += n + n//2 + 1
        assert len({x['fixed_states'] for x in rows}) == 4
        assert len({tuple(x['weighted_quotient_cycles']) for x in rows}) == 1
        assert len({tuple(x['raw_cycles']) for x in rows}) == 4
        family.append({'m':m, 'modulus':n, 'fixed_sum':2*m*m-4, 'multipliers':rows})
    return {'scope':'unit involutions only; finite checks support, not replace, the proof',
            'exhaustive':{'modulus_range':[2,1024], 'maps':checked, 'states':states,
                          'weighted_class_lift_histogram':dict(sorted(histogram.items())),
                          'maximum_raw_lifts':max_lifts, 'first_four_modulus':first_four},
            'family':family, 'family_states':family_states, 'sharp_classes_through_1024':sharp_classes}


def serialized():
    return json.dumps(compute(), indent=2, sort_keys=True) + '\n'


if __name__ == '__main__':
    target = Path(__file__).parent/'outputs'/'involution-fibres.json'
    text = serialized()
    if sys.argv[1:] == ['--check']:
        assert target.read_text(encoding='utf-8') == text
        print('Exact involution dataset reproduced; no writes.')
    elif not sys.argv[1:]:
        target.write_text(text, encoding='utf-8', newline='\n')
        print('Wrote original involution dataset.')
    else:
        raise SystemExit('Use no argument to generate, or --check for read-only verification.')
