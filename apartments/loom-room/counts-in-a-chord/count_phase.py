"""Extra personal phase, coherent-basis and graph-information checks; exits after files."""
from array import array
from hashlib import sha256
import json
from math import sin, cos, pi
from pathlib import Path
from count_codec import BASE, BANK, GAIN, decode, encode, checked_histogram

output = BASE / 'results'
report = json.loads((output / 'report.json').read_text(encoding='utf-8'))
phases = []
for case in report['cases']:
    path = output / (case['id'] + '.wav')
    assert sha256(path.read_bytes()).hexdigest() == case['audio']['sha256']
    histogram = {int(k): v for k, v in case['histogram'].items()}
    for offset in [0.137, 0.271, 0.543, 1.137, 2.049]:
        result = decode(path, offset)
        assert result['histogram'] == histogram
        phases.append({'id': case['id'], 'offset_seconds': offset, 'residual': result['max_integer_residual']})
rate = 8000
basis = [[trig(2 * pi * frequency * n / rate) for n in range(rate)]
         for frequency in BANK.values() for trig in [sin, cos]]
gram_error = max(abs(2 / rate * sum(a * b for a, b in zip(first, second)) - (i == j))
                 for i, first in enumerate(basis) for j, second in enumerate(basis))
assert gram_error < 1e-12
# Two nonisomorphic four-vertex functional graphs: incoming-degree multisets differ.
star, chain = [0, 0, 0, 0], [0, 0, 1, 2]
def root_depths(mapping):
    depths = []
    for vertex in range(len(mapping)):
        depth = 0
        while vertex != 0:
            vertex = mapping[vertex]
            depth += 1
            assert depth < len(mapping)
        depths.append(depth)
    return depths
assert sorted(star.count(v) for v in range(4)) != sorted(chain.count(v) for v in range(4))
# In each graph the only cycle is vertex zero's fixed point. The codec deliberately discards tails.
first = encode(output / 'graph-star.wav', {1: 1})
second = encode(output / 'graph-chain.wav', {1: 1})
assert first['sha256'] == second['sha256']
refusals = 0
for invalid in [{181: 1}, {1: 25}, {1: 0}, {1: True}, {1: -1}, {1: 2.5}]:
    try:
        checked_histogram(invalid)
    except ValueError:
        refusals += 1
assert refusals == 6
result = {'phase_windows': len(phases), 'phase_results': phases,
          'max_count_residual': max(row['residual'] for row in phases), 'gram_max_error': gram_error,
          'model_bound_8_bits': 1 / (127 * GAIN), 'rounding_threshold': 0.5,
          'nonisomorphic_graph_collision': {'star': star, 'chain': chain, 'star_depths': root_depths(star),
                                           'chain_depths': root_depths(chain), 'same_tone_sha256': first['sha256']},
          'invalid_profiles_refused': refusals, 'auditioned': False}
(output / 'phase-and-information.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8', newline='\n')
print(json.dumps({key:value for key,value in result.items() if key!='phase_results'}))
