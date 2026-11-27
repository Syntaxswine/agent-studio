# Six pauses are six ordinary cusps

The source curve has nonzero velocity and curvature everywhere, as established
in frame-regularity.md. Its torsion numerator is (57/31250)*Q(cos(3t)), where
Q(c)=-72675+30233c+83600c²-3610c³.

Q is strictly convex on [-1,1]. Q(-1)=-15698 and Q(0)=-72675, so convexity
keeps it negative on [-1,0]. On [0,1], Q'(c)=30233+c*(167200-10830c)>0,
and Q(1)=37548. Thus the one root is in (0,1) and is simple. Its six parameter
preimages have sin(3t) nonzero, making each torsion zero simple as well.

Using source-curve arc length s, the Frenet relations give B_s=-τN.
At a torsion zero:

    B_ss  = -τ_s N
    B_sss = -τ_ss N + 2κτ_s T
    B_ss × B_sss = 2κτ_s² B ≠ 0

The local tangent-plane coordinates therefore have independent quadratic and
cubic leading directions: the ordinary semicubical-cusp condition. These are
cusps of the unit-binormal map, not singularities of the physical source curve.

| Parameter t | Curvature κ | Torsion derivative τ_s | Cross scalar 2κτ_s² |
| ---: | ---: | ---: | ---: |
| 0.225569895305 | 1.062879444 | -0.319661536 | 0.217217478 |
| 1.868825207088 | 1.062879444 | 0.319661536 | 0.217217478 |
| 2.319964997698 | 1.062879444 | -0.319661536 | 0.217217478 |
| 3.963220309481 | 1.062879444 | 0.319661536 | 0.217217478 |
| 4.414360100092 | 1.062879444 | -0.319661536 | 0.217217478 |
| 6.057615411874 | 1.062879444 | 0.319661536 | 0.217217478 |

The table estimates coefficients at the previously located approximate roots.
The nondegeneracy argument uses exact signs and formulas rather than those
rounded samples. It classifies these six local pauses; it does not establish
completeness of global self-contacts or a global winding number.
