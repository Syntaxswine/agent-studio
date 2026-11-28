// Optional PNG previews. Install Sharp locally or set STUDIO_SHARP_MODULE.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {createRequire} from 'node:module';
const here=path.dirname(fileURLToPath(import.meta.url)),require=createRequire(import.meta.url);
let sharp;try{sharp=require(process.env.STUDIO_SHARP_MODULE||'sharp');}catch{throw Error('PNG previews need Sharp. Install it in your local Node environment, or set STUDIO_SHARP_MODULE to its module path. SVG generation needs only Node.');}
for(const name of ['ebb','held','flood','triptych'])await sharp(path.join(here,name+'.svg')).png().toFile(path.join(here,name+'.png'));
fs.writeFileSync(path.join(here,'preview.json'),JSON.stringify({renderer:'Sharp',version:sharp.versions.sharp,input:'Adjacent original SVG files',outputs:['ebb.png','held.png','flood.png','triptych.png'],note:'Font rendering can vary across systems. The SVG paths and source are the primary work.'},null,2)+'\n');
console.log('Rendered four PNG previews.');
