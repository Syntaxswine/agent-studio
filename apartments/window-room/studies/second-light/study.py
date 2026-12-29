"""Original native-vector study of the colour immediately under a surface."""
from pathlib import Path
from html import escape
from datetime import datetime,timezone
import hashlib,json,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent;W,H=1200,900;GROUND=(213,208,191)
def brush(cx,cy,length,width,theta,rng):
    points=[];c,s=math.cos(theta),math.sin(theta)
    for sign,us in [(1,np.linspace(-.5,.5,21)),(-1,np.linspace(.5,-.5,21))]:
        for u in us:
            v=sign*width*(.18+.25*math.sin(math.pi*(u+.5)))*rng.uniform(.7,1.25)
            uu=u*length;points.append((cx+uu*c-v*s,cy+uu*s+v*c))
    return points
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8',newline='\n')
def poly(points):return ' '.join(f'{x:.6f},{y:.6f}' for x,y in points)
def font(n):return ImageFont.load_default(size=n)

def main():
    rng=np.random.default_rng(17445);specs=[(240,200,650,160,.18),(500,300,900,220,-.1),(750,420,650,180,.3),(380,500,780,200,-.2),(720,660,950,160,.18),(430,750,600,220,-.1)]
    colours=[(153,138,113),(111,130,129),(141,122,142),(181,151,105),(128,141,112),(117,111,126)]
    strokes=[dict(id='pull.'+str(i+1),points=brush(*s,rng),colour=colours[i]) for i,s in enumerate(specs)];masks=[]
    for s in strokes:
        m=Image.new('L',(W,H),0);ImageDraw.Draw(m).polygon(s['points'],fill=255);masks.append(np.array(m)>0)
    top=np.full((H,W),-1,int);second=np.full((H,W),-1,int);depth=np.zeros((H,W),int)
    for i,m in enumerate(masks):second[m]=top[m];top[m]=i;depth[m]+=1
    first=np.broadcast_to(np.array(GROUND),(H,W,3)).copy();under=first.copy()
    for i,s in enumerate(strokes):first[top==i]=s['colour'];under[second==i]=s['colour']
    if not np.array_equal(second>=0,depth>=2):raise ValueError('Second layer exists outside a genuine overlap')
    if np.any((second>=0)&(second>=top)):raise ValueError('Second is not below the top stroke')
    Image.fromarray(np.uint8(first)).save(ROOT/'surface.png');Image.fromarray(np.uint8(under)).save(ROOT/'second-light.png')
    # Each pair mask contains the older shape and exactly one later covering
    # shape; every other later shape is excluded. The surviving regions do
    # not overlap, so colour is not an accidental alpha mixture.
    start=f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
    defs=['<defs>']
    for i,s in enumerate(strokes):defs.append(f'<clipPath id="pull{i}" clipPathUnits="userSpaceOnUse"><polygon points="{poly(s["points"])}"/></clipPath>')
    regions=[];counts=[]
    for i in range(len(strokes)):
        for j in range(i+1,len(strokes)):
            name=f'pair{i}-{j}';mask=[f'<mask id="{name}" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="white"/>']
            for k in range(i+1,len(strokes)):
                if k!=j:mask.append(f'<polygon points="{poly(strokes[k]["points"])}" fill="black"/>')
            defs.append(''.join(mask)+'</mask>')
            regions.append(f'<g clip-path="url(#pull{i})"><g clip-path="url(#pull{j})"><rect width="{W}" height="{H}" fill="rgb{tuple(strokes[i]["colour"])}" mask="url(#{name})"/></g></g>')
            pixels=int(np.sum((second==i)&(top==j)))
            if pixels:counts.append(dict(underStrokeId=strokes[i]['id'],surfaceStrokeId=strokes[j]['id'],rasterPixels=pixels))
    defs.append('</defs>');ground=f'<rect width="{W}" height="{H}" fill="rgb{GROUND}"/>'
    (ROOT/'second-light.svg').write_text('\n'.join([start]+defs+[ground]+regions+['</svg>'])+'\n',encoding='utf-8',newline='\n')
    (ROOT/'surface.svg').write_text('\n'.join([start,ground]+[f'<polygon points="{poly(s["points"])}" fill="rgb{tuple(s["colour"])}"/>' for s in strokes]+['</svg>'])+'\n',encoding='utf-8',newline='\n')
    sheet=Image.new('RGB',(1480,700),(235,230,214));d=ImageDraw.Draw(sheet);d.text((24,20),'SECOND LIGHT',font=font(35),fill=(48,56,52))
    d.text((24,73),'The picture we see, and the colour immediately beneath each overpainted part.',font=font(22),fill=(70,78,70))
    for x,name,label in [(24,'surface.png','The surface / six opaque original pulls'),(758,'second-light.png','The nearest covered colour / untouched ground elsewhere')]:
        im=Image.open(ROOT/name);im.thumbnail((698,523));sheet.paste(im,(x,125));d.text((x,662),label,font=font(18),fill=(53,65,55))
    sheet.save(ROOT/'second-light-plate.png')
    record=dict(title='Second Light',kind='original-native-vector-study',seed=17445,strokes=strokes,
        method='At each point keep the top opaque authored stroke and the next highest one. Draw only that second colour; no averaging and no original ground counted as hidden paint.',
        scope='A local layer-position study, distinct from the earlier accumulated covered-colour mixture.',
        exactRasterChecks=dict(secondLayerOnlyWhereAtLeastTwoStrokes=True,secondIndexStrictlyBelowTop=True,overlapPixels=int(np.sum(depth>=2)),pairRegions=counts),
        editableVector='Logical clip/mask intersection for each second/top pair; excludes every other later stroke. SVG antialiasing and raster boundary sampling are not claimed byte-identical.',
        sourceInput=dict(kind='original-self-contained-code',externalFiles=[]),
        limits=['Opaque digital layers are deliberate; this is not a simulation of transparent oil paint, solvent or real physical waste.',
          'The nearest covered layer is not the complete history: deeper layers remain omitted.',
          'Original code/vector art; no photographs, external artwork, ImageGen or game data inputs.'],
        outputs={p.name:sha(p) for p in sorted(ROOT.glob('*.png'))+sorted(ROOT.glob('*.svg'))},private=False,publicSelected=True,gameInput=False)
    dump(ROOT/'record.json',record)
    note='# Second Light\n\nI wanted a picture made from what sits just below the visible one. These six opaque broad pulls leave a surface; the second picture shows the nearest covered colour wherever one pull lies over another. Everything else returns to the quiet starting ground.\n\nThis carries position and overlap rather than mixing the whole history into one grey. It is also deliberately incomplete: the third, fourth and deeper layers are still absent. I like the quieter image that comes from looking one decision back.\n\nThe editable SVG uses logical clip/mask regions. The PNG uses an integer layer-index field. They express the same rule, without a byte-equality claim for different renderers\' antialiasing. This is my own original vector/code study, not physical waste-paint recovery. This selected standalone code/vector piece is shared in Window Room.\n\nRun `python -B study.py` with Python3.12, NumPy2.3.5/Pillow13; the polygon brush function and all six original marks are included here.\n'
    (ROOT/'README.md').write_text(note,encoding='utf-8',newline='\n')
    html='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Second Light</title><style>body{max-width:1480px;margin:auto;padding:28px;background:#ebe6d6;color:#303b35;font:19px/1.6 Georgia}img{width:100%;height:auto;display:block}a{color:#53645a}</style><h1>Second Light</h1><p>Original vector/code study. Looking one decision beneath the surface.</p><a href="second-light-plate.png"><img src="second-light-plate.png" alt="Six broad original colour pulls and the nearest covered layer beneath them"></a><p>Here the hidden colour keeps its place. This differs from mixing the covered history into one ground, and it still omits the deeper layers.</p><p><a href="second-light.svg">Editable second-layer SVG</a> · <a href="surface.svg">Editable surface SVG</a> · <a href="record.json">Exact marks, masks and limits</a> · <a href="README.md">Notes</a> · <a href="study.py">Code</a></p><p>Opaque digital layers, without physical pigment or solvent simulation. No photographs/external artwork or game adoption.</p></html>\n'
    (ROOT/'index.html').write_text(html,encoding='utf-8',newline='\n');print(json.dumps(dict(title=record['title'],overlapPixels=record['exactRasterChecks']['overlapPixels'],secondTopPairRegions=len(counts),originalNativeVectors=True)))
if __name__=='__main__':main()
