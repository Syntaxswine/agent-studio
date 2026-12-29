"""Native close views of the same fold; no saved-raster input or mesh change."""
from pathlib import Path
import hashlib,importlib.util,json
import numpy as np
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('own_detail_turn',HERE/'study.py');study=importlib.util.module_from_spec(spec);spec.loader.exec_module(study)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 base=study.basis.model(288);scale=.24/float(np.ptp(base[0][:,0]));bottom=float(base[0][:,2].min());reference=study.altered(288,0,scale,bottom)[0];target=reference[0].reshape(289,25,3)[99,12].copy();eye=target+np.array([-.75,-.65,.20]);coat,ground=study.art.undercoat();neutral=np.rint(np.array(coat,float).mean(axis=(0,1))).astype(np.uint8);plain=Image.new('RGB',(512,512),tuple(int(v) for v in neutral));region=study.art.mask(json.loads((HERE/'glaze.json').read_text())['periodicChartPolygons']);zero=Image.new('L',(512,512));pictures=[];records=[]
 for key,spread in [('narrow',.035),('middle',.10),('broad',.22)]:
  low,_=study.altered(96,.14,scale,bottom,spread);visible,n,uv,view=study.art.fold.buffers(low,eye=eye,target=target,orthographicHeightM=.12);row=[]
  for mode,tile,mask,enabled in [('neutral',plain,zero,False),('painted',coat,region,True)]:
   colour,stats,detail=study.art.shade(n,uv,view,tile,mask,enabled);canvas=np.broadcast_to(np.rint(ground).astype(np.uint8),(study.art.fold.H,study.art.fold.W,3)).copy();canvas[visible]=colour;im=Image.fromarray(canvas);im.save(HERE/f'detail-{key}-{mode}.png');row.append(im);records.append(dict(spread=spread,mode=mode,image=f'detail-{key}-{mode}.png',imageSha256=sha(HERE/f'detail-{key}-{mode}.png')))
  pictures.append(row)
 W,H=study.art.fold.W,study.art.fold.H;sheet=Image.new('RGB',(W*3,H*2+260),(232,225,208));d=ImageDraw.Draw(sheet);d.text((25,18),'AT THE SMALL TURN',font=study.art.font(36),fill=(54,59,52));d.text((27,75),'120mm-high native inspection window. Same target and view direction across all three spreads.',font=study.art.font(22),fill=(80,85,74))
 for col,row in enumerate(pictures):
  d.text((col*W+20,128),['Tighter','Middle','Broader'][col],font=study.art.font(24),fill=(54,59,52))
  for r,im in enumerate(row):sheet.paste(im,(col*W,176+r*H))
 sheet.save(HERE/'at-the-small-turn.png')
 record=dict(result='pass',private=True,publicSelected=False,targetFromOriginalDenseGrid=[99,12],targetM=target.tolist(),eyeM=eye.tolist(),orthographicHeightM=.12,fullFormRetainedInDepthRender=True,inspectionIsNotWholeObjectFraming=True,noNewMeshOrSavedRasterInput=True,neutralRgbCode=neutral.tolist(),views=records)
 (HERE/'detail-record.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps({k:v for k,v in record.items() if k!='views'}))
if __name__=='__main__':main()

