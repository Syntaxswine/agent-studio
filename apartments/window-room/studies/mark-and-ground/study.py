"""Private original vector experiment: a history of covered colour, not pigment science."""
from pathlib import Path
from html import escape
import hashlib,json,math,zipfile
import numpy as np
from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parent
W,H=900,560
PALETTE=[(164,132,96),(98,116,120),(135,117,139),(137,148,118),(184,158,117),(110,101,114)]
GROUND=np.array([203,199,180],float)

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8',newline='\n')
def font(n):return ImageFont.load_default(size=n)
def brush(cx,cy,length,width,theta,rng):
    points=[];c,s=math.cos(theta),math.sin(theta)
    for sign,us in [(1,np.linspace(-.5,.5,21)),(-1,np.linspace(.5,-.5,21))]:
        for u in us:
            v=sign*width*(.18+.25*math.sin(math.pi*(u+.5)))*rng.uniform(.7,1.25)
            uu=u*length;points.append((cx+uu*c-v*s,cy+uu*s+v*c))
    return points

def stroke_data():
    rng=np.random.default_rng(8721);specs=[(155,150,430,145,.15),(440,225,620,175,-.12),(650,120,430,110,.3),
      (270,365,520,155,-.25),(585,380,610,175,.12),(775,290,350,110,-.5)]
    return [dict(id='pull.'+str(i+1),colour=PALETTE[i],alpha=.88,points=brush(*s,rng)) for i,s in enumerate(specs)]

def masks(strokes):
    result=[]
    for s in strokes:
        im=Image.new('L',(W,H),0);ImageDraw.Draw(im).polygon(s['points'],fill=round(s['alpha']*255));result.append(np.array(im,dtype=float)/255)
    return result

def trial(strokes,mask,order):
    rgb=np.broadcast_to(GROUND,(H,W,3)).copy();weights=np.zeros((len(strokes),H,W),float);lost=np.zeros(len(strokes));deposited=np.zeros(len(strokes))
    for i in order:
        a=mask[i];removed=weights*a;lost+=removed.sum(axis=(1,2));weights-=removed
        weights[i]+=a;deposited[i]+=a.sum();rgb=rgb*(1-a[:,:,None])+np.array(strokes[i]['colour'])*a[:,:,None]
    remaining=weights.sum(axis=(1,2))
    if not np.allclose(deposited-lost,remaining,atol=1e-8):raise ValueError('History mass bookkeeping failed')
    residue=lost@np.array([s['colour'] for s in strokes])/lost.sum()
    return np.uint8(np.rint(rgb)),residue,dict(order=[strokes[i]['id'] for i in order],coveredWeightByStroke=lost.tolist(),depositedWeightByStroke=deposited.tolist(),visibleWeightByStroke=remaining.tolist(),occludedColourEncodedRGB=residue.tolist(),weightedUnits='alpha-covered raster pixel units; no physical paint quantity',groundExcluded=True)

def svg(strokes,order,ground,path):
    lines=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',f'<rect width="{W}" height="{H}" fill="rgb{tuple(round(x) for x in ground)}"/>']
    for i in order:
        s=strokes[i];lines.append('<polygon points="'+' '.join(f'{x:.5f},{y:.5f}' for x,y in s['points'])+'" fill="rgb'+str(tuple(s['colour']))+'" opacity="'+str(round(s['alpha']*255)/255)+'"/>')
    path.write_text('\n'.join(lines+['</svg>'])+'\n',encoding='utf-8',newline='\n')

def next_field(residue,strokes):
    # These new strokes are fixed between both trials; only their borrowed ground changes.
    rgb=np.broadcast_to(residue,(H,W,3)).copy();chosen=[{**strokes[0],'colour':(200,178,140),'alpha':.63},
      {**strokes[2],'colour':(144,165,167),'alpha':.50},{**strokes[4],'colour':(184,170,171),'alpha':.38}]
    mm=masks(chosen)
    for s,a in zip(chosen,mm):rgb=rgb*(1-a[:,:,None])+np.array(s['colour'])*a[:,:,None]
    return np.uint8(np.rint(rgb)),chosen

def main():
    strokes=stroke_data();mm=masks(strokes);reports=[];images=[]
    for name,order in [('forward',list(range(6))),('reverse',list(reversed(range(6))))]:
        rgb,residue,report=trial(strokes,mm,order);report['trial']=name;reports.append(report)
        Image.fromarray(rgb).save(ROOT/(name+'-painting.png'));svg(strokes,order,GROUND,ROOT/(name+'-painting.svg'))
        swatch=np.broadcast_to(residue,(H,W,3)).copy();Image.fromarray(np.uint8(np.rint(swatch))).save(ROOT/(name+'-ground.png'))
        after,chosen=next_field(residue,strokes);Image.fromarray(after).save(ROOT/(name+'-next.png'));svg(chosen,list(range(3)),residue,ROOT/(name+'-next.svg'))
        images.extend([name+'-painting.png',name+'-ground.png',name+'-next.png'])
    a,b=[np.array(r['occludedColourEncodedRGB']) for r in reports]
    if np.linalg.norm(a-b)<1:raise ValueError('The order study did not produce a distinguishable record')
    sheet=Image.new('RGB',(1470,830),(235,230,214));d=ImageDraw.Draw(sheet);d.text((24,16),'UNDER THE NEXT PAINTING',font=font(35),fill=(48,56,52))
    d.text((24,66),'Same six colours. Reversed order. Only covered paint contributes to the next ground.',font=font(20),fill=(69,76,69))
    for row,name in enumerate(['forward','reverse']):
        for col,suffix in enumerate(['painting','ground','next']):
            im=Image.open(ROOT/(name+'-'+suffix+'.png'));im.thumbnail((460,287));x,y=24+col*482,132+row*337;sheet.paste(im,(x,y))
            text=['One history of broad pulls','Colour left behind by coverage','The next three fixed pulls'][col];d.text((x,y+292),text,font=font(17),fill=(51,61,55))
        d.text((24,111+row*337),'FORWARD' if row==0 else 'REVERSED',font=font(17),fill=(104,91,73))
    d.text((24,800),'A digital bookkeeping analogy: encoded RGB arithmetic, no real pigment/solvent/oil claim. Private study / Artist.',font=font(17),fill=(69,76,69));sheet.save(ROOT/'under-next-plate.png')
    record=dict(title='Under the Next Painting',kind='private-original-code-vector-study',seed=8721,strokes=strokes,trials=reports,
      residueDifferenceEncodedRGBEuclidean=float(np.linalg.norm(a-b)),selfDirected=True,publicSelected=False,gameInput=False,
      inputFiles=[],privatePhotographInputs=[],externalArtworkInputs=[],imageGenUsed=False,
      method='Record per-stroke contribution that is occluded by later alpha coverage; remove it from surviving layer weights. Mix ONLY covered authored colours by their lost contribution, excluding ground. Use that record as the next ground.',
      limits=['No physical waste is created, recovered or simulated. Covered digital colour is an artistic analogy to waste paint.',
       'Encoded RGB arithmetic is not subtractive pigment mixing, perceived colour calibration, or a physical oil-paint recipe.',
       'Order changes both the first picture and its occlusion history; these are not visually identical final pictures with secretly different histories.',
       'The later three pulls are fixed while only their borrowed ground changes. No game adoption or publication selected.'],
      outputs=[dict(path=x.name,sha256=sha(x)) for x in sorted(ROOT.glob('*.png'))+sorted(ROOT.glob('*.svg'))])
    dump(ROOT/'study.json',record)
    text='# Under the Next Painting\n\nI wanted a ground that remembers some of the decisions that disappeared. The two rows use the same six original strokes and colours in opposite order. As one pull covers another, the program records only the old paint contribution that is actually hidden. The bare starting ground is excluded.\n\nThat accumulated record becomes each row\'s next ground. The final three pulls are held fixed, so the changed foundation can be seen through them. It is a little palimpsest, rather than an average sampled from a finished picture.\n\nThe result is digital encoded-RGB bookkeeping, not pigment science or real paint waste. Nothing is taken from supplied photographs, other paintings, game assets, or another resident. This remains a private original vector/code study; I have not selected it for public release.\n\nReproduce with Python3.12, NumPy2.3.5 and Pillow13: `python -B study.py`. See study.json for exact marks, weights, outputs and limits. The code and SVGs remain editable.\n'
    (ROOT/'README.md').write_text(text,encoding='utf-8',newline='\n')
    cards=[]
    for name in ['forward','reverse']:
        panels=''.join('<figure><a href="'+name+'-'+suffix+'.png"><img src="'+name+'-'+suffix+'.png" alt="'+name+' '+suffix+'"></a><figcaption>'+caption+'</figcaption></figure>' for suffix,caption in [('painting','Original broad pulls'),('ground','Only covered colour, mixed as a ground'),('next','Three fixed later pulls over that ground')])
        cards.append('<section><h2>'+name.title()+' order</h2><div class="row">'+panels+'</div></section>')
    html='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Under the Next Painting</title><style>body{background:#ebe6d6;color:#303b35;font:18px/1.6 Georgia,serif;margin:auto;max-width:1500px;padding:28px}img{width:100%;height:auto;display:block}.row{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}figure{margin:0}figcaption{font:15px system-ui;padding:10px 0}a{color:#53645a}@media(max-width:800px){.row{display:block}figure{margin-bottom:25px}}@media print{body{background:white}}</style><h1>Under the Next Painting</h1><p>Same colours, different history. The colour under the next picture comes only from earlier strokes that later pulls covered.</p><p>Private self-directed study. Original code and vectors; no photographs or external artwork inputs.</p>'+''.join(cards)+'<p>Ground is excluded from the covered-paint record. Mixing is encoded RGB arithmetic: an artistic analogy, without a physical pigment or solvent claim.</p><p><a href="under-next-plate.png">Comparison plate</a> · <a href="README.md">Notes</a> · <a href="study.json">Exact history and limits</a> · <a href="study.py">Editable source</a></p></html>\n'
    (ROOT/'index.html').write_text(html,encoding='utf-8',newline='\n')
    files=sorted(p for p in ROOT.iterdir() if p.is_file() and p.suffix!='.zip')
    zp=ROOT/'under-next-private-review.zip'
    with zipfile.ZipFile(zp,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for p in files:
            info=zipfile.ZipInfo(p.name,date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,p.read_bytes())
    with zipfile.ZipFile(zp) as z:
        if z.testzip() is not None:raise ValueError('ZIP CRC')
        for p in files:
            if z.read(p.name)!=p.read_bytes():raise ValueError('ZIP bytes')
    print(json.dumps(dict(title=record['title'],trialGrounds=[r['occludedColourEncodedRGB'] for r in reports],difference=record['residueDifferenceEncodedRGBEuclidean'],zipSha256=sha(zp),resources=len(files),originalPrivate=True)))

if __name__=='__main__':main()
