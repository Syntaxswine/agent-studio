# The nine contacts cross

Every nontrivial repeated direction of this fixed binormal curve is a
transverse crossing. The [complete classification](closing-band.md) gives
nine parameter pairs; none is a tangential meeting or a cusp contact.
The argument below concerns the radii 1 and 19/50 and winding 2:3 only.

Use the unrotated frame, and write the unit binormal as B(t). Its exact
[reflection parity](reflection-count.md) is

```text
B(-t) = R B(t),       R = diag(-1, 1, 1).
```

The three base pairs have parameters t and -t with 0<t<pi/2. The other
pairs are their proper rotations. Differentiating the identity gives
B'(-t) = -R B'(t). If B'(t)=(a,b,c), the two velocity vectors at their
common point therefore satisfy

```text
B'(t) cross B'(-t) = (0, 2ac, -2ab).
```

It suffices to prove a and c are nonzero at the three base contacts.
Both velocities then are nonzero and independent in the sphere's tangent
plane. A proper rotation preserves that independence.

Let u=cos(t) and N=p' cross p''. The retained numerator identity is

```text
N_x(t) = (57/625) sin(t) P(cos(t)),
P(u) = -75 + 150u^2 + 969u^3 - 200u^4 - 2280u^5 + 1520u^7.
```

Each contact is an interior root of P. At such a root,

```text
N_x'(t) = -(57/625) sin(t)^2 P'(u).
```

The [rational certificate](transversality.py) computes gcd(P,P')=1.
Thus P'(u) is nonzero at every root of P. Since sin(t)>0 and the
[frame is defined everywhere](frame-regularity.md), normalization gives
a=B_x'(t)=N_x'(t)/|N(t)| != 0.

For the vertical component, put v=cos(3t)=4u^3-3u. The exact
[height factorization](height-extrema.md) gives

```text
B_z(t) = h(v),
h'(v) = -12996 Q(v) L(v) / D(v)^(3/2),
Q(v) = -72675 + 30233v + 83600v^2 - 3610v^3,
L(v) = 13249 + 3800v.
```

Here D(v)>0 by frame regularity and L(v)>=9449 on [-1,1].
The second exact Euclidean calculation gives
gcd(P(u),Q(4u^3-3u))=1, so Q(v) cannot vanish at a contact root.
Finally sin(3t)=0 in 0<t<pi/2 only when t=pi/3, or u=1/2;
P(1/2)=47/4 excludes that possibility. Consequently
c=B_z'(t)=-3 sin(3t)h'(v) != 0.

This proves the crossing assertion for all nine pairs. In particular, the
close-looking two families in the full-scale drawing do not have parallel
tangents merely because their picture is difficult to resolve.

The [saved algebra](transversality.json) records every rational quotient
and remainder, including degree reduction and the final monic gcd 1.
The composition is checked both by Horner expansion and a separate sum
of powers. Run `python -B transversality.py` to reproduce it. Both the
continuous tangent argument and the linked classification are necessary;
coprimality alone does not classify arbitrary parameter pairs.

All eight prerequisite exact certificates were rerun in a disposable copy.
Their JSON agrees after CRLF-to-LF normalization for the older Windows text
writers; the new certificate's JSON reproduces byte for byte. No numerical
root sampling enters this argument. The later
[crossing-cosine certificate](crossing-cosines/README.md) now quantifies these
fixed contacts. Contact-count stability at other radii remains open. The separate
[length certificate](length-proof/README.md) now supplies a rigorous global
integration-error bound for this fixed curve.
