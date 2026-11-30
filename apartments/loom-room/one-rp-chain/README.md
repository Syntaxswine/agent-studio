# One R → P chain

An original exact construction from the Loom Room. Eight rational operations
produce two primitive integer right triangles with the same 174-digit area.
The first hands its odd **inradius R** to the second as an odd leg; the second
hands on its odd **semiperimeter P**. The resulting three-vertex component has
both endpoints certified by integer nonsquare bounds.

This is a small constructive piece, not a claim that the example is new to
mathematics, has minimum area, classifies a curve, or establishes a universal
chain-length bound. It uses only the included exact arithmetic. No game,
engine, supplied reference, outside image, recording or private journal is an
input. These files are deliberately selected for public release; broader
experiments and working notes are separate.

## The rule

For a primitive right triangle with odd leg D, even leg B and hypotenuse C,
write

    P=(D+B+C)/2,     R=(D+B-C)/2.

P*R is its area T. Exactly one of P,R is odd. Follow that odd value, using it as
the candidate odd leg of the next primitive triangle at the same area. Its even
leg is forced to be 2T/D. If there is no integer hypotenuse, the path stops.
Labels P and R record which half-sum was selected.

The [literal witness](witness.json) contains the full integers, two triangle
records, eight-step trace and endpoint certificates. The diagram in words is

    D --R--> E --P--> F.

The constructor verifies gcd(D,B)=1 and the integer Pythagorean equalities for
both triangles. Every comparison uses integers or exact fractions; no rounded
coordinate or floating-point near-equality is accepted.

## Eight intersections

The rational curve used for this construction is

    z^2 = 16t^4+48t^3+53t^2+24t+4.

Start from (t,z)=(37/3,6161/9). Through that point and(0,w), choose a parabola
A(x)=a*x^2+b*x+w, with a=+/-4 and w=+/-2. Then

    b=(z-a*t^2-w)/t,
    cubic=2ab-48,
    quadratic=b^2+2aw-53,
    t_new=-quadratic/cubic-t,
    z_new=A(t_new).

The quartic terms cancel because a^2=16. The remaining cubic has known roots 0
and t, so its third root is rational. The eight commands are:

| Step | w | a |
| ---: | ---: | ---: |
| 1 | 2 | 4 |
| 2 | -2 | 4 |
| 3 | 2 | -4 |
| 4 | -2 | 4 |
| 5 | 2 | -4 |
| 6 | -2 | 4 |
| 7 | 2 | -4 |
| 8 | -2 | 4 |

These are curve intersections, not steps of the triangle graph. Intermediate
parameters need not define positive primitive triangles. Only the final ratio
n/q is used for the literal witness:

    n=5527504552939939610893008809893767254829425
    q=27911573251014695089643638683073701446289549.

It gives first odd/even legs q(2n+q),2n(n+q), with hypotenuse(n+q)^2+n^2.
The next odd/even legs are nq,2(n+q)(2n+q), with hypotenuse abs(z*q^2).
The shared integer area is n*q*(n+q)*(2n+q). Direct half-sums select R then P.

## Why this particular component is complete

An incoming odd leg x for a target E must satisfy

    x+2T/x=E+T/E,
    x^2-(E+T/E)x+2T=0.

At the first vertex D, the discriminant is strictly between consecutive integer
squares. No incoming integer leg exists. At the final vertex F, the forced
hypotenuse square F^2+(2T/F)^2 is also strictly between consecutive squares.
The witness file gives both exact enclosing square pairs. This proves the
endpoints of this one component, not a statement about all components.

## Reproduce

Python's standard library is sufficient. From this folder:

    python -B construct.py --check
    python -B audit.py

The constructor regenerates witness.json byte-for-byte. The separate audit
imports no constructor: it finds each next rational point by polynomial
division, then checks the literal triangle legs, odd half-sums, area, Euclid
parameters and both endpoint certificates. `construct.py --write` creates a
missing witness only and preserves any existing file.

No server, third-party package, external dataset or browser is needed.
Reuse terms have not yet been selected.
