"""Private control: pin chosen chart-family linear-Y means, not perceived brightness."""
from pathlib import Path
import json,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import study as s
import animation as a
import projection_basis as p
from colour_basis import decode,rgb
HERE=Path(__file__).resolve().parent
WEIGHTS=np.array([.2126,.7152,.0722])
def balanced(chart,lab,factors,phase):
 base=decode(chart);out=base.copy();rows=[]
 for i,factor in enumerate(factors):
  phi=i*2*math.pi/5;dx=int(round(28*(math.sin(phase+phi)-math.sin(phi))));dy=int(round(20*(math.cos(phase+phi)-math.cos(phi))));field=np.roll(factor,(dy,dx),(0,1));mask=lab==i
  yy=base[mask]@WEIGHTS;gain=float(yy.sum()/np.sum(yy*field[mask]))
  out[mask]*=(field[mask]*gain)[:,None];expected=float(yy.mean());got=float((out[mask]@WEIGHTS).mean())
  if abs(expected-got)>1e-12:raise ValueError('Prequantized family mean changed')
  rows.append(dict(classId=i,offsetPixels=[dx,dy],gain=gain,expectedLinearY=expected,prequantizedLinearY=got))
 if out.min()<0 or out.max()>1:raise ValueError('Matching needs out-of-range display values; no clipping permitted')
 result=rgb(out);quant=decode(result)
 for row in rows:
  row['encodedLinearY']=float((quant[lab==row['classId']]@WEIGHTS).mean());row['quantizationResidual']=row['encodedLinearY']-row['expectedLinearY']
 return result,rows
def main():
 origin=json.loads((HERE/'origin.json').read_text(encoding='utf-8'));config=json.loads((HERE/'basis-origin.json').read_text(encoding='utf-8'));chart=np.asarray(Image.open(HERE/'signal-chart.png').convert('RGB'))
 lab=s.labels(chart,origin['paletteFamilies']);raw,_,factors=s.collage(chart,lab,origin);matched,rows=balanced(chart,lab,factors,0)
 Image.fromarray(matched).save(HERE/'balanced-chart.png')
 fold=p.load_fold();mesh=p.add_receiver(fold,config);pr=config['projector'];projector=p.raster(mesh,pr['eyeM'],pr['targetM'],pr['orthographicHeightM'],pr['mapSize'],pr['mapSize']);cam=config['cameras'][1]['view']
 view=p.raster(mesh,cam['eyeNativeM'],cam['targetNativeM'],cam['orthographicHeightM'],p.old.W,p.old.H);sel=p.light_selection(view,projector,config)
 original=p.shade(view,sel,raw,1);got=p.shade(view,sel,matched,1)
 flat=p.shade(view,sel,chart,1)
 xx=np.floor((sel['ix']+.5)/sel['mapSize']*chart.shape[1]).astype(int);yy=np.floor((sel['iy']+.5)/sel['mapSize']*chart.shape[0]).astype(int);which=lab[yy,xx];kinds=view['which'][view['visible']]
 means=[]
 for kind in [0,1]:
  for field in range(5):
   use=(which==field)&sel['lit']&(kinds==kind)
   vals=[]
   for image in [flat,original,got]:
    vals.append(float((decode(image[view['visible']][use])@WEIGHTS).mean()) if use.any() else None)
   means.append(dict(receiver='fold' if kind==0 else 'plane',classId=field,pixels=int(use.sum()),flatEncodedY=vals[0],firstCollageEncodedY=vals[1],chartBalancedEncodedY=vals[2],balancedMinusFlat=None if vals[0] is None else vals[2]-vals[0]))

 Image.fromarray(got).save(HERE/'turn-balanced.png');frames=[];cycles=[]
 for i in range(8):
  phase=2*math.pi*i/8;pattern,rec=balanced(chart,lab,factors,phase);im=p.shade(view,sel,pattern,1);frames.append(Image.fromarray(im));cycles.append(dict(phase=phase,families=rec))
 sheet=Image.new('RGB',(p.old.W,p.old.H*8))
 for i,f in enumerate(frames):sheet.paste(f,(0,i*p.old.H))
 palette=sheet.quantize(colors=256,method=Image.Quantize.MEDIANCUT);quant=[im.quantize(palette=palette,dither=Image.Dither.NONE) for im in frames]
 quant[0].save(HERE/'turn-balanced-drift.gif',save_all=True,append_images=quant[1:],duration=320,loop=0,optimize=False,disposal=2)
 allowed=np.zeros_like(view['visible']);allowed[view['visible']]=sel['lit']
 with Image.open(HERE/'turn-balanced-drift.gif') as gif:
  first=None
  for i in range(gif.n_frames):
   gif.seek(i);im=np.asarray(gif.convert('RGB'))
   if first is None:first=im
   if np.any(np.any(im!=first,2)&~allowed):raise ValueError('Balanced drift changed unlit pixels')
 plate=Image.new('RGB',(p.old.W*2,p.old.H+100),(226,219,203));d=ImageDraw.Draw(plate);d.text((20,14),'IMAGES WITH THEIR OWN VALUES / CHART-FAMILY MEANS KEPT',font=ImageFont.load_default(size=24),fill=(47,57,53));plate.paste(Image.fromarray(original),(0,100));plate.paste(Image.fromarray(got),(p.old.W,100));plate.save(HERE/'value-comparison.png')
 s.dump(HERE/'value-control.json',dict(result='pass',control='Chosen linear-Y formula, five chart-family means before RGB8 encoding',weights=WEIGHTS.tolist(),rows=rows,cycle=cycles,viewWeightedMeans=means,all8x5PrequantizedMeansExactWithin=1e-12,encodedRgbAndGifMeansNotExact=True,visibleObjectMeansNotMatched=True,notPerceivedBrightnessEquality=True,geometryCameraLightMaskFieldsFixed=True,allOriginalInputsUnchanged=True,limits=['This control changes gains inside each field, not mask geometry. No clipping is permitted.','The chart mean does not pin a view-weighted visible mean; fold/receiver visibility and shadow still select different samples.','RGB8/GIF quantization and human brightness perception are separate. No equal-perception or physical projection claim.']))
 h=(HERE/'index.html').read_text(encoding='utf-8');section='<h2>A steadier colour mass</h2><figure><a href="value-comparison.png"><img src="value-comparison.png" alt="Original collage values beside a control retaining chart-family linear-value means"></a><figcaption>Left: image values as first chosen. Right: each field keeps its chosen average linear value on the chart before encoding. The moving image can still change which values a particular view receives.</figcaption></figure><figure><a href="turn-balanced-drift.gif"><img src="turn-balanced-drift.gif" alt="Balanced chart-family means with images drifting under fixed masks"></a><figcaption>A chart-value control; the difference is small in this pose. Not equal perceived brightness: the viewing samples and RGB/GIF quantization remain separate.</figcaption></figure><p><a href="value-control.json">Measured chart means and limits</a></p>'
 if '<h2>A steadier colour mass' not in h:h=h.replace('<p>Private study, not selected',section+'<p>Private study, not selected')
 (HERE/'index.html').write_text(h,encoding='utf-8',newline='\n');print(json.dumps(dict(result='pass',phaseControls=8,familyControls=40,maxEncodedMeanResidual=max(abs(x['quantizationResidual']) for r in cycles for x in r['families']))))
if __name__=='__main__':main()
