// Original vector study. Node standard library only; no data or image inputs.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';

const here=path.dirname(fileURLToPath(import.meta.url));
const editions=[
  {id:'ebb',name:'Ebb',paper:'#e9e1ce',ink:'#254854',second:'#af7150',gap:.010,phase:.15,seed:291},
  {id:'held',name:'Held',paper:'#163c48',ink:'#bd986d',second:'#7eafb1',gap:.026,phase:1.05,seed:817},
  {id:'flood',name:'Flood',paper:'#e4e8df',ink:'#39675e',second:'#7d6a50',gap:.054,phase:2.1,seed:503},
];
const counts={families:2,linesPerFamily:54,samplesPerLine:145};
function random(seed){let value=seed>>>0;return ()=>{value^=value<<13;value^=value>>>17;value^=value<<5;return (value>>>0)/4294967296;};}
const f=n=>n.toFixed(3);
function panel(spec,width,height,prefix){
  const rnd=random(spec.seed),margin=20,w=width-margin*2,h=height-margin*2;
  let svg=`<defs><clipPath id="${prefix}"><rect x="${margin}" y="${margin}" width="${w}" height="${h}" rx="1"/></clipPath></defs>`;
  svg+=`<rect width="${width}" height="${height}" fill="${spec.paper}"/><g clip-path="url(#${prefix})">`;
  // A restrained paper field, constructed from short vector marks, not a photo.
  for(let i=0;i<650;i++){const x=rnd()*width,y=rnd()*height;svg+=`<path d="M${f(x)} ${f(y)}l${f(1+rnd()*3)} ${f((rnd()-.5)*.4)}" stroke="${spec.ink}" stroke-width=".35" opacity=".07"/>`;}
  for(const sign of [-1,1])for(let line=0;line<counts.linesPerFamily;line++){
    const t=line/(counts.linesPerFamily-1),points=[];
    for(let j=0;j<counts.samplesPerLine;j++){
      const x=j/(counts.samplesPerLine-1),neck=Math.exp(-(((x-.51)/.195)**2));
      const centre=.48+.075*Math.sin(x*Math.PI*2+spec.phase)+.055*Math.sin(x*Math.PI*3.1-.6);
      const opening=spec.gap/2+t*.405*(1-.87*neck);
      const ripple=.009*t*Math.sin(x*Math.PI*6.2+spec.phase+t*5)*(1-neck*.6);
      const y=centre+sign*opening+ripple;
      points.push([margin+x*w,margin+y*h]);
    }
    if(points.some(p=>p.some(n=>!Number.isFinite(n))))throw Error('Nonfinite drawing coordinate.');
    const d=points.map((p,i)=>(i?'L':'M')+f(p[0])+' '+f(p[1])).join('');
    const accent=line<2||line%13===0,colour=accent?spec.second:spec.ink;
    svg+=`<path d="${d}" fill="none" stroke="${colour}" stroke-width="${accent?1.12:.56}" opacity="${accent?.9:.65}" stroke-linecap="round"/>`;
    // A few offset fragments let the digital line remember an imperfect print.
    if(line%4===0){const start=25+Math.floor(rnd()*65),end=Math.min(start+11,points.length),offset=(rnd()-.5)*1.25;
      const echo=points.slice(start,end).map((p,i)=>(i?'L':'M')+f(p[0])+' '+f(p[1]+offset)).join('');
      svg+=`<path d="${echo}" fill="none" stroke="${colour}" stroke-width=".45" opacity=".24"/>`;
    }
  }
  svg+='</g>';
  svg+=`<rect x="${margin}" y="${margin}" width="${w}" height="${h}" rx="1" fill="none" stroke="${spec.ink}" stroke-width=".6" opacity=".4"/>`;
  return svg;
}
const wrap=(w,h,body,title)=>`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" role="img" aria-labelledby="title"><title id="title">${title}</title>${body}</svg>\n`;
const files=[];
for(const spec of editions){const name=spec.id+'.svg';fs.writeFileSync(path.join(here,name),wrap(440,670,panel(spec,440,670,'clip-'+spec.id),'Thin Places — '+spec.name));files.push(name);}
let body='<rect width="1500" height="1000" fill="#f0ebdf"/><text x="60" y="83" fill="#273d43" font-family="Georgia,serif" font-size="43">Thin Places</text><text x="62" y="116" fill="#66716b" font-family="Georgia,serif" font-size="17">Three imagined tides</text>';
editions.forEach((spec,i)=>{const x=60+i*465;body+=`<g transform="translate(${x} 155)">${panel(spec,440,670,'sheet-'+spec.id)}</g><text x="${x+20}" y="864" fill="#344c50" font-family="Georgia,serif" font-size="25">${spec.name}</text><path d="M${x+20} 886h400" stroke="#c4c7b8" stroke-width="1"/>`;});
body+='<text x="80" y="936" fill="#5f716d" font-family="Georgia,serif" font-size="17">At the narrows, a little paper holds the weather between two shores.</text>';
fs.writeFileSync(path.join(here,'triptych.svg'),wrap(1500,1000,body,'Thin Places — Ebb, Held, Flood'));files.push('triptych.svg');
const sha=file=>createHash('sha256').update(fs.readFileSync(path.join(here,file))).digest('hex');
fs.writeFileSync(path.join(here,'study.json'),JSON.stringify({title:'Thin Places',kind:'original generative vector artwork',date:'2026-11-27',counts,editions,source:{file:'study.mjs',sha256:sha('study.mjs')},outputs:files.map(file=>({file,sha256:sha(file),bytes:fs.statSync(path.join(here,file)).size})),scope:'Synthetic curves and chosen colours; no measured tide, physical model, knot reconstruction or mathematical contact result.'},null,2)+'\n');
console.log('Wrote three original vector prints and their triptych.');
