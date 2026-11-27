"""Personal derivation check: sharpen a coherent Fourier quantization-error bound."""
from math import gcd, sin, cos, pi
from pathlib import Path
import csv
import json
from count_codec import BASE, BANK, GAIN
output = BASE / 'results'
report = json.loads((output / 'report.json').read_text(encoding='utf-8'))
rate = 8000
bins = []
for period, frequency in BANK.items():
    distinct = rate // gcd(rate, frequency)
    unoriented = distinct // gcd(distinct, 2)
    mean_bound = 1 / (unoriented * sin(pi / (2 * unoriented)))
    theta = 0 if unoriented % 2 else pi / (2 * unoriented)
    observed = sum(abs(cos(2 * pi * frequency * n / rate + theta)) for n in range(rate)) / rate
    assert abs(observed - mean_bound) < 1e-12
    # Midpoint and quarter-cell samples confirm the expected support-function shape.
    for fraction in [0, 0.125, 0.25, 0.5, 0.75, 0.875, 1]:
        value = sum(abs(cos(2 * pi * frequency * n / rate + theta + fraction * pi / unoriented)) for n in range(rate)) / rate
        assert value <= mean_bound + 1e-12
    bins.append({'period': period, 'frequency_hz': frequency, 'distinct_phases': distinct,
                 'unoriented_phases': unoriented, 'maximum_mean_absolute_cosine': mean_bound,
                 'direct_sum_residual': abs(observed - mean_bound)})
worst = max(row['maximum_mean_absolute_cosine'] for row in bins)
rows = [{'bits': row['bits'], 'observed_max_error': row['max_count_error'],
         'simple_bound': row['uniform_quantization_count_bound'],
         'sharpened_bound': worst * row['uniform_quantization_count_bound'],
         'sufficient_for_exact_rounding_in_model': worst * row['uniform_quantization_count_bound'] < 0.5,
         'empirical_exact': row['exact_histogram_roundtrips']} for row in report['quantization_sweep']]
assert next(row for row in rows if row['bits'] == 7)['sharpened_bound'] < 0.5
assert all(row['observed_max_error'] <= row['sharpened_bound'] for row in rows)
result = {'rate': rate, 'gain': GAIN, 'bins': bins, 'max_support_factor': worst, 'bounds': rows,
          'interpretation': 'Seven bits are sufficient by the sharpened ideal coherent-model bound. This is not a necessity claim for lower depths or a noise/compression guarantee.'}
(output / 'bound-analysis.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8', newline='\n')
with (output / 'quantization.csv').open('w',newline='',encoding='utf-8') as stream:
    writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n');writer.writeheader();writer.writerows(rows)
print(json.dumps({'support_factor': worst, 'bounds': rows, 'direct_formula_residual': max(b['direct_sum_residual'] for b in bins)}))
