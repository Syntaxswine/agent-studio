"""Two places to look from: parallel virtual eyes and the same original glaze."""
from pathlib import Path
import hashlib,importlib.util,json,math
import numpy as np
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('own_shared_glaze',HERE/'study.py');art=importlib.util.module_from_spec(spec);spec.loader.exec_module(art)
W,H=690,850
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def camera(side):
 mid=np.array([.10,-.55,.33]);target=np.array([0,0,.15]);forward=art.fold.unit(target-mid);right=art.fold.unit(np.cross(forward,[0.,0.,1.]));up=np.cross(right,forward);D=float(np.linalg.norm(target-mid));eye=mid+right*side;f=H/(2*np.tan(np.deg2rad(50)/2))
 return eye,forward,right,up,f,f*side/D
def buffers(mesh,side):
 pos,norm,uv,faces=mesh;eye,forward,right,up,f,shift=camera(side);rel=pos-eye;z=rel@forward;assert z.min()>.02
 screen=np.column_stack([rel@right/z*f+W/2+shift,H/2-rel@up/z*f,1/z]);depth=np.full((H,W),np.inf);ns=np.zeros((H,W,3));uvs=np.zeros((H,W,2));ps=np.zeros((H,W,3))
 for face in faces:
  tri=screen[face];a,b,c=tri;x0=max(0,int(np.floor(tri[:,0].min())));x1=min(W-1,int(np.ceil(tri[:,0].max())));y0=max(0,int(np.floor(tri[:,1].min())));y1=min(H-1,int(np.ceil(tri[:,1].max())))
  if x0>x1 or y0>y1:continue
  den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
  if abs(den)<1e-12:continue
  yy,xx=np.mgrid[y0:y1+1,x0:x1+1];xx=xx+.5;yy=yy+.5;wa=((b[1]-c[1])*(xx-c[0])+(c[0]-b[0])*(yy-c[1]))/den;wb=((c[1]-a[1])*(xx-c[0])+(a[0]-c[0])*(yy-c[1]))/den;wc=1-wa-wb
  inv=wa*a[2]+wb*b[2]+wc*c[2];inside=(wa>=0)&(wb>=0)&(wc>=0)&(inv>0);distance=np.full(inv.shape,np.inf);distance[inside]=1/inv[inside];dest=depth[y0:y1+1,x0:x1+1];chosen=inside&(distance<dest)
  if not chosen.any():continue
  weights=np.column_stack([wa[chosen]*a[2],wb[chosen]*b[2],wc[chosen]*c[2]])/inv[chosen,None]
  ns[y0:y1+1,x0:x1+1][chosen]=art.fold.unit(weights@norm[face]);uvs[y0:y1+1,x0:x1+1][chosen]=weights@uv[face];ps[y0:y1+1,x0:x1+1][chosen]=weights@pos[face];dest[chosen]=distance[chosen]
 visible=np.isfinite(depth);n=ns[visible];points=ps[visible];view=art.fold.unit(eye-points);n*=np.where(np.sum(n*view,axis=1)>=0,1.,-1.)[:,None]
 return visible,n,uvs[visible],view,points
def ray_first(mesh,eye,point):
 tri=mesh[0][mesh[3]];a=tri[:,0];e1=tri[:,1]-a;e2=tri[:,2]-a;delta=point-eye;distance=float(np.linalg.norm(delta));direction=delta/distance;p=np.cross(np.broadcast_to(direction,e2.shape),e2);det=np.einsum('ij,ij->i',e1,p);good=np.abs(det)>1e-12;inv=np.zeros(len(det));inv[good]=1/det[good];s=eye-a;u=np.einsum('ij,ij->i',s,p)*inv;q=np.cross(s,e1);v=q@direction*inv;t=np.einsum('ij,ij->i',e2,q)*inv;hits=good&(u>=0)&(v>=0)&(u+v<=1)&(t>0)
 return float(np.min(t[hits])) if hits.any() else float('inf'),distance
def main():
 coat,ground=art.undercoat();controls=json.loads((HERE/'glaze.json').read_text());regions=art.mask(controls['periodicChartPolygons']);dense,mesh=art.width.prior.meshes();panels=[];records=[]
 for label,side in [('left',-.032),('middle',0.),('right',.032)]:
  visible,n,uv,view,points=buffers(mesh,side);pair=[]
  for enabled in [False,True]:
   colour,stats,detail=art.shade(n,uv,view,coat,regions,enabled);canvas=np.broadcast_to(np.rint(ground).astype(np.uint8),(H,W,3)).copy();canvas[visible]=colour;im=Image.fromarray(canvas);name=f'near-{label}-'+('glaze' if enabled else 'undercoat')+'.png';im.save(HERE/name);pair.append(im)
  panels.append(pair);records.append(dict(label=label,eye=camera(side)[0].tolist(),visiblePixels=int(visible.sum()),glazeStats=stats,sourceShade='Same study.shade function; each perspective pixel uses its own surface-to-eye direction'))
 # A visible actual triangle-centroid probe: same surface point and normal, different eye.
 candidates=[]
 for index in range(0,len(mesh[3]),7):
  ids=mesh[3][index];point=mesh[0][ids].mean(0);normal=art.fold.unit(mesh[1][ids].mean(0));uv=mesh[2][ids].mean(0);values=[]
  for side in [-.032,.032]:
   eye=camera(side)[0];view=art.fold.unit(eye-point)
   if normal@view<=0:break
   colour,stats,detail=art.shade(normal[None,:],uv[None,:],view[None,:],coat,regions,True);values.append(dict(eye=eye,view=view,strength=float(detail[1][0]),rgb=colour[0].tolist()))
  if len(values)==2 and max(v['strength'] for v in values)>.3:candidates.append((abs(values[0]['strength']-values[1]['strength']),index,point,normal,uv,values))
 selected=None
 for difference,index,point,normal,uv,values in sorted(candidates,key=lambda r:-r[0]):
  rays=[ray_first(mesh,v['eye'],point) for v in values]
  if all(abs(first-distance)<1e-9 for first,distance in rays):
   selected=dict(faceIndex=index,positionM=point.tolist(),normal=normal.tolist(),uv=uv.tolist(),sameActualTriangleCentroidVisibleToBothEyes=True,firstHitDistanceErrorsM=[abs(first-distance) for first,distance in rays],leftResponse=values[0]['strength'],rightResponse=values[1]['strength'],leftRgbCode=values[0]['rgb'],rightRgbCode=values[1]['rgb'],responseDifference=difference);break
 assert selected and selected['responseDifference']>.01
 sheet=Image.new('RGB',(W*2,H+230),(232,225,208));d=ImageDraw.Draw(sheet);d.text((25,20),'TWO PLACES TO LOOK FROM',font=art.font(34),fill=(54,59,52));d.text((27,77),'Two virtual eyes64mm apart. The same painted point gives each a different answer.',font=art.font(22),fill=(80,85,74));sheet.paste(panels[0][1],(0,150));sheet.paste(panels[2][1],(W,150));sheet.save(HERE/'two-places-to-look-from.png')
 row=Image.new('RGB',(W*2,H+200),(232,225,208));d=ImageDraw.Draw(row);d.text((25,20),'NEARER TO THE FOLD',font=art.font(34),fill=(54,59,52));d.text((27,77),'The middle eye. Original coat, then the same chosen glaze rule.',font=art.font(22),fill=(80,85,74));row.paste(panels[1][0],(0,140));row.paste(panels[1][1],(W,140));row.save(HERE/'nearer-to-the-fold.png')
 result=dict(title='Two Places to Look From',camera=dict(chosenSeparationM=.064,chosenMiddleEyeM=[.10,-.55,.33],targetM=[0,0,.15],verticalFovDeg=50,parallelAxes=True,offAxisShift='f*eyeSide/distance(midEye,target); target is the shared zero-parallax plane',interpolation='Perspective-correct positions/normals/UV, with per-pixel view directions; all source vertices beyond near.02m'),views=records,sameSurfaceProbe=selected,geometrySourceTriangles=len(dense[3]),geometryProductionTriangles=len(mesh[3]),private=True,publicSelected=False,limits=['64mm and camera distance are authored virtual choices, not measurements of a viewer, a human average or binocular perception certification.','Two perspective pictures are not a stereoscopic device or calibrated viewing setup.','Colour response is the same nonphysical digital glaze rule; no mineral/pigment optics claim.','Original source and simplified fold stay fixed.'])
 (HERE/'near-view.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps(dict(result='pass',probe=selected,virtualSeparationM=.064)))
if __name__=='__main__':main()

