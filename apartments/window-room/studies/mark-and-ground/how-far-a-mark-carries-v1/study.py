"""How Far a Mark Carries: chart frequency and apparent size, private original work."""
from pathlib import Path
import hashlib,json,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import renderer_basis as fold
from colour_basis import decode,rgb
HERE=Path(__file__).resolve().parent
SIZE=512
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,v):p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8',newline='\n')
def font(n):return ImageFont.load_default(size=n)
def mesh():
 p=[];n=[];uv=[];faces=[]
 for line in (HERE/'production.obj').read_text(encoding='utf-8').splitlines():
  if line.startswith('v '):p.append([float(v) for v in line.split()[1:]])
  elif line.startswith('vn '):n.append([float(v) for v in line.split()[1:]])
  elif line.startswith('vt '):uv.append([float(v) for v in line.split()[1:]])
  elif line.startswith('f '):
   triple=[[int(v)-1 for v in g.split('/')] for g in line.split()[1:]]
   if len(triple)!=3 or not all(a==b==c for a,b,c in triple):raise ValueError('Original tuple indices changed')
   faces.append([a for a,b,c in triple])
 return np.asarray(p),np.asarray(n),np.asarray(uv),np.asarray(faces)
def histogram(chart):
 values,count=np.unique(chart.reshape(-1,3),axis=0,return_counts=True)
 return values,count
def periodic_chart(chart,factor):
 if type(factor) is not int or factor<=0 or math.gcd(factor,SIZE)!=1:raise ValueError('A positive integer coprime to512 is required for the chart permutation')
 if chart.shape!=(SIZE,SIZE,3) or chart.dtype!=np.uint8:raise ValueError('Exact512 RGB chart required')
 order=np.arange(SIZE)*factor%SIZE
 return chart[order[:,None],order[None,:]]
def bake(chart):
 v,u=np.mgrid[:SIZE,:SIZE];uu=(u+.5)/SIZE;vv=(v+.5)/SIZE
 return chart[np.floor(((vv+.5*uu)%1)*SIZE).astype(int),u]
def validate_chart(original,changed):
 a,b=histogram(original),histogram(changed)
 if not all(np.array_equal(x,y) for x,y in zip(a,b)):raise ValueError('Chart code-count histogram changed')
def render(m,texture,camera,height):
 if not math.isfinite(height) or height<=0:raise ValueError('Positive finite orthographic framing required')
 visible,n,uv,view=fold.buffers(m,eye=np.array(camera['eyeNativeM']),target=np.array(camera['targetNativeM']),orthographicHeightM=height)
 ij=(np.floor((uv[:,1]%1)*SIZE).astype(int),np.floor((uv[:,0]%1)*SIZE).astype(int))
 light=fold.unit(np.array([-.5,-.7,1.]));shine=fold.unit(np.array([.8,-.5,.3]))
 shade=.65+.30*np.maximum(0,n@light);highlight=.055*np.maximum(0,n@shine)**18
 canvas=np.broadcast_to(np.array([223,216,198],dtype=np.uint8),(fold.H,fold.W,3)).copy()
 sampled=texture[ij]
 canvas[visible]=rgb(decode(texture)[ij]*shade[:,None]+highlight[:,None])
 stats=dict(visibleUnshadedTextureRgbCodeMean=sampled.mean(axis=0).tolist(),visibleUnshadedTextureSampleSha256=hashlib.sha256(sampled.tobytes()).hexdigest(),scope='Unweighted screen-pixel texture samples before lighting; not physical surface or perceived brightness.')
 return canvas,visible,stats
def validate_pair(a,b,visible):
 bg=np.array([223,216,198],dtype=np.uint8)
 if not np.all(a[~visible]==bg) or not np.all(b[~visible]==bg):raise ValueError('An empty ray changed')
 if np.array_equal(a[visible],b[visible]):raise ValueError('Fine control made no visible change')
def main():
 origin=json.loads((HERE/'origin.json').read_text(encoding='utf-8'))
 for f in origin['unchangedInputs']:
  if sha(HERE/f['path'])!=f['sha256']:raise ValueError('Unchanged private input drift')
 m=mesh();source=np.array(Image.open(HERE/'broad-chart.png').convert('RGB'))
 fine=periodic_chart(source,5);validate_chart(source,fine);Image.fromarray(fine).save(HERE/'fine-chart.png')
 charts={'broad':source,'fine':fine};textures={k:bake(v) for k,v in charts.items()}
 for name,tex in textures.items():
  validate_chart(source,tex)
  Image.fromarray(tex).save(HERE/(name+'-uv.png'))
 if not np.array_equal(textures['broad'],np.array(Image.open(HERE/'control-broad-uv.png'))):raise ValueError('Prior UV coat changed')
 rows=[];controls=[]
 for previous in origin['previousNativeControls']:
  pose=previous['view']['pose'];camera=previous['view']
  zooms=[('near',1.),('far',2.25)] if pose=='front' else [('near',1.)]
  for framing,multiplier in zooms:
   height=camera['orthographicHeightM']*multiplier;images=[];arrays=[];mask=None
   for coat,texture in textures.items():
    canvas,visible,stats=render(m,texture,camera,height);mask=visible
    image=f'{coat}-{pose}-{framing}.png';Image.fromarray(canvas).save(HERE/image);arrays.append(canvas)
    images.append(dict(coat=coat,path=image,sha256=sha(HERE/image),decodedPixelSha256=hashlib.sha256(canvas.tobytes()).hexdigest(),unshadedSampleControl=stats))
   validate_pair(*arrays,mask)
   if framing=='near':
    expected=np.array(Image.open(HERE/f'control-before-change-{pose}.png').convert('RGB'))
    if not np.array_equal(arrays[0],expected):raise ValueError('Previous broad native pixels not reproduced')
    controls.append(dict(pose=pose,previousBroadNativePixelsReproduced=True))
   maskPath=f'mask-{pose}-{framing}.png';Image.fromarray(mask.astype(np.uint8)*255).save(HERE/maskPath)
   rows.append(dict(pose=pose,framing=framing,orthographicFramingMultiplier=multiplier,orthographicHeightM=height,eyeNativeM=camera['eyeNativeM'],targetNativeM=camera['targetNativeM'],geometryScale=1,visiblePixels=int(mask.sum()),mask=dict(path=maskPath,sha256=sha(HERE/maskPath)),changedVisiblePixels=int(np.any(arrays[0]!=arrays[1],axis=2).sum()),images=images))
 plate=Image.new('RGB',(fold.W*2,fold.H*2+200),(232,225,210));d=ImageDraw.Draw(plate)
 d.text((24,15),'HOW FAR A MARK CARRIES',font=font(31),fill=(48,57,55))
 d.text((24,59),'Same chart and UV pixel counts / same original fold',font=font(22),fill=(48,57,55))
 for row,y in zip([r for r in rows if r['pose']=='front'],[135,fold.H+185]):
  for i,entry in enumerate(row['images']):
   plate.paste(Image.open(HERE/entry['path']),(fold.W*i,y))
   d.text((24+fold.W*i,y-31),f"{entry['coat'].capitalize()} / {('full frame' if row['framing']=='near' else 'wider frame')}",font=font(24),fill=(48,57,55))
 plate.save(HERE/'front-comparison.png')
 turn=Image.new('RGB',(fold.W*2,fold.H+100),(232,225,210));d=ImageDraw.Draw(turn)
 d.text((24,12),'One second viewpoint / same two coats',font=font(29),fill=(48,57,55))
 for i,name in enumerate(['broad','fine']):turn.paste(Image.open(HERE/f'{name}-turn-near.png'),(i*fold.W,100))
 turn.save(HERE/'turn-comparison.png')
 flat=Image.new('RGB',(SIZE*2,SIZE+85),(232,225,210));d=ImageDraw.Draw(flat)
 for i,name in enumerate(['broad','fine']):
  d.text((20+SIZE*i,18),name.capitalize()+' / complete flat chart',font=font(22),fill=(48,57,55));flat.paste(Image.fromarray(charts[name]),(i*SIZE,85))
 flat.save(HERE/'flat-chart-control.png')
 record=dict(title=origin['title'],private=True,publicSelected=False,chartPermutation=dict(factor=5,size=SIZE,positiveCoprimeBijection=True,originalPixelCountsIdentical=True,bothBakedUvPixelCountsAlsoIdentical=True,uniqueRgbCodes=len(histogram(source)[0]),broadChartSha256=sha(HERE/'broad-chart.png'),fineChartSha256=sha(HERE/'fine-chart.png')),geometry=dict(path='production.obj',sha256=sha(HERE/'production.obj'),triangles=len(m[3]),widthM=float(np.ptp(m[0][:,0])),scaleChanged=False),controls=controls,views=rows,figures=[dict(path=p,sha256=sha(HERE/p)) for p in ['front-comparison.png','turn-comparison.png','flat-chart-control.png']],inputs=[dict(path=p,sha256=sha(HERE/p)) for p in ['origin.json','study.py','renderer_basis.py','colour_basis.py','production.obj','broad-chart.png','control-broad-uv.png']],limits=['The equal counts are exact in the periodic charts and both half-turn UV bakes. This is not equal visible paint area, physical pigment amount, surface area, value or perceived brightness.','The5x chart permutation makes a repeated fine control, not a claim about hand-painted small marks. Sampling and occlusion can change the visible distributions.','Far is2.25x orthographic framing at the same geometry/camera direction, not a physical observer distance or a change to the actual0.24m object.','The retained simple normal/light rule is illustrative. No optical vibration, human perception or calibrated reflectance measurement.','Private original study; no supplied photographs, outside paintings or game assets are inputs. Earlier private pieces remain fixed.'])
 dump(HERE/'record.json',record)
 html='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>How Far a Mark Carries</title><style>body{max-width:1380px;margin:auto;padding:28px;background:#e8e1d2;color:#303937;font:24px/1.6 Georgia}img{max-width:100%;height:auto}a{color:#4a646c}details{font-size:18px}@media print{body{font-size:12pt;padding:0}}</style><h1>How Far a Mark Carries</h1><p>I kept the original fold and its broad inherited coat. The control repeats the chart at a finer scale while preserving every chart colour and its exact texel count. I then pulled the framing back without shrinking the object.</p><a href="front-comparison.png"><img src="front-comparison.png" alt="Broad and fivefold chart coats, each with near and wider orthographic framing"></a><p>The broad shoulder continues to read as a shape to me when the fold takes less of the frame. The repeated control settles toward a busy, softer aggregate. Up close it has its own patterned interest, but I prefer the broad coat for this fold.</p><a href="turn-comparison.png"><img src="turn-comparison.png" alt="The same broad and fine control coats from a second fixed view"></a><p>Turning the piece brings a different portion of each coat forward. That makes the placement of the big marks matter, even though neither coat has more of any chart colour.</p><details><summary>Controls, limits and editable sources</summary><p>The complete flat charts remove the fold's visibility selection. Their exact pixel histograms match; the native visible samples do not have matching means.</p><a href="flat-chart-control.png"><img src="flat-chart-control.png" alt="Complete broad and fine flat charts with identical colour-code counts"></a><p>The wider view uses 2.25 times the orthographic height. It is a framing control, not a measured human distance. Both charts and their UV bakes have identical colour-code counts. The native comparison also changes which chart areas the folded surface presents to the camera. Its entire visible difference cannot be attributed to mark size alone. Unshaded visible sample means are retained separately in the record.</p><p><a href="record.json">Exact controls and costs</a> | <a href="origin.json">Original private sources</a> | <a href="study.py">Study program</a> | <a href="check.py">Replay and refusal checks</a> | <a href="broad-chart.png">Original broad chart</a> | <a href="fine-chart.png">Fine permutation chart</a> | <a href="production.obj">Unchanged native fold</a> | <a href="materials.mtl">Broad coat material</a> | <a href="requirements.txt">Dependencies</a> | <a href="reflection.txt">Private note</a></p></details><p>Private original study. No outside photograph, artwork or game payload used. Not selected for public release. Browser layout remains unclaimed.</p></html>'''
 (HERE/'index.html').write_text(html+'\n',encoding='utf-8',newline='\n')
 print(json.dumps(dict(result='pass',triangles=len(m[3]),chartCodeCountsIdentical=True,nearBroadOriginalPixelsReproduced=len(controls),renderedCoats=6,private=True,publicSelected=False)))
if __name__=='__main__':main()
