"""My selected smaller, tighter fold; all comparison variants remain."""
from pathlib import Path
import hashlib,importlib.util,json
import numpy as np
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('own_selected_turn',HERE/'study.py');study=importlib.util.module_from_spec(spec);spec.loader.exec_module(study)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 base=study.basis.model(288);scale=.24/float(np.ptp(base[0][:,0]));bottom=float(base[0][:,2].min());dense,_=study.altered(288,.14,scale,bottom,.035);low,_=study.altered(96,.14,scale,bottom,.035)
 coat,ground=study.art.undercoat();regions=study.art.mask(json.loads((HERE/'glaze.json').read_text())['periodicChartPolygons']);pictures=[];views=[]
 for name,eye in [('front',[.16,-1,.35]),('corner',[-.75,-.65,.35]),('high',[.40,-.55,.85])]:
  im,visible,stats,detail=study.art.render(low,coat,ground,eye,regions,True);im.save(HERE/f'selected-{name}.png');pictures.append(im);views.append(dict(name=name,eye=eye,sha256=sha(HERE/f'selected-{name}.png')))
 W,H=study.art.fold.W,study.art.fold.H;sheet=Image.new('RGB',(W*3,H+230),(232,225,208));d=ImageDraw.Draw(sheet);d.text((26,20),'A SMALL TURN / THE FOLD I KEPT',font=study.art.font(36),fill=(54,59,52));d.text((28,77),'A tighter crease beside the broader shoulder. The earlier painted coat stays.',font=study.art.font(23),fill=(80,85,74))
 for i,im in enumerate(pictures):sheet.paste(im,(i*W,150))
 sheet.save(HERE/'the-fold-i-kept.png')
 record=dict(title='The Fold I Kept',private=True,publicSelected=False,chosenAmount=.14,chosenSpread=.035,decision='The tighter turn holds a small crease beside the broad shoulder. The deeper amount competes with the main form; the broader spread softens this particular corner too much for my choice.',sourceObj='source-spread-narrow.obj',productionObj='production-spread-narrow.obj',material='materials.mtl',sourceTriangles=13824,productionTriangles=4608,actualSourceBounds=dict(min=dense[0].min(0).tolist(),max=dense[0].max(0).tolist()),actualProductionBounds=dict(min=low[0].min(0).tolist(),max=low[0].max(0).tolist()),sameOriginalPaintVectors=True,views=views,humanApprovalRequested=False,limitations='Original digital sculpt and chosen nonphysical glaze. No game/physical manufacturing/body-fit adoption.')
 (HERE/'selection.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps({k:record[k] for k in ['title','chosenAmount','chosenSpread','sourceTriangles','productionTriangles','private','publicSelected']}))
if __name__=='__main__':main()

