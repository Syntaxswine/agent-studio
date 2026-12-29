"""Five original images live inside the broad marks of one unchanged projected chart."""
from pathlib import Path
import json,hashlib,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageOps
import projection_basis as p
from colour_basis import decode,rgb
HERE=Path(__file__).resolve().parent
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def dump(path,v):path.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8',newline='\n')
def fonts(n):return ImageFont.load_default(size=n)
def labels(chart,palette):
 a=np.asarray(chart,float)
 if a.ndim!=3 or a.shape[2]!=3 or np.asarray(palette).shape!=(5,3):raise ValueError('RGB chart and five families required')
 return np.argmin(((a[:,:,None,:]-np.asarray(palette)[None,None,:,:])**2).sum(3),2).astype(np.uint8)
def collage(chart,lab,origin):
 if lab.shape!=chart.shape[:2] or set(np.unique(lab))!=set(range(5)):raise ValueError('Five nonempty, exclusive masks required')
 out=decode(chart).copy();sources=[];factors=[]
 for source in origin['fragments']:
  i=source['classId'];path=HERE/source['path']
  if sha(path)!=source['sha256']:raise ValueError('Original fragment changed')
  im=Image.open(path).convert('RGB');w,h=im.size
  # Each source gets one explicitly recorded square crop, not a hidden resize of the fold.
  side=min(w,h);left=(w-side)//2;top=(h-side)//2;crop=(left,top,left+side,top+side)
  fitted=im.crop(crop).resize((chart.shape[1],chart.shape[0]),Image.Resampling.LANCZOS)
  val=decode(np.asarray(fitted));y=val@np.array([.2126,.7152,.0722]);factor=np.clip(.65+.70*y/max(float(np.quantile(y,.96)),1e-9),.65,1.35)
  mask=lab==i;out[mask]*=factor[mask,None];factors.append(factor)
  sources.append(dict(**source,cropBox=list(crop),sampledSize=list(fitted.size),maskedChartPixels=int(mask.sum()),factorRange=[float(factor[mask].min()),float(factor[mask].max())]))
 if np.max(out)>1 or np.min(out)<0:raise ValueError('Chosen un-clipped linear RGB exceeds display range')
 return rgb(out),sources,factors
def main():
 o=json.loads((HERE/'origin.json').read_text(encoding='utf-8'));base=json.loads((HERE/'basis-origin.json').read_text(encoding='utf-8'))
 for f in o['inputs']:
  if sha(HERE/f['path'])!=f['sha256']:raise ValueError('Frozen private basis changed')
 chart=np.array(Image.open(HERE/'signal-chart.png').convert('RGB'));lab=labels(chart,o['paletteFamilies']);new,sources,factors=collage(chart,lab,o)
 Image.fromarray(lab).save(HERE/'colour-labels.png')
 for i in range(5):Image.fromarray((lab==i).astype(np.uint8)*255).save(HERE/f'mask-{i}.png')
 Image.fromarray(new).save(HERE/'collage-chart.png')
 chartPlate=Image.new('RGB',(1024,580),(226,219,203));d=ImageDraw.Draw(chartPlate);d.text((20,15),'THE MARK / FIVE IMAGES WITHIN IT',font=fonts(25),fill=(47,57,53));chartPlate.paste(Image.fromarray(chart),(0,68));chartPlate.paste(Image.fromarray(new),(512,68));chartPlate.save(HERE/'chart-comparison.png')
 fold=p.load_fold();scene=p.add_receiver(fold,base);pr=base['projector'];projector=p.raster(scene,pr['eyeM'],pr['targetM'],pr['orthographicHeightM'],pr['mapSize'],pr['mapSize']);views=[];controls=[]
 for row in base['cameras']:
  camera=row['view'];pose=camera['pose'];p.native_control(fold,camera)
  view=p.raster(scene,camera['eyeNativeM'],camera['targetNativeM'],camera['orthographicHeightM'],p.old.W,p.old.H);selection=p.light_selection(view,projector,base)
  absent=p.shade(view,selection,chart,0);solid=p.shade(view,selection,chart,1);collaged=p.shade(view,selection,new,1)
  p.validate_change(view,selection,absent,collaged)
  allowed=np.zeros_like(view['visible']);allowed[view['visible']]=selection['lit']
  if np.any(np.any(solid!=collaged,2)&~allowed):raise ValueError('Collage changed unlit samples')
  for name,im in [('solid',solid),('collage',collaged)]:Image.fromarray(im).save(HERE/f'{pose}-{name}.png')
  # The flat control exactly reproduces the previous piece, not a newly lit approximation.
  oldPath=HERE/'fragments'/('image-2.png' if pose=='front' else 'image-1.png')
  if not np.array_equal(solid,np.array(Image.open(oldPath).convert('RGB'))):raise ValueError('Prior solid projection differs')
  single=chart.copy();single[lab==1]=new[lab==1];one=p.shade(view,selection,single,1)
  sx=np.floor((selection['ix']+.5)/selection['mapSize']*chart.shape[1]).astype(int);sy=np.floor((selection['iy']+.5)/selection['mapSize']*chart.shape[0]).astype(int)
  allowedOne=np.zeros_like(allowed);allowedOne[view['visible']]=selection['lit']&(lab[sy,sx]==1)
  if np.any(np.any(one!=solid,2)&~allowedOne) or not np.any(one!=solid):raise ValueError('Single-field isolation failed')
  controls.append(dict(pose=pose,singleClass=1,onlyItsProjectedSamplesChanged=True,changedPixels=int(np.any(one!=solid,2).sum())))
  views.append(dict(pose=pose,camera=camera,priorNativeControlExact=True,priorSolidProjectionPixelsExact=True,changedCollagePixels=int(np.any(solid!=collaged,2).sum()),onlyLitSamplesChange=True,images=[dict(path=f'{pose}-{name}.png',sha256=sha(HERE/f'{pose}-{name}.png')) for name in ['solid','collage']]))
 plate=Image.new('RGB',(p.old.W*2,p.old.H*2+170),(226,219,203));d=ImageDraw.Draw(plate);d.text((24,17),'WITHIN EACH MARK',font=fonts(32),fill=(47,57,53));d.text((24,59),'The same broad fields / each opens onto another image of the fold',font=fonts(22),fill=(47,57,53))
 for i,pose in enumerate(['front','turn']):
  top=120+i*(p.old.H+25)
  for j,name in enumerate(['solid','collage']):plate.paste(Image.open(HERE/f'{pose}-{name}.png'),(j*p.old.W,top))
 plate.save(HERE/'comparison.png')
 contact=Image.new('RGB',(1200,300),(226,219,203));d=ImageDraw.Draw(contact)
 for i,s in enumerate(sources):
  im=Image.open(HERE/s['path']).convert('RGB');im=ImageOps.fit(im,(230,245));contact.paste(im,(i*240,40));d.text((i*240+5,10),f'Field {i}',font=fonts(18),fill=(47,57,53))
 contact.save(HERE/'image-sources.png')
 frozen=o['frozenEarlierPrivateFiles'];present=[f for f in frozen if (HERE.parent/f['path']).exists()]
 for f in present:
  if sha(HERE.parent/f['path'])!=f['sha256']:raise ValueError('Earlier private work changed')
 negatives=[]
 def reject(name,fn):
  try:fn()
  except (ValueError,AssertionError,KeyError):negatives.append(dict(case=name,result='refused'));return
  raise ValueError('Negative accepted '+name)
 reject('four-colour-families',lambda:labels(chart,o['paletteFamilies'][:4]))
 bad=lab.copy();bad[bad==4]=3;reject('missing-mask-family',lambda:collage(chart,bad,o))
 bad=lab.copy();bad[0,0]=9;reject('foreign-mask-label',lambda:collage(chart,bad,o))
 altered=json.loads(json.dumps(o));altered['fragments'][0]['sha256']='0'*64;reject('changed-source-image',lambda:collage(chart,lab,altered))
 reject('negative-projection-frame',lambda:p.raster(scene,pr['eyeM'],pr['targetM'],-.2,32,32))
 reject('signal-below-zero',lambda:p.shade(view,selection,chart,-.01))
 reject('nonfinite-signal',lambda:p.shade(view,selection,chart,float('nan')))
 dump(HERE/'record.json',dict(title=o['title'],private=True,publicSelected=False,originalFold=dict(path='production.obj',sha256=sha(HERE/'production.obj'),triangles=len(fold[3]),geometryUnchanged=True),newGeometry=False,receiverTriangles=2,sourceChart=dict(path='signal-chart.png',sha256=sha(HERE/'signal-chart.png')),collageChart=dict(path='collage-chart.png',sha256=sha(HERE/'collage-chart.png')),maskPolicy='Nearest of five declared RGB paint-family centres; all20 original RGB codes retained as chromatic base. Exactly one image supplies tone inside each exclusive mask.',originalChartColourCount=len(np.unique(chart.reshape(-1,3),axis=0)),familyCounts=[int((lab==i).sum()) for i in range(5)],fragments=sources,views=views,isolationControls=controls,negativeCases=negatives,earlierPreservationManifestEntries=len(frozen),parentReferencesVerifiedWhenPresent=True,completeParentAuditRequiresOriginalContext=True,signalIntensityFixedAt=1,limits=['Every image is an earlier original private render or first-hit map of this same fold. No outside photograph, artwork or game input.','Collage changes within-field values and their distribution; no equal-value/histogram or pure isolated perception claim.','No geometry/camera/receiver/light or signal-amplitude change. Five image crops are independent chart images, not a UV remesh.','Illustrative parallel-ray projection, not a calibrated physical optical/electrical apparatus. Private raster shadow bias is not native/support tolerance.','Previous pieces remain fixed. This piece is not selected for public release.']))
 html='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Within Each Mark</title><style>body{margin:0;background:#e3dccb;color:#303b34;font:19px/1.6 Georgia,serif}main{max-width:1100px;margin:auto;padding:36px 24px}h1{font-size:48px;font-weight:normal}img{width:100%;height:auto;display:block}figure{margin:30px 0}figcaption{font:15px/1.5 system-ui,sans-serif}a{color:#596d70}</style><main><p>PRIVATE / original fold study</p><h1>Within Each Mark</h1><p>The marks stay broad. Each colour becomes a window onto another view of the same fold. The image disappears at the edge of its field and returns somewhere else.</p><figure><a href="comparison.png"><img src="comparison.png" alt="Flat coloured projection beside five-image collage projection, in two poses"></a><figcaption>Same original fold, receiver, camera, light and signal strength. Only the chart becomes a collage.</figcaption></figure><figure><a href="chart-comparison.png"><img src="chart-comparison.png" alt="Original broad colour chart and its five-image collage"></a><figcaption>Five exclusive paint-family masks. Each holds its own source image and crop; original paint colours tint the fragments.</figcaption></figure><figure><a href="image-sources.png"><img src="image-sources.png" alt="Five original source images"></a><figcaption>All fragments come from my earlier private renders of this same object, including the projection depth map. No supplied photographs or outside art.</figcaption></figure><p>I prefer the turning view: the image on the far plane reads as a separate thought, while the fold interrupts it. The frontal view is busier; some of the collage gets mistaken for surface ornament.</p><p><a href="record.json">Exact controls and limits</a> · <a href="origin.json">Source identities</a> · <a href="reflection.txt">Working note</a></p><p>Private study, not selected for public release. The image values change, so this is not an equal-value perception experiment or a calibrated projection claim.</p></main></html>'
 (HERE/'index.html').write_text(html,encoding='utf-8',newline='\n')
 (HERE/'reflection.txt').write_text("The palette does not only remember earlier work: each field literally contains another state of this same fold. I prefer the turning view, where an image continues on the receiver and the fold interrupts it. Retaining chart-family mean values changes this still only slightly; it does not hold the view-weighted mean or perceived brightness fixed. The drift feels more like a page being reconsidered than a body moving. All images are my own earlier private renders. This piece is not selected for public release.\n",encoding='utf-8',newline='\n')
 print(json.dumps(dict(result='pass',earlierPrivateFilesExact=len(present),fragments=5,poses=len(views),refusals=len(negatives))))
if __name__=='__main__':main()
