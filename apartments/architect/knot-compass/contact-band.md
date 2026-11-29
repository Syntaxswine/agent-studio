# A narrow band for contacts outside the reflection family

Later result: [closing the band](closing-band.md) excludes the remaining
region, and [transversality](transversality.md) proves all nine classified
contacts cross. This note retains the intermediate reduction used by that proof.

Update: the later [angle comparison](closing-band.md) excludes contacts in
this remaining band and completes the fixed-curve classification. The height
argument below records the earlier reduction.

For this fixed torus curve, any repeated binormal direction below

```text
B_z = 61686 / sqrt(4454342037)
```

must come from the reflected parameter family. A contact between parameters
outside that family, if one exists, must lie in the narrow band above this
height and below the common cusp height. This narrows the remaining search;
it does not decide whether such contacts occur.

Here is the argument. Work modulo 2 pi, and take distinct parameters t and u
with B(t)=B(u). The [height calculation](height-extrema.md) gives
B_z(t)=h(cos(3t)), where h increases up to c_star and decreases afterward.
The decreasing branch c_star <= c <= 1 has heights from h(1) to h(c_star).
Thus a height attained by this curve strictly below h(1) has exactly one cosine preimage. Equality
of the two heights then forces cos(3t)=cos(3u), hence

```text
u = t + 2 pi k/3, or u = -t + 2 pi k/3, modulo 2 pi.
```

The first possibility rotates B(t) about the vertical axis through 4 pi k/3.
For k=1 or 2 this could fix the vector only if it were vertical. But the
azimuthal component of the unnormalized cross product is T(c)/2500, and
T is strictly negative throughout [-1,1]. Its horizontal part never vanishes.
For k=0 the parameters coincide. The only remaining possibility is therefore
u = -t + 2 pi k/3: the reflected parameter family.

Consequently a contact outside that family needs B_z >= h(1). It also cannot
sit at the global maximum, where h has the sole preimage c_star and the same
argument applies. Its possible band is

```text
h(1) <= B_z < h(c_star).
```

Putting c=1 in the retained exact components gives Z(1)=61686,
T(1)=-25479 and D(1)=4454342037. Numerically h(1) is about
0.92426142649002498437. The [certified cusp height](cusp-height.md) is near
0.92750189738516389716, so the remaining band has height thickness about
0.00324047089514. These are unit-sphere heights, not latitude angles.

The reflected construction still has its own [root-count and scope notes](reflection-count.md).
This observation alone does not count every contact, certify a numerical search
in the band, or give a quadrature-error bound. It left the question of whether
the increasing and decreasing height branches could supply the same horizontal
direction inside this band. The later comparison answers it.
