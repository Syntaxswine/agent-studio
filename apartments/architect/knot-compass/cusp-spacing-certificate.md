# Six distinct directions, unequal spacing

Work in the explicit zero-yaw reflection frame. The six torsion-zero parameters
are ±t0 plus the three rotations. Let c=cos(3t0), s=sin(3t0)>0, a=19/50,
R=18a(ac-1), H=-27a²-12ac-12a²c² and D=|gamma-prime cross gamma-double-prime|².
The horizontal cross component is e^(2it)*(sR+iH). Its cube has imaginary
numerator P(c) and real numerator s*G(c), with positive denominator D^(3/2).
The script expands both exactly, reduces them modulo the torsion cubic Q,
and encloses the remainders on the exact root bracket from cusp-height.json.

The resulting P interval is strictly positive; the G interval is strictly
negative. Both real and imaginary parts of the horizontal binormal cube are
therefore nonzero at the first cusp. Exact coefficients and bounds are in
the JSON; the polynomial division identities are checked with rational arithmetic.

Rotation by120 degrees leaves this cube fixed. Reflection across the vertical
yz-plane sends w=B_x+iB_y to -conjugate(w), changing the cube's real sign.
Since that real part is nonzero, the reflected three-point orbits cannot
coincide. Their horizontal radius is nonzero, so each orbit has three distinct
points: six directions in total.

For two such reflected orbits to form a regular hexagon, their azimuth difference
must be60 degrees modulo120. That requires the first azimuth to be a multiple
of60 degrees, making Im(w³)=0. The positive P certificate excludes it.
This establishes the unequal-spacing claim independently of the rounded angle
table. The decimal gap sizes remain numerical; no global self-contact or
integration-error claim follows.
