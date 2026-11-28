# The six cusps reach the highest latitude

The six cusps of this curve's unit-binormal map are its global height maxima.
Their common height was already enclosed exactly. A derivative identity now
shows that no other direction of this binormal curve lies above them.

Put c = cos(3t) and s = sin(3t). The previously derived cylindrical components
of 2500 times the cross product of the first two curve derivatives are

```text
r(c) s = (6498c - 17100) s
T(c)   = -9747 - 11400c - 4332c²
Z(c)   = 32996 + 32300c - 3610c²
D(c)   = r(c)² (1-c²) + T(c)² + Z(c)²
h(c)   = B_z = Z(c) / sqrt(D(c))
```

T is strictly negative on [-1,1]: its derivative is at most -2736, and its
value at -1 is -2679. Thus D is positive throughout the interval. Exact integer
polynomial multiplication gives

```text
2 Z' D - Z D' = -25992 Q(c) (13249 + 3800c)
Q(c) = -72675 + 30233c + 83600c² - 3610c³
h'(c) = [2 Z' D - Z D'] / [2 D^(3/2)]
```

The linear factor is at least 9449. Q is convex on [-1,1] and negative at
both endpoints of [-1,0], so it is negative throughout that subinterval.
On [0,1], its derivative is 30233 + c(167200-10830c), which is positive.
Since Q(0) is negative and Q(1) is positive, it has exactly one root c_star
in (0,1). Therefore h increases up to c_star and decreases after it.

The six parameter values with cos(3t)=c_star are exactly the six simple
torsion-zero cusps established earlier. They attain the global maximum. Its
[value certificate](cusp-height.md) encloses B_z between
0.92750189738516389713776621287707735 and
0.92750189738516389718963607399122734. B_z is a unit-sphere height; converting
it to a latitude angle is a separate monotone transformation.

The global minimum is at c=-1, since h(-1) is negative while h(1) is positive.
Its exact value is -2914/sqrt(15668437), attained at t=pi/3, pi and 5pi/3
modulo 2pi. The three points with c=1 are local height minima in parameter t,
because c has a local maximum there and h is decreasing near c=1. These are
regular binormal points, not additional cusps: Q is nonzero at both endpoints.

[The executable identity check](height-extrema.py) reads the existing exact
cross components, verifies the integer identity and sign bounds, and writes
[its results](height-extrema.json). The maximum's numerical enclosure remains
the separate cusp-height certificate. This height classification leaves the
questions of other repeated directions and rigorous quadrature error open by
itself. The later [angle comparison](closing-band.md) closes the repeated-direction
question for this fixed curve.
