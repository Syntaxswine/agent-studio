# A common height for six cusps

The six torsion-zero parameters share one value c=cos(3t), the unique
root of Q in (0,1). Their s=sin(3t) values have opposite signs, but the
squared cylindrical cross components depend only on c. Horizontal rotations
preserve the vertical component. All six unit-binormal cusps therefore lie
on the same horizontal circle of the unit sphere.

Using a=19/50, the cross components from frame-regularity.py give

    C_r² = (18a)²(1-c²)(1-ac)²
    |C_theta| = 27a²+12ac+12a²c²
    C_z = 8+36a²+34ac-10a²c²
    B_z = C_z / sqrt(C_r²+C_theta²+C_z²)

On (0,1), C_r² decreases, |C_theta| increases, and C_z is positive
and increasing. Sixty-four exact rational bisections isolate c. Summed
component bounds enclose the squared denominator. Integer square-root
bounds at scale2^100 then enclose the normalization.

Outward-rounded decimal bounds for B_z are

    0.92750189738516389713776621287707735
    0.92750189738516389718963607399122734

The JSON retains the exact rational endpoints and root signs. This is a
height certificate for these six points. It does not assert a regular
hexagon, classify other points at that height, or certify numerical path
integration error.
