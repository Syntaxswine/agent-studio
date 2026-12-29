"""Private native turn study; no photograph or saved raster is an input."""
from pathlib import Path
import hashlib,importlib.util,json,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('opening_native_study',HERE/'study.py');study=importlib.util.module_from_spec(spec);spec.loader.exec_module(study);fold=study.fold
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    dense=fold.model(288);low=fold.model(96);scale=.30/float(np.ptp(dense[0][:,0]));bottom=float(dense[0][:,2].min())
    for mesh in [dense,low]:mesh[0][:,2]-=bottom;mesh[0]*=scale
    fold.periodic_normals(low);fold.PALETTE=study.PALETTE;images=[];records=[]
    for name,angle in [('left',-.40),('front',0.),('right',.40)]:
        c,s=math.cos(angle),math.sin(angle);eye=[c*.16-s*(-1),s*.16+c*(-1),.35];target=[0.,0.,.15]
        visible,n,uv,view=fold.buffers(low,eye=eye,target=target);rgb=np.broadcast_to(np.array([213,207,191],dtype=np.uint8),(fold.H,fold.W,3)).copy();rgb[visible]=fold.foreground(n,uv,view);image=Image.fromarray(rgb);image.save(HERE/('turn-'+name+'.png'));images.append(image)
        records.append(dict(name=name,eyeNativeM=eye,targetNativeM=target,cameraOrbitRadians=angle,orthographicHeightM=.43,imageSha256=sha(HERE/('turn-'+name+'.png'))))
    sheet=Image.new('RGB',(3*fold.W,fold.H+200),(235,230,212));d=ImageDraw.Draw(sheet);d.text((28,18),'OPENING HELD LOW / A LITTLE TURN',font=ImageFont.load_default(size=36),fill=(54,60,54));d.text((30,70),'The same new30cm native fold; three orthographic camera positions, fixed world light.',font=ImageFont.load_default(size=23),fill=(74,79,71))
    for i,(image,record) in enumerate(zip(images,records)):
        sheet.paste(image,(i*fold.W,110));d.text((i*fold.W+28,fold.H+132),record['name'].capitalize(),font=ImageFont.load_default(size=24),fill=(54,60,54))
    sheet.save(HERE/'a-little-turn.png')
    (HERE/'turn-view-record.json').write_text(json.dumps(dict(title='Opening Held Low / a little turn',productionVerticesSha256=hashlib.sha256(np.asarray(low[0],dtype='<f8').tobytes()).hexdigest(),views=records,originalNativeCodeSha256=sha(HERE/'original_fold.py'),programSha256=sha(HERE/'turn_views.py'),cameraChangesIntentional=True,sameForegroundPixelsAcrossAnglesClaimed=False,physicalMaterialOrPerceptionModel=False,photographInputs=[],rasterInputs=[],private=True,publicSelected=False),indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(dict(nativeTurnViews=3,private=True)))
if __name__=='__main__':main()
