"""One local periodic fold added to an original private asymmetrical form."""
from pathlib import Path
from io import BytesIO
import hashlib,importlib.util,json,math
import numpy as np
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parent
def load(name,file):
 spec=importlib.util.spec_from_file_location(name,HERE/file);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
basis=load('own_fixed_corner','corner_basis.py');art=load('own_fixed_glaze','glaze_study.py')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def png_sha(im):
 b=BytesIO();im.save(b,format='PNG');return hashlib.sha256(b.getvalue()).hexdigest()
def altered(rows,amount,scale,bottom,spread=.10):
 mesh=basis.model(rows);u,v=mesh[2].T;t=2*np.pi*u;q=2*np.pi*(v+.5*u)
 bump=np.exp((np.cos(t-2.15)-1)/spread)
 mesh[0][:,0]+=amount*.20*bump*np.cos(q+.4)
 mesh[0][:,1]+=amount*bump*(.55*np.cos(q)+.25*np.sin(2*q))
 mesh[0][:,2]+=amount*.50*bump*np.sin(q-.6)
 mesh[0][:,2]-=bottom;mesh[0]*=scale;seam=art.fold.periodic_normals(mesh)
 tri=mesh[0][mesh[3]];assert np.all(np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)>1e-12)
 return mesh,seam
def obj(path,mesh):
 p,n,uv,faces=mesh;lines=['# A Small Turn / original private sculpt / metres','mtllib materials.mtl','usemtl own-undercoat']
 lines+=['v '+' '.join(f'{v:.9f}' for v in row) for row in p]
 lines+=['vt '+f'{u:.9f} {v+.5*u:.9f}' for u,v in uv]
 lines+=['vn '+' '.join(f'{v:.9f}' for v in row) for row in n]
 lines+=['f '+' '.join(f'{int(k+1)}/{int(k+1)}/{int(k+1)}' for k in face) for face in faces]
 path.write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
def main():
 baseline=basis.model(288);scale=.24/float(np.ptp(baseline[0][:,0]));bottom=float(baseline[0][:,2].min());coat,ground=art.undercoat();coat.save(HERE/'undercoat-regenerated.png')
 (HERE/'materials.mtl').write_text('newmtl own-undercoat\nKd 1 1 1\nillum 2\nmap_Kd undercoat-regenerated.png\n',encoding='utf-8',newline='\n')
 regions=art.mask(json.loads((HERE/'glaze.json').read_text())['periodicChartPolygons']);provenance=json.loads((HERE/'provenance.json').read_text());pictures=[];records=[];dense_base=altered(288,0,scale,bottom)[0]
 for key,amount in [('base',0.),('small',.14),('deep',.28)]:
  dense,seam_dense=altered(288,amount,scale,bottom);low,seam_low=altered(96,amount,scale,bottom);obj(HERE/f'source-{key}.obj',dense);obj(HERE/f'production-{key}.obj',low);views=[];row=[]
  for name,eye in [('front',[.16,-1,.35]),('corner',[-.75,-.65,.35]),('high',[.40,-.55,.85])]:
   im,visible,stats,detail=art.render(low,coat,ground,eye,regions,True);im.save(HERE/f'{name}-{key}.png');row.append(im)
   if key=='base':assert png_sha(im)==provenance['baselineViews'][name]
   views.append(dict(name=name,eye=eye,visiblePixels=int(visible.sum()),imageSha256=png_sha(im)))
  pictures.append(row);records.append(dict(key=key,rawCreaseAmount=amount,maximumDenseDisplacementM=float(np.linalg.norm(dense[0]-dense_base[0],axis=1).max()),sourceTriangles=len(dense[3]),productionTriangles=len(low[3]),sourceBounds=dict(min=dense[0].min(0).tolist(),max=dense[0].max(0).tolist()),productionBounds=dict(min=low[0].min(0).tolist(),max=low[0].max(0).tolist()),actualSourceWidthM=float(np.ptp(dense[0][:,0])),actualProductionWidthM=float(np.ptp(low[0][:,0])),periodicNormalErrors=[seam_dense,seam_low],views=views))
 W,H=art.fold.W,art.fold.H;sheet=Image.new('RGB',(W*3,H*3+300),(232,225,208));d=ImageDraw.Draw(sheet);d.text((26,20),'A SMALL TURN',font=art.font(38),fill=(54,59,52));d.text((28,77),'One local fold, carried by the same paint. No crease / a smaller turn / a deeper turn.',font=art.font(23),fill=(80,85,74))
 for col,row in enumerate(pictures):
  d.text((col*W+22,130),['The earlier corner','A small lifted fold','A deeper lifted fold'][col],font=art.font(24),fill=(54,59,52))
  for r,im in enumerate(row):sheet.paste(im,(col*W,185+r*H))
 sheet.save(HERE/'a-small-turn.png')
 comparison=Image.new('RGB',(W*3,H+230),(232,225,208));d=ImageDraw.Draw(comparison);d.text((26,20),'THE INNER TURN',font=art.font(36),fill=(54,59,52));d.text((28,77),'The same oblique camera and light. Only the authored crease amount changes.',font=art.font(23),fill=(80,85,74))
 for i,row in enumerate(pictures):comparison.paste(row[1],(i*W,150))
 comparison.save(HERE/'the-inner-turn.png')
 report=dict(title='A Small Turn',private=True,publicSelected=False,method='Periodic local XYZ displacement on my original raw corner model. One common baseline scale/bottom for every variant; no per-variant resize or floor correction.',rawBump='exp((cos(2pi*u-2.15)-1)/.10); transverse phase q=2pi*(v+.5u) preserves the original half-turn seam',commonScale=scale,commonRawBottom=bottom,baselineNativeViewBytesMatchEarlierSelection=True,geometryChanges=True,paintCameraLightAndBackgroundFixed=True,variants=records,limits=['Artistic deformation, not physical bending, mineral growth or manufacturing.','Actual widths/heights differ slightly and are recorded; no silhouette/constant-width or support guarantee is claimed.','OBJ UVs export(u,v+.5u) for the original periodic undercoat. The simple MTL contains that diffuse coat only; the chosen view-dependent glaze remains in the Python source.','No physical self-intersection, bristle/pigment optics, body fit, collision or game reuse claim.'])
 (HERE/'record.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps(dict(title=report['title'],baselineMatch=True,variants=[{k:r[k] for k in ['key','maximumDenseDisplacementM','actualSourceWidthM','sourceTriangles','productionTriangles']} for r in records])))
if __name__=='__main__':main()

