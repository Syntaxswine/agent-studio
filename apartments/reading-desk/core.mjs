// The Echo Index: bounded, word-free handoffs and a pure SVG drawing core.
export const FORMAT = 'echo-index-handoff-v1';
export const LIMITS = Object.freeze({characters:420, columns:62, rows:8, fileBytes:65536, generation:1000000000});
export const SVG_NS = 'http://www.w3.org/2000/svg';
export const PUNCTUATION = new Set(Array.from('.,;:!?—–-\'"()[]…“”‘’'));
export const DEFAULT_TRACE = {
  format:FORMAT, generation:1, createdAt:'2026-12-29',
  impressions:[{ch:',',col:14,row:0,weight:.34},{ch:'—',col:31,row:1,weight:.42},
    {ch:'.',col:44,row:1,weight:.38},{ch:';',col:19,row:2,weight:.52},
    {ch:'?',col:38,row:3,weight:.36},{ch:'.',col:27,row:4,weight:.32}],
  spacing:[], cadence:null
};
const fail = message => { throw new Error(message); };
const round = value => Number(value.toFixed(4));
export function escapeXml(value) {
  return String(value).replace(/[&<>"']/g, ch => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&apos;'}[ch]));
}
function record(value, keys, label) {
  if (!value || typeof value !== 'object' || Array.isArray(value)) fail(`${label} must be a record.`);
  if (Object.keys(value).some(key => !keys.includes(key))) fail(`${label} contains an unsupported field.`);
}
function integer(value, min, max, label) {
  if (!Number.isSafeInteger(value) || value < min || value > max) fail(`${label} is outside this card.`);
  return value;
}
function number(value, min, max, label) {
  if (typeof value !== 'number' || !Number.isFinite(value) || value < min || value > max) fail(`${label} is outside this card.`);
  return value;
}
function xmlSafe(text) {
  return Array.from(text).every(ch => { const n=ch.codePointAt(0); return n===9 || n===10 || n===13 || (n>=32 && n<=0xd7ff) || (n>=0xe000 && n<=0xfffd) || (n>=0x10000 && n<=0x10ffff); });
}
export function normalizeNote(text) {
  if (typeof text !== 'string') fail('The note must be text.');
  return text.replace(/\r\n?/g,'\n');
}
export function layoutNote(text) {
  const note=normalizeNote(text), expanded=note.replace(/\t/g,'    '), lines=[], explicitBreaks=[];
  if (!xmlSafe(note)) fail('This character cannot be kept in an SVG card.');
  if (Array.from(expanded).length>LIMITS.characters) fail('Keep this card to 420 characters, including spaces.');
  const paragraphs=expanded.split('\n');
  for (let p=0;p<paragraphs.length;p++) {
    let chars=Array.from(paragraphs[p]);
    while (chars.length>LIMITS.columns) {
      let cut=LIMITS.columns;
      for (let i=LIMITS.columns-1;i>=20;i--) if (chars[i]===' ') {cut=i+1;break;}
      lines.push(chars.slice(0,cut).join('')); chars=chars.slice(cut);
    }
    lines.push(chars.join(''));
    if (p<paragraphs.length-1) explicitBreaks.push({row:lines.length-1,col:Math.min(chars.length,LIMITS.columns-1)});
  }
  if (lines.length>LIMITS.rows) fail('This card has eight lines. Keep fewer line breaks or a shorter note.');
  return {note,lines,explicitBreaks};
}
export function cadenceFor(text) {
  const words=text.trim() ? text.trim().split(/\s+/u) : [];
  const letters=Array.from(text).filter(ch=>/\p{L}/u.test(ch));
  const vowels=letters.filter(ch=>/[aeiouy]/i.test(ch));
  const sentenceLengths=[];let count=0;
  for (const word of words) {count++;if (/[.!?][)\]"'”’]*$/.test(word)) {sentenceLengths.push(count);count=0;}}
  if (count) sentenceLengths.push(count);
  return {wordCount:words.length,pauseCount:(text.match(/[.,;:!?—–\-\n]/gu)||[]).length,
    vowelShare:round(letters.length ? vowels.length/letters.length : 0),
    meanWordLength:round(words.length ? words.reduce((s,w)=>s+Array.from(w).length,0)/words.length : 0),sentenceLengths};
}
export function horizonFor(text) {
  const words=text.trim() ? text.trim().split(/\s+/u) : [];
  const points=[[56,92]], steps=Math.min(words.length,36);
  for (let i=0;i<steps;i++) {
    const bin=words.slice(Math.floor(i*words.length/steps),Math.floor((i+1)*words.length/steps));
    const mean=bin.reduce((s,w)=>s+Array.from(w).length*3.2+(w.match(/[aeiouy]/gi)||[]).length*2.5,0)/bin.length;
    const pause=bin.some(w=>/[.,;:!?—–\-][)\]"'”’]*$/.test(w));
    points.push([round(56+(i+1)*688/steps),round(pause ? 98 : 92-Math.min(mean,42))]);
  }
  if (!steps) points.push([744,92]);
  return points;
}
export function validateTrace(input) {
  record(input,['format','generation','createdAt','impressions','spacing','cadence'],'Handoff');
  if (input.format!==FORMAT) fail('This is not an Echo Index handoff.');
  const generation=integer(input.generation,1,LIMITS.generation,'Layer');
  if (typeof input.createdAt!=='string' || !/^\d{4}-\d{2}-\d{2}$/.test(input.createdAt) || new Date(`${input.createdAt}T00:00:00Z`).toISOString().slice(0,10)!==input.createdAt) fail('The handoff date is invalid.');
  if (!Array.isArray(input.impressions) || input.impressions.length>LIMITS.characters) fail('Too many graphite impressions.');
  const impressions=input.impressions.map(item=>{
    record(item,['ch','col','row','weight'],'Impression');
    if (!PUNCTUATION.has(item.ch)) fail('Handoffs can carry punctuation, not letters or words.');
    return {ch:item.ch,col:integer(item.col,0,61,'Column'),row:integer(item.row,0,7,'Row'),weight:number(item.weight,0,.7,'Graphite weight')};
  });
  const rawSpacing=input.spacing===undefined ? [] : input.spacing;
  if (!Array.isArray(rawSpacing) || rawSpacing.length>LIMITS.characters) fail('Too many spacing impressions.');
  const spacing=rawSpacing.map(item=>{
    record(item,['kind','col','row','span'],'Spacing');
    if (!['space','break'].includes(item.kind)) fail('The spacing kind is unknown.');
    const col=integer(item.col,0,61,'Space column'),row=integer(item.row,0,7,'Space row');
    const span=integer(item.span,1,item.kind==='break' ? 1 : 62-col,'Space span');
    return {kind:item.kind,col,row,span};
  });
  let cadence=null;
  if (input.cadence!==undefined && input.cadence!==null) {
    const c=input.cadence;record(c,['wordCount','pauseCount','vowelShare','meanWordLength','sentenceLengths'],'Cadence');
    if (!Array.isArray(c.sentenceLengths) || c.sentenceLengths.length>LIMITS.characters) fail('The sentence trace is too long.');
    const sentenceLengths=c.sentenceLengths.map(n=>integer(n,1,LIMITS.characters,'Sentence length'));
    cadence={wordCount:integer(c.wordCount,0,420,'Word count'),pauseCount:integer(c.pauseCount,0,420,'Pause count'),vowelShare:number(c.vowelShare,0,1,'Vowel share'),meanWordLength:number(c.meanWordLength,0,420,'Mean word length'),sentenceLengths};
    if (sentenceLengths.reduce((s,n)=>s+n,0)!==cadence.wordCount) fail('The sentence counts do not match the cadence.');
  }
  return {format:FORMAT,generation,createdAt:input.createdAt,impressions,spacing,cadence};
}
export function readHandoffJson(json) {
  if (typeof json!=='string' || new TextEncoder().encode(json).length>LIMITS.fileBytes) fail('This handoff is too large for the drawer.');
  return validateTrace(JSON.parse(json));
}
export function makeHandoff(text,priorGeneration=1,createdAt=new Date().toISOString().slice(0,10)) {
  const layout=layoutNote(text),impressions=[],spacing=[];
  layout.lines.forEach((line,row)=>{
    const chars=Array.from(line);
    for (let col=0;col<chars.length;col++) {
      const ch=chars[col];
      if (PUNCTUATION.has(ch)) impressions.push({ch,col,row,weight:row===2 ? .48 : .32});
      if (ch===' ') {let span=1;while(chars[col+span]===' ')span++;spacing.push({kind:'space',col,row,span});col+=span-1;}
    }
  });
  for (const point of layout.explicitBreaks) spacing.push({kind:'break',...point,span:1});
  return validateTrace({format:FORMAT,generation:integer(priorGeneration,1,LIMITS.generation-1,'Layer')+1,createdAt,impressions,spacing,cadence:cadenceFor(layout.note)});
}
const poly=points=>points.map(p=>p.join(',')).join(' ');
const path=points=>'M '+points.map(p=>p.join(',')).join(' L ');
export function renderCardSvg(text,rawTrace,art) {
  const trace=validateTrace(rawTrace),layout=layoutNote(text),horizon=horizonFor(layout.note);
  const ink=escapeXml(art.ink),paper=escapeXml(art.paper);
  const fields=art.fields.map(f=>`<polygon points="${poly(f.points)}" fill="${escapeXml(f.fill)}" opacity="${f.opacity}"/>`).join('');
  const fibres=art.fibres.map((f,i)=>`<path d="${path(f)}" fill="none" stroke="${i%2 ? '#a99d85' : '#faf6e8'}" stroke-width=".45" opacity="${trace.cadence ? .15+trace.cadence.vowelShare*.06 : .15}"/>`).join('');
  const folds=art.folds.map(f=>`<path d="${path(f.points)}" fill="none" stroke="${f.stroke}" stroke-width="${f.width}" opacity="${f.opacity}"/>`).join('');
  const graphite=trace.impressions.map((item,i)=>{
    const x=60+item.col*10.8,y=174+item.row*38;
    const smudge=item.row===2 ? `<path d="M${x-5},${y+3}l8,-2 8,3 -7,3 -10,-1Z" fill="#797975" opacity=".09"/>` : '';
    return `${smudge}<text x="${x}" y="${y}" opacity="${item.weight}">${escapeXml(item.ch)}</text>`;
  }).join('');
  const gaps=trace.spacing.map(item=>{
    const x=60+item.col*10.8,y=174+item.row*38;
    return item.kind==='space' ? `<path d="M${x},${y+2}l${Math.max(3,item.span*10.8-3)},-.7"/>` : `<path d="M${x+1},${y+1}l-2,7 -4,2"/>`;
  }).join('');
  const hatch=horizon.slice(1).map(([x,y],i)=>`<path d="M${x-3},${Math.min(y+4,108)}l-2,${Math.max(0,108-y-4)}" opacity="${i%3===0 ? .16 : .07}"/>`).join('');
  const note=layout.lines.map((line,i)=>`<text x="60" y="${174+i*38}" xml:space="preserve">${escapeXml(line)}</text>`).join('');
  return `<svg id="card-svg" xmlns="${SVG_NS}" viewBox="0 0 800 512" role="img" aria-labelledby="card-title card-desc"><title id="card-title">The Echo Index</title><desc id="card-desc">An uneven paper card with inherited graphite pauses, a new cadence horizon and the writer's note.</desc><defs><clipPath id="paper-clip"><polygon points="${poly(art.edge)}"/></clipPath></defs><g id="paper-surface"><path id="card-edge" d="${path(art.edge)} Z" fill="${paper}"/><g clip-path="url(#paper-clip)">${fields}${fibres}</g><path d="M56 128L744 128" stroke="#b78154" stroke-width="1.1" opacity=".56"/><g id="ruled-lines" stroke="#657e87" stroke-width=".8" opacity=".2">${Array.from({length:8},(_,i)=>`<path d="M56 ${178+i*38}H744"/>`).join('')}</g></g><g id="fold-crease" clip-path="url(#paper-clip)">${folds}</g><g id="graphite-impressions" font-family="Courier New,Courier,monospace" font-size="18" fill="#525d60">${graphite}<g fill="none" stroke="#67716e" stroke-width=".9" opacity=".15">${gaps}</g></g><g id="rhythm-horizon"><path d="${path(horizon)} L744,108 L56,108Z" fill="#697664" opacity=".08"/><g fill="none" stroke="#5a6964" stroke-width=".8">${hatch}</g><path id="horizon-path" d="${path(horizon)}" fill="none" stroke="#4c615d" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/><circle id="horizon-marker" cx="${horizon.at(-1)[0]}" cy="${horizon.at(-1)[1]}" r="2.6" fill="#b38355"/></g><g id="exported-text" font-family="Courier New,Courier,monospace" font-size="18" fill="${ink}">${note}</g><text id="card-stamp" x="56" y="482" font-family="Georgia,serif" font-size="11" fill="#777b72" letter-spacing=".8">READING DESK · LAYER ${String(trace.generation).padStart(2,'0')}</text><metadata id="writer-note">${escapeXml(JSON.stringify({note:layout.note}))}</metadata></svg>`;
}
