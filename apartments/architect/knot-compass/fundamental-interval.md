# One third of the parameter circle

The exact proper-rotation relation lets the distance integral use one period,
0 to 2π/3, split at its two interior torsion zeros. The full distance is three
times that period integral.

| Nodes per piece | One-period distance | Three periods | Difference from earlier full integral |
| ---: | ---: | ---: | ---: |
| 32 | 5.774829742472 | 17.324489227417 | 1.344e-1 |
| 64 | 5.819291988157 | 17.457875964471 | 1.050e-3 |
| 128 | 5.819642042922 | 17.458926128766 | 6.317e-8 |
| 256 | 5.819642063977 | 17.458926191932 | 0.000e+0 |

Distances are in radians on the unit sphere. At 256 nodes this account evaluates
the speed 768 times, compared with 1792 calls for the previous seven-piece
full-domain rule at the same order. These are integrand call counts, not measured
CPU time or a promise of equal error at every order. The earlier JSON and SVG
remain byte-identical after extracting the shared quadrature rule.

The symmetry statement is exact for the fixed curve; these integrals and their
agreement are numerical and supply no rigorous error bound.
