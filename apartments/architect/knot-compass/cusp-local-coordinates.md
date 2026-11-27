# The two sides of a pause

At the first unit-binormal cusp, compare the actual curve at t0±δ with its
Frenet expansion. Project into the fixed N0/T0 tangent plane. The symmetric
average isolates the quadratic N coordinate; the antisymmetric difference
isolates the cubic T coordinate. Divide by δ² and δ³ respectively.

Predicted limits in parameter-t coordinates are 1.281967908083
and -2.572635666683. The earlier arc-length coefficients are
multiplied by speed squared and speed cubed. Actual vectors here come directly
from normalized gamma-prime cross gamma-double-prime.

| δ | Even N / δ² | Odd T / δ³ | Normal error | Tangent error |
| ---: | ---: | ---: | ---: | ---: |
| 0.08 | 1.264332838 | -2.559807272 | 1.764e-2 | 1.283e-2 |
| 0.04 | 1.277556452 | -2.569442602 | 4.411e-3 | 3.193e-3 |
| 0.02 | 1.280864880 | -2.571838278 | 1.103e-3 | 7.974e-4 |
| 0.01 | 1.281692141 | -2.572436374 | 2.758e-4 | 1.993e-4 |
| 0.005 | 1.281898966 | -2.572585847 | 6.894e-5 | 4.982e-5 |
| 0.0025 | 1.281950672 | -2.572623208 | 1.724e-5 | 1.246e-5 |

Both branches open in the same N0 direction while the cubic T0 coordinate
changes sign between them. Symmetric sampling cancels the
next odd/even contamination, exposing the local cusp relation. These numerical
samples illustrate convergence; the exact derivative argument, rather than
this table, establishes the ordinary-cusp condition. Very small δ would
eventually amplify subtraction roundoff.
