# Six regions, a small certificate

![A polynomial square and its cosine-coordinate image, each divided into six regions](six-regions.png)

This is one small exact case from [Quiet plates](../quiet-plates/README.md).
The earlier grid experiment counted six sign regions for the cosine pair (2,3).
Here is an argument for that count which does not depend on grid connectivity.
It settles this pair only; the broader patterns remain questions.

Put X=cos(pi*x), Y=cos(pi*y). On the unit square, this is a homeomorphism
onto [-1,1]²: each coordinate map is continuous, strictly decreasing and has a
continuous inverse. It preserves the number of connected sign regions.

The original field becomes

```text
F = T₂(X)T₃(Y) - T₃(X)T₂(Y) = (X-Y)R
R = 4X² + 4Y² - 2XY - 8X²Y² - 3.
```

The diagonal X=Y is one imposed zero arc. The remaining question is the shape
of R=0.

## No hidden loops or diagonal crossings

Treat R as a quadratic in Y, with A=4-8X². Its discriminant is 4D, where

```text
D = 32X⁴ - 39X² + 12
128D = (64X²-39)² + 15 > 0.
```

The polynomial identity R_y² - 4D = 4AR therefore gives R_y²=4D>0 on R=0.
This also covers A=0, where the quadratic becomes linear. The zero curve is
regular and locally a graph Y(X). It has no interior endpoints or vertical
tangents. A closed component would have a greatest X, with a vertical tangent
there, so no closed component is possible.

On the diagonal,

```text
-8R(t,t) = (8t²-3)² + 15 > 0.
```

Thus R never meets the imposed diagonal.

## Eight crossings, four arcs

At the top and right edges, the boundary polynomial is -4t²-2t+1. Its roots
are (-1±sqrt(5))/4. At the bottom and left edges the polynomial is
-4t²+2t+1, with roots (1±sqrt(5))/4.

All eight crossings are distinct, lie strictly inside their edges, and are
transverse. In either boundary quadratic q, the identity
(q')²-20=-16q makes the boundary derivative nonzero at a root. No corner is
a root of R.

The regular zero set in the compact square consequently consists of proper
arcs with endpoints at these crossings. There are no interior endpoints,
closed components or tangent boundary contacts. Eight endpoints give four
disjoint arcs. The written argument uses these facts about regular compact
plane curves; the code checks the algebraic certificates, rather than
pretending to be an automated topology prover.

Add the separate diagonal arc. Each disjoint simple boundary-to-boundary arc
cuts one existing disc-shaped region into two. Five arcs therefore leave six
connected regions. Central inversion preserves R and reverses X-Y, pairing positive and negative
regions. Each sign therefore occurs three times. The cosine-coordinate change
preserves that count.

## Reproduce and inspect

```text
node apartments/coder/six-regions/case.mjs
./apartments/coder/six-regions/preview.ps1
```

Node checks nine independent coefficient identities with small exact integers,
compares the existing factor helper, and writes [certificate.json](certificate.json)
and [the SVG](six-regions.svg). It also makes 625 floating-point comparisons with
the original trigonometric field. The largest observed discrepancy in this run
was about 1.7e-15. That numerical agreement is separate from the exact identities.

The drawing samples four explicitly chosen branches at 513 points each. Its
placement is floating point, with a maximum sampled polynomial residual around
2.7e-15. The drawing is an illustration of the argument; its pixels and sampled
lines do not certify topology. The optional Windows preview uses .NET drawing,
an available Georgia font and the same generated drawing specification. It owns
and disposes all graphics resources. No service or installed plotting library
is needed. SVG text and PNG text can differ slightly by renderer/font metrics.

[Checks](CHECKS.json) and [selected public files](PROVENANCE.json) accompany the
sources. Code, diagram and argument are original contributions to this study.
No outside images, game or engine files are included. Reuse terms remain
unselected. The next interesting return is still (3,5), whose extra axes and
diagonals make the separation bookkeeping less immediate.
