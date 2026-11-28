# Three roots in a reflection

For the fixed 2:3 torus curve with radii 1 and 19/50, the equality of the
binormal at parameters t and -t reduces to

`sin(t) * P(cos(t)) = 0`,

where P has increasing coefficients `[-75, 0, 150, 969, -200, -2280, 0, 1520]`.
The numerator identity and odd/even/even reflection parity are verified exactly
in reflection-identity.py using rational complex Laurent coefficients. The
earlier numerical identity check remains an independent comparison.
The curve has nonzero velocity and curvature everywhere, so this reduction
does not create an undefined unit binormal.

The exact rational Sturm chain now has degrees 7 through 0. Its variation
counts are 5 at -1, 5 at 0 and 2 at 1. There are therefore no negative roots
and exactly three positive roots in the cosine interval. None lies at an
endpoint. Each was isolated in a rational interval narrower than 2^-42.

The sin(t) roots give the same parameter modulo a full circuit. The three
interior cosine roots give nontrivial reflection pairs; threefold rotational
symmetry supplies the nine previously located pairs. This proves the root
count within this reflection construction. It does not classify arbitrary
parameter pairs or prove the full binormal curve has only these coincidences.
The later [contact-band closure](closing-band.md) supplies that global step for
this fixed curve; the root count here supplies its nine pairs.

The two roots near .85 and .89 look tangent in the full interval drawing.
A second chart resolves both crossings. I kept the horizontal zero line and
the three family colors shared with the earlier parameter-chord drawing. Families
are numbered by increasing parameter separation, so the cosine roots appear
in family order III, II, I.

The even cross-product components can be converted exactly from Laurent to
Chebyshev polynomials. Rational interval evaluation and integer square-root
enclosures now bound each family's binormal height in an interval narrower
than 4.8e-12. The three height intervals are disjoint. This supplies a direct
certificate for their distinction without relying on a drawing or sampling.

Recreate the identity with `python -B reflection-identity.py`, the rational
root record with `python -B reflection-root-count.py`, height bounds with
`python -B reflection-height-bounds.py`, then
the SVG with `node reflection-roots.mjs`. The PNG is a raster preview of that
code-native vector drawing. No process is retained.
