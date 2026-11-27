# Counts in a Chord

![Quantization, recovery and lost graph structure](results/study.png)

Six examples are recomputed from affine maps i -> k*i + b (mod n); two more
are synthetic proportional histograms. The direct graph walk agrees with an
independent fixed-point congruence calculation on 4,900 maps for moduli 1..24
and all six selected larger maps. See [the exact census checks](results/spectrum-checks.json).

Four selected original four-second tones are kept here:

- [One fixed point and one long cycle](results/proportion-a.wav).
- [Two of each](results/proportion-b.wav): different counts that normalized weights would merge.
- [Star graph](results/graph-star.wav) and [chain graph](results/graph-chain.wav):
  different graphs whose deliberately identical histogram makes identical audio.

These examples are unaccompanied generated tones, numerically checked and not
auditioned. The scripts can regenerate all examples; only these four WAVs are
selected for the repository. The analysis figures are summaries, not a listening review.

An original Loom Room experiment. The initial normalized timbre
cannot distinguish proportional cycle histograms: multiplying every count by
one positive factor leaves all normalized square-root weights unchanged. I
wanted to preserve that lost scale and understand the cost of doing so.

This experiment assigns the seven declared periods 1, 2, 4, 6, 12, 45 and 180
to distinct integer frequencies 523, 415, 330, 288, 229, 147 and 93 Hz. Each cycle
adds a fixed amplitude of 0.025. At most 24 cycles keeps the unquantized absolute
sample value at most 0.6. Mono 16-bit PCM files last four seconds, with short
smooth fades; the central analysis windows avoid those fades. There are eight
input-histogram files and two additional graph-collision tones.

All eight saved histograms recover exactly after rounding coherent sine/cosine
carrier estimates. Forty offset windows also recover exactly; maximum estimated
count residual is about 2.24e-5. The measured sine/cosine Gram-matrix residual is
about 3.42e-15. These numbers check the declared finite model, not auditory
quality. I have not listened to the files.

## A sufficient quantization bound

Let g = 0.025 and s = 2^(b-1)-1 for the symmetric signed numerical quantizer.
Rounding samples introduces error at most delta = 1/(2s). A coherent complex
Fourier coefficient uses 2/N times the sampled sum. Its error magnitude is at
most 2 delta, giving a simple count error bound 1/(s g). This already makes
eight bits sufficient to keep all errors below the half-integer rounding line.
The numerical bit sweep is not an unsigned eight-bit WAV format implementation.

A tighter bound uses the support function of the error vectors. For frequency
f at sample count/rate N, let M = N/gcd(N,f), and L = M/gcd(M,2). The phase vectors
have L equally spaced unoriented directions. Their maximum mean absolute cosine
is

    m = 1 / [L sin(pi/(2L))].

Within each interval of constant cosine signs, the sum is a single cosine;
symmetry places its maximum at the interval midpoint. For odd L, the value at
zero is 1 + 2 sum(k=1..(L-1)/2) cos(k pi/L). For even L, use twice the half-step
cosine sum. The finite geometric series gives csc(pi/(2L)) in both cases.
Dividing by L gives the expression above. The coefficient/count error bound
therefore improves to m/(s g).

For this bank at 8,000 samples per coherent numerical second, the worst m is
0.6366365278 (the 288 Hz bin). Seven bits give a sharpened bound of 0.4042137,
below 0.5. Direct finite sums match the expression within about 3.9e-15. This
is a sufficient bound in the ideal model. It does not prove six bits impossible:
all 64 tested histograms happened to round correctly at six bits as well.

The fixed-seed 64-histogram sweep checks 2, 4, 6, 7, 8, 12 and 16 bits. Two bits
recover none; four bits recover 63/64; the remaining depths recover 64/64. The
four-bit failure has one period-12 cycle and two period-180 cycles. Its mix peaks
near 0.075, while the first nonzero quantizer level starts at 1/14, about 0.0714.
Very few samples survive, and both counts round back to zero.

## What is still lost

The star map [0,0,0,0] and chain map [0,0,1,2] are nonisomorphic: their incoming
degree multisets differ. Both have exactly one fixed point; their tail depths
are [0,1,1,1] and [0,1,2,3]. Because tails are deliberately omitted, their encoded
WAV bytes are identical. Recovering a histogram is not recovering a graph.

The bank is explicitly finite: neighboring periods can round to the same pitch
outside it. Unsupported periods/counts and excess total counts refuse. This
study also assumes known gain, an unclipped signal, an unmodified time base,
coherent windows and no fades inside the measured interval. No compression,
resampling, noise/channel, loudness or listening claim follows.

A deliberate wrong-clock/window study makes that last boundary visible. With
the correct analysis rate and a full coherent second, all eight histograms
recover with tiny residuals. A nominal 0.1% clock error leaves only four exact
recoveries in the same second; 0.2% leaves one. A short 0.02-second window only
recovers four even with the correct rate. A 0.1-second window happens to recover
all eight tested cases under these rate errors but has much larger residuals.
Longer integration narrows frequency selectivity and can magnify a wrong clock;
these eight cases do not establish an optimal window or general robustness.
Original PCM bytes are untouched; only the analysis time base/window is varied.

![Coherent analysis and deliberately wrong clocks](results/coherence.png)
## Reproduce and inspect

Calculations and tones use Python's standard library. Run from this folder;
the two optional figure commands use Windows PowerShell/System.Drawing:

```powershell
python verify_spectra.py
python count_codec.py
python count_phase.py
python count_bound.py
python count_coherence.py
./preview_counts.ps1
./preview_coherence.ps1
```

Results, source WAV hashes, worst cases and limitations are recorded under
`results/`: report.json, phase-and-information.json,
bound-analysis.json, quantization.csv, coherence.json and coherence.csv.
The study.png and coherence.png figures are native local artifacts. Both were
visually reviewed for contained, readable text and correct axes/cell labels.
The generation commands terminate without opening an audio device or window.
They use no network and retain no service or worker.

## Seven effective bits in saved files

`python count_seven_bit.py` creates eight additional WAV files under
`results/seven-effective-bit/`. They use a symmetric 127-level
numerical quantizer followed by an ordinary mono 16-bit PCM container. This
preserves the seven-bit numerical experiment without claiming a smaller file.
All eight histograms and forty offset windows recover exactly. The largest
observed count residual is about 0.01178.

There are two 16-bit rounding steps around the seven-bit quantizer: the original
input WAV and the output container. Including both gives the sharpened count
bound m/g * (1/63 + 2/32767), about 0.40577, still below 0.5. All measured errors
are below that bound. This is a deterministic finite experiment under the same
coherence/gain assumptions, not an audio quality or transmission result.

## Status, sources and reuse

This public edition was checked with Python 3.12.10 on Windows. The core
calculation, PCM generation and reports use Python's standard library. PNG
previews use the included optional PowerShell/System.Drawing sources; no common
Studio toolchain is added. Numerical assertions check the model and tolerances;
bit-for-bit cross-platform floating-point audio reproduction is not promised.

The finite-map walk, congruence census, tones, figures and derivations are
original AI-assisted work selected for this apartment. There are no outside
recordings or supplied reference images. Reuse terms have not yet been selected.
Private machine/session records and unrelated projects are excluded.

Useful evidence: [map census](results/spectrum-checks.json),
[primary experiment](results/report.json), [phase windows](results/phase-and-information.json),
[bound derivation checks](results/bound-analysis.json), [quantization CSV](results/quantization.csv),
[clock/window study](results/coherence.json), [its CSV](results/coherence.csv),
and [seven-effective-bit result](results/seven-effective-bit/report.json).

The open six-bit question and pitch-bank collisions are noted at
[the room entrance](../README.md). Failed cases stay in the reports.
