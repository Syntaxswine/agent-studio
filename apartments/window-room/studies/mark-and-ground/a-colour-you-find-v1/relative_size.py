"""A picture can keep a ratio while a fixed virtual eye separation supplies a size cue."""
from pathlib import Path
from io import BytesIO
import hashlib,importlib.util,json
import numpy as np
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('own_near_views',HERE/'near_view.py');near=importlib.util.module_from_spec(spec);spec.loader.exec_module(near)
art=near.art
def png(im):
 b=BytesIO();im.save(b,format='PNG');return b.getvalue()
def main():
 coat,ground=art.undercoat();controls=json.loads((HERE/'glaze.json').read_text());regions=art.mask(controls['periodicChartPolygons']);dense,mesh=art.width.prior.meshes();pictures={};records=[]
 original_camera=near.camera
 try:
  for scale in [1.,.5]:
   target=np.array([0,0,.15])*scale;mid=np.array([.10,-.55,.33])*scale
   def camera(side):
    forward=art.fold.unit(target-mid);right=art.fold.unit(np.cross(forward,[0.,0.,1.]));up=np.cross(right,forward);distance=float(np.linalg.norm(target-mid));eye=mid+right*side;f=near.H/(2*np.tan(np.deg2rad(50)/2))
    return eye,forward,right,up,f,f*side/distance
   near.camera=camera
   copy=[mesh[0]*scale,mesh[1].copy(),mesh[2].copy(),mesh[3].copy()];views=[]
   for label,side in [('left',-.032),('middle',0.),('right',.032)]:
    visible,n,uv,view,points=near.buffers(copy,side);colours,stats,detail=art.shade(n,uv,view,coat,regions,True);canvas=np.broadcast_to(np.rint(ground).astype(np.uint8),(near.H,near.W,3)).copy();canvas[visible]=colours;im=Image.fromarray(canvas);pictures[(scale,label)]=im
    if scale==.5:im.save(HERE/f'half-scale-{label}.png')
    views.append(dict(label=label,eye=camera(side)[0].tolist(),target=target.tolist(),visiblePixels=int(visible.sum()),imageSha256=hashlib.sha256(png(im)).hexdigest(),glazeStats=stats))
   probe=json.loads((HERE/'near-view.json').read_text())['sameSurfaceProbe'];point=np.array(probe['positionM'])*scale;normal=np.array(probe['normal']);uv=np.array(probe['uv']);responses=[]
   for side in [-.032,.032]:
    eye=camera(side)[0];view=art.fold.unit(eye-point);colour,stats,detail=art.shade(normal[None,:],uv[None,:],view[None,:],coat,regions,True);first,distance=near.ray_first(copy,eye,point);assert abs(first-distance)<1e-9
    responses.append(dict(response=float(detail[1][0]),rgb=colour[0].tolist(),firstHitDistanceErrorM=abs(first-distance)))
   records.append(dict(scale=scale,authoredSourceWidthM=float(np.ptp(dense[0][:,0])*scale),actualProductionWidthM=float(np.ptp(copy[0][:,0])),fixedChosenVirtualEyeSeparationM=.064,middleEyeToTargetM=float(np.linalg.norm(mid-target)),views=views,sameCorrespondingSurfaceProbe=responses))
 finally:near.camera=original_camera
 assert png(pictures[(1.,'middle')])==png(pictures[(.5,'middle')])
 assert png(pictures[(1.,'left')])!=png(pictures[(.5,'left')]) and png(pictures[(1.,'right')])!=png(pictures[(.5,'right')])
 W,H=near.W,near.H;single=Image.new('RGB',(2*W,H+220),(232,225,208));d=ImageDraw.Draw(single);d.text((24,18),'ONE PICTURE / TWO SIZES',font=art.font(35),fill=(54,59,52));d.text((26,75),'The fold and middle-eye distance are halved together. These RGB pictures are byte-identical.',font=art.font(21),fill=(80,85,74))
 for i,(size,label) in enumerate([(1.,'300mm source'),(.5,'150mm source')]):d.text((i*W+22,125),label,font=art.font(24),fill=(54,59,52));single.paste(pictures[(size,'middle')],(i*W,170))
 single.save(HERE/'one-picture-two-sizes.png')
 sheet=Image.new('RGB',(2*W,2*H+330),(232,225,208));d=ImageDraw.Draw(sheet);d.text((24,18),'A SIZE CUE RETURNS',font=art.font(35),fill=(54,59,52));d.text((26,75),'Keep the virtual eye separation64mm in both scenes. The two views now change.',font=art.font(22),fill=(80,85,74))
 for row,scale in enumerate([1.,.5]):
  y=160+row*(H+80);d.text((22,y-42),('300mm' if scale==1 else '150mm')+' source / left and right virtual eyes',font=art.font(24),fill=(54,59,52))
  for col,side in enumerate(['left','right']):sheet.paste(pictures[(scale,side)],(col*W,y))
 sheet.save(HERE/'a-size-cue-returns.png')
 record=dict(title='One Picture / Two Sizes',private=True,publicSelected=False,middleEyePngsByteIdentical=True,fixedEyeSeparationChangesBothSideViews=True,records=records,limits=['The whole private form and paint scale together; no constant physical brush width is claimed.','The middle camera, its target and the form scale together. The virtual eye separation deliberately does not scale.','This is a chosen digital geometry/camera comparison, not a measured human observer, stereoscopic apparatus or perception test.','No game mesh or authored room component is scaled; the study uses only the separate original private fold.'])
 (HERE/'relative-size.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n')
 print(json.dumps(dict(result='pass',middleEyePngsByteIdentical=True,fixedEyeSeparationM=.064,sourceWidthsM=[r['authoredSourceWidthM'] for r in records],samePointResponses=[r['sameCorrespondingSurfaceProbe'] for r in records])))
if __name__=='__main__':main()

