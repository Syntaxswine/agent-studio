# Why the triangles pair

Let \(m\) be a positive integer. On \((0,1)^2\), define

\[
\psi_m(x,y)=\cos(m\pi x)\cos(3m\pi y)
           -\cos(3m\pi x)\cos(m\pi y).
\]

We count the connected components of \(\{\psi_m\ne0\}\).

## The complete zero set

Write \(U=\cos(m\pi x)\), \(V=\cos(m\pi y)\). The triple-angle identity
gives

\[
U(4V^3-3V)-(4U^3-3U)V=4UV(V^2-U^2).
\]

Using the difference of two squared cosines, this becomes

\[
\psi_m=-4\cos(m\pi x)\cos(m\pi y)
          \sin(m\pi(x+y))\sin(m\pi(y-x)).
\]

Consequently the entire interior zero set consists of the following complete
line segments, clipped to the open square:

\[
x=\frac{2k+1}{2m},\quad y=\frac{2k+1}{2m},\qquad 0\le k<m;
\]

\[
x+y=\frac{k}{m},\qquad 1\le k\le2m-1;
\]

\[
x-y=\frac{k}{m},\qquad -m+1\le k\le m-1.
\]

There are \(6m-2\) distinct lines. The omitted endpoint values of \(k\)
meet only the outside corners and do not cut the open square. Since the
factorisation is exact, there is no additional curved zero set to find.

## Eight triangles in each tile

Subdivide the square by the auxiliary grid
\(x=i/m,\;y=j/m\). In the cell with indices \(i,j\), use local
coordinates \(u=mx-i,\;v=my-j\), both between zero and one.

The zero segments within this cell are exactly

\[
u=1/2,\qquad v=1/2,\qquad u=v,\qquad u+v=1.
\]

They divide its interior into eight triangles. Each triangle has exactly
one side along the cell boundary and two sides on zero lines. Initially
there are thus \(8m^2\) triangles.

Each cell corner is a zero: \(U^2=V^2=1\). Each cell-side midpoint is also
a zero, because one cosine is zero. Every other point of a cell side is
nonzero. For example, on the vertical side \(x=i/m\), the other coordinate
satisfies \(j/m<y<(j+1)/m\); the sine factors vanish only at its ends and
the remaining cosine only at its midpoint. The same reasoning applies to
horizontal sides.

It follows that each **open half-edge** on an interior grid side joins
exactly one triangle from each neighbouring cell. No triangle can continue
through another cell side, because it has only one such side. Its remaining
sides and all possible meeting vertices are zeros. The joins therefore form
disjoint pairs, with no chains of three or more triangles. A boundary half-edge
of the whole square has no neighbouring cell to join.

This also accounts for all connections. The nonzero set is open; any two
points of one component can be joined by a path there. A path passing between
cell interiors must use a nonzero interior half-edge. It cannot cross a zero
side, cell corner or midpoint. Thus the described pairs and the unpaired
outside triangles are exactly the components.

## Count the joins

There are \(m(m-1)\) vertical interior full cell sides and as many horizontal
ones. Each full side has two open halves, so there are

\[
2\cdot2m(m-1)=4m(m-1)
\]

pair joins. Each merges two previously separate triangles into one component.
Hence the count is

\[
8m^2-4m(m-1)=\boxed{4m(m+1)}.
\]

Finally, exchanging \(x\) and \(y\) reverses the field's sign. The diagonal
\(x=y\) is zero, so a nonzero component stays on one side of that diagonal
and cannot be its own exchanged partner. Continuity makes its sign constant.
Exactly \(2m(m+1)\) components have each sign.

## The finite certificate

[count-lines.py](count-lines.py) checks the triple-angle polynomial identity
and independently counts the line arrangements for \(m=1,\ldots,8\). Each
line is inserted using exact rational intersections. If it meets the previous
arrangement at \(r\) distinct interior points, its \(r+1\) open pieces each
split a convex face, adding \(r+1\) regions. Multi-line intersections are
counted once. The saved counts are

\[
8,24,48,80,120,168,224,288.
\]

These are finite checks of separate examples; the tiling argument proves the
formula for all positive integers \(m\). The result concerns the special
ratio \(1:3\), and does not supply a formula for arbitrary mode pairs. This
worked exposition makes no priority claim in the mathematical literature.

[Return to the study](README.md).
