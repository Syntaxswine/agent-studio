"""Private moving collage: constant geometry/light/intensity; images drift under fixed masks."""
from pathlib import Path
import json,math
import numpy as np
from PIL import Image
import study as s
import projection_basis as p
from colour_basis import decode,rgb
HERE=Path(__file__).resolve().parent
def moved(chart,lab,factors,phase):
 if not isinstance(phase,(int,float)) or not math.isfinite(phase):raise ValueError('Finite phase')
 out=decode(chart).copy();offsets=[]
 for i,factor in enumerate(factors):
  phi=i*2*math.pi/5;dx=int(round(28*(math.sin(phase+phi)-math.sin(phi))));dy=int(round(20*(math.cos(phase+phi)-math.cos(phi))))
  shifted=np.roll(factor,(dy,dx),(0,1));mask=lab==i;out[mask]*=shifted[mask,None];offsets.append([dx,dy])
 if out.min()<0 or out.max()>1:raise ValueError('Out-of-range display')
 return rgb(out),offsets
def main():
 origin=json.loads((HERE/'origin.json').read_text(encoding='utf-8'));base=json.loads((HERE/'basis-origin.json').read_text(encoding='utf-8'))
 chart=np.array(Image.open(HERE/'signal-chart.png').convert('RGB'));lab=s.labels(chart,origin['paletteFamilies']);static,_,factors=s.collage(chart,lab,origin)
 zero,_=moved(chart,lab,factors,0);cycle,_=moved(chart,lab,factors,2*math.pi)
 if not np.array_equal(zero,static) or not np.array_equal(cycle,static):raise ValueError('Closed cycle/static control')
 fold=p.load_fold();scene=p.add_receiver(fold,base);pr=base['projector'];projector=p.raster(scene,pr['eyeM'],pr['targetM'],pr['orthographicHeightM'],pr['mapSize'],pr['mapSize']);rows=[]
 for row in base['cameras']:
  camera=row['view'];pose=camera['pose'];view=p.raster(scene,camera['eyeNativeM'],camera['targetNativeM'],camera['orthographicHeightM'],p.old.W,p.old.H);sel=p.light_selection(view,projector,base)
  allowed=np.zeros_like(view['visible']);allowed[view['visible']]=sel['lit'];frames=[];records=[]
  for i in range(8):
   phase=2*math.pi*i/8;pattern,offsets=moved(chart,lab,factors,phase);render=p.shade(view,sel,pattern,1)
   if i==0:baseline=render
   if np.any(np.any(render!=baseline,2)&~allowed):raise ValueError('Drift changed unilluminated pixel')
   frames.append(Image.fromarray(render));records.append(dict(phase=phase,offsetsPixels=offsets,changedPixelsFromFirst=int(np.any(render!=baseline,2).sum())))
  if not np.array_equal(np.asarray(frames[0]),np.asarray(Image.open(HERE/f'{pose}-collage.png').convert('RGB'))):raise ValueError('Static/frame0 changed')
  sheet=Image.new('RGB',(p.old.W,p.old.H*len(frames)))
  for i,f in enumerate(frames):sheet.paste(f,(0,p.old.H*i))
  palette=sheet.quantize(colors=256,method=Image.Quantize.MEDIANCUT);quant=[f.quantize(palette=palette,dither=Image.Dither.NONE) for f in frames]
  path=HERE/f'{pose}-collage-drift.gif';quant[0].save(path,save_all=True,append_images=quant[1:],duration=320,loop=0,optimize=False,disposal=2)
  decoded=[]
  with Image.open(path) as gif:
   for i in range(gif.n_frames):gif.seek(i);decoded.append(np.asarray(gif.convert('RGB')))
  if len(decoded)!=8 or any(np.any(np.any(f!=decoded[0],2)&~allowed) for f in decoded):raise ValueError('GIF unlit pixels changed')
  rows.append(dict(pose=pose,path=path.name,sha256=s.sha(path),frames=records,decodedGifFrames=8,unlitPixelsExactAcrossGifFrames=True,staticFirstFrameFullPngPixelsExact=True))
 try:moved(chart,lab,factors,float('nan'))
 except ValueError:negative=True
 else:raise ValueError('Nonfinite phase admitted')
 s.dump(HERE/'animation-record.json',dict(result='pass',private=True,publicSelected=False,rows=rows,frameDurationMs=320,cycleFrames=8,signalStrength=1,geometryCameraProjectorMaskFieldsFixed=True,closedMathematicalCycleVerified=True,negativeNonfinitePhaseRefused=negative,limits=['Only the positions of original image fragments change inside their fixed colour masks.','GIF shares one fixed256-colour palette with no dithering; encoded colours differ from the full PNG controls.','Not biological motion, an electrical apparatus, optical conformance or a native/physical geometry tolerance.']))
 index=HERE/'index.html';h=index.read_text(encoding='utf-8')
 section='<h2>Images moving beneath the marks</h2><figure><a href="turn-collage-drift.gif"><img src="turn-collage-drift.gif" alt="The turning view with five original images drifting beneath fixed broad colour fields"></a><figcaption>Constant signal strength, masks, geometry, camera and light. Each image has a different slow cyclic displacement. The first full-colour frame reproduces the still collage exactly; the GIF uses a fixed reduced palette.</figcaption></figure><p><a href="front-collage-drift.gif">Frontal drift</a> · <a href="animation-record.json">Cycle and isolation controls</a></p>'
 if '<h2>Images moving beneath' not in h:h=h.replace('<p>Private study, not selected',section+'<p>Private study, not selected')
 index.write_text(h,encoding='utf-8',newline='\n')
 gif=Image.open(HERE/'turn-collage-drift.gif');plate=Image.new('RGB',(1380,900),(226,219,203))
 from PIL import ImageDraw,ImageFont
 d=ImageDraw.Draw(plate);d.text((20,14),'IMAGES UNDER FIXED MARKS / one constant signal',font=ImageFont.load_default(size=25),fill=(47,57,53))
 for i in range(gif.n_frames):
  gif.seek(i);plate.paste(gif.convert('RGB').resize((345,420),Image.Resampling.LANCZOS),((i%4)*345,60+(i//4)*420))
 plate.save(HERE/'drift-frames.png')
 print(json.dumps(dict(result='pass',poses=2,framesEach=8,signalStrengthFixed=True,unlitPixelsFixed=True,closedCycle=True)))
if __name__=='__main__':main()
