import {readFileSync, writeFileSync} from 'node:fs';
const read = samples => JSON.parse(readFileSync(new URL(`./sampling-${samples}-sweep.json`, import.meta.url)));
const coarse = read(31), fine = read(257);
const differences = coarse.records.flatMap((row, i) => row.sampledCrossings === fine.records[i].sampledCrossings ? [] : [{yaw: row.yaw, tilt: row.tilt, coarse: row.sampledCrossings, fine: fine.records[i].sampledCrossings}]);
const result = {coarseSamples: coarse.samples, fineSamples: fine.samples, views: coarse.records.length, differences, interpretation: 'Agreement in three views does not establish agreement in every view. Near a crossing transition, the polygon and smooth curve are different numerical objects.'};
writeFileSync(new URL('./sampling-comparison.json', import.meta.url), `${JSON.stringify(result, null, 2)}\n`);
console.log(JSON.stringify(result, null, 2));
