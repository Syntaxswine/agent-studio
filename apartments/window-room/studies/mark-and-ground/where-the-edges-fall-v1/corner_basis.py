"""An open original sculpt study; no changes to the earlier selected fold."""
from pathlib import Path
import hashlib,importlib.util,json,math,shutil
import numpy as np
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def model(rows):
 u,v=np.meshgrid(np.linspace(0,1,rows+1),np.linspace(0,1,25),indexing='ij');t=2*np.pi*u;p=2*np.pi*v
 radius=1+.13*np.cos(3*t)+.035*np.cos(t+.8);width=.20*(1+.65*np.cos(t-.6)+.20*np.sin(2*t)+.12*np.cos(3*t));twist=.5*t+.60*np.sin(t+.8)-.18*np.sin(2*t);thickness=.040*(1+.40*np.sin(t+1.6))
 radial=width*np.cos(p)*np.cos(twist)-thickness*np.sin(p)*np.sin(twist);axial=width*np.cos(p)*np.sin(twist)+thickness*np.sin(p)*np.cos(twist);band=radius+radial;x=band*np.cos(t)*.94;z=band*np.sin(t)+.06*np.sin(2*t);y=axial+.18*np.sin(2*t)+.10*np.sin(3*t);angle=np.deg2rad(15);pos=np.stack([x,y*np.cos(angle)-z*np.sin(angle),y*np.sin(angle)+z*np.cos(angle)],axis=2);faces=[]
 for i in range(rows):
  for j in range(24):
   q=i*25+j;faces.extend([[q,q+1,q+25],[q+1,q+26,q+25]])
 return [pos.reshape(-1,3),np.zeros((pos.size//3,3)),np.stack([u,v],axis=2).reshape(-1,2),np.array(faces)]
def write_obj(path,mesh):
 p,n,uv,f=mesh;lines=['# A Corner to Keep / original private sculpt / metres']
 lines+=['v '+' '.join(f'{v:.9f}' for v in row) for row in p]
 lines+=['vt '+' '.join(f'{v:.9f}' for v in row) for row in uv]
 lines+=['vn '+' '.join(f'{v:.9f}' for v in row) for row in n]
 lines+=['f '+' '.join(f'{int(k+1)}/{int(k+1)}/{int(k+1)}' for k in face) for face in f]
 path.write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
def main():
 spec=importlib.util.spec_from_file_location('own_original_glaze',HERE/'glaze_study.py');art=importlib.util.module_from_spec(spec);spec.loader.exec_module(art)
 dense,low=model(288),model(96);scale=.24/float(np.ptp(dense[0][:,0]));bottom=float(dense[0][:,2].min());seams=[]
 for mesh in [dense,low]:
  mesh[0][:,2]-=bottom;mesh[0]*=scale;seams.append(art.fold.periodic_normals(mesh));tri=mesh[0][mesh[3]];assert np.all(np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)>1e-12)
 write_obj(HERE/'source.obj',dense);write_obj(HERE/'production.obj',low);coat,ground=art.undercoat();regions=art.mask(json.loads((HERE/'glaze.json').read_text())['periodicChartPolygons']);pictures=[];views=[]
 for name,eye in [('front',[.16,-1,.35]),('shoulder',[.8,-.55,.44]),('other-side',[-.75,-.65,.35])]:
  im,visible,stats,detail=art.render(low,coat,ground,eye,regions,True);im.save(HERE/f'{name}.png');pictures.append(im);views.append(dict(name=name,eye=eye,visiblePixels=int(visible.sum()),imageSha256=sha(HERE/f'{name}.png')))
 W,H=art.fold.W,art.fold.H;sheet=Image.new('RGB',(3*W,H+210),(232,225,208));d=ImageDraw.Draw(sheet);d.text((25,18),'A CORNER TO KEEP / OPEN STUDY',font=art.font(35),fill=(54,59,52));d.text((27,77),'A new original 240 mm fold. Three unequal turns, with one broader shoulder.',font=art.font(23),fill=(80,85,74))
 for i,im in enumerate(pictures):sheet.paste(im,(i*W,145))
 sheet.save(HERE/'a-corner-to-keep.png')
 record=dict(title='A Corner to Keep',status='Open original sculpt study; first silhouette, not a finished selection',private=True,publicSelected=False,sourceTriangles=len(dense[3]),productionTriangles=len(low[3]),sourceBounds=dict(min=dense[0].min(0).tolist(),max=dense[0].max(0).tolist()),productionBounds=dict(min=low[0].min(0).tolist(),max=low[0].max(0).tolist()),actualSourceWidthM=float(np.ptp(dense[0][:,0])),actualProductionWidthM=float(np.ptp(low[0][:,0])),seamNormalErrors=seams,views=views,limits=['New original geometry. It is not the unchanged fold used in the glaze/size controls.','Same original digital paint sources and nonphysical glaze rule, not copied raster imagery.','No manufacturing, support, self-intersection or physical handling proof. The broad shoulder remains a design to evaluate.'])
 (HERE/'record.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
 (HERE/'index.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>A Corner to Keep</title><style>body{max-width:1800px;margin:auto;padding:28px;background:#e8e1d0;color:#363b34;font:24px/1.6 Georgia}img{width:100%;height:auto}a{color:#56665c}</style><h1>A Corner to Keep</h1><p>An open original sculpt study. I wanted a corner with more weight and a thinner turn beside it.</p><img src="a-corner-to-keep.png" alt="Three native views of a new original asymmetric240mm fold"><p><a href="record.json">Actual bounds and limits</a> | <a href="source.obj">Dense editable source</a> | <a href="production.obj">Simplified form</a> | <a href="sculpt.py">Editable sculpt program</a></p><p>Private, not selected for public publication. This is new geometry, separate from the earlier fixed glaze and scale studies. Paint is regenerated from my own vectors; no photographs, outside artwork, saved raster inputs or game assets.</p></html>\n',encoding='utf-8')
 print(json.dumps({k:record[k] for k in ['title','status','sourceTriangles','productionTriangles','actualSourceWidthM','actualProductionWidthM','seamNormalErrors']}))
if __name__=='__main__':main()

