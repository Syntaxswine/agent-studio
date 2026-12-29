"""The same original fold surface against three controlled colour fields."""
from pathlib import Path
import hashlib,json,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import renderer_basis as fold
from colour_basis import decode,rgb
HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n',encoding='utf-8',newline='\n')
def font(n):return ImageFont.load_default(size=n)
def mesh():
 p=[];n=[];uv=[];faces=[]
 for line in (HERE/'production.obj').read_text(encoding='utf-8').splitlines():
  if line.startswith('v '):p.append([float(x) for x in line.split()[1:]])
  elif line.startswith('vn '):n.append([float(x) for x in line.split()[1:]])
  elif line.startswith('vt '):uv.append([float(x) for x in line.split()[1:]])
  elif line.startswith('f '):
   triples=[[int(x)-1 for x in v.split('/')] for v in line.split()[1:]]
   if len(triples)!=3 or not all(a==b==c for a,b,c in triples):raise ValueError('Original tuple indexing changed')
   faces.append([a for a,b,c in triples])
 return np.array(p),np.array(n),np.array(uv),np.array(faces)
def fields(o,amount=None):
 amount=o['directionAmount'] if amount is None else amount
 if not isinstance(amount,(int,float)) or not math.isfinite(amount) or not 0<=amount<=1:raise ValueError('Finite direction amount in [0,1]')
 base=decode(o['inheritedGroundRgbCode']);weights=np.array(o['chosenLinearBrightnessWeights'])
 if weights.shape!=(3,) or not np.all(weights>0) or abs(weights.sum()-1)>1e-12:raise ValueError('Chosen positive weights must sum to1')
 out=[]
 for name in ['warm','inherited','cool']:
  stock=decode(o['tintStocksRgbCode'][name]) if name!='inherited' else base
  direction=stock-base;direction-=weights@direction;colour=base+amount*direction
  if np.min(colour)<0 or np.max(colour)>1:raise ValueError('Out-of-gamut field; no automatic clipping in this control')
  out.append(dict(name=name,linearRgb=colour.tolist(),rgbCode=rgb(colour).tolist(),chosenWeightedLinearValue=float(weights@colour),decodedQuantizedWeightedValue=float(weights@decode(rgb(colour))),quantizationError=float(weights@(decode(rgb(colour))-colour))))
 if max(r['chosenWeightedLinearValue'] for r in out)-min(r['chosenWeightedLinearValue'] for r in out)>1e-13:raise ValueError('Weighted field control lost')
 return out
def validate_pixels(visible,foreground,canvases,fieldRows):
 for canvas,row in zip(canvases,fieldRows):
  if not np.array_equal(canvas[visible],foreground):raise ValueError('Foreground changed between colour fields')
  if not np.all(canvas[~visible]==row['rgbCode']):raise ValueError('Empty rays differ from declared field')
def main():
 o=json.loads((HERE/'origin.json').read_text())
 for f in o['unchangedInputs']:
  if sha(HERE/f['path'])!=f['sha256']:raise ValueError('Unchanged source changed')
 m=mesh();tex=decode(np.array(Image.open(HERE/'r50-forward-uv.png').convert('RGB')));fieldRows=fields(o);views=[]
 for control in o['previousNativeControls']:
  v=control['view'];eye=np.array(v['eyeNativeM']);target=np.array(v['targetNativeM']);height=v['orthographicHeightM'];visible,n,uv,view=fold.buffers(m,eye=eye,target=target,orthographicHeightM=height)
  ij=(np.floor((uv[:,1]%1)*512).astype(int),np.floor((uv[:,0]%1)*512).astype(int));light=fold.unit(np.array([-.5,-.7,1.]));shine=fold.unit(np.array([.8,-.5,.3]));shade=.65+.30*np.maximum(0,n@light);highlight=.055*np.maximum(0,n@shine)**18
  foreground=rgb(tex[ij]*shade[:,None]+highlight[:,None]);pose=v['pose']
  original=np.broadcast_to(np.array([223,216,198],dtype=np.uint8),(fold.H,fold.W,3)).copy();original[visible]=foreground
  if hashlib.sha256(original.tobytes()).hexdigest()!=control['previousRgbPixelSha256']:raise ValueError('Prior complete native control pixels differ')
  legacy='control-before-change-'+pose+'.png';Image.fromarray(original).save(HERE/legacy)
  mask='object-mask-'+pose+'.png';Image.fromarray(visible.astype(np.uint8)*255).save(HERE/mask)
  plate=Image.new('RGB',(fold.W*3,fold.H+145),(232,225,210));d=ImageDraw.Draw(plate);d.text((24,14),'THE GROUND AROUND / the same surface pixels',font=font(30),fill=(48,57,55));records=[];canvases=[]
  for i,row in enumerate(fieldRows):
   canvas=np.broadcast_to(np.array(row['rgbCode'],dtype=np.uint8),(fold.H,fold.W,3)).copy();canvas[visible]=foreground;canvases.append(canvas)
   image=row['name']+'-'+pose+'.png';im=Image.fromarray(canvas);im.save(HERE/image);plate.paste(im,(i*fold.W,105));d.text((24+i*fold.W,67),['Warm field','Inherited ground','Cool field'][i],font=font(24),fill=(48,57,55))
   records.append(dict(image=image,sha256=sha(HERE/image),fieldName=row['name'],objectPixelSha256=hashlib.sha256(canvas[visible].tobytes()).hexdigest()))
  validate_pixels(visible,foreground,canvases,fieldRows);figure='three-grounds-'+pose+'.png';plate.save(HERE/figure)
  views.append(dict(pose=pose,eyeNativeM=eye.tolist(),targetNativeM=target.tolist(),orthographicHeightM=height,drawable=[fold.W,fold.H],visibleObjectPixels=int(visible.sum()),emptyRayPixels=int((~visible).sum()),mask=dict(path=mask,sha256=sha(HERE/mask)),originalFullControl=dict(path=legacy,sha256=sha(HERE/legacy),previousDecodedPixelsReproduced=True),foregroundPixelSha256=hashlib.sha256(foreground.tobytes()).hexdigest(),allThreeForegroundsByteIdentical=True,images=records,comparison=dict(path=figure,sha256=sha(HERE/figure))))
 record=dict(title=o['title'],private=True,publicSelected=False,rule=o['rule'],fields=fieldRows,fieldControl='Same chosen weighted linear value BEFORE display quantization; resulting decoded quantization error recorded. Not a perceived-brightness or display-calibration claim.',geometry=dict(path='production.obj',sha256=sha(HERE/'production.obj'),triangles=len(m[3]),actualBoundsM=dict(min=m[0].min(0).tolist(),max=m[0].max(0).tolist()),actualWidthM=float(np.ptp(m[0][:,0])),geometryAltered=False),inputs=[dict(path=n,sha256=sha(HERE/n)) for n in ['origin.json','study.py','production.obj','renderer_basis.py','colour_basis.py','r50-forward-uv.png']],views=views,limits=['The object pixels, geometry, coat, camera and illustrative light rule are unchanged within each pose. Only empty ray colour changes, including the open centre of the fold.','Chosen arithmetic control does not certify equal perceived brightness. No background light-bounce or physical reflectance has been measured.','Private original work, not a game asset or selected public Studio release.','Prior parent file references are preservation/control evidence only, never runtime dependencies.'])
 dump(HERE/'record.json',record)
 html='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>The Ground Around</title><style>body{max-width:2070px;margin:auto;padding:28px;background:#e8e1d2;color:#303937;font:24px/1.6 Georgia}img{max-width:100%;height:auto}a{color:#4a646c}details{font-size:18px}@media print{body{font-size:12pt;padding:0}}</style><h1>The Ground Around</h1><p>I kept the folded surface fixed and changed the colour around it. The empty centre takes the same field as the space outside, so both edges meet a new neighbour.</p><a href="three-grounds-front.png"><img src="three-grounds-front.png" alt="One unchanged painted fold against warm, inherited and cool colour fields"></a><p>All three foreground pixel arrays are byte-identical. Any difference in my reading comes from how the same marks meet these grounds, rather than a recolouring of the object.</p><a href="three-grounds-turn.png"><img src="three-grounds-turn.png" alt="The same three fields with one second fixed viewpoint"></a><p>From the turn, the broad neutral shoulder occupies more of the form. I prefer the cool field for showing its warmth. The inherited neutral lets much of the rim settle into the field, while the warm field makes that same border read cooler to me. Those are visual readings, not measured perceptual outcomes.</p><details><summary>Arithmetic controls and editable sources</summary><p>The three fields share one chosen weighted linear-RGB value before display quantization. Their quantized errors are retained. This is not proof of equal perceived brightness or calibrated material response.</p><p><a href="record.json">Exact colours, geometry and pixel controls</a> | <a href="origin.json">Prior identities</a> | <a href="study.py">Study program</a> | <a href="check.py">Replay/refusal checks</a> | <a href="requirements.txt">Dependencies</a> | <a href="production.obj">Unchanged original fold</a> | <a href="materials.mtl">Unchanged coat recipe</a> | <a href="reflection.txt">Private note</a></p><p><a href="control-before-change-front.png">Previous full view reproduced</a> | <a href="object-mask-front.png">Exact visible-object mask</a></p></details><p>Private original study. No photographs, outside artworks or game assets are inputs; earlier pieces stay fixed. Not selected for public release. Browser layout remains unclaimed.</p></html>'''
 (HERE/'index.html').write_text(html+'\n',encoding='utf-8',newline='\n')
 print(json.dumps(dict(result='pass',fields=fieldRows,poses=2,identicalForegrounds=True,unchangedTriangles=len(m[3]),private=True)))
if __name__=='__main__':main()
