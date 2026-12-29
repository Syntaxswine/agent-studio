
"""An original private collage study: detail inside a broad field or along its boundary."""
from pathlib import Path
import json,hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont,ImageOps
import projection_basis as p
from colour_basis import decode,rgb
HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,v):p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8',newline='\n')
def zones(labels,width=21):
 if width<3 or width%2!=1:raise ValueError('Odd positive edge width')
 if set(np.unique(labels))!=set(range(5)):raise ValueError('Five original exclusive families')
 out=[]
 for i in range(5):
  mask=Image.fromarray((labels==i).astype('uint8')*255)
  core=np.asarray(mask.filter(ImageFilter.MinFilter(width)).filter(ImageFilter.GaussianBlur(2.5)),float)/255
  edge=1-core
  out.append(dict(edge=edge,interior=core))
 return out
def charts(chart,labels,origin,phase=0,fixed_sigma=None):
 z=zones(labels);linear=decode(chart);results={k:linear.copy() for k in ['edge','interior']};stats=[]
 for i in range(5):
  mask=labels==i;path=HERE/f'fragments/image-{i}.png'
  match=next(f for f in origin['inputs'] if f['path']==path.relative_to(HERE).as_posix())
  if sha(path)!=match['sha256']:raise ValueError('Original fragment identity')
  im=ImageOps.fit(Image.open(path).convert('RGB'),(chart.shape[1],chart.shape[0]),method=Image.Resampling.LANCZOS)
  arr=np.array(im);dx=round(34*np.sin(phase*(1+i%2)+i)-34*np.sin(i));dy=round(23*np.cos(phase+i*.7)-23*np.cos(i*.7));arr=np.roll(arr,[dy,dx],[0,1])
  luminance=decode(arr)@np.array([.2126,.7152,.0722])
  centered=luminance-float(luminance[mask].mean());signals={}
  sigma=.027
  for location in ['edge','interior']:
   a=(centered*z[i][location])[mask];a-=a.mean();sd=a.std()
   if sd<1e-10:raise ValueError('Empty image/region variation')
   a/=sd;signals[location]=a
   current=linear[mask]
   pos=a>0;neg=a<0
   if pos.any():sigma=min(sigma,float(((.99-current[pos])/a[pos,None]).min()))
   if neg.any():sigma=min(sigma,float(((current[neg]-.002)/(-a[neg,None])).min()))
  sigma*=.94
  if fixed_sigma is not None:sigma=min(sigma,float(fixed_sigma[i]))
  for location in signals:
   results[location][mask]+=sigma*signals[location][:,None]
  before=linear[mask].mean(0)
  for k in results:
   if np.max(np.abs(results[k][mask].mean(0)-before))>1e-12:raise ValueError('Family linear RGB means changed')
  stats.append(dict(family=i,maskPixels=int(mask.sum()),addedLinearRgbRms=sigma,edgeWeightMean=float(z[i]['edge'][mask].mean()),interiorWeightMean=float(z[i]['interior'][mask].mean()),sourceImage=dict(path=path.relative_to(HERE).as_posix(),sha256=sha(path)),prequantizedFamilyRgbMean=before.tolist()))
 for a in results.values():
  if a.min()<0 or a.max()>1:raise ValueError('No clipping allowed')
 return {k:rgb(a) for k,a in results.items()},stats
def main():
 o=json.loads((HERE/'origin.json').read_text(encoding='utf-8'))
 for f in o['inputs']:
  if sha(HERE/f['path'])!=f['sha256']:raise ValueError('Private input changed')
 chart=np.array(Image.open(HERE/'signal-chart.png').convert('RGB'));labels=np.array(Image.open(HERE/'colour-labels.png'))
 result,stats=charts(chart,labels,o);result['solid']=chart
 for k,im in result.items():Image.fromarray(im).save(HERE/f'chart-{k}.png')
 basis=json.loads((HERE/'basis-origin.json').read_text(encoding='utf-8'))
 fold=p.load_fold();scene=p.add_receiver(fold,basis);pr=basis['projector'];projector=p.raster(scene,pr['eyeM'],pr['targetM'],pr['orthographicHeightM'],pr['mapSize'],pr['mapSize'])
 views=[]
 for v in basis['cameras']:
  c=v['view'];pose=c['pose'];p.native_control(fold,c)
  view=p.raster(scene,c['eyeNativeM'],c['targetNativeM'],c['orthographicHeightM'],p.old.W,p.old.H);selection=p.light_selection(view,projector,basis)
  off=p.shade(view,selection,chart,0);on={}
  for k,im in result.items():
   canvas=p.shade(view,selection,im,1);p.validate_change(view,selection,off,canvas)
   Image.fromarray(canvas).save(HERE/f'{pose}-{k}.png');on[k]=canvas
  allowed=np.zeros_like(view['visible']);allowed[view['visible']]=selection['lit']
  if np.any(np.any(on['edge']!=on['interior'],2)&~allowed):raise ValueError('Unlit pixels changed')
  # An actual single-family ablation must stay inside its projected mask.
  one=chart.copy();one[labels==2]=result['edge'][labels==2];isolated=p.shade(view,selection,one,1)
  xx=np.floor((selection['ix']+.5)/selection['mapSize']*labels.shape[1]).astype(int);yy=np.floor((selection['iy']+.5)/selection['mapSize']*labels.shape[0]).astype(int)
  only=np.zeros_like(allowed);only[view['visible']]=selection['lit']&(labels[yy,xx]==2)
  changed=np.any(isolated!=on['solid'],2)
  if np.any(changed&~only) or not changed.any():raise ValueError('Single-family isolation')
  views.append(dict(pose=pose,camera=c,changedEdgeVsInteriorPixels=int(np.any(on['edge']!=on['interior'],2).sum()),singleFamilyIsolation=True,onlyIlluminatedPixelsChange=True,images=[dict(path=f'{pose}-{k}.png',sha256=sha(HERE/f'{pose}-{k}.png')) for k in ['solid','edge','interior']]))
 font=lambda n:ImageFont.load_default(size=n)
 plate=Image.new('RGB',(3*p.old.W,2*p.old.H+190),(228,220,204));d=ImageDraw.Draw(plate)
 d.text((24,18),'AT THE EDGE OF A COLOUR',font=font(34),fill=(47,57,53))
 for j,k in enumerate(['solid','edge','interior']):
  d.text((j*p.old.W+24,75),k.upper(),font=font(23),fill=(47,57,53))
  for i,pose in enumerate(['front','turn']):plate.paste(Image.open(HERE/f'{pose}-{k}.png'),(j*p.old.W,120+i*(p.old.H+20)))
 plate.save(HERE/'comparison.png')
 chartPlate=Image.new('RGB',(1536,590),(228,220,204));d=ImageDraw.Draw(chartPlate)
 for i,k in enumerate(['solid','edge','interior']):
  d.text((i*512+16,17),k.upper(),font=font(23),fill=(47,57,53));chartPlate.paste(Image.fromarray(result[k]),(i*512,65))
 chartPlate.save(HERE/'chart-comparison.png')
 residual=0
 for i in range(5):
  mask=labels==i
  for k in ['edge','interior']:residual=max(residual,float(np.max(np.abs(decode(result[k])[mask].mean(0)-decode(chart)[mask].mean(0)))))
 earlier=0
 for f in o['earlierPrivateFiles']:
  path=HERE.parent/f['path']
  if path.exists():
   if sha(path)!=f['sha256']:raise ValueError('Earlier private file changed')
   earlier+=1
 negatives=[]
 def reject(name,fn):
  try:fn()
  except ValueError:negatives.append(dict(case=name,result='refused'));return
  raise ValueError('Negative accepted')
 reject('zero-edge-band',lambda:zones(labels,0))
 reject('foreign-colour-family',lambda:zones(np.where(labels==4,8,labels)))
 bad=json.loads(json.dumps(o));bad['inputs'][12]['sha256']='0'*64
 reject('altered-original-fragment',lambda:charts(chart,labels,bad))
 dump(HERE/'record.json',dict(title=o['title'],private=True,publicSelected=False,newGeometry=False,foldTriangles=len(fold[3]),receiverTriangles=2,fixedGeometrySha256=sha(HERE/'production.obj'),chartSize=list(chart.shape[:2][::-1]),broadMasksUnchanged=True,edgeBandWidthChartPixels=21,method='Original image luminance is weighted near the boundary or inside each fixed colour field. Neutral linear-RGB deltas have equal per-family RMS and zero per-family mean before RGB8 quantization.',families=stats,maxQuantizedFamilyRgbMeanResidual=residual,views=views,negativeCases=negatives,earlierPrivateManifestEntries=len(o['earlierPrivateFiles']),parentAuditPolicy='Verify every earlier file when original context is present. Portable replay needs only these fixed self-contained inputs; parent audit remains a separate original-context check.',limits=['All five images and the fold are original earlier private work. No photographs, outside artwork or game input.','Family chart means and added-signal RMS are held, not view-weighted brightness, perceived brightness or full output histogram.','Images remain broad-field collage; this is not a calibrated optical/electrical apparatus or new geometry.','Private study, not selected for public release.']))
 html='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>At the Edge of a Colour</title><style>body{background:#e4dccb;color:#303b34;font:19px/1.6 Georgia,serif;margin:0}main{max-width:1350px;margin:auto;padding:32px 24px}h1{font-size:48px;font-weight:normal}img{width:100%;height:auto}figcaption{font:15px system-ui,sans-serif}figure{margin:30px 0}a{color:#596d70}</style><main><p>PRIVATE / original fold and image study</p><h1>At the Edge of a Colour</h1><p>An image can inhabit the middle of a mark or wait at its edges. The broad colours and the object stay put.</p><figure><a href="comparison.png"><img src="comparison.png" alt="Solid colour, edge-weighted collage and interior-weighted collage in two fixed views"></a><figcaption>Same geometry, receiver, projector, light, camera and strength. Chart-family means and added-signal RMS match before quantization; visible brightness is not matched.</figcaption></figure><figure><a href="chart-comparison.png"><img src="chart-comparison.png" alt="Three signal charts"></a><figcaption>Five original source images, five unchanged exclusive paint fields.</figcaption></figure><p><a href="record.json">Controls and limits</a> · <a href="origin.json">Original private source identities</a></p><p>Private, not selected for public release.</p></main></html>'
 (HERE/'index.html').write_text(html,encoding='utf-8',newline='\n')
 print(json.dumps(dict(result='pass',earlierFilesVerified=earlier,chartMeanResidual=residual,poses=len(views),refusals=len(negatives))))
if __name__=='__main__':main()
