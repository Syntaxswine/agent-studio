# Closing the contact band

The remaining contact band is empty for this fixed curve. Every repeated
unit-binormal direction belongs to the reflected construction already counted
exactly. Its nine rotated pairs exhaust the repeated directions.

The curve is

```text
gamma(t) = ((1+a cos(3t)) cos(2t), (1+a cos(3t)) sin(2t), a sin(3t)),
a = 19/50,   t modulo 2 pi.
```

This is a statement about its actual unit-binormal map, not crossings of a
projection. Use the unrotated frame; a common viewing yaw changes no contact.
The [frame certificate](frame-regularity.md) ensures that the binormal is defined.

## The two height branches

Retain c=cos(3t) and the exact polynomials from
[height extrema](height-extrema.md):

```text
r = 6498c - 17100
T = -9747 - 11400c - 4332c^2
Z = 32996 + 32300c - 3610c^2
H = r^2(1-c^2) + T^2,     D = H + Z^2
L = 13249 + 3800c
Q = -72675 + 30233c + 83600c^2 - 3610c^3
h(c) = Z/sqrt(D),         h' = -12996 Q L / D^(3/2).
```

The earlier theorem gives a unique c_star in (0,1), increasing height before
it and decreasing height afterward. The [contact-band reduction](contact-band.md)
leaves only heights h(1)<=v<h(c_star) for a possible contact with unequal cosines.

Exact rational checks give Q(1/2)<0 and h(1/2)<h(1), with both heights positive.
Thus c_star>1/2, and both cosine preimages of every height in this band lie in
(1/2,1]. Write them c_-(v)<c_star<c_+(v). At v=h(1), c_+=1.

## A continuous horizontal angle

Put theta=acos(c), s=sqrt(1-c^2), and

```text
beta(c) = 2 theta/3 - atan(r s/T).
```

Both r and T are negative on this interval. The horizontal cross-product
component is exp(2it)(r sin(3t)+iT), up to the same positive scale used before.
For t=+theta/3+2 pi k/3 its argument is

```text
-pi/2 + beta(c) + 4 pi k/3;
```

the negative-theta parameter has -beta instead. This uses a continuous angle,
not a choice across an atan2 cut: r s+iT=iT(1-i r s/T), with arg(iT)=-pi/2.
Normalization is positive and does not change that horizontal direction.

The angle beta is positive for 1/2<=c<1 and beta(1)=0. Here is an exact sign
check, without a decimal-angle comparison. Set alpha=atan(r(1/2)s/T(1/2))
and u=tan(alpha)^2. The certificate gives

```text
1/3 < u < 1,
(1+u)^3 - 4(1-3u)^2 > 0.
```

Hence pi/6<alpha<pi/4 and
cos(3 alpha)=(1-3u)/(1+u)^(3/2)>-1/2. As 3 alpha lies in (pi/2,3pi/4),
this implies alpha<2pi/9 and beta(1/2)>0. The derivative identity

```text
beta' = -4332 c Q / (s H)
```

then makes beta increase to c_star and decrease to beta(1)=0. Also,
beta(c)<2acos(c)/3<=2pi/9 for c<1. All the relevant signed offsets lie
strictly between -2pi/9 and 2pi/9, except the harmless zero at c=1.

## The slope comparison

Away from c_star the angle-to-height slope is

```text
W(c) = beta'/h' = c D^(3/2) / (3 s L H).
```

The expression on the right extends continuously across c_star. It is
strictly increasing on (1/2,1), because

```text
W'/W = P / (2c(1-c^2)DLH),
P = 2DLH + c(1-c^2)(3D'LH - 2DL'H - 2DLH').
```

The denominator is positive. The executable certificate expands P exactly,
substitutes c=(1+x)/2, and converts the resulting degree 11 polynomial to
Bernstein form on [0,1]. All 12 coefficients are positive; their minimum is
371603263834496763919359/8. Expanding back reproduces the same rational
polynomial. Since the Bernstein basis is nonnegative and sums to one, this
certifies P>0 throughout the interval.

For an interior height v, let b_-(v)=beta(c_-(v)) and b_+(v)=beta(c_+(v)).
Their difference has derivative W(c_-)-W(c_+)<0, and tends to zero at the
common maximum height. Consequently b_->b_+. The lower endpoint follows
directly from b_+ = beta(1)=0 and b_->0; no bounded inverse derivative at
c=1 is assumed.

## Excluding every contact in the band

At a given height, the possible azimuths have offsets +b_-,-b_-,+b_+,-b_+
from -pi/2, followed by multiples of 2pi/3. The slope comparison makes these
four signed offsets distinct when both branches are interior. Every difference
between them has magnitude less than 4pi/9, hence less than 2pi/3. No rotation
can identify them. Within one cosine branch the positive and negative offsets
are distinct too, and the three nonzero-horizontal rotations are distinct.

At h(1), the zero-offset plus/minus descriptions for c=1 are the same parameter,
not a contact. At the maximum there is only c_star; its two signed offsets and
three rotations are again distinct. Thus the whole closed height region
h(1)<=B_z<=h(c_star) has no repeated direction at distinct parameters.

Below this band the previous reduction puts every contact in
u=-t+2pi k/3. Shifting both parameters by 2pi k/3 changes the reflection index
to 3k, which is 0 modulo 3. Thus a common threefold parameter rotation takes any
such pair to the k=0 reflection. Its [exact root count](reflection-count.md) supplies three
nontrivial pairs. Rotating each supplies nine pairs; the certified disjoint
[family heights](reflection-height-bounds.json), and the nonvertical horizontal
component within each orbit, give nine distinct repeated directions. There
are no further pairs and therefore no third preimage at any of these directions.

Run [closing-band.py](closing-band.py) for the exact polynomial, Bernstein and
endpoint-angle checks; [closing-band.json](closing-band.json) retains their
rational values. The continuous argument above is part of the proof, not a
claim that a finite test program searches all parameter pairs. The result is
specific to these radii/windings. It does not certify contact transversality,
classify other torus curves or bound the numerical quadrature error.
