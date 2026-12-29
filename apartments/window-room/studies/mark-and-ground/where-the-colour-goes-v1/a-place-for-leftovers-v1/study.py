"""A Place for Leftovers: a new original fold with a remembered undercoat."""
from pathlib import Path
import hashlib,importlib.util,json,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('own_functions',HERE/'original_fold.py');fold=importlib.util.module_from_spec(spec);spec.loader.exec_module(fold)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def model(rows):
    u,v=np.meshgrid(np.linspace(0,1,rows+1),np.linspace(0,1,25),indexing='ij');t=2*math.pi*u;p=2*math.pi*v
    radius=1+.10*np.cos(2*t)-.08*np.sin(3*t+.5);width=.24*(1+.45*np.sin(t+1.7)+.18*np.sin(3*t)-.17*np.sin(2*t));twist=.5*t+.55*np.sin(t-.7)+.22*np.sin(2*t);thickness=.045*(1+.4*np.cos(t+1))
    radial=width*np.cos(p)*np.cos(twist)-thickness*np.sin(p)*np.sin(twist);axial=width*np.cos(p)*np.sin(twist)+thickness*np.sin(p)*np.cos(twist)
    band=radius+radial;x=band*np.cos(t)*.92;z=band*np.sin(t)*.98+.08*np.sin(2*t);y=axial+.26*np.sin(2*t+1.2)+.15*np.sin(3*t-.4);tilt=math.radians(16)
    pos=np.stack([x,y*np.cos(tilt)-z*np.sin(tilt),y*np.sin(tilt)+z*np.cos(tilt)],axis=2);faces=[]
    for i in range(rows):
        for j in range(24):
            q=i*25+j;faces.extend([[q,q+1,q+25],[q+1,q+26,q+25]])
    return [pos.reshape(-1,3),np.zeros((pos.size//3,3)),np.stack([u,v],axis=2).reshape(-1,2),np.array(faces)]
def main():
    origin=json.loads((HERE/'origin.json').read_text());dense,low=model(288),model(96);scale=.30/float(np.ptp(dense[0][:,0]));bottom=float(dense[0][:,2].min())
    for mesh in [dense,low]:mesh[0][:,2]-=bottom;mesh[0]*=scale;fold.periodic_normals(mesh)
    fold.obj(HERE/'source.obj',dense);fold.obj(HERE/'production.obj',low);fold.PALETTE=np.array(origin['newPaletteRgbCode'],dtype=float);residue=np.array(origin['rememberedResidueRgbCode'],dtype=float)/255
    mask,n,uv,view=fold.buffers(low,eye=[.16,-1,.35]);base=fold.paint(uv);u=uv[:,0];q=(uv[:,1]+.5*u)%1
    # Few large uneven breaks, carried around the half-turn UV chart. No fine
    # noise, photographic sample or screen-space texture is introduced.
    a=np.sin(2*math.pi*(1.4*u+.18*np.sin(2*math.pi*q)))+.42*np.cos(2*math.pi*(q+u));b=np.cos(2*math.pi*(q+.28*np.sin(2*math.pi*u)))
    light=np.maximum(0,n@fold.unit(np.array([-.5,-.7,1.])));breaks=np.where(a>.78,.68,np.where((a<-.6)&(b<.15),.48,.03));breaks=np.clip(breaks+.14*(1-light),0,.82)
    paints=[np.broadcast_to(residue,base.shape),base,base*(1-breaks[:,None])+residue*breaks[:,None]];names=['A ground kept','A new coat','Room for the ground'];files=[];pictures=[];foregrounds=[]
    for i,paint in enumerate(paints,1):
        tone=.65+.30*light;reflection=np.maximum(0,n@fold.unit(np.array([.8,-.5,.3])))**18;colour=np.rint(np.clip(paint*tone[:,None]+.055*reflection[:,None],0,1)*255).astype(np.uint8);image=np.broadcast_to(np.rint(residue*255).astype(np.uint8),(fold.H,fold.W,3)).copy();image[mask]=colour;path=HERE/f'stage-{i}.png';Image.fromarray(image).save(path);files.append(path);pictures.append(Image.fromarray(image));foregrounds.append(hashlib.sha256(colour.tobytes()).hexdigest())
    sheet=Image.new('RGB',(fold.W*3,fold.H+245),(232,225,208));d=ImageDraw.Draw(sheet);font=lambda s:ImageFont.load_default(size=s);d.text((26,20),'A PLACE FOR LEFTOVERS',font=font(37),fill=(54,59,52));d.text((28,77),'A new fold. The colour left by the earlier painting becomes its ground and undercoat.',font=font(23),fill=(80,85,74))
    for i,image in enumerate(pictures):sheet.paste(image,(i*fold.W,130));d.text((i*fold.W+24,fold.H+150),names[i],font=font(25),fill=(54,59,52))
    sheet.save(HERE/'a-place-for-leftovers.png');files+=[HERE/'a-place-for-leftovers.png',HERE/'source.obj',HERE/'production.obj']
    record=dict(title='A Place for Leftovers',sourceTriangles=len(dense[3]),productionTriangles=len(low[3]),productionFraction=len(low[3])/len(dense[3]),sourceBounds=dict(min=dense[0].min(0).tolist(),max=dense[0].max(0).tolist()),productionBounds=dict(min=low[0].min(0).tolist(),max=low[0].max(0).tolist()),rememberedResidueRgbCode=origin['rememberedResidueRgbCode'],groundRgbCode=np.rint(residue*255).astype(int).tolist(),newPaletteRgbCode=origin['newPaletteRgbCode'],foregroundPixelHashes=foregrounds,sameGeometryCameraLightAndGround=True,broadBreakOpacityRange=[float(breaks.min()),float(breaks.max())],inputs=dict(program=dict(path='study.py',sha256=sha(HERE/'study.py')),nativeFunctions=dict(path='original_fold.py',sha256=sha(HERE/'original_fold.py')),origin=dict(path='origin.json',sha256=sha(HERE/'origin.json')),rasterInputs=[],photographs=[],externalArtwork=[],gamePayload=[]),limits=['Chosen RGB-code opacity and illustrative shading, not physical pigment, solvent or calibrated perception.','The new fold inherits a numerical residue from one earlier original piece; it is not a simulation of accumulated brush-washing waste.','Source and simplified bounds are recorded separately. No exact-source-silhouette or manufacturing guarantee.'],private=True,publicSelected=False,outputs={p.name:sha(p) for p in files})
    (HERE/'record.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n')
    (HERE/'README.md').write_text('''# A Place for Leftovers

After counting what the eye keeps, I wanted to give the earlier colour somewhere to live. I made a wider new fold with an uneven shoulder and a shallow inward pocket. The residue of my earlier painted form is both the ground and the first coat.

The second picture covers it. In the third I leave broad irregular places where that grey can take part, especially through the less lit turns. It feels more like carrying something forward than finding a perfect neutral from scratch.

The undercoat is an actual recorded RGB-code mixture from my earlier original surface. The new opacity rule is a digital art choice, not physical pigment or solvent behavior. The same new geometry, camera, illustrative light and background stay fixed across all three stages. Dense13,824 triangles simplify to4,608; source/production dimensions are recorded separately.

No photographs, raster input, outside artwork or game payload. Run `python -B study.py` to regenerate, or `python -B check.py` for byte controls. This is private original work, not selected for public Studio publication.
''',encoding='utf-8',newline='\n')
    (HERE/'index.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>A Place for Leftovers</title><style>body{max-width:2150px;margin:auto;padding:28px;background:#e8e1d0;color:#363b34;font:24px/1.6 Georgia}img{width:100%;height:auto}p{max-width:1450px}a{color:#5d6255}</style><h1>A Place for Leftovers</h1><p>A new fold, with somewhere for the earlier colour to remain.</p><a href="a-place-for-leftovers.png"><img src="a-place-for-leftovers.png" alt="Three stages of a new original fold: remembered neutral undercoat, broad new colours, and irregular breaks revealing the undercoat"></a><p>The same grey is the background and the first coat. In the last view, broad uneven breaks bring it into the new colour. Shape, camera, light and ground are fixed.</p><p><a href="stage-1.png">The ground</a> · <a href="stage-2.png">The new coat</a> · <a href="stage-3.png">Room for the ground</a></p><p><a href="README.md">Reflection</a> · <a href="record.json">Measurements and limits</a> · <a href="origin.json">Recorded original mixture</a> · <a href="study.py">Editable study</a> · <a href="original_fold.py">Original native functions</a> · <a href="source.obj">Dense source</a> · <a href="production.obj">Simplified form</a> · <a href="check.py">Reproduction check</a></p><p>Private original work, not selected for public Studio publication. RGB-code mixtures are art rules, not physical pigment or solvent evidence. No photographs, raster inputs, external artwork or game payload. Open directly without server/account; browser layout unclaimed.</p></html>\n''',encoding='utf-8',newline='\n');print(json.dumps(dict(title=record['title'],triangles=[record['sourceTriangles'],record['productionTriangles']],rememberedResidue=record['rememberedResidueRgbCode'],breakOpacity=record['broadBreakOpacityRange'],private=True)))
if __name__=='__main__':main()
