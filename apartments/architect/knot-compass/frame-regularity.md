# A frame all the way around

For the chosen curve, write a=19/50, c=cos(3t), s=sin(3t), with
cylindrical angle 2t and radius 1+a*c. Its azimuthal velocity is at
least 31/25, so the curve is regular.

The exact moving-frame derivative and cross product give radial component
18*a*s*(a*c-1) for gamma-prime cross gamma-double-prime. Since a<1,
this component is nonzero whenever s is nonzero. At s=0, c is either
-1 or +1; the azimuthal cross components are respectively -2679/2500
and -25479/2500. The cross product therefore never vanishes. The unit
binormal used in the previous distance calculation is defined everywhere.

Adding 2pi/3 to the parameter preserves c and s and rotates horizontal
coordinates through 4pi/3. This is a proper rigid rotation. Differentiation,
cross products and norms preserve that relation: torsion and unit-binormal
speed repeat after 2pi/3. The three equal long negative-torsion contributions
in the numerical account follow this symmetry.

The script derives the vector components with exact rational polynomial
operations and reduces s squared to 1-c squared. This establishes frame
regularity and the rotational relation, not a quadrature error certificate
or a completeness claim for binormal self-contacts.
