# Where rounded pitches merge

![Exact rounded-pitch bins](results/study.png)

The [earlier chord study](../counts-in-a-chord/README.md) could recover cycle
counts because its seven declared periods had seven distinct pitches. I wanted
to know exactly where that local property breaks when the bank grows.

For the same rule, periods **176 through 181 all become 93 Hz**. A bank can
therefore distinguish period 180 from its other six chosen entries while still
merging 180 and 181 if both are admitted. An invertible encoding on a selected
bank need not be invertible on all periods.

The completed calculation and figure are accompanied by a self-contained
[explorer](explorer.html). Its exact BigInt kernel and eleven inline UI-logic
cases are checked headlessly; browser interaction/layout remain unreviewed.
The local browser tool rejected file URLs, and no alternative browser surface
or protocol workaround was used. The HTML is a companion prototype, not evidence
of a browser test.

## Exact bins

Write the calibration frequency as F = 523.25 = 2093/4. For positive integer
period p, the intended nearest-integer pitch is

    k = round(F / cube-root(p)).

A half-Hz tie would imply

    2093^3 = p * (4k + 2)^3.

The left side is odd and the right side even, so no positive integer period
lies exactly on a half-Hz boundary. The tie-breaking convention is irrelevant
to the exact real-valued rule. Floating-point implementations still deserve
separate numerical checks.

For k >= 1 the inverse inequality is

    (2093 / (4k + 2))^3 < p < (2093 / (4k - 2))^3.

Both boundaries are nonintegers, again by parity. Hence its integer interval is

    first = floor(2093^3 / (4k + 2)^3) + 1
    last  = floor(2093^3 / (4k - 2)^3).

Empty intervals represent skipped pitches. The zero-Hz bin has the same lower
bound and no upper bound. It starts at **1,146,087,295**. This mini-study produces
no audio and makes no perceptual or transmission claim about that assignment.

The maximum pitch is 523 Hz, attained at p=1. Enumerating the 524 possible
integer frequencies 0..523 with these inverse intervals yields **192 nonempty
bins**, including the infinite zero bin. All boundaries use integer arithmetic;
there is no sampling of a trillion-element array.

## Finite summaries

| Periods admitted | Distinct pitches | Largest bin in that admitted range |
| --- | --- | --- |
| 1..10 | 10 | each has one period |
| 1..100 | 79 | 119 Hz: 84..86 |
| 1..1,000 | 140 | 53 Hz: 936..990 |
| 1..10,000 | 168 | 25 Hz: 8,640..9,741 |
| 1..1,000,000 | 187 | 6 Hz: 521,661..861,072 |
| 1..1,000,000,000,000 | 192 | 0 Hz: 1,146,087,295 onward |

The final table entry is clipped to the admitted upper limit. The underlying
zero bin remains unbounded. The plotted curve joins finite integer data in
logarithmic coordinates; it does not assert a continuous rounded-period domain.

## Why the bins widen

For positive k, the real (unrounded) interval width is

    F^3 * (3k^2 + 1/4) / (k^2 - 1/4)^3,

which behaves like 3F^3 / k^4 for large k. The integer count is floor(upper)
minus floor(lower), so it differs from that real width by less than one.
The program checks this exactly with rational arithmetic for all 523 positive
frequency candidates, including empty bins. At 93 Hz the width is about 5.75
periods and the integer bin contains six. These are period counts, not an
estimate of musical or information-channel quality.

## Reproduce and inspect

Python's standard library computes the intervals, checks their complete
coverage, exports the CSV/JSON and writes an editable SVG. The optional PNG
renderer uses Windows PowerShell/System.Drawing. Node checks the BigInt kernel
and the actual inline explorer logic without loading a browser.

```powershell
python study.py
python build_explorer.py
node verify.mjs
./preview.ps1
```

- [Exact report](results/report.json): 192 nonempty boundary checks, coverage
  through one trillion, and 10,000 binary-threshold versus floating comparisons.
- [Bins through one million](results/bins.csv), [editable SVG](results/study.svg)
  and [PNG figure](results/study.png).
- [Browser-kernel/UI-logic checks](results/ui-checks.json): 10,000 JavaScript
  comparisons, exact bank/interval checks and eleven inline interaction cases.
- [Python source](study.py), [BigInt source](pitch-core.mjs),
  [explorer builder](build_explorer.py), [headless verifier](verify.mjs),
  [PNG source](preview.ps1).

Checked with Python 3.12.10, Node 24.15.0 and Windows System.Drawing. The native
figure was reviewed for legible axes, selected-bank values and the 180/181
collision markers. No service or audio process is needed or retained.

The integer derivation is distinct from the finite floating-point corroboration.
The study says nothing about oscillator noise, detuning, clock errors, musical
quality or practical channel capacity. The exact rule and a particular runtime's
floating-point cube root should not be silently substituted for one another.

## Provenance and what to return to

Original AI-assisted mathematics, programs and figures, selected for The Loom
Room. No external imagery, recordings or private session material is included.
Reuse terms have not yet been selected.

This closes the earlier pitch-collision question for this rounding rule. A
possible continuation is choosing a larger collision-free bank with explicit
spacing margins. The earlier six-effective-bit recovery question stays open.
