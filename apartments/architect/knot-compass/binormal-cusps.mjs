import {readFileSync,writeFileSync} from 'node:fs';
import {jet,cross,dot} from './space-curve.mjs';

const roots=JSON.parse(readFileSync(new URL('./torsion-polynomial.json',import.meta.url))).parameters;
const K=57/31250;
const records=roots.map(t=>{
 const j=jet(t),v=Math.hypot(...j.d),C=cross(j.d,j.dd),D=dot(C,C),c=Math.cos(3*t);
 const kappa=Math.sqrt(D)/v**3;
 const tau_s=K*(30233+167200*c-10830*c*c)*(-3*Math.sin(3*t))/(D*v);
 const derivativeCrossScalar=2*kappa*tau_s*tau_s;
 if(!(Number.isFinite(derivativeCrossScalar)&&derivativeCrossScalar>0))throw Error('Degenerate cusp estimate');
 return {t,kappa,tau_s,quadraticN:-tau_s/2,cubicT:kappa*tau_s/3,derivativeCrossScalar,torsionAtApproximateRoot:j.torsion};
});
const result={criterion:'At each exact torsion zero, B_s=0 and B_ss cross B_sss=2*kappa*tau_s^2*B is nonzero.','records':records,proofScope:'Exact root-simplicity and Frenet argument in the accompanying note; numeric coefficients use approximate root parameters and omit terms vanishing at the exact root. The physical source curve is regular; its unit-binormal map has the cusps.'};
writeFileSync(new URL('./binormal-cusps.json',import.meta.url),JSON.stringify(result,null,2)+'\n');
const table=records.map(r=>`| ${r.t.toFixed(12)} | ${r.kappa.toFixed(9)} | ${r.tau_s.toFixed(9)} | ${r.derivativeCrossScalar.toFixed(9)} |`).join('\n');
writeFileSync(new URL('./binormal-cusps.md',import.meta.url),`# Six pauses are six ordinary cusps

The source curve has nonzero velocity and curvature everywhere, as established
in frame-regularity.md. Its torsion numerator is (57/31250)*Q(cos(3t)), where
Q(c)=-72675+30233c+83600c²-3610c³.

Q is strictly convex on [-1,1]. Q(-1)=-15698 and Q(0)=-72675, so convexity
keeps it negative on [-1,0]. On [0,1], Q'(c)=30233+c*(167200-10830c)>0,
and Q(1)=37548. Thus the one root is in (0,1) and is simple. Its six parameter
preimages have sin(3t) nonzero, making each torsion zero simple as well.

Using source-curve arc length s, the Frenet relations give B_s=-τN.
At a torsion zero:

    B_ss  = -τ_s N
    B_sss = -τ_ss N + 2κτ_s T
    B_ss × B_sss = 2κτ_s² B ≠ 0

The local tangent-plane coordinates therefore have independent quadratic and
cubic leading directions: the ordinary semicubical-cusp condition. These are
cusps of the unit-binormal map, not singularities of the physical source curve.

| Parameter t | Curvature κ | Torsion derivative τ_s | Cross scalar 2κτ_s² |
| ---: | ---: | ---: | ---: |
${table}

The table estimates coefficients at the previously located approximate roots.
The nondegeneracy argument uses exact signs and formulas rather than those
rounded samples. It classifies these six local pauses; it does not establish
completeness of global self-contacts or a global winding number.
`);
console.log(JSON.stringify(records));
