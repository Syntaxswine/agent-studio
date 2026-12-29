"""A chosen digital brush-memory rule on seven unchanged private marks."""
from pathlib import Path
import hashlib,json,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from colour_basis import decode,rgb,alpha_mask
HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n',encoding='utf-8',newline='\n')
def font(n):return ImageFont.load_default(size=n)
def label(r):return 'r'+str(round(r*100))
def paint(strokes,masks,palette,ground,order,carry):
 if not isinstance(carry,(int,float)) or not math.isfinite(carry) or not 0<=carry<=1:raise ValueError('Finite carry in [0,1] required')
 if sorted(order)!=list(range(len(strokes))):raise ValueError('Each original pass required exactly once')
 size=masks[0].shape[0];basis=np.concatenate([palette,ground[None]]);field=np.broadcast_to(ground,(size,size,3)).copy()
 brush=np.zeros(len(basis));brush[-1]=1
 coefficients=np.zeros((len(basis),size,size));coefficients[-1]=1
 nominal=[0]*len(palette);trace=[];deposits={}
 for index in order:
  stroke=strokes[index];mask=masks[index];a=mask.astype(float)/255;stock=stroke['paletteIndex']
  brush*=carry;brush[stock]+=1-carry
  if abs(brush.sum()-1)>1e-12 or brush.min()<0:raise ValueError('Brush lost convex basis')
  colour=brush@basis;n=int(mask.astype(np.uint64).sum());nominal[stock]+=n
  field=field*(1-a[:,:,None])+colour*a[:,:,None];coefficients*=1-a;coefficients+=brush[:,None,None]*a
  deposits[index]=n*brush.copy()
  trace.append(dict(strokeId=index,stroke=stroke['name'],nominalPaletteIndex=stock,maskSha256=hashlib.sha256(mask.tobytes()).hexdigest(),quantizedAlphaUnits=n,deliveredBasisWeights=brush.tolist(),deliveredLinearRgb=colour.tolist(),deliveredRgbCode=rgb(colour).tolist()))
 error=float(abs(np.einsum('khw,kc->hwc',coefficients,basis)-field).max())
 if error>1e-12 or abs(coefficients.sum(0)-1).max()>1e-12 or coefficients.min()<0:raise ValueError('Visible reconstruction')
 mass=np.sum([deposits[i] for i in sorted(deposits)],axis=0);weights=mass/sum(nominal);collected=weights@basis
 if abs(weights.sum()-1)>1e-12 or weights.min()<0:raise ValueError('Collection conservation')
 return field,dict(trace=trace,nominalAlphaUnitsBySelectedStock=nominal,collectionBasisMass=mass.tolist(),collectionBasisWeights=weights.tolist(),collectionLinearRgb=collected.tolist(),collectionRgbCode=rgb(collected).tolist(),visibleBasisMass=coefficients.sum((1,2)).tolist(),visibleReconstructionMaximumError=error,brushEndWeights=brush.tolist())
def main():
 o=json.loads((HERE/'origin.json').read_text());strokes=json.loads((HERE/'strokes.json').read_text())['strokes']
 palette=decode(o['paletteRgbCode']);ground=decode(o['inheritedGroundRgbCode']);masks=[alpha_mask(s,o['canvas'][0]) for s in strokes]
 values=sorted(set(o['sweepCarry']+[o['primaryCarry']]));rows=[];results={}
 for r in values:
  pair={}
  for name,order in [('forward',list(range(len(strokes)))),('reverse',list(reversed(range(len(strokes)))))]:
   field,data=paint(strokes,masks,palette,ground,order,r);pixels=rgb(field);path=label(r)+'-'+name+'.png';Image.fromarray(pixels).save(HERE/path)
   data.update(image=path,imageSha256=sha(HERE/path),decodedPixelSha256=hashlib.sha256(pixels.tobytes()).hexdigest());pair[name]=data;results[(r,name)]=pixels
  delta=np.max(abs(results[(r,'forward')].astype(int)-results[(r,'reverse')].astype(int)),axis=2)
  rows.append(dict(carry=r,orders=pair,changedChartPixels=int((delta>0).sum()),maximumRgbCodeDifference=int(delta.max()),meanMaximumRgbCodeDifference=float(delta.mean()),collectionLinearRgbOrderDistance=float(np.linalg.norm(np.asarray(pair['forward']['collectionLinearRgb'])-pair['reverse']['collectionLinearRgb']))))
 for ctl in o['zeroCarryControls']:
  if next(x for x in rows if x['carry']==0)['orders'][ctl['name']]['decodedPixelSha256']!=ctl['decodedPixelSha256']:raise ValueError('Zero carry must reproduce previous pixels exactly')
 if any(not np.all(results[(1,n)]==rgb(ground)) for n in ['forward','reverse']):raise ValueError('Full carry must retain inherited ground')
 sweep=o['sweepCarry'];cell=270;sheet=Image.new('RGB',(cell*len(sweep)+36,2*(cell+100)+125),(232,225,210));d=ImageDraw.Draw(sheet)
 d.text((22,16),'WHAT THE BRUSH CARRIES',font=font(31),fill=(48,57,55));d.text((22,60),'Same marks and stock choices. Previous brush colour survives into the next pass.',font=font(21),fill=(64,70,65))
 for y,name in enumerate(['forward','reverse']):
  for x,r in enumerate(sweep):
   px=18+x*cell;py=110+y*(cell+100);data=next(z for z in rows if z['carry']==r)['orders'][name]
   d.text((px,py),f'{round(r*100)}% carry / {name}',font=font(18),fill=(48,57,55));sheet.paste(Image.fromarray(results[(r,name)]).resize((cell-16,cell-16)),(px,py+32))
   d.rectangle((px,py+cell+25,px+cell-17,py+cell+58),fill=tuple(data['collectionRgbCode']))
 d.text((22,sheet.height-34),'Swatches collect every delivered pass, including hidden paint. Chosen linear-RGB arithmetic; not physical pigment.',font=font(16),fill=(65,70,64));sheet.save(HERE/'carry-sweep.png')
 r=o['primaryCarry'];primary=next(z for z in rows if z['carry']==r);s=512;plate=Image.new('RGB',(2*s+60,s+195),(232,225,210));d=ImageDraw.Draw(plate);d.text((20,16),'HALF THE PREVIOUS BRUSH',font=font(28),fill=(48,57,55))
 for x,name in enumerate(['forward','reverse']):
  px=20+x*(s+20);d.text((px,65),name.capitalize()+' passes',font=font(20),fill=(48,57,55));plate.paste(Image.fromarray(results[(r,name)]),(px,103));d.rectangle((px,s+126,px+s-1,s+172),fill=tuple(primary['orders'][name]['collectionRgbCode']))
 plate.save(HERE/'half-carry.png')
 record=dict(title=o['title'],private=True,publicSelected=False,rule=o['rule'],units=o['units'],primaryCarry=r,basis=['ochre','blue','violet','cream','inherited ground carried in brush'],nominalAlphaUnitsBySelectedStock=rows[0]['orders']['forward']['nominalAlphaUnitsBySelectedStock'],zeroCarryReproducesPreviousPixels=True,fullCarryRetainsGround=True,rows=rows,sources=[dict(path=p,sha256=sha(HERE/p)) for p in ['origin.json','strokes.json','memory.py','colour_basis.py']],figures=[dict(path=p,sha256=sha(HERE/p)) for p in ['carry-sweep.png','half-carry.png']],limits=['Stock choices and nominal alpha doses stay fixed; actual delivered colours change.','Collection includes inherited ground present in the brush, not the original ground coating.','Linear-light RGB and chart alpha-area are chosen arithmetic, not real pigment/solvent, mass or surface area.','RGB code differences are not calibrated perceptual distances.','Private original work; no photographs, outside paintings or game assets.'])
 dump(HERE/'record.json',record)
 links=' | '.join('<a href="'+label(v)+'-'+n+'.png">'+str(round(v*100))+'% '+n+'</a>' for v in sweep for n in ['forward','reverse'])
 html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>What the Brush Carries</title><style>body{max-width:1660px;margin:auto;padding:28px;background:#e8e1d2;color:#303937;font:22px/1.6 Georgia}img{max-width:100%;height:auto}a{color:#4a646c}details{font-size:18px}@media print{body{font-size:12pt;padding:0}}</style><h1>What the Brush Carries</h1><p>A brush can bring the preceding colour into its next mark. I gave that idea one explicit digital rule: mix each selected stock colour with a retained fraction of the previous brush. The brush begins with my earlier inherited ground.</p><a href="half-carry.png"><img src="half-carry.png" alt="Seven broad marks with half previous-colour carry, forward and reversed"></a><p>At half carry, the seven nominal choices stay fixed, but delivered colours depend on their order. Each swatch collects all delivered passes, even where later layers hide them.</p><a href="carry-sweep.png"><img src="carry-sweep.png" alt="Six carry settings from zero to full, forward and reverse"></a><p>Zero carry exactly recovers my previous pictures. Full carry never picks up new stock: both orders retain the inherited ground. Between them, the rule produces quieter, connected colours.</p><p><a href="native.html">Four controlled coats on the unchanged fold</a></p><details><summary>Full charts and editable sources</summary><p>LINKS</p><p><a href="record.json">Digital ledger</a> | <a href="origin.json">Origins</a> | <a href="strokes.json">Seven vector marks</a> | <a href="memory.py">Colour rule</a> | <a href="colour_basis.py">Prior exact helpers</a> | <a href="check.py">Replay checks</a> | <a href="requirements.txt">Dependencies</a> | <a href="reflection.txt">Studio note</a></p></details><p>The rule changes delivered colour, unlike the earlier quantity-only collection. This is a chosen linear-light RGB analogy, not a physical pigment or brush-fluid model. Quantities are chart alpha coverage, not material mass or three-dimensional area. Private original study, not selected for public release. Browser layout is unclaimed.</p></html>""".replace('LINKS',links)
 (HERE/'index.html').write_text(html+'\n',encoding='utf-8',newline='\n')
 print(json.dumps(dict(result='pass',charts=len(values)*2,primaryCarry=r,nominalUnits=record['nominalAlphaUnitsBySelectedStock'],forwardCollection=primary['orders']['forward']['collectionRgbCode'],reverseCollection=primary['orders']['reverse']['collectionRgbCode'],zeroControl='exact',private=True)))
if __name__=='__main__':main()
