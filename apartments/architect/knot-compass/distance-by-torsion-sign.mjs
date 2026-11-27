import {readFileSync,writeFileSync} from 'node:fs';
import {jet} from './space-curve.mjs';

const prior=JSON.parse(readFileSync(new URL('./binormal-distance.json',import.meta.url)));
const groups={positive:0,negative:0};
const pieces=prior.pieces.map(piece=>{
 const torsion=jet((piece.a+piece.b)/2).torsion;
 if(!Number.isFinite(torsion)||torsion===0)throw Error('Unresolved interior sign');
 const sign=torsion>0?'positive':'negative';
 groups[sign]+=piece.value;
 return {...piece,torsionSign:sign};
});
const distance=groups.positive+groups.negative;
const signed=groups.positive-groups.negative;
if(Math.abs(distance-prior.unitBinormalLengthRadians)>1e-10||Math.abs(signed-prior.signedTorsionIntegral)>1e-10)throw Error('Integral accounts disagree');
const result={method:'Group the previously integrated pieces by midpoint torsion sign; exact torsion-zero count supplies the intervening sign boundaries.',groups,distance,signed,positiveFraction:groups.positive/distance,pieces,scope:'This is a numerical account on one fixed curve, not a winding number or rigorous error bound.'};
writeFileSync(new URL('./distance-by-torsion-sign.json',import.meta.url),JSON.stringify(result,null,2)+'\n');
const note=`# Where the path's distance comes from

For this fixed curve, most of the unit-binormal's travel occurs on portions with
negative Frenet torsion. The positive portions contribute approximately
${(100*result.positiveFraction).toFixed(6)}% of the total spherical distance.

| Torsion sign | Distance on unit sphere, radians |
| --- | ---: |
| Positive | ${groups.positive.toFixed(12)} |
| Negative | ${groups.negative.toFixed(12)} |
| Total distance | ${distance.toFixed(12)} |

The signed torsion integral is the difference of those contributions,
${signed.toFixed(12)}. This sign labels the source curve's torsion; it supplies
no global clockwise direction on the sphere. Distance divided by 2π supplies
no winding number.

The account groups the seven earlier quadrature pieces. Six established
torsion-zero parameters separate their interiors. The positive interval through
the parameter seam appears as two pieces; piece count is not band count.
The absolute and signed totals agree with the earlier independent integrals
within the script's numerical tolerance. No rigorous error bound is claimed.
`;
writeFileSync(new URL('./distance-by-torsion-sign.md',import.meta.url),note);
console.log(JSON.stringify({groups,distance,signed,positiveFraction:result.positiveFraction}));
