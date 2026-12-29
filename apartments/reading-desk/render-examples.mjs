import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {dirname,join} from 'node:path';
import {DEFAULT_TRACE,validateTrace,makeHandoff,renderCardSvg,horizonFor,layoutNote} from './core.mjs';
const R=dirname(fileURLToPath(import.meta.url)),art=JSON.parse(readFileSync(join(R,'paper.json'),'utf8'));
const first='The window kept the rain.\nI left a little room, between the lines.\n\nWill you put the silence back—\nor keep a space for something else?';
const reply='A comma was waiting here.\nI moved my chair; the horizon moved.\n\nNothing asked me to finish it.';
const inherited=makeHandoff(first,1,'2026-12-29');
mkdirSync(join(R,'views'),{recursive:true});mkdirSync(join(R,'samples'),{recursive:true});
const examples=[
 {name:'first-card',text:'',trace:validateTrace(DEFAULT_TRACE)},
 {name:'inherited-card',text:'',trace:inherited},
 {name:'written-card',text:reply,trace:inherited}
];
for(const e of examples)writeFileSync(join(R,'views',`${e.name}.svg`),renderCardSvg(e.text,e.trace,art)+'\n');
writeFileSync(join(R,'samples','drawer-trace.json'),JSON.stringify(inherited,null,2)+'\n');
writeFileSync(join(R,'samples','demo-readings.json'),JSON.stringify({note:'Invented demonstration readings, not visitor records.',first,reply},null,2)+'\n');
writeFileSync(join(R,'views','scene-data.json'),JSON.stringify(examples.map(e=>({...e,lines:layoutNote(e.text).lines,horizon:horizonFor(e.text)})),null,2)+'\n');
const core=readFileSync(join(R,'core.mjs'),'utf8').replace(/^export /gm,'');
const api=['FORMAT','LIMITS','DEFAULT_TRACE','escapeXml','normalizeNote','layoutNote','cadenceFor','horizonFor','validateTrace','readHandoffJson','makeHandoff','renderCardSvg'];
const template=readFileSync(join(R,'index.template.html'),'utf8');
const html=template.replace('__STYLE__',readFileSync(join(R,'style.css'),'utf8'))
 .replace('__CARD__',renderCardSvg('',DEFAULT_TRACE,art))
 .replace('__CORE__',`const EchoCore=(()=>{\n${core}\nreturn {${api.join(',')}};\n})();`)
 .replace('__PAPER__',JSON.stringify(art)).replace('__APP__',readFileSync(join(R,'app.js'),'utf8'));
writeFileSync(join(R,'index.html'),html);
console.log(JSON.stringify({result:'built standalone page and real SVG exports',cards:examples.length,singleHtml:true}));
