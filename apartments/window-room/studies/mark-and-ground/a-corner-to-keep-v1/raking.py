"""Two additional inspection poses; earlier sculpt checkpoint bytes stay fixed."""
from pathlib import Path
import hashlib,importlib.util,json
import numpy as np
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parent
def load(name,file):
 spec=importlib.util.spec_from_file_location(name,HERE/file);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 protected=[p for p in HERE.iterdir() if p.is_file() and p.name not in ['raking.py','raking-record.json','raking.html','raking-views.png','low.png','high.png']];before={p.name:sha(p) for p in protected};sculpt=load('own_corner_source','sculpt.py');art=load('own_corner_colour','glaze_study.py');dense,mesh=sculpt.model(288),sculpt.model(96);scale=.24/float(np.ptp(dense[0][:,0]));bottom=float(dense[0][:,2].min())
 for m in [dense,mesh]:m[0][:,2]-=bottom;m[0]*=scale;art.fold.periodic_normals(m)
 coat,ground=art.undercoat();regions=art.mask(json.loads((HERE/'glaze.json').read_text())['periodicChartPolygons']);pictures=[];records=[]
 for name,eye in [('low',[.16,-1,.05]),('high',[.40,-.55,.85])]:
  im,visible,stats,detail=art.render(mesh,coat,ground,eye,regions,True);im.save(HERE/f'{name}.png');pictures.append(im);records.append(dict(name=name,eye=eye,imageSha256=sha(HERE/f'{name}.png'),visiblePixels=int(visible.sum()),chosenResponseStats=stats))
 W,H=art.fold.W,art.fold.H;sheet=Image.new('RGB',(2*W,H+210),(232,225,208));d=ImageDraw.Draw(sheet);d.text((24,18),'THE SHOULDER / TWO MORE VIEWS',font=art.font(34),fill=(54,59,52));d.text((26,77),'Only the viewpoint changes. Lower, then higher around the same new fold.',font=art.font(22),fill=(80,85,74))
 for i,im in enumerate(pictures):sheet.paste(im,(i*W,145))
 sheet.save(HERE/'raking-views.png')
 (HERE/'raking.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>The Shoulder</title><style>body{max-width:1500px;padding:28px;margin:auto;background:#e8e1d0;color:#363b34;font:23px/1.6 Georgia}img{width:100%;height:auto}a{color:#56665c}</style><h1>The Shoulder</h1><p>The same open sculpt from below and above. I am keeping the heavier corner; the thin return beside it makes its weight easier to read.</p><img src="raking-views.png" alt="Two native views of the new original fold, low and high"><p><a href="index.html">First three views</a> | <a href="raking.py">Editable poses</a> | <a href="raking-record.json">Actual pose controls</a></p><p>Private original work, not selected for public publication. Same fixed digital coat and illustrative light; no physical material or manufacturing claim.</p></html>\n',encoding='utf-8',newline='\n')
 assert before=={name:sha(HERE/name) for name in before}
 report=dict(result='pass',views=records,earlierCheckpointFilesUnchanged=len(before),sameOriginalGeometryAndVectorPaint=True,private=True,publicSelected=False,status='Additional views of an open sculpt')
 (HERE/'raking-record.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps(report))
if __name__=='__main__':main()

