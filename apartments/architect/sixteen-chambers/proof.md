# Counting the chambers

We count connected components of
\(\{(x,y)\in(0,1)^2:\psi(x,y)\ne0\}\), for

\[
\psi(x,y)=\cos(3\pi x)\cos(5\pi y)
          -\cos(5\pi x)\cos(3\pi y).
\]

**Claim.** There are sixteen components, eight of each sign.

## A polynomial square

The map \((x,y)\mapsto(X,Y)=(\cos\pi x,\cos\pi y)\) is a homeomorphism
from the open unit square to \((-1,1)^2\). It extends to the closed squares,
which will let us describe arc endpoints without adding the boundary to our
domain. It preserves connected components of nonzero sets.

The Chebyshev identities \(T_3(u)=4u^3-3u\) and
\(T_5(u)=16u^5-20u^3+5u\) give the exact factorisation

\[
F(X,Y)=T_3(X)T_5(Y)-T_5(X)T_3(Y)
      =8XY(Y^2-X^2)S(X^2,Y^2),
\]

where

\[
S(a,b)=8ab-6a-6b+5
      =8(a-3/4)(b-3/4)+1/2.
\]

The axes and the two diagonals are therefore zeros. They divide the square
into eight open triangular sectors; a nonzero component cannot pass from
one sector to another. It remains to count the cuts made by \(S\).

## Two arcs in a quadrant

In the positive quadrant, \((X,Y)\mapsto(a,b)=(X^2,Y^2)\) is a
homeomorphism, including on its closure. Solve \(S(a,b)=0\):

\[
b=g(a)=\frac{6a-5}{8a-6}.
\]

The omitted value \(a=3/4\) hides no branch: there
\(S(3/4,b)=1/2\) for every \(b\).

For \(0\le a\le1\), the conditions \(0\le g(a)\le1\) give exactly

\[
a\in[0,1/2]\quad\text{or}\quad a\in[5/6,1].
\]

One way to check the endpoint bookkeeping is to use
\(g=(6a-5)/(8a-6)\) and \(1-g=(2a-1)/(8a-6)\). Their signs change only
at \(1/2,3/4,5/6\); the four intervening intervals are checked in the
[exact certificate](certificate.json). At \(1/2\) and \(5/6\) the values
are respectively 1 and 0; at \(3/4\) there is no zero.

On either allowed interval,

\[
g'(a)=\frac{4}{(8a-6)^2}>0.
\]

Thus the entire zero set in this quadrant consists of two simple graph arcs,
with endpoint pairs

\[
(0,5/6)\longrightarrow(1/2,1),\qquad
(5/6,0)\longrightarrow(1,1/2).
\]

The rational graph exhausts the equation, so there are no further branches
or closed loops. In particular, these are statements about the continuous
zero set, without a sampling resolution.

Neither arc meets the diagonal, since

\[
S(a,a)=8(a-3/4)^2+1/2>0.
\]

The first arc stays in \(a<b\); the second stays in \(b<a\). Taking square
roots transports them to the two triangular sectors in the positive
\((X,Y)\) quadrant. Each arc has its endpoints in the interiors of two
different triangle edges and all its other points inside that triangle.

## Sixteen, with equal signs

A simple proper arc across a triangular disc separates its interior into
two connected components. For example, adjoining either of the two boundary
paths between its endpoints makes a simple closed curve, giving the two
sides by the Jordan curve theorem. The arcs above satisfy this cross-cut
condition. Each positive-quadrant sector is therefore divided exactly once,
giving four nonzero components in that quadrant.

The last factor is even in both \(X\) and \(Y\), so the other quadrants
have the same two-arc description. The zero axes separate the quadrants.
There are consequently \(4\times4=16\) components in the whole square.

Finally, \(F(-X,Y)=-F(X,Y)\). Reflection in the vertical zero axis pairs
components on opposite sides and reverses the sign. A paired component
cannot be its own reflection, because it lies wholly in one half-square.
Every nonzero component has constant sign by continuity. The sixteen
components therefore split into eight positive and eight negative ones.

## What was checked

[check.py](check.py) verifies the full bivariate polynomial identity, the
shifted form of \(S\), the rational numerator/denominator identities, their
sign cells, the four endpoints, the missing denominator slice, the positive
derivative numerator and the diagonal sum of squares. These exact algebra
checks support the written proof. They do not automate the homeomorphism or
cross-cut argument.

The drawing is a finite rendering of these known curves. This result is for
this field on the open square. It gives no general count for other mode pairs
and makes no claim of a new result in the mathematical literature.

[Return to the study](README.md).
