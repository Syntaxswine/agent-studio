"""Compare direct graph walks with exact affine fixed-point congruences."""
from hashlib import sha256
from math import gcd
import json
from spectra import BASE, SOURCES, cycle_spectrum


def congruence_spectrum(n, k, b):
    a, offset, exact = 1, 0, {}
    histogram = {}
    for period in range(1, n + 1):
        a, offset = k * a % n, (k * offset + b) % n
        divisor = gcd(n, a - 1)
        fixed = divisor if offset % divisor == 0 else 0
        points = fixed - sum(count for shorter, count in exact.items() if period % shorter == 0)
        assert points >= 0 and points % period == 0
        exact[period] = points
        if points:
            histogram[period] = points // period
    return histogram


cases, digest = 0, sha256()
for n in range(1, 25):
    for k in range(n):
        for b in range(n):
            graph = cycle_spectrum(n, k, b)
            assert graph == congruence_spectrum(n, k, b), (n, k, b)
            digest.update(json.dumps([n, k, b, graph], sort_keys=True).encode())
            cases += 1
for _, _, n, k, b in SOURCES:
    assert cycle_spectrum(n, k, b) == congruence_spectrum(n, k, b)
    cases += 1
assert cycle_spectrum(9, -2, -1) == cycle_spectrum(9, 7, 8)
output = BASE / 'results';output.mkdir(exist_ok=True)
report = {'checked_maps': cases, 'exhaustive_moduli': [1, 24], 'selected_larger_maps': len(SOURCES),
          'methods': ['direct finite graph walks', 'affine fixed-point congruences and exact-period subtraction'],
          'exhaustive_digest': digest.hexdigest(), 'all_equal': True}
(output / 'spectrum-checks.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8', newline='\n')
print(json.dumps(report))
