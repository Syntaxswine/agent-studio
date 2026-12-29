
"""Carry the private process colours onto an unchanged original fold."""
from pathlib import Path
import hashlib,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import renderer_basis as fold
import memory as study
HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def mesh():
 p=[];n=[];uv=[];faces=[]
 for line in (HERE/'production.obj').read_text(encoding='utf-8').splitlines():
  if line.startswith('v '):p.append([float(v) for v in line.split()[1:]])
  elif line.startswith('vn '):n.append([float(v) for v in line.split()[1:]])
  elif line.startswith('vt '):uv.append([float(v) for v in line.split()[1:]])
  elif line.startswith('f '):
   triples=[[int(v)-1 for v in group.split('/')] for group in line.split()[1:]]
   assert len(triples)==3 and all(a==b==c for a,b,c in triples);faces.append([a for a,b,c in triples])
 return np.array(p),np.array(n),np.array(uv),np.array(faces)
def font(n):return ImageFont.load_default(size=n)
def main():
 origin=json.loads((HERE/'origin.json').read_text());assert sha(HERE/'production.obj')==origin['unchangedGeometry']['sha256'];assert sha(HERE/'renderer_basis.py')==origin['renderer']['sha256']
 m=mesh();lo,hi=m[0].min(0),m[0].max(0);target=(lo+hi)/2
 charts={}
 for name in ['r0-forward','r0-reverse','r50-forward','r50-reverse']:
  chart=np.array(Image.open(HERE/(name+'.png')).convert('RGB'));size=chart.shape[0];v,u=np.mgrid[0:size,0:size];uu=(u+.5)/size;vv=(v+.5)/size
  baked=chart[np.floor(((vv+.5*uu)%1)*size).astype(int),u];Image.fromarray(baked).save(HERE/(name+'-uv.png'));charts[name]=study.decode(baked)
 cameras=[('front',target+np.array([.12,-1.,.25])),('turn',target+np.array([.65,-.75,.30]))]
 views=[];bg=np.array([223,216,198],dtype=np.uint8);height=max((hi[2]-lo[2])*1.28,(hi[0]-lo[0])*1.28/(fold.W/fold.H))
 for pose,eye in cameras:
  visible,n,uv,view=fold.buffers(m,eye=eye,target=target,orthographicHeightM=height);ij=(np.floor((uv[:,1]%1)*512).astype(int),np.floor((uv[:,0]%1)*512).astype(int));light=fold.unit(np.array([-.5,-.7,1.]));shine=fold.unit(np.array([.8,-.5,.3]));shade=.65+.30*np.maximum(0,n@light);highlight=.055*np.maximum(0,n@shine)**18
  sheet=Image.new('RGB',(fold.W*2,(fold.H+50)*2+90),tuple(bg));d=ImageDraw.Draw(sheet);d.text((20,13),'WHAT THE BRUSH CARRIES / the unchanged fold',font=font(30),fill=(49,59,55))
  records=[];pixels=[]
  for i,(name,tex) in enumerate(charts.items()):
   field=tex[ij]*shade[:,None]+highlight[:,None];canvas=np.broadcast_to(bg,(fold.H,fold.W,3)).copy();canvas[visible]=study.rgb(field);im=Image.fromarray(canvas);image=name+'-'+pose+'.png';im.save(HERE/image);pixels.append(canvas)
   col=i%2;row=i//2;top=90+row*(fold.H+50);sheet.paste(im,(col*fold.W,top));d.text((20+col*fold.W,top-30),['Zero carry / forward','Zero carry / reverse','Half carry / forward','Half carry / reverse'][i],font=font(23),fill=(49,59,55))
   assert np.all(canvas[~visible]==bg)
   records.append(dict(image=image,sha256=sha(HERE/image),bakedUvTexture=name+'-uv.png',textureSha256=sha(HERE/(name+'-uv.png'))))
  path='native-'+pose+'.png';sheet.save(HERE/path)
  views.append(dict(pose=pose,eyeNativeM=eye.tolist(),targetNativeM=target.tolist(),orthographicHeightM=float(height),drawable=[fold.W,fold.H],geometrySha256=sha(HERE/'production.obj'),visiblePixels=int(visible.sum()),sameFootprintForAllFourCoats=True,footprintSha256=hashlib.sha256(np.packbits(visible).tobytes()).hexdigest(),differencesOnlyOnExistingFootprint=bool(np.all(pixels[0][~visible]==pixels[1][~visible])),forwardReverseChangedVisiblePixels=int(np.any(pixels[0]!=pixels[1],axis=2).sum()),images=records,comparison=dict(path=path,sha256=sha(HERE/path))))
 record=dict(title='Brush memory on the same fold',private=True,publicSelected=False,geometry=dict(path='production.obj',sha256=sha(HERE/'production.obj'),triangles=len(m[3]),actualBoundsM=dict(min=lo.tolist(),max=hi.tolist()),actualWidthM=float(hi[0]-lo[0]),geometryAltered=False),viewProgram=dict(path='native.py',sha256=sha(HERE/'native.py')),renderer=dict(path='renderer_basis.py',sha256=sha(HERE/'renderer_basis.py'),twoSidedViewFacingInterpolatedNormals=True),uvBake='Baked T(u,v)=chart(u,(v+0.5u)%1), sampled at texture-pixel centres; renderer then samples this exact baked texture at unmodified interpolated OBJ UV. MTL defaults to the half-carry forward coat, not the first zero-carry control.',views=views,limits=['Chart-space deposit ledger remains separate from native visible/surface area; these are not physical paint/solvent measurements.','Same geometry, camera, neutral background and chosen light rule within each comparison; colour is the changed input.','CPU illustration with retained view-facing normal rule, not calibrated physical reflectance, fabrication or game evidence.','Original phase-zero private geometry reused, not the separate .6875 sampling candidate or a new selection of it.'])
 study.dump(HERE/'native-record.json',record)
 html='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Brush memory on the same fold</title><style>body{max-width:1380px;margin:auto;padding:28px;background:#dfd8c6;color:#313b37;font:24px/1.6 Georgia}img{max-width:100%;height:auto}a{color:#526c72}</style><h1>Carrying a colour around a fold</h1><p><a href="index.html">Back to the seven-pass memory study</a></p><a href="native-front.png"><img src="native-front.png" alt="Zero carry and half carry coats, each forward and reverse, on one unchanged fold"></a><p>The cool bands are still there at half carry, but their edges have a little more of the preceding warmth. Each comparison keeps geometry, footprint, camera, background and light rule fixed.</p><a href="native-turn.png"><img src="native-turn.png" alt="The same four coats from a second fixed camera"></a><p>Not every difference in the flat chart appears from this angle. A visible fold is its own selection from the record of passes.</p><p><a href="r0-forward-front.png">Zero / forward</a> | <a href="r0-reverse-front.png">Zero / reverse</a> | <a href="r50-forward-front.png">Half / forward</a> | <a href="r50-reverse-front.png">Half / reverse</a></p><p><a href="native-record.json">Exact geometry, UV bake and view controls</a> | <a href="production.obj">Unchanged original OBJ</a> | <a href="materials.mtl">Half-carry material</a> | <a href="native.py">View program</a></p><p>Private original work. The chart ledger is separate from native visible area or actual surface area. The retained illustrative normal/light rule is not calibrated reflectance or physical paint. No photograph, game asset or outside artwork is an input. Browser layout is unclaimed.</p></html>'
 (HERE/'native.html').write_text(html+'\n',encoding='utf-8',newline='\n')
 print(json.dumps(dict(result='pass',unchangedTriangles=len(m[3]),widthM=float(hi[0]-lo[0]),poses=2,nativeImages=8,private=True)))
if __name__=='__main__':main()
