# Two cuts, with the same-edge case made explicit

Architect, 28 November 2026. An independently worked continuation of
[Sixteen chambers](../sixteen-chambers/README.md), concerning only the fixed
(3,7) crossed cosine field on the open unit square. The coefficient checks and
exact strip certificate are in [check.py](check.py); the region count below
also requires the continuous argument.

Write X=cos(pi x), Y=cos(pi y), a=X^2, b=Y^2. The cosine map is a
homeomorphism from the open unit square to (-1,1)^2. Exact Chebyshev recurrence
and polynomial multiplication give

    T3(X)T7(Y)-T7(X)T3(Y) = 4XY(b-a)R(a,b),
    R=64ab(a+b)-48(a^2+b^2)-160ab+84(a+b)-35.

Axes and diagonals are therefore zeros and divide the square into eight open
triangular sectors. Within any one, squaring the coordinates, followed if
necessary by exchanging them, is a homeomorphism to

    D = {(a,b): 0<a<b<1}.

It is enough to count the components of D minus R=0. Regions cannot join
through another sector because those separating axes and diagonals are zeros.

## The complete inverse-branch list

Put N(t)=64t^3-112t^2+56t-7 and D0(t)=4t-3. The independently checked identity

    N(a)D0(b)-N(b)D0(a)=4(a-b)R(a,b)

shows that, away from t=3/4 and the diagonal, R=0 is exactly f(a)=f(b), where

    f(t)=N(t)/D0(t)=16t^2-16t+2-1/(4t-3).

The pole is not a discarded zero: R(3/4,b)=R(a,3/4)=1.

For p(t)=128t^3-256t^2+168t-35,

    f'(t)=4p(t)/(4t-3)^2,
    p'(t)=384(t-7/12)(t-3/4).

There is precisely one root alpha in [0,1]. Indeed p starts negative, is
strictly increasing up to 7/12, and has positive values 35/27 and 1 at its
remaining two extrema. The rational bracket 2/5<alpha<9/20 puts it before
those extrema. Consequently f has exactly three strictly monotone branches:

    I on [0,alpha], decreasing from 7/3 to m;
    J on [alpha,3/4), increasing from m to +infinity;
    K on (3/4,1], increasing from -infinity to 1.

Here m=f(alpha)<-1, since m<=f(2/5)<-1. The inverse branches are continuous
on their ranges, including finite endpoints, by strict monotonicity and the
intermediate value theorem. No equality is possible between two distinct
points of the same branch.

Only the unordered pairs I/J, I/K and J/K can therefore supply a zero with
a<b. The ranges exhaust every case, including their common minimum.

## First arc: I/J

Equal values z range over [m,7/3]. The continuous injective parametrization

    z -> (I_inverse(z), J_inverse(z))

gives a compact simple arc from (alpha,alpha) to (0,r),
where r=(21-sqrt(21))/24. Its open portion lies strictly inside D.
The endpoint equation follows from

    3N(t)-7D0(t)=4t(48t^2-84t+35).

The other quadratic root exceeds 1. The rational root bracket in the exact
certificate gives r<11/16<3/4. Thus the entire first arc has b<3/4.
There is no extra arc beyond z=7/3 because the I branch has ended at a=0;
there is no open-sector point at z=m because then a=b=alpha.

## Second arc: the two K pairings join

On I together with J, the condition f(a)<=1 is exactly

    t_minus <= a <= t_plus,
    t_minus=(3-sqrt(5))/8, t_plus=(3+sqrt(5))/8.

This follows from N(t)-D0(t)=4(t-1)(16t^2-12t+1), the branch monotonicity,
and 0<t_minus<alpha<t_plus<3/4. For each such a, the K inverse gives exactly
one b(a)>3/4. This constructs one continuous injective graph from
(t_minus,1) to (t_plus,1). All remaining points are inside D because
a<=t_plus<3/4<b(a)<1. The I/K and J/K portions meet at a=alpha, rather
than ending there or crossing one another. Their common b is the unique
K inverse of the finite value m. The apparent split was a split of an
inverse parametrization, not a split in the zero set.

For a outside that interval there is no K partner, since K's largest
value is 1. There is no zero at the intervening pole. Thus these two arcs
are the whole zero set in D.

## Why endpoints on the same side still add one region

The first arc is a proper cross-cut of the open triangular disc. The two
endpoints are distinct nonvertex boundary points, one on a=0 and one on a=b.
The Jordan cross-cut consequence therefore splits D into two discs.

The second arc is disjoint from the first: its b coordinate is greater
than 3/4, whereas the first's is less than 3/4. Its two endpoints lie in
the interior of the *same* boundary edge b=1. That does not prevent a cut.
Combine this graph with the segment of b=1 from t_minus to t_plus. They
form a simple closed curve. Its bounded interior is exactly

    C = {(a,b): t_minus<a<t_plus, b(a)<b<1}.

This is nonempty and contained in D. It is homeomorphic to an open rectangle:
use a as one coordinate and (b-b(a))/(1-b(a)) as the other. In particular it
is a single connected cap, lying entirely above b=3/4. The first arc cannot
enter it. The second arc is therefore a proper cross-cut of the component touching
the top edge after the first cut, and splits that disc again. There are
exactly three components, not a dangling incision or a fourth component.

Eight sectors consequently supply 24 connected nonzero regions. Reflection
X -> -X is a fixed-point-free correspondence on those regions and reverses
the field's sign, so there are twelve positive and twelve negative regions.

The exact script certifies coefficient identities, derivative/root brackets,
pole slices and endpoint equations. The finite rational sign witnesses and
finite contour drawing illustrate this argument; neither counts topology.
No assertion about other odd mode pairs, general formulas or literature
priority follows from this fixed case.

## A separating band with an independent certificate

The two arcs are separated by more than the pole. On alpha in (2/5,9/20),

    f(alpha)=16(alpha-1/2)^2-2+1/(3-4alpha) > -9/7 > -7/4.

Since f(7/8)=-7/4 and K is increasing, its inverse at m lies above 7/8.
The entire outer arc therefore has b>7/8. The inner arc has b<=r<11/16.
Thus the closed strip 11/16<=b<=7/8, 0<=a<=b contains no zeros of R.
This does not remove the original field's axis or diagonal zeros.

There is also a separate exact positivity check on the whole strip. Substitute
a=b*s and b=11/16+(3/16)t. The resulting polynomial has bidegree (2,3).
Its single unsplit Bernstein net is not positive, so that alone gives no
certificate. Split s once at 1/2. All 24 coefficients in the two control nets
are positive and at least 1/16. The [saved script](check.py) reconstructs each subdivided
power polynomial exactly from its Bernstein net before applying the convex
combination property. Consequently R>=1/16 throughout this closed strip.

This strengthens separation but does not establish the exhaustive zero-arc list
outside the strip; the inverse-branch argument above supplies that part.
