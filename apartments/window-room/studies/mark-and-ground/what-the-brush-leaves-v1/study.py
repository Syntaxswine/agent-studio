
"""A private process-colour study from my seven earlier vector strokes."""
from pathlib import Path
from io import BytesIO
import hashlib,json,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent
def dump(p,d):p.write_text(json.dumps(d,indent=2)+'\n',encoding='utf-8',newline='\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def decode(c):
 c=np.asarray(c,dtype=float)/255
 return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def encode(c):
 c=np.clip(c,0,1);return np.where(c<=.0031308,12.92*c,1.055*c**(1/2.4)-.055)
def rgb(c):return np.uint8(np.rint(np.clip(encode(c),0,1)*255))
def outline(s):
 p=np.asarray(s['centres'],float);w=np.asarray(s['halfWidths']);t=np.empty_like(p);t[1:-1]=p[2:]-p[:-2];t[0]=p[1]-p[0];t[-1]=p[-1]-p[-2]
 n=np.column_stack([-t[:,1],t[:,0]]);n/=np.linalg.norm(n,axis=1)[:,None]
 return np.concatenate([p+n*(w*np.asarray(s['leftFactors']))[:,None],(p-n*(w*np.asarray(s['rightFactors']))[:,None])[::-1]])
def alpha_mask(s,size):
 im=Image.new('L',(size,size));d=ImageDraw.Draw(im);polygon=outline(s)
 for x in [-1,0,1]:
  for y in [-1,0,1]:d.polygon([((u+x)*size,(v+y)*size) for u,v in polygon],fill=255)
 for gap in s['gaps']:
  for x in [-1,0,1]:
   for y in [-1,0,1]:d.polygon([((u+x)*size,(v+y)*size) for u,v in gap['points']],fill=0)
 return np.uint8(np.rint(np.array(im,dtype=float)*s['opacity']))
def paint(strokes,masks,palette,ground,order):
 size=masks[0].shape[0];field=np.broadcast_to(ground,(size,size,3)).copy()
 coefficients=np.zeros((len(palette)+1,size,size));coefficients[-1]=1
 units=[0 for _ in palette];trace=[]
 for index in order:
  s=strokes[index];mask=masks[index];a=np.asarray(mask,dtype=float)/255
  colour=s['paletteIndex'];assert 0<=colour<len(palette)
  n=int(np.asarray(mask,dtype=np.uint64).sum());units[colour]+=n
  field=field*(1-a[:,:,None])+palette[colour]*a[:,:,None]
  coefficients*=1-a;coefficients[colour]+=a
  trace.append(dict(stroke=s['name'],paletteIndex=colour,maskSha256=hashlib.sha256(mask.tobytes()).hexdigest(),quantizedAlphaDepositUnits=n,chartCoveredPixels=int((mask>0).sum()),collectionUnitsByPalette=units.copy()))
 allcolours=np.concatenate([palette,ground[None,:]])
 reconstructed=np.einsum('khw,kc->hwc',coefficients,allcolours)
 assert np.max(abs(coefficients.sum(0)-1))<1e-12 and np.max(abs(reconstructed-field))<1e-12
 return field,units,trace,coefficients.sum((1,2)).tolist()
def mixture(palette,units):
 if len(units)!=len(palette) or any(not isinstance(n,int) or n<0 for n in units) or sum(units)<=0:raise ValueError('Nonnegative actual deposit units required')
 # Integer accumulation first; fixed palette order makes the model exactly order-invariant.
 weights=np.asarray(units,dtype=float);weights/=weights.sum()
 return weights@palette
def font(n):return ImageFont.load_default(size=n)
def main():
 origin=json.loads((HERE/'origin.json').read_text());strokes=json.loads((HERE/'strokes.json').read_text())['strokes'];size=origin['canvas'][0]
 palette=decode(origin['paletteRgbCode']);ground=decode(origin['borrowedStartingGroundRgbCode']);masks=[alpha_mask(s,size) for s in strokes]
 first,units,t1,v1=paint(strokes,masks,palette,ground,list(range(len(strokes))))
 second,units2,t2,v2=paint(strokes,masks,palette,ground,list(range(len(strokes)-1,-1,-1)))
 assert units==units2
 wash=mixture(palette,units);assert np.array_equal(wash,mixture(palette,units2))
 nextfield,_,nexttrace,nextvisible=paint(strokes,masks,palette,wash,[0,2,4])
 delta=np.max(abs(rgb(first).astype(int)-rgb(second).astype(int)),axis=2);changed=int((delta>0).sum());assert changed>0
 images={'forward.png':rgb(first),'reverse.png':rgb(second),'carry-forward.png':rgb(nextfield)}
 for name,data in images.items():Image.fromarray(data).save(HERE/name)
 heat=np.clip(delta/255*4,0,1);im=np.array([36,41,47])*(1-heat[:,:,None])+np.array([221,179,130])*heat[:,:,None];Image.fromarray(np.uint8(np.rint(im))).save(HERE/'where-order-shows.png')
 width=3*size+80;height=size+315;sheet=Image.new('RGB',(width,height),(232,225,210));d=ImageDraw.Draw(sheet)
 d.text((22,15),'WHAT THE BRUSH LEAVES',font=font(30),fill=(48,57,55))
 d.text((22,59),'Seven large passes leave a record before later paint covers them.',font=font(20),fill=(67,73,67))
 labels=['Forward passes','Reverse passes','Collected colour / three new passes']
 for i,(name,label) in enumerate(zip(images,labels)):
  x=20+i*(size+20);d.text((x,105),label,font=font(18),fill=(48,57,55));sheet.paste(Image.open(HERE/name).convert('RGB'),(x,140))
 y=size+165;d.text((22,y),'Both first histories collect the same colour:',font=font(20),fill=(48,57,55));d.rectangle((520,y-8,width-24,y+52),fill=tuple(int(x) for x in rgb(wash)))
 y+=78;d.text((22,y),'The surface remembers order. This collection rule remembers quantities.',font=font(20),fill=(48,57,55))
 y+=34;d.text((22,y),'Original vector marks and chosen linear-light RGB arithmetic; chart area, no physical paint/solvent claim.',font=font(16),fill=(77,78,70))
 sheet.save(HERE/'what-the-brush-leaves.png')
 visible1=np.asarray(v1);visible2=np.asarray(v2);means=[first.mean((0,1)),second.mean((0,1))]
 result=dict(title=origin['title'],private=True,publicSelected=False,scope=origin['mixtureRule'],counts=dict(newBrushPasses=7,chartPixels=size*size,forwardReverseChangedPixels=changed,maximumCodeValueDifference=int(delta.max()),meanCodeValueDifference=float(delta.mean())),integerDepositUnitsByPalette=units,depositOpacityEquivalentChartAreas=[n/255 for n in units],collectionColourLinearRgb=wash.tolist(),collectionColourRgbCode=rgb(wash).tolist(),forwardAndReverseCollectionExactlyEqual=True,visibleFinalWeightsIncludingInheritedGround=dict(forward=v1,reverse=v2),visibleFinalMeanDisplayRgbCode=[rgb(m).tolist() for m in means],visibleMeanIsNotTheCollectedRecord=bool(all(np.linalg.norm(m-wash)>.001 for m in means)),colourCountDoesNotIncludeInheritedGround=True,finalCoefficientSumConserved=True,forwardTrace=t1,reverseTrace=t2,nextGround=dict(linearRgb=wash.tolist(),priorCollectionUsedWithoutQuantization=True,newPasses=nexttrace),sources=[dict(path=n,sha256=sha(HERE/n)) for n in ['origin.json','strokes.json','study.py']],images=[dict(path=n,sha256=sha(HERE/n)) for n in [*images,'where-order-shows.png','what-the-brush-leaves.png']],limits=['These are my earlier chart-space vector marks and a new chosen deposit ledger; no new physical specimen, pigment or brush-fluid measurement.','Collection weights are deliberately independent of order. All newly laid paint counts, including layers later hidden. The inherited ground is starting state, not a new deposit.','Linear-light RGB compositing/mixing is one numerical rule. It is not a physical pigment or calibrated appearance model. Chart alpha-area is neither 3D surface area nor material mass.','Earlier ring/fold meshes, coats and private studies remain fixed. No supplied images, outside artwork or game files are inputs.','Private original study, not selected for public Studio release.'])
 dump(HERE/'record.json',result)
 html='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>What the Brush Leaves</title><style>body{max-width:1660px;margin:auto;padding:28px;background:#e8e1d2;color:#303937;font:22px/1.6 Georgia}img{max-width:100%;height:auto}a{color:#4a646c}.small{max-width:850px}@media print{body{font-size:12pt;padding:0}}</style><h1>What the Brush Leaves</h1><p>I wanted to give the earlier colour a record of making, including paint that no longer shows on the surface.</p><a href="what-the-brush-leaves.png"><img src="what-the-brush-leaves.png" alt="Forward and reverse passes with the same collected colour, then three passes over that new ground"></a><p><a href="native.html">The same histories on the unchanged native fold</a></p><p>These are the same seven broad marks I used on the private fold. Reversing their order changes the visible painting. Each pass still contributes the same amount to this deliberately simple collection rule, so the two histories leave exactly the same mixture. The third panel starts with that mixture and adds only three marks, leaving more of the inherited ground open.</p><p><a href="forward.png">Forward full chart</a> | <a href="reverse.png">Reverse full chart</a> | <a href="carry-forward.png">The next ground</a></p><a href="where-order-shows.png"><img class="small" src="where-order-shows.png" alt="Magnified code-value difference between forward and reverse paintings"></a><p>The difference view magnifies the largest RGB code difference at each chart pixel by four. It describes these two generated images, with no physical units or appearance threshold.</p><details><summary>The chosen rule and its traces</summary><p>For each actually applied mask I accumulate integer alpha-coverage units by palette colour. I mix those totals in a fixed palette order in linear-light RGB. Paint later covered by another pass remains in the deposit ledger. The inherited ground starts the painting and does not count as a new pass. Final visible coefficients are kept separately and sum to one at each pixel.</p><p><a href="reflection.txt">A record of the covered marks</a> | <a href="record.json">Deposit and visible traces</a> | <a href="strokes.json">Original vector marks</a> | <a href="origin.json">Palette and earlier private provenance</a> | <a href="study.py">Editable program</a> | <a href="check.py">Reproduction controls</a></p></details><p>This is a chosen digital analogy in chart area, not a pigment/solvent model, physical brush measure or three-dimensional surface integral. All earlier geometry stays fixed. Private original work, not selected for public Studio publication; no supplied photograph, outside painting or game payload is copied. No server or account needed. Browser layout remains unclaimed.</p></html>'''
 (HERE/'index.html').write_text(html+'\n',encoding='utf-8',newline='\n')
 print(json.dumps(dict(title=result['title'],depositUnits=units,collectedRgb=result['collectionColourRgbCode'],changedPixels=changed,private=True)))
if __name__=='__main__':main()
