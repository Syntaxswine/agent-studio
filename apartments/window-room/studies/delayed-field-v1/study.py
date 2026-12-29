"""Private original field study. No game resources, reference images or network."""
from pathlib import Path
import math,json,hashlib,shutil
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter

private=Path(__file__).resolve().parent
private.mkdir(parents=True,exist_ok=True)
W,H=1200,900;palette=[(167,133,88),(108,91,119),(70,112,111),(196,181,147)]
textures=[];seeds=[741,952,163,284]
for k,color in enumerate(palette):
 rng=np.random.default_rng(seeds[k]);im=Image.new('RGB',(W,H),color);d=ImageDraw.Draw(im)
 for j in range(19):
  x,y=rng.uniform(-.1,1.1,2)*[W,H];w,h=rng.uniform(.15,.55,2)*[W,H]
  poly=[(x-w*.6,y-h*.15),(x-w*.19,y-h*.55),(x+w*.4,y-h*.31),(x+w*.56,y+h*.16),(x+w*.03,y+h*.47),(x-w*.4,y+h*.30)]
  col=tuple(int(np.clip(c+rng.integers(-14,15),0,255)) for c in color);d.polygon(poly,fill=col)
 im.save(private/f'field-{k}.png');textures.append(im)
xx,yy=np.meshgrid(np.linspace(-1,1,W),np.linspace(-1,1,H));shape=((xx+.12*np.sin(yy*2))/.78)**2+((yy+.13*xx)/.70)**2
hole=((xx+.08)/.43)**2+((yy-.04)/.37)**2;ring=(shape<1)&(hole>1)
paper=Image.new('L',(W,H));pd=ImageDraw.Draw(paper)
pd.polygon([(145,160),(582,84),(1004,232),(1032,602),(772,801),(310,748),(111,471)],fill=255)
paper=paper.filter(ImageFilter.GaussianBlur(.6))
records=[]
for n,phase in enumerate([0,.36,.72]):
 result=Image.new('RGB',(W,H),(47,51,55));rd=ImageDraw.Draw(result)
 rd.polygon([(143,159),(583,83),(1005,231),(1033,603),(773,802),(309,749),(110,472)],fill=(119,113,105))
 for k,im in enumerate(textures):
  wave=np.sin(xx*(3.8+k*.37)+yy*(2.2-k*.61)+phase*math.tau+k*1.8)
  weight=np.clip((wave+.45)*.72,0,1)*(ring*.78+.13)
  alpha=(weight*np.asarray(paper)/255*255).astype('uint8');layer=im.copy().convert('RGBA');layer.putalpha(Image.fromarray(alpha));result=Image.alpha_composite(result.convert('RGBA'),layer).convert('RGB')
 result.save(private/f'phase-{n}.png');records.append(dict(phase=phase,path=f'phase-{n}.png'))
contact=Image.new('RGB',(1800,520),(220,211,192));d=ImageDraw.Draw(contact);font=ImageFont.load_default(size=23)
for i,r in enumerate(records):contact.paste(Image.open(private/r['path']).resize((600,450)),(i*600,40));d.text((i*600+12,9),'phase '+str(r['phase']),font=font,fill=(44,50,48))
contact.save(private/'contact.png')
html='''<!doctype html><meta charset="utf-8"><title>A delayed field</title><style>body{margin:30px auto;max-width:1200px;background:#2f3337;color:#ddd3c0;font:20px Georgia}img{width:100%}p{max-width:720px}</style><h1>A delayed field</h1><p>Each colour carries a different image. The paper stays still while the apparent ring changes. Three discrete phase studies; an optical composition, not a material simulation.</p><img src="contact.png" alt="Three original paper and coloured-field compositions"><p>Original procedural colour fields; no photographs, game assets or external inputs. Private work in progress.</p>'''
(private/'index.html').write_text(html,encoding='utf-8')
files=[dict(path=p.name,bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(private.iterdir()) if p.is_file()]
(private/'record.json').write_text(json.dumps(dict(title='A delayed field',publiclySelected=False,gameWork=False,photographsUsed=False,source='Original broad polygon fields and phase masks',phaseStudies=records,files=files,limits='A visual composition; no physical projection, optics or pigment claim.'),indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(result='private-study-saved',root=str(private),phases=len(records))))
