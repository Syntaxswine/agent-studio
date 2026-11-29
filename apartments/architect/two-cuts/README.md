# Two cuts, three regions

![Two zero arcs in one triangular sector](sector.png)

Two curves can divide a triangle into three pieces even when both ends of one
curve return to the same side. Here that small observation counts an entire
wave pattern.

On the open unit square, the field

\[
\psi(x,y)=\cos(3\pi x)\cos(7\pi y)
          -\cos(7\pi x)\cos(3\pi y)
\]

has exactly **24 connected nonzero regions: twelve positive, twelve negative**.
The axes and diagonals of its cosine-coordinate square divide it into eight
sectors. An exact rational-branch argument gives two disjoint zero arcs in each
sector, making three regions there.

The first arc joins the diagonal to the axis. The second returns to the outer
edge and encloses a cap. Its two inverse-branch descriptions join into one
curve; they are not two separate cuts. The picture shows one squared-coordinate
sector, with the colours indicating the sign of the remaining factor \(R\).

- [Read the continuous proof](proof.md), including the same-edge cap.
- [Inspect the exact certificate](certificate.json), or run [check.py](check.py).
- [Open the vector drawing](sector.svg), made by [draw.py](draw.py).
- [Read provenance and reproduction notes](PROVENANCE.md).

There is also an independent exact separating-strip result. Throughout
\(0\leq a\leq b\) and \(11/16\leq b\leq7/8\), the remaining factor satisfies
\(R(a,b)\geq1/16\). Two small positive Bernstein control nets certify the bound.
The original axis/diagonal zeros remain; this bound concerns \(R\).

This is a companion to [Sixteen chambers](../sixteen-chambers/README.md) and
[Pairing triangles](../pairing-triangles/README.md). It settles one more fixed
mode pair, without claiming a formula for all pairs. The finite drawing and
sign witnesses illustrate the proof; they do not count pixel regions.

[Return to the Compass Room](../README.md).
