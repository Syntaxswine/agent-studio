"""Private parallel-image projection on one unchanged fold and one new receiver."""
from pathlib import Path
import hashlib,json,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import renderer_basis as old
from colour_basis import decode,rgb
HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,v):p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8',newline='\n')
def font(n):return ImageFont.load_default(size=n)
def load_fold():
 p=[];n=[];uv=[];faces=[]
 for line in (HERE/'production.obj').read_text(encoding='utf-8').splitlines():
  if line.startswith('v '):p.append([float(v) for v in line.split()[1:]])
  elif line.startswith('vn '):n.append([float(v) for v in line.split()[1:]])
  elif line.startswith('vt '):uv.append([float(v) for v in line.split()[1:]])
  elif line.startswith('f '):
   triple=[[int(v)-1 for v in g.split('/')] for g in line.split()[1:]]
   if len(triple)!=3 or not all(a==b==c for a,b,c in triple):raise ValueError('Original tuple indexing changed')
   faces.append([a for a,b,c in triple])
 return (np.asarray(p),np.asarray(n),np.asarray(uv),np.asarray(faces,dtype=int),np.zeros(len(faces),dtype=int))
def add_receiver(fold,o):
 h=o['receivingPlane'];x=h['halfWidthM'];y=h['yM'];lo=h['minHM'];hi=h['maxHM']
 p=np.array([[-x,y,lo],[x,y,lo],[x,y,hi],[-x,y,hi]])
 n=np.broadcast_to([0.,-1.,0.],(4,3));uv=np.array([[0.,0.],[1.,0.],[1.,1.],[0.,1.]])
 f=np.array([[0,1,2],[0,2,3]],dtype=int);base=len(fold[0])
 scene=(np.concatenate([fold[0],p]),np.concatenate([fold[1],n]),np.concatenate([fold[2],uv]),np.concatenate([fold[3],f+base]),np.concatenate([fold[4],np.ones(2,dtype=int)]))
 lines=['# NEW private receiving plane / metres, not part of original fold']
 lines+=['v '+' '.join(f'{v:.9f}' for v in row) for row in p]
 lines+=['f '+' '.join(str(int(v+1)) for v in row) for row in f]
 (HERE/'receiver.obj').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
 return scene
def raster(mesh,eye,target,height,W,H):
 if not math.isfinite(height) or height<=0:raise ValueError('Positive finite framing required')
 pos,norm,uv,faces,kinds=mesh;eye=np.asarray(eye);target=np.asarray(target)
 forward=old.unit(target-eye);right=old.unit(np.cross(forward,[0.,0.,1.]));up=np.cross(right,forward);relative=pos-target
 screen=np.stack([relative@right/height*H+W/2,H/2-relative@up/height*H,relative@forward],axis=1)
 depth=np.full((H,W),np.inf);normal=np.zeros((H,W,3));coords=np.zeros((H,W,2));world=np.zeros((H,W,3));geo=np.zeros((H,W,3));which=np.full((H,W),-1,dtype=np.int16)
 for face,kind in zip(faces,kinds):
  tri=screen[face];a,b,c=tri;x0=max(0,int(np.floor(tri[:,0].min())));x1=min(W-1,int(np.ceil(tri[:,0].max())));y0=max(0,int(np.floor(tri[:,1].min())));y1=min(H-1,int(np.ceil(tri[:,1].max())))
  if x0>x1 or y0>y1:continue
  den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
  if abs(den)<1e-8:continue
  yy,xx=np.mgrid[y0:y1+1,x0:x1+1];xx=xx+.5;yy=yy+.5
  wa=((b[1]-c[1])*(xx-c[0])+(c[0]-b[0])*(yy-c[1]))/den;wb=((c[1]-a[1])*(xx-c[0])+(a[0]-c[0])*(yy-c[1]))/den;wc=1-wa-wb;z=wa*a[2]+wb*b[2]+wc*c[2]
  dest=depth[y0:y1+1,x0:x1+1];mask=(wa>=-1e-6)&(wb>=-1e-6)&(wc>=-1e-6)&(z<dest)
  if not mask.any():continue
  weights=np.stack([wa[mask],wb[mask],wc[mask]],axis=1)
  normal[y0:y1+1,x0:x1+1][mask]=old.unit(weights@norm[face]);coords[y0:y1+1,x0:x1+1][mask]=weights@uv[face];world[y0:y1+1,x0:x1+1][mask]=weights@pos[face]
  geo[y0:y1+1,x0:x1+1][mask]=old.unit(np.cross(pos[face[1]]-pos[face[0]],pos[face[2]]-pos[face[0]]));which[y0:y1+1,x0:x1+1][mask]=kind;dest[mask]=z[mask]
 visible=np.isfinite(depth);n=normal[visible];n*=np.where(n@(-forward)>=0,1.,-1.)[:,None];normal[visible]=n
 return dict(visible=visible,depth=depth,normal=normal,uv=coords,world=world,geo=geo,which=which,forward=forward,right=right,up=up,target=target,height=height)
def light_selection(view,projector,o):
 mask=view['visible'];p=view['world'][mask];geo=view['geo'][mask];pr=o['projector'];size=pr['mapSize'];height=pr['orthographicHeightM']
 rel=p-np.asarray(pr['targetM']);r=projector['right'];u=projector['up'];f=projector['forward'];sx=rel@r;sy=rel@u;depth=rel@f
 ix=np.floor(sx/height*size+size/2).astype(int);iy=np.floor(size/2-sy/height*size).astype(int)
 inside=(ix>=0)&(ix<size)&(iy>=0)&(iy<size)&(((p-np.asarray(pr['eyeM']))@f)>0)
 lit=np.zeros(len(p),dtype=bool);valid=np.flatnonzero(inside);nf=geo@f;stable=np.abs(nf)>1e-4;valid=valid[stable[valid]]
 # Compare on the exact receiver triangle's plane at the light texel centre.
 dx=((ix[valid]+.5)-size/2)*height/size-sx[valid];dy=(size/2-(iy[valid]+.5))*height/size-sy[valid]
 receiverDepth=depth[valid]-((geo[valid]@r)*dx+(geo[valid]@u)*dy)/nf[valid]
 closest=projector['depth'][iy[valid],ix[valid]]
 lit[valid]=np.isfinite(closest)&(receiverDepth<=closest+o['shadowDepthBiasM'])
 return dict(inside=inside,lit=lit,ix=np.clip(ix,0,size-1),iy=np.clip(iy,0,size-1),forward=f,mapSize=size)
def shade(view,selection,chart,strength):
 if not isinstance(strength,(int,float)) or not math.isfinite(strength) or not 0<=strength<=1:raise ValueError('Finite signal strength in [0,1] required')
 visible=view['visible'];n=view['normal'][visible];light=np.abs(n@(-selection['forward']));ambient=.08+.06*np.maximum(0,n@old.unit(np.array([-.3,-.4,1.])))
 albedo=decode([210,202,183]);chartY=np.floor((selection['iy']+.5)/selection['mapSize']*chart.shape[0]).astype(int);chartX=np.floor((selection['ix']+.5)/selection['mapSize']*chart.shape[1]).astype(int)
 source=decode(chart)[chartY,chartX]
 added=selection['lit'][:,None]*source*(.90*light[:,None])*strength
 linear=albedo*(ambient[:,None]+added)
 if np.any(linear<0) or np.any(linear>1):raise ValueError('Chosen signal exceeds linear display range')
 canvas=np.broadcast_to(np.array([47,49,47],dtype=np.uint8),(old.H,old.W,3)).copy();canvas[visible]=rgb(linear)
 return canvas
def validate_change(view,selection,off,on):
 changed=np.any(off!=on,axis=2);allowed=np.zeros_like(view['visible']);allowed[view['visible']]=selection['lit']
 if np.any(changed&~allowed):raise ValueError('Signal changed an unilluminated pixel')
 if not np.any(changed):raise ValueError('Signal made no visible change')
 return int(changed.sum())
def native_control(mesh,camera):
 got=raster(mesh,camera['eyeNativeM'],camera['targetNativeM'],camera['orthographicHeightM'],old.W,old.H)
 mask,n,uv,_=old.buffers(mesh[:4],eye=np.array(camera['eyeNativeM']),target=np.array(camera['targetNativeM']),orthographicHeightM=camera['orthographicHeightM'])
 if not np.array_equal(mask,got['visible']) or not np.array_equal(n,got['normal'][mask]) or not np.array_equal(uv,got['uv'][mask]):raise ValueError('New position buffer changed prior native surface samples')
 tex=decode(np.array(Image.open(HERE/'control-paint-uv.png').convert('RGB')));ij=(np.floor((uv[:,1]%1)*512).astype(int),np.floor((uv[:,0]%1)*512).astype(int))
 shadeValue=.65+.30*np.maximum(0,n@old.unit(np.array([-.5,-.7,1.])));highlight=.055*np.maximum(0,n@old.unit(np.array([.8,-.5,.3])))**18
 canvas=np.broadcast_to(np.array([223,216,198],dtype=np.uint8),(old.H,old.W,3)).copy();canvas[mask]=rgb(tex[ij]*shadeValue[:,None]+highlight[:,None])
 expected=np.array(Image.open(HERE/f"control-original-{camera['pose']}.png").convert('RGB'))
 if not np.array_equal(canvas,expected):raise ValueError('Prior native full pixels differ')
 return got
def main():
 o=json.loads((HERE/'origin.json').read_text(encoding='utf-8'))
 for f in o['unchangedInputs']:
  if sha(HERE/f['path'])!=f['sha256']:raise ValueError('Original private input changed')
 fold=load_fold();scene=add_receiver(fold,o);p=o['projector'];size=p['mapSize'];projector=raster(scene,p['eyeM'],p['targetM'],p['orthographicHeightM'],size,size)
 debug=np.full((size,size,3),47,dtype=np.uint8);debug[projector['which']==0]=[145,132,164];debug[projector['which']==1]=[193,182,152];Image.fromarray(debug).save(HERE/'first-hit-map.png')
 chart=np.array(Image.open(HERE/'signal-chart.png').convert('RGB'));views=[];amplitudes=[float(.5-.5*math.cos(2*math.pi*i/o['pulseFrames'])) for i in range(o['pulseFrames'])]
 for row in o['cameras']:
  camera=row['view'];pose=camera['pose'];control=native_control(fold,camera);view=raster(scene,camera['eyeNativeM'],camera['targetNativeM'],camera['orthographicHeightM'],old.W,old.H)
  if not np.array_equal(view['which']==0,control['visible']):raise ValueError('Receiver plane changed visible original fold footprint')
  selection=light_selection(view,projector,o);off=shade(view,selection,chart,0);on=shade(view,selection,chart,1);changed=validate_change(view,selection,off,on)
  for name,canvas in [('absent',off),('present',on)]:Image.fromarray(canvas).save(HERE/f'{pose}-{name}.png')
  frames=[Image.fromarray(shade(view,selection,chart,a)) for a in amplitudes]
  paletteSheet=Image.new('RGB',(old.W,old.H*len(frames)))
  for i,frame in enumerate(frames):paletteSheet.paste(frame,(0,i*old.H))
  palette=paletteSheet.quantize(colors=256,method=Image.Quantize.MEDIANCUT)
  quantized=[f.quantize(palette=palette,dither=Image.Dither.NONE) for f in frames]
  quantized[0].save(HERE/f'{pose}-pulse.gif',save_all=True,append_images=quantized[1:],duration=240,loop=0,optimize=False,disposal=2)
  allowed=np.zeros_like(view['visible']);allowed[view['visible']]=selection['lit'];gifImages=[]
  with Image.open(HERE/f'{pose}-pulse.gif') as gif:
   for i in range(gif.n_frames):gif.seek(i);gifImages.append(np.array(gif.convert('RGB')))
  if len(gifImages)!=len(amplitudes) or any(np.any(np.any(frame!=gifImages[0],axis=2)&~allowed) for frame in gifImages):raise ValueError('GIF changes unilluminated pixels')
  ids=view['which'][view['visible']];shadow=(~selection['lit'])&selection['inside'];board=ids==1;body=ids==0
  for name,mask in [('fold',view['which']==0),('receiver',view['which']==1)]:
   Image.fromarray(mask.astype(np.uint8)*255).save(HERE/f'{pose}-{name}-mask.png')
  lit=np.zeros_like(view['visible']);lit[view['visible']]=selection['lit'];Image.fromarray(lit.astype(np.uint8)*255).save(HERE/f'{pose}-light-mask.png')
  if not np.any(selection['lit']&board) or not np.any(shadow&board) or not np.any(selection['lit']&body):raise ValueError('Expected lit fold, lit receiver and occluded receiver controls absent')
  views.append(dict(pose=pose,camera=camera,priorNativeSamplesAndFullPixelsReproduced=True,foldFootprintUnchangedWithReceiver=True,visibleFoldPixels=int(body.sum()),visibleReceiverPixels=int(board.sum()),litFoldPixels=int((selection['lit']&body).sum()),litReceiverPixels=int((selection['lit']&board).sum()),occludedReceiverPixels=int((shadow&board).sum()),changedSignalPixels=changed,
   images=[dict(path=f'{pose}-{n}',sha256=sha(HERE/f'{pose}-{n}')) for n in ['absent.png','present.png','pulse.gif','fold-mask.png','receiver-mask.png','light-mask.png']],
   geometryAndCameraFixedAcrossPulse=True,onlyLitPixelsChange=True,gifFixedPaletteAndUnlitPixelsExact=True))
 plate=Image.new('RGB',(old.W*2,old.H*2+190),(226,219,203));draw=ImageDraw.Draw(plate)
 draw.text((24,15),'WHERE LIGHT CAN REST',font=font(32),fill=(47,57,53));draw.text((24,63),'One unchanged fold / a new receiving plane / the signal varies',font=font(23),fill=(47,57,53))
 for i,pose in enumerate(['front','turn']):
  top=130+i*(old.H+50)
  for j,name in enumerate(['absent','present']):plate.paste(Image.open(HERE/f'{pose}-{name}.png'),(j*old.W,top));draw.text((24+j*old.W,top-32),f'{pose.capitalize()} / signal {name}',font=font(24),fill=(47,57,53))
 plate.save(HERE/'comparison.png')
 record=dict(title=o['title'],private=True,publicSelected=False,originalFold=dict(path='production.obj',sha256=sha(HERE/'production.obj'),triangles=len(fold[3]),actualWidthM=float(np.ptp(fold[0][:,0])),geometryChanged=False),newReceiver=dict(path='receiver.obj',sha256=sha(HERE/'receiver.obj'),triangles=2,dimensions=o['receivingPlane']),
  projector=p,shadowModel=dict(type='Parallel-ray first-hit depth map with per-receiver-triangle texel-centre correction',depthBiasM=o['shadowDepthBiasM'],shadowMapSize=size,modelNotNativeClearance=True),
  signal=dict(path='signal-chart.png',sha256=sha(HERE/'signal-chart.png'),amplitudes=amplitudes,frameDurationMs=240,intensityOnly=True),views=views,figure=dict(path='comparison.png',sha256=sha(HERE/'comparison.png')),
  inputs=[dict(path=n,sha256=sha(HERE/n)) for n in ['origin.json','study.py','production.obj','renderer_basis.py','colour_basis.py','signal-chart.png','control-paint-uv.png']],limits=['The2-triangle receiving plane is new; the original4608-triangle fold stays exact.','An illustrative virtual parallel-image projector, not a calibrated lens, real electrical circuit, optical validation or physical installation.','Depth bias is a private raster sampling control, not a geometry/support/native tolerance.','Signal intensity changes, not geometry, body state or biological motion. GIF palette quantization differs from full PNG colours.','All earlier private works and game inputs remain fixed. No supplied photos, outside artwork or game media used. Not selected for public release.'])
 dump(HERE/'record.json',record)
 html='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Where Light Can Rest</title><style>body{max-width:1380px;margin:auto;padding:28px;background:#e2dbcb;color:#2f3935;font:24px/1.6 Georgia}img{max-width:100%;height:auto}a{color:#4c6570}details{font-size:18px}.pair{display:grid;grid-template-columns:1fr 1fr;gap:20px}@media(max-width:800px){.pair{display:block}}@media print{body{font-size:12pt}}</style><h1>Where Light Can Rest</h1><p>I let a colour field arrive as light. The fold receives some of it, casts a shadow, and leaves an opening through which the new plane behind it can receive the image.</p><a href="comparison.png"><img src="comparison.png" alt="Signal absent and present on one unchanged fold and a separate receiving plane, from two views"></a><p>The signal strength changes while the form stays still. The receiving surface and the shadow help make that change visible.</p><div class="pair"><a href="front-pulse.gif"><img src="front-pulse.gif" alt="Brightness-only pulse on the fixed front view"></a><a href="turn-pulse.gif"><img src="turn-pulse.gif" alt="The same brightness pulse from a second fixed view"></a></div><details><summary>Editable sources and controls</summary><p>This is an idealized parallel-image projection with a first-hit visibility map, not a calibrated physical projector. The fold is unchanged; the receiving plane is new. Original full painted-view pixels reproduce in both control cameras. Shadow-map sampling and GIF quantization remain explicit limits.</p><p><a href="record.json">Exact scene and signal record</a> | <a href="origin.json">Private input identities</a> | <a href="study.py">Study program</a> | <a href="check.py">Replay and refusal checks</a> | <a href="production.obj">Unchanged original fold</a> | <a href="receiver.obj">New receiving plane</a> | <a href="first-hit-map.png">Projector first-hit map</a> | <a href="signal-chart.png">Original private colour signal</a> | <a href="requirements.txt">Dependencies</a> | <a href="reflection.txt">Private reflection</a></p></details><p>Private original work. No supplied photograph, outside artwork or game payload is an input. No public/Studio release selected. Browser layout unclaimed.</p></html>'''
 (HERE/'index.html').write_text(html+'\n',encoding='utf-8',newline='\n')
 print(json.dumps(dict(result='pass',unchangedFoldTriangles=len(fold[3]),newReceiverTriangles=2,views=2,pulseFrames=len(amplitudes),onlyLitPixelsChange=True,occludedReceiverPixels=[v['occludedReceiverPixels'] for v in views],private=True,publicSelected=False)))
if __name__=='__main__':main()
