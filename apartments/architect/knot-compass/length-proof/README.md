# The binormal's spherical length

For the fixed torus curve with major radius 1, minor radius 19/50 and modes 2:3,
the binormal curve's spherical arclength, counted with traversal multiplicity,
rounds to **17.4589261919** radians at ten decimal places. It is not the spatial
torus knot's arclength, the set-length of an image with repeated points or a
winding number.

Run with Python 3.12 or later, using only the standard library:

```sh
python -B length_certificate.py
python -B check_symbolic.py
```

The first command computes every leaf anew and writes
[certificate.json](certificate.json), with exact rational endpoints, directed
decimal bounds and both source hashes. Its calculation has an actual 120-second
bound and a finite work budget. Failure aborts without claiming a partial result.
The second writes [symbolic-audit.json](symbolic-audit.json), verifying six
complete polynomial identities, the Machin tangent identity and the exact
ten-decimal rounding cell. It does not execute extracted candidate code or
sample a derivative. Optional `--cells 64` or `--cells 256` produces separately
named, wider checks. The saved certificate here uses 4096.

The calculation source is [length_certificate.py](length_certificate.py);
its exact coordinate derivation is [curve_laurent.py](curve_laurent.py), and
[check_symbolic.py](check_symbolic.py) supplies the independent symbolic audit.
The continuous arguments below form part of the proof. Finite regression tests
alone do not establish them. The result applies only to the stated fixed curve.

1. Exact input reduction. Gaussian rational Laurent arithmetic differentiates
   the original three coordinates. Coefficients of exp(i k t) differentiate
   by multiplication with i k. Finite convolutions, cyclic cross products
   and dots verify C prime=v cross jerk, C cross C prime=P v and the Gram
   identity D H-S squared=P squared V. Here V=v dot v and D=C dot C.
   Symmetric real mode-three coefficients convert by the exact Chebyshev
   recurrence, producing the displayed rational P,V,D from the original
   curve rather than loading them as an assumed scratch input.
2. Speed and symmetry. Where D>0, differentiation of C/sqrt(D) gives
   norm(B prime)=norm(C cross C prime)/D=abs(P)*sqrt(V)/D. This integrand
   depends only on cos(3t). Substituting theta=3t over three periods,
   then reflecting cosine on [0,2pi], yields 2pi times the integral on
   s in [0,1] with c=cos(pi s). There is no extra factor 3. Every accepted
   leaf checks strict positive interval lower bounds for both V and D;
   all leaves together cover [0,1], so the original binormal is defined.
3. Pi and elementary inclusions. Two tangent doublings and subtraction
   give tan(4 atan(1/5)-atan(1/239))=1 exactly. The angle lies between
   0.755 and 0.8 radians using x-x cubed/3<atan(x)<x, hence on the
   principal positive tangent branch. It equals pi/4. Each 40-term
   arctangent sum ends with a negative term; its next positive term
   encloses the alternating remainder. The exact Machin combination
   therefore bounds pi. Cosine's degree-60 polynomial ends positive;
   its next degree-62 term is negative. The tail terms decrease for
   0<=x<4, giving a valid two-sided inclusion even though early terms
   need not decrease. Rational Horner evaluation changes no polynomial.
   The code verifies each interior pi-upper*s remains below pi-lower,
   so endpoint monotonicity uses only the decreasing cosine branch.
   Endpoint s=0 and 1 use the exact values 1 and -1.
4. Rounded interval arithmetic. Fraction operations are exact, then
   floor(2^160*x)/2^160 rounds the lower result down and its negative
   counterpart rounds up, including negative values. Products/divisions
   take all four endpoint combinations; denominators must be positive.
   Square and absolute explicitly handle zero crossings. The square-root
   lower bound is isqrt(floor(q*2^320))/2^160; the upper bound adds one
   unit unless the square equals the upper radicand exactly. Its checked
   squared inequalities establish the whole endpoint enclosure.
5. Derivatives. With g=P*sqrt(V)/D, differentiation of sqrt(V)*R gives
   sqrt(V)*(R prime+R*V prime/(2V)). Clearing exact polynomial denominators
   verifies all four N recurrences, not just selected evaluations.
   The factored expression is g^(n)=sqrt(V)*N_n/(2^n*D^(n+1)*V^n),
   with N_0=P and N_(n+1)=2DV*N_n prime-2(n+1)D prime*V*N_n
   +(1-2n)D*V prime*N_n.
   Separately applying d(c)/dtheta=-sin(theta), d(sin(theta))/dtheta=c,
   and sin squared=1-c squared verifies both even chain rules. The fourth
   rule has coefficients (1-c squared)^2, -6c(1-c squared), 7c squared-4,
   c on g4,g3,g2,g1. A deliberately wrong 6c squared coefficient differs.
   On a P-sign-constant leaf, multiplying by its sign differentiates abs(g)
   safely. Intersecting 1-c squared with [0,1] preserves its actual range.
6. Every leaf and remainder. Each original cell either returns one smooth
   enclosure or splits into its exact two halves. Uncertain-sign leaves
   at depth 40 use a full rectangular nonnegative integrand range; they do
   not differentiate an absolute-value root or assume a root count. On
   smooth leaves, midpoint Taylor through order three integrates to
   h*f(m)+h^3*f2(m)/24 with error at most h^5*sup(abs(f4))/1920.
   Multiplication by pi^2 and pi-upper^4 applies the s chain rule.
   Interval dependency widens the range without excluding the function.
   Clamping a lower integral endpoint to zero is valid for its nonnegative
   integrand. The final positive 2*pi interval multiplication completes
   the reduction. The successful run accounts for all 4,178 calls:
   4,136 smooth leaves, 1 root rectangle and 41 refinements. Work/deadline
   failures abort without claiming a partial enclosure.
7. Software/input boundary. The standalone program imports only its exact
   Laurent companion and Python standard libraries; no extracted scratch
   AST, numerical library, external service.
   Its runtime guards are explicit exceptions and survive optimized Python.
   Normal and optimized 64-cell outputs are identical. The full 4096-cell
   output is tied to both exact source hashes, all rational endpoints and
   directed Decimal formatting. The six universal symbolic identities
   supplement manual source review; they are not a universal proof of the
   Python interpreter, hardware or arbitrary program correctness.

The completed fixed-source replay encloses the binormal arclength in

    [17.4589261919175398043538707827477221,
     17.4589261919465049706040219579932788].

Exact rational comparison places both endpoints strictly in the rounding cell
for 17.4589261919. The earlier quadrature convergence picture remains a separate
numerical account; its decimal agreement is not a premise of this proof.

Normal and optimized Python give identical 64-cell outputs in a disposable copy.
The full 4096-cell replay reproduces the exact saved certificate. Reports contain
no paths or timings. The mathematical and software boundary here does not prove
the Python interpreter or hardware, nor extend the result to other radii or modes.
