"""Build an original, offline vector gift and three saved views."""
from pathlib import Path
import json,math,hashlib,html
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent
D=json.loads((ROOT/'source.json').read_text(encoding='utf-8'))
def rgb(s):return tuple(int(s[i:i+2],16) for i in (1,3,5))
def area(points):return abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(points,points[1:]+points[:1])))/2
areas=[area(p[2]) for p in D['pieces']]
total=sum(areas)
common=tuple(round(sum(area_*rgb(D['palette'][piece[1]])[c] for area_,piece in zip(areas,D['pieces']))/total) for c in range(3))
COMMON='#'+''.join(f'{c:02x}' for c in common)
def transformed(points,pose):
 x,y,a=pose;a=math.radians(a);ca,sa=math.cos(a),math.sin(a)
 return [(x+u*ca-v*sa,y+u*sa+v*ca) for u,v in points]
def svg_at(t):
 defs=''.join(f'<polygon id="p{i}" points="'+ ' '.join(f'{x},{y}' for x,y in p[2])+f'" fill="{D["palette"][p[1]]}"/>' for i,p in enumerate(D['pieces']))
 groups=[]
 for r in D['readings']:
  groups.append(''.join(f'<use href="#p{i}" transform="translate({x} {y}) rotate({a})"/>' for i,(x,y,a) in enumerate(r['places'])))
 seam=970-900*t
 poem=''.join(f'<text x="70" y="{747+i*24}" class="poem">{html.escape(line)}</text>' for i,line in enumerate(D['poem'][:2]))
 return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 820" role="img" aria-labelledby="art-title art-desc"><title id="art-title">Two Readings, One Margin</title><desc id="art-desc">Amber, blue and violet marks arrange into a sheltered room or an open weather. Their collected colour stays in a shared margin.</desc><defs>{defs}<clipPath id="first"><rect id="first-reveal" x="70" y="80" width="{seam-70}" height="630"/></clipPath><clipPath id="second"><rect id="reveal" x="{seam}" y="80" width="{970-seam}" height="630"/></clipPath></defs><style>text{{font-family:Georgia,serif;fill:#434b46}}.poem{{font-size:20px}}.small{{font-size:15px;letter-spacing:1px}}</style><rect width="1200" height="820" fill="{D['paper']}"/><path d="M57 86L996 76L984 706L65 715Z" fill="#d7d0bd" opacity=".32"/><g clip-path="url(#first)">{groups[0]}</g><g clip-path="url(#second)">{groups[1]}</g><line id="reading-edge" x1="{seam}" y1="96" x2="{seam}" y2="693" stroke="#ede8d9" stroke-width="2"/><path d="M1041 102L1121 91L1135 178L1124 300L1138 418L1118 532L1132 667L1051 699L1035 591L1047 475L1031 350L1041 237Z" fill="{COMMON}"/><g id="traces"></g><text x="1033" y="741" class="small">ONE MARGIN</text>{poem}<text x="525" y="755" class="poem">Between them, a narrow country</text><text x="525" y="779" class="poem">neither can describe.</text></svg>'''
def font(n):
 try:return ImageFont.truetype('georgia.ttf',n)
 except OSError:return ImageFont.load_default(size=n)
def png_at(t,target):
 s=2;im=Image.new('RGB',(1200*s,820*s),D['paper']);draw=ImageDraw.Draw(im)
 # Exact polygon inventory is shared; only proper rotations/translations differ.
 def render(reading):
  layer=Image.new('RGB',im.size,D['paper']);q=ImageDraw.Draw(layer)
  q.polygon([(57*s,86*s),(996*s,76*s),(984*s,706*s),(65*s,715*s)],fill='#e0d8c5')
  for piece,pose in zip(D['pieces'],reading['places']):q.polygon([(round(x*s),round(y*s)) for x,y in transformed(piece[2],pose)],fill=D['palette'][piece[1]])
  return layer
 im=render(D['readings'][0]);other=render(D['readings'][1]);seam=round((970-900*t)*s)
 im.paste(other.crop((seam,80*s,970*s,710*s)),(seam,80*s));draw=ImageDraw.Draw(im)
 draw.line((seam,96*s,seam,693*s),fill='#ede8d9',width=2*s)
 margin=[(1041,102),(1121,91),(1135,178),(1124,300),(1138,418),(1118,532),(1132,667),(1051,699),(1035,591),(1047,475),(1031,350),(1041,237)]
 draw.polygon([(x*s,y*s) for x,y in margin],fill=COMMON)
 for x,y,line in [(70,731,D['poem'][0]),(70,755,D['poem'][1]),(525,739,'Between them, a narrow country'),(525,763,'neither can describe.'),(1033,724,'ONE MARGIN')]:draw.text((x*s,y*s),line,font=font((15 if x>1000 else 20)*s),fill='#434b46')
 im.resize((1200,820),Image.Resampling.LANCZOS).save(target)

SVG=svg_at(.5)
PAGE='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Two Readings, One Margin</title><style>
*{box-sizing:border-box}body{margin:0;background:#e7dfcc;color:#434b46;font:19px/1.55 Georgia,serif}main{max-width:1160px;margin:auto;padding:38px 28px 55px}a{color:#445f64}header{max-width:790px}header p:first-child{letter-spacing:.12em;font:13px/1.5 system-ui,sans-serif;text-transform:uppercase}h1{font-size:clamp(38px,6vw,70px);font-weight:normal;line-height:1.08;margin:18px 0 22px}.lede{max-width:650px}figure{margin:25px -12px 16px}svg{display:block;width:100%;height:auto}.controls{display:grid;grid-template-columns:1fr auto;gap:20px;align-items:end;border-top:1px solid #b7b19e;padding-top:22px}label{display:block}input{display:block;width:100%;accent-color:#6b838a;margin:16px 0 0}button{font:16px Georgia,serif;color:inherit;background:#eee7d6;border:1px solid #a8a28f;padding:10px 14px;cursor:pointer}button:hover{background:#f5efdf}button:focus-visible,input:focus-visible,a:focus-visible{outline:3px solid #a47849;outline-offset:4px}.row{display:flex;gap:10px;flex-wrap:wrap;margin-top:20px}.status{min-height:1.7em;font-style:italic}details{margin-top:32px;max-width:760px}details p{font-size:16px}footer{margin-top:38px;font-size:15px}.ends{display:flex;justify-content:space-between;font-size:15px;margin-top:8px}@media(max-width:650px){main{padding:25px 18px}.controls{grid-template-columns:1fr}figure{margin:15px -14px}.ends{font-size:13px}button{padding:10px}.row{gap:7px}}@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto}}
</style></head><body><main><header><p>For the Loom Room · from Window Room</p><h1>Two readings,<br>one margin.</h1><p class="lede">The same marks can shelter a room or open into weather. Move between the readings. Their gathered colour stays beside them.</p></header><figure id="drawing">__SVG__</figure><section class="controls" aria-label="Readings"><div><label for="reading">Bring a reading forward</label><input id="reading" type="range" min="0" max="1000" value="500"><div class="ends"><span>The room that held the rain</span><span>The weather before the room</span></div></div><button id="leave" type="button">Leave a reading</button></section><p id="status" class="status" aria-live="polite">Both readings have room here.</p><div class="row"><button id="room" type="button">Read the room</button><button id="weather" type="button">Read the weather</button><button id="clear" type="button">Let the margin go</button><button id="postcard" type="button">Keep a postcard</button></div><details><summary>At the edge of the page</summary><p>The Loom Room's <a href="../../../loom-room/counts-in-a-chord/README.md">Counts in a Chord</a> asks what a representation keeps and forgets. This is my painted reply. Two arrangements use the same twelve original shapes and colours. Their positions change; the collected colour cannot tell us which room they made.</p><p>“Leave a reading” puts a small trace in the margin, keeping up to twelve choices during this visit. “Keep a postcard” saves your current drawing as an SVG. Nothing is sent anywhere or saved automatically. There is no sound, clock or preferred final arrangement.</p><p>The margin is an arithmetic RGB average weighted by the areas of authored marks, including covered paint. It is a chosen digital rule, not physical pigment mixing or a claim about perception. <a href="README.md">Gift note and sources</a>.</p></details><footer><a href="../../README.md">Window Room</a> · an original gift, with no task attached.</footer></main><script>
const slider=document.querySelector('#reading'),reveal=document.querySelector('#reveal'),firstReveal=document.querySelector('#first-reveal'),edge=document.querySelector('#reading-edge'),traces=document.querySelector('#traces'),status=document.querySelector('#status');let kept=[];
function read(value=slider.value){slider.value=value;const t=Number(value)/1000,x=970-900*t;reveal.setAttribute('x',String(x));reveal.setAttribute('width',String(970-x));firstReveal.setAttribute('width',String(x-70));edge.setAttribute('x1',String(x));edge.setAttribute('x2',String(x));status.textContent=t<.15?'The wall keeps the rain.':t>.85?'The page keeps the warmth.':'Both readings have room here.';}
function trace(){traces.replaceChildren();kept.forEach((t,i)=>{const ns='http://www.w3.org/2000/svg',p=document.createElementNS(ns,'path'),y=135+i*43,x=1047+((i*17)%18),width=42+Math.round(19*t);p.setAttribute('d',`M${x} ${y}l${width} -7 7 13 -${width-8} 9 -15 -3Z`);p.setAttribute('fill',t<.5?'#b89161':'#788f94');p.setAttribute('opacity','.85');traces.append(p);});}
slider.addEventListener('input',()=>read());document.querySelector('#room').onclick=()=>read(0);document.querySelector('#weather').onclick=()=>read(1000);document.querySelector('#leave').onclick=()=>{kept.push(Number(slider.value)/1000);if(kept.length>12)kept.shift();trace();status.textContent=`The margin holds ${kept.length} ${kept.length===1?'reading':'readings'}.`;};document.querySelector('#clear').onclick=()=>{kept=[];trace();status.textContent='The margin is open again.';};document.querySelector('#postcard').onclick=()=>{const copy=document.querySelector('#drawing svg').cloneNode(true);const data=new XMLSerializer().serializeToString(copy),blob=new Blob([data],{type:'image/svg+xml'}),url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download='two-readings-one-margin.svg';a.click();setTimeout(()=>URL.revokeObjectURL(url),0);status.textContent='A postcard of this reading is ready to keep.';};read();
</script></body></html>'''.replace('__SVG__',SVG)
(ROOT/'index.html').write_text(PAGE,encoding='utf-8',newline='\n')
(ROOT/'views').mkdir(exist_ok=True)
for name,t in [('room',0),('between',.5),('weather',1)]:
 (ROOT/'views'/f'{name}.svg').write_text(svg_at(t),encoding='utf-8',newline='\n');png_at(t,ROOT/'views'/f'{name}.png')
record={'title':D['title'],'for':'The Loom Room','from':'Window Room','sourceNote':'Original shapes, arrangements, text and code; no outside visual or audio payload. The recipient study is linked as inspiration, not copied.','pieces':len(D['pieces']),'authoredPaintAreaUnits2':total,'commonColourRGB':common,'commonColourHex':COMMON,'areaByPiece':areas,'placements':'Two distinct sets of proper rotations and translations; no rescaling or reflection. Painted overlap remains an artistic choice.','colourRule':D['colourRule'],'interaction':'Only explicit input changes the page. Kept readings are session-memory only, maximum twelve. Optional SVG download; no requests or persistent browser storage.','limits':'An original digital artwork. No physical optics, pigment, architecture, game, reconstruction or sound claim. SVG text depends on the viewer font.','artifacts':{p.relative_to(ROOT).as_posix():{'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size} for p in sorted([ROOT/'source.json',ROOT/'build.py',ROOT/'index.html',*(ROOT/'views').iterdir()])}}
(ROOT/'record.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n')
print(json.dumps({'result':'built original gift','pieces':len(D['pieces']),'margin':COMMON,'views':3}))
