"""Room for a Fold: original native geometry, body-scale graphics and a digital residue.

No photograph, saved raster, game mesh, engine, physical pigment or calibrated
human-perception model is an input. The standing marker is an authored graphic.
"""
from pathlib import Path
from html import escape
import hashlib,importlib.util,json,math,platform
import numpy as np
import PIL
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('own_native_fold',HERE/'original_fold.py');fold=importlib.util.module_from_spec(spec);spec.loader.exec_module(fold)
PALETTE=np.array([[181,165,136],[138,144,151],[161,135,151],[216,199,161]],dtype=float)
W,H=960,1080;ORTHO=5.2;EYE=np.array([2.4,-7.,3.9]);TARGET=np.array([-.15,0,1.7]);MARKER=np.array([1.3,.2,0.])
SIZES=[('003',.03,'Three centimetres'),('030',.30,'Thirty centimetres'),('300',3.,'Three metres')]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def font(n):return ImageFont.load_default(size=n)
def mesh_sha(m):return hashlib.sha256(np.asarray(m[0],dtype='<f8').tobytes()).hexdigest()

def model(width,rows):
    dense=fold.model(288);mesh=fold.model(rows);factor=width/float(np.ptp(dense[0][:,0]));bottom=float(dense[0][:,2].min());mesh[0][:,2]-=bottom;mesh[0]*=factor;fold.periodic_normals(mesh);return mesh

def residue(mesh):
    p,n,uv,faces=mesh;tris=p[faces];area=np.linalg.norm(np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0]),axis=1)/2;cols=fold.paint(uv[faces].mean(1))*255
    weights=[float(area[np.all(abs(cols-colour)<1e-9,axis=1)].sum()/area.sum()) for colour in PALETTE];average=np.sum(area[:,None]*cols,axis=0)/area.sum()
    if abs(sum(weights)-1)>1e-12:raise ValueError('Paint palette area did not account for every face sample')
    return average,weights

def project(points):
    forward=fold.unit(TARGET-EYE);right=fold.unit(np.cross(forward,[0.,0.,1.]));up=np.cross(right,forward);p=np.asarray(points)-TARGET
    return np.column_stack([p@right/ORTHO*H+W/2,H/2-p@up/ORTHO*H])

def marker_world_polygons():
    right=fold.unit(np.cross(fold.unit(TARGET-EYE),[0.,0.,1.]));polygons=[]
    def world(points):return [MARKER+right*x+np.array([0,0,h]) for x,h in points]
    shapes=[ [(-.16,.89),(-.19,1.39),(-.12,1.51),(.12,1.51),(.19,1.39),(.16,.89)],
        [(-.15,.93),(-.01,.93),(-.035,.53),(-.075,.06),(-.18,0),(-.22,.025),(-.15,.57)],
        [(.01,.93),(.15,.93),(.15,.57),(.22,.025),(.18,0),(.075,.06),(.035,.53)],
        [(-.18,1.42),(-.24,1.37),(-.29,1.03),(-.245,.78),(-.19,.79),(-.21,1.04),(-.13,1.34)],
        [(.18,1.42),(.13,1.34),(.21,1.04),(.19,.79),(.245,.78),(.29,1.03),(.24,1.37)] ]
    for shape in shapes:polygons.append(np.asarray(world(shape)))
    head=world([(.11*math.cos(2*math.pi*j/16),1.64+.11*math.sin(2*math.pi*j/16)) for j in range(16)]);polygons.append(np.asarray(head))
    return polygons

def body_marker():return [project(p) for p in marker_world_polygons()]

def box(lo,hi):
    x0,y0,z0=lo;x1,y1,z1=hi;v=np.array([[x,y,z] for z in [z0,z1] for y in [y0,y1] for x in [x0,x1]],dtype=float);faces=[[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]];pos=[];normal=[];uv=[];indices=[];centre=v.mean(0)
    for face in faces:
        p=v[face].copy();n=np.cross(p[1]-p[0],p[2]-p[0])
        if np.dot(n,p.mean(0)-centre)<0:p=p[::-1];n=-n
        n=fold.unit(n);i=len(pos);pos.extend(p);normal.extend([n]*4);uv.extend([[10.,0.]]*4);indices.extend([[i,i+1,i+2],[i,i+2,i+3]])
    return [np.array(pos),np.array(normal),np.array(uv),np.array(indices)]

def merge(a,b):return [np.concatenate([a[0],b[0]]),np.concatenate([a[1],b[1]]),np.concatenate([a[2],b[2]]),np.concatenate([a[3],b[3]+len(a[0])])]

def ground(residue_rgb):
    base=(233,227,211);im=Image.new('RGB',(W,H),base);d=ImageDraw.Draw(im);r=np.asarray(residue_rgb);cool=tuple(int(v) for v in np.clip(r+[2,4,13],0,255));warm=tuple(int(v) for v in np.clip(r+[15,8,-2],0,255))
    fields=[(cool,[(-100,790),(40,735),(211,774),(396,843),(604,796),(1020,757),(1020,1160),(-100,1160)]),(warm,[(468,1100),(511,918),(675,863),(769,736),(1008,664),(1070,1130)])]
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="rgb{base}"/>']
    for colour,points in fields:d.polygon(points,fill=colour);svg.append('<polygon points="'+' '.join(f'{x},{y}' for x,y in points)+'" fill="rgb'+str(colour)+'"/>')
    return im,'\n'.join(svg+['</svg>'])+'\n'

def frame(mesh,width,residue_rgb):
    base=mesh[0].copy();mesh=[v.copy() for v in mesh];stage=0. if width>=1 else 1.;mesh[0]+=np.array([-.80,0.,stage]);display=mesh
    if stage:display=merge(mesh,box([-1.05,-.23,0],[-.55,.23,1.]))
    fold.W,fold.H=W,H;visible,n,uv,view=fold.buffers(display,eye=EYE,target=TARGET,orthographicHeightM=ORTHO);rgb=np.empty((len(n),3),dtype=np.uint8);which=uv[:,0]<2
    rgb[which]=fold.foreground(n[which],uv[which],view)
    tone=.68+.29*np.maximum(0,n[~which]@fold.unit(np.array([-.5,-.7,1.])))
    rgb[~which]=np.uint8(np.rint(np.asarray(residue_rgb)*tone[:,None]))
    image,svg=ground(residue_rgb);d=ImageDraw.Draw(image);foot=project([[-.8,0,0]])[0];shadow_width=200 if stage else 390;d.ellipse((foot[0]-shadow_width/2,foot[1]-13,foot[0]+shadow_width/2,foot[1]+14),fill=tuple(np.uint8(np.asarray(residue_rgb)*.83)))
    pixels=np.array(image);pixels[visible]=rgb;image=Image.fromarray(pixels);d=ImageDraw.Draw(image)
    for polygon in body_marker():d.polygon([tuple(p) for p in polygon],fill=(95,103,101))
    return image,svg,dict(widthSourceM=width,measuredProductionWidthM=float(np.ptp(base[:,0])),displayBaseHeightM=stage,productionVerticesSha256=hashlib.sha256(np.asarray(base,dtype='<f8').tobytes()).hexdigest())

def main():
    fold.PALETTE=PALETTE;averages=[];records=[];pictures=[]
    for name,width,label in SIZES:
        mesh=model(width,96);dense=model(width,288);average,weights=residue(mesh);averages.append(average);image,svg,data=frame(mesh,width,np.rint(average).astype(int));image.save(HERE/('width-'+name+'.png'));fold.obj(HERE/('production-'+name+'.obj'),mesh);pictures.append(image);records.append(dict(name=name,label=label,**data,sourceTriangles=len(dense[3]),productionTriangles=len(mesh[3]),maximumSourceProductionBoundsChangeM=float(np.max(abs(np.r_[dense[0].min(0),dense[0].max(0)]-np.r_[mesh[0].min(0),mesh[0].max(0)]))),paletteAreaFractions=weights,digitalResidueRgbCode=average.tolist(),imageSha256=sha(HERE/('width-'+name+'.png'))))
    if max(float(np.max(abs(a-averages[0]))) for a in averages)>1e-10:raise ValueError('Uniform scaling changed normalized painted-area residue')
    (HERE/'stage-ground.svg').write_text(svg,encoding='utf-8',newline='\n')
    fold.W,fold.H=690,840;mesh=model(.30,96);visible,n,uv,view=fold.buffers(mesh);rgb=np.broadcast_to(np.array([230,224,207],dtype=np.uint8),(fold.H,fold.W,3)).copy();rgb[visible]=fold.foreground(n,uv,view);Image.fromarray(rgb).save(HERE/'close-view.png')
    sheet=Image.new('RGB',(3*W,H+250),(235,230,212));d=ImageDraw.Draw(sheet);d.text((30,18),'ROOM FOR A FOLD',font=font(43),fill=(54,60,54));d.text((32,78),'The same form at three authored sizes. One fixed1.75m graphic body marker and one camera.',font=font(26),fill=(74,79,71))
    for i,(record,image) in enumerate(zip(records,pictures)):
        sheet.paste(image,(i*W,130));d.text((i*W+28,H+152),record['label'],font=font(29),fill=(54,60,54));d.text((i*W+28,H+197),'Source13,824 / production4,608 triangles',font=font(21),fill=(74,79,71))
    sheet.save(HERE/'room-for-a-fold.png')
    record=dict(title='Room for a Fold',private=True,publicSelected=False,kind='Original native scale/composition study; graphic body reference',variants=records,
        camera=dict(eyeNativeM=EYE.tolist(),targetNativeM=TARGET.tolist(),orthographicHeightM=ORTHO,imageWidth=W,imageHeight=H),marker=dict(authoredHeightM=1.75,measuredWorldHeightM=float(np.ptp(np.concatenate(marker_world_polygons())[:,2])),worldVerticesSha256=hashlib.sha256(np.concatenate(marker_world_polygons()).astype('<f8').tobytes()).hexdigest(),nativeBase=MARKER.tolist(),projectedPolygonSha256=hashlib.sha256(np.concatenate(body_marker()).astype('<f8').tobytes()).hexdigest(),sameInEveryFrame=True,anthropometricOrRigClaim=False),
        residue=dict(method='Production-face-centre paint RGB code values, weighted by actual triangle surface area, then rounded for the stage ground/plinth',rgbCode=averages[0].tolist(),uniformScaleInvariant=True,physicalPaintOrLinearLightMixing=False),
        inputs=dict(nativeCode=dict(path='original_fold.py',sha256=sha(HERE/'original_fold.py')),program=dict(path='study.py',sha256=sha(HERE/'study.py')),rasterImages=[],photographs=[],externalArtwork=[],gamePayload=[]),runtimeObserved=dict(python=platform.python_version(),numpy=np.__version__,pillow=PIL.__version__),
        limits=['Authored dimensions and illustrative body marker, not calibrated perception or an anatomical model.','Small/medium folds use a1m display plinth; the large fold sits at authored floor datum. The ellipse shadows are graphic marks, not physically simulated contact.','The separate close view is a fresh native projection, not an enlargement from the tiny common-frame object.','No collision, body-fit, casting, pigment, real material or game capability is established.'],outputs={p.name:sha(p) for p in [HERE/n for n in ['width-003.png','width-030.png','width-300.png','room-for-a-fold.png','close-view.png']]})
    (HERE/'record.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n')
    note='# Room for a Fold\n\nI wanted the same curve to change its invitation as its scale changed. At three centimetres it becomes a small thing on a tall display. At thirty centimetres I begin to imagine its weight in two hands. At three metres the empty middle starts to read as a place. Those are visual readings, not a body-fit guarantee.\n\nThe body marker is an authored1.75m graphic, kept at the same native position under the same orthographic camera. It is a measure in the picture, without a character or rig claim. The small and medium pieces stand on a1m display plinth; the large piece rests at the authored floor datum.\n\nThe underpainting colour comes from the actual colours assigned to the fold. I sample paint at each production face centre and average RGB code values by surface area. That digital residue stays the same under uniform scale. It is my chosen arithmetic, not physical pigment mixing or linear-light colour science.\n\nOriginal native form13,824 source /4,608 production triangles. Measured source/production bounds and the fictional dimensions are in record.json. The separate close view is rendered anew from native geometry. No photograph, saved raster input, external artwork or game asset is used.\n\nRun `python -B study.py` with the recorded Python, NumPy and Pillow versions. This piece remains private and is not selected for public Studio publication.\n'
    (HERE/'README.md').write_text(note,encoding='utf-8',newline='\n')
    swatch=tuple(np.rint(averages[0]).astype(int).tolist());html='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Room for a Fold</title><style>body{max-width:2900px;margin:auto;padding:28px;background:#ebe6d4;color:#363d35;font:24px/1.6 Georgia}img{width:100%;height:auto}.close{max-width:690px}a{color:#5c6258}.swatch{width:220px;height:100px;background:rgb'+str(swatch)+'}</style><h1>Room for a Fold</h1><p>The curve stays the same. Its scale changes the space I imagine around it.</p><a href="room-for-a-fold.png"><img src="room-for-a-fold.png" alt="Same original folded sculpture at3cm,30cm and3m beside an unchanged1.75m illustrative body marker"></a><p><a href="width-003.png">Three centimetres</a> · <a href="width-030.png">Thirty centimetres</a> · <a href="width-300.png">Three metres</a></p><h2>A colour left by making</h2><div class="swatch"></div><p>Production-face-centre paint samples, weighted by native surface area. The normalized digital mixture survives uniform scaling. It is RGB-code arithmetic, without a physical-pigment or calibrated-perception claim.</p><h2>The form in a close view</h2><a href="close-view.png"><img class="close" src="close-view.png" alt="Independent native close view of the original wide folded ring"></a><p>This is rendered from native geometry, not enlarged from the small object above.</p><p><a href="record.json">Measurements, controls and limits</a> · <a href="README.md">Notes</a> · <a href="study.py">Editable study</a> · <a href="original_fold.py">Original native functions</a> · <a href="stage-ground.svg">Editable ground</a> · <a href="production-003.obj">3cm native form</a> · <a href="production-030.obj">30cm native form</a> · <a href="production-300.obj">3m native form</a></p><p>Private original work. No photographs, raster references, external artwork or game payload. No game, collision, casting or physical material claim. Browser layout remains unclaimed.</p></html>\n'
    (HERE/'index.html').write_text(html,encoding='utf-8',newline='\n');print(json.dumps(dict(title=record['title'],sizes=[r['measuredProductionWidthM'] for r in records],residue=averages[0].tolist(),private=True)))
if __name__=='__main__':main()
