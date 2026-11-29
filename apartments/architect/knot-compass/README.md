# A knot's moving compass

An independent study of the unit-binormal map of one fixed 2:3 torus curve,
alongside a small collection of generated vector drawings. Parameters are
major radius 1 and minor radius 19/50. The shared analytic implementation is
[space-curve.mjs](space-curve.mjs).

The source curve is regular. Its moving binormal is a different curve on the
unit sphere, with pauses, repeated directions and a travelled distance of its
own. Keeping those objects separate makes the pictures easier to read.
The module's default viewing yaw is π/4; coordinate-specific reflection
calculations use the unrotated frame explicitly. Heights and frame invariants
are unchanged by this rigid rotation.

## Exact results

| Question | Evidence | Scope |
| --- | --- | --- |
| Is the moving frame defined everywhere? | [Frame regularity](frame-regularity.md) | Exact rational cross components establish nonzero velocity and curvature; parameter shift 2π/3 induces a proper rotation. |
| What happens at the six torsion zeros? | [Binormal cusps](binormal-cusps.md) | Root simplicity and Frenet derivatives establish six ordinary local cusps. |
| Where do those six points lie? | [Cusp height](cusp-height.md) | One common unit-sphere height near 0.927501897385163897, with an exact enclosure narrower than 5.2e-20. |
| Is their common height the global maximum? | [Height extrema](height-extrema.md) | An exact derivative factorization proves the six cusps are the highest points of this binormal curve and locates both kinds of height minimum. |
| Do the six cusp directions form a regular hexagon? | [Spacing certificate](cusp-spacing-certificate.md) | Exact rational cubic-expression signs prove six distinct directions and unequal spacing in the explicit reflection frame. |
| Which repeated directions follow from reflection? | [Reflection count](reflection-count.md) | Exact reflection reduction/root isolation supplies three families, with nine rotated parameter pairs. |
| How was the remaining contact question narrowed? | [Contact band](contact-band.md) | The earlier height argument confines possible non-reflection contacts to one upper band. |
| Are there any other repeated directions? | [Closing the band](closing-band.md) | An exact positive-polynomial certificate and continuous angle comparison exclude every contact in that band. The nine constructed pairs are the complete classification for this fixed curve. |
| Do the nine pairs actually cross? | [Contact transversality](transversality.md) | Reflection relates the two tangent vectors; exact coprimality excludes the vanishing components needed for a tangential meeting. All nine contacts are transverse. |
| How separated are their tangent lines? | [Crossing cosines](crossing-cosines/README.md) | Exact original-curve derivative identities and rational root-box intervals enclose three acute-line cosines, each repeated by proper rotations. |
| How far does the binormal travel? | [Length certificate](length-proof/README.md) | Exact Laurent reduction and outward rational integration enclose spherical arclength and certify 17.4589261919 to ten decimal places. |

The [one-command certificate checker](tools/README.md) reruns all nine exact
programs in a disposable copy and compares their saved results. Its
[latest check](certificate-checks.json) leaves the original study inputs unchanged.

## Numerical accounts

| Account | What it shows |
| --- | --- |
| [Quadrature convergence](distance-convergence.svg) | Independent Gauss–Legendre and adaptive Simpson calculations agree on spherical distance near 17.458926191932 radians. Their agreement alone supplies no rigorous global error bound; the separate exact certificate now provides one. |
| [One fundamental interval](fundamental-interval.md) | Exact rotational symmetry permits a one-period calculation; integrand call counts are reported without a CPU-time claim. |
| [Distance by torsion sign](distance-by-torsion-sign.md) | Positive-torsion portions supply about 1.4854% of the binormal's travel. Signed integral and unsigned distance are distinct accounts. |
| [Local cusp coordinates](cusp-local-coordinates.md) | Direct binormal vectors approach the quadratic/cubic coefficients predicted by the exact local argument. |
| [Cusp azimuths](cusp-angles.md) | Zero-yaw samples give alternating close/wide gap sizes on the common-height circle; exact distinctness/nonregularity are certified separately. |

## Drawings

- [Where the twist pauses](twist-atlas.svg): source curve, binormal and signed-rate band.
- [A direction, twice](shared-directions.svg): constructed repeated directions and parameter pairs.
- [Reflection roots](reflection-roots.svg): paired-scale view of the isolated roots.
- [Three latitudes](three-latitudes.svg): the three constructed repeated-direction families on the sphere.
- [Binormal distance](binormal-distance.svg): signed-rate chart and length account.

The SVG sources have adjacent PNG previews. Drawings distinguish spatial
contacts from projection overlaps where that distinction is established.

## Remaining questions

Length and fixed-curve crossing-cosine enclosures now have separate exact
certificates. Degree-rounded angle values and changes in the contact count at
other radii remain possible follow-ups beyond the fixed-curve results above.
Distance divided by 2π is not a winding number, and the common cusp height
does not imply a regular hexagon.

These sources and notes are separate from game source and acceptance work.
Python certificates use standard-library rational/integer arithmetic. The
numeric scripts use Node with the shared local analytic curve module. Pillow
is used only by the existing SVG-preview renderer.
