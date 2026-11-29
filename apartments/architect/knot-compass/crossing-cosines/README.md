# Cosines at the nine crossings

For the fixed torus curve with radii 1 and 19/50 and modes 2:3, each of the
[nine classified binormal contacts](../closing-band.md) has a strictly positive
acute crossing angle. The three base families have the following **certified
cosines**; proper rotations repeat each family three times.

| Family, in increasing cos(t) | Lower acute-line cosine | Upper acute-line cosine |
| --- | ---: | ---: |
| 1 | 0.1289035045007574872954 | 0.1289035045532537830344 |
| 2 | 0.9777265372918243589942 | 0.9777265372927571433151 |
| 3 | 0.9708700306549771479966 | 0.9708700306561289483225 |

These are outward bounds, not rounded point estimates. The
[certificate](certificate.json) retains exact rational endpoints for the root
boxes, velocity fraction, oriented cosine, acute-line cosine and sine squared.
It does not compute or certify degree-rounded angle values. The distinction
between an oriented velocity pair and two unoriented tangent lines matters here.

Run with Python 3.12 or later and only the standard library:

```sh
python -B crossing_certificate.py
python -B check_edition.py
```

The first command derives the identities from the original curve and recomputes
the root counts and interval bounds. The second replays the saved output in a
disposable copy under normal and optimized Python, checks this table and exercises
four failure inputs. It writes [verification.json](verification.json). Regression
tests support reproducibility; the continuous argument below is also required.

Write r(t)=((1+a cos(3t)) cos(2t), (1+a cos(3t)) sin(2t), a sin(3t)), with a=19/50.
Set C=r' cross r'', D=C dot C, V=r' dot r' and T=C dot r'''. The
[exact Laurent source](curve_laurent.py), copied unchanged from the
[length proof](../length-proof/README.md), uses Gaussian rational coefficients.
For B=C/sqrt(D), put E=2D C'−C D'. The new program verifies the full identity

```text
B' = E / (2 D^(3/2)),       E dot E = 4 D T^2 V.
```

Reflection gives B(−t)=R B(t), R=diag(−1,1,1). If w=B'(t)=(a_x,b,c), then
B'(−t)=−R w=(a_x,−b,−c). Their speeds are equal. With q=a_x^2/(w dot w),

```text
oriented velocity cosine = 2q−1
acute tangent-line cosine = abs(2q−1)
sine squared              = 4q(1−q).
```

Use u=cos(t), v=cos(3t)=4u^3−3u and k=57/625. To avoid confusing two earlier
uses of P, call the reflection polynomial F and the scalar triple product T:

```text
F(u) = −75 + 150u^2 + 969u^3 − 200u^4 − 2280u^5 + 1520u^7
C_x(t) = k sin(t) F(u).
```

At a contact root F(u)=0, exact differentiation gives
C_x'=−k(1−u^2)F'(u). Normalization then gives a_x=C_x'/sqrt(D), since C_x=0.
The full E_x identity is checked before reduction modulo F; a root substitution
is not guessed from sampled derivatives. Combining it with the speed identity
produces the rational expression

```text
q = k^2 (1−u^2)^2 F'(u)^2 D(v) / (T(v)^2 V(v)).
```

The program independently recomputes the exact rational Sturm chain for F,
verifies zero roots on (−1,0), three on (0,1), squarefreeness and one root in each
of the three disjoint pinned boxes. The [input](reflection-roots.input.json)
is the unchanged [public reflection-root certificate](../reflection-root-count.json); its floating-point midpoint
fields are not used. Endpoint nonvanishing is checked explicitly.

Exact rational interval Horner arithmetic encloses the displayed expression
over each complete root box. Every denominator is strictly positive, including
T^2; each result proves 0<q<1. Consequently 4q(1−q)>0 and the tangent lines
cross. Products and quotients take all endpoint combinations; square and absolute
value handle zero crossings. Decimal division rounds lower bounds down and upper
bounds up. No square root, trigonometric sample, acos or numerical root estimate
is a premise of the enclosure.

The [classification](../closing-band.md), [frame regularity](../frame-regularity.md)
and [reflection/transversality argument](../transversality.md) supply the global
contact and proper-rotation statements. The new computation quantifies those
fixed contacts; it does not reclassify every parameter pair or address other
radii/modes. The separate [length certificate](../length-proof/README.md) is
unchanged. The calculation source and pinned input are included for standalone replay.
