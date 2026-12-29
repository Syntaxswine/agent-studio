"""Choose the spread of one fold; neutral comes from the original painted chart."""
from pathlib import Path
from io import BytesIO
import hashlib,importlib.util,json
import numpy as np
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('own_fold_turn',HERE/'study.py');study=importlib.util.module_from_spec(spec);spec.loader.exec_module(study)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def png_sha(im):
 b=BytesIO();im.save(b,format='PNG');return hashlib.sha256(b.getvalue()).hexdigest()
def sampled_error(dense,low):
 grid=dense[0].reshape(289,25,3);coarse=low[0].reshape(97,25,3);i=np.arange(289);a=np.minimum(i//3,96);b=np.minimum(a+1,96);t=(i%3)/3;linear=coarse[a]*(1-t[:,None,None])+coarse[b]*t[:,None,None];errors=np.linalg.norm(grid-linear,axis=2);at=np.unravel_index(np.argmax(errors),errors.shape)
 return dict(sampledDenseVertices=errors.size,maxCorrespondingGridErrorM=float(errors.max()),rmsCorrespondingGridErrorM=float(np.sqrt(np.mean(errors**2))),maxAtDenseRowAndSection=[int(v) for v in at],definition='Dense vertices compared with matching-v linear interpolation along production longitudinal edges. A sampled parameter-correspondence error, not Hausdorff or an all-surface/manufacturing bound.')
def main():
 base=study.basis.model(288);scale=.24/float(np.ptp(base[0][:,0]));bottom=float(base[0][:,2].min());coat,ground=study.art.undercoat();regions=study.art.mask(json.loads((HERE/'glaze.json').read_text())['periodicChartPolygons'])
 neutral=np.rint(np.array(coat,float).mean(axis=(0,1))).astype(np.uint8);plain=Image.new('RGB',(512,512),tuple(int(v) for v in neutral));empty=Image.new('L',(512,512));pictures=[];records=[]
 for key,spread in [('narrow',.035),('middle',.10),('broad',.22)]:
  dense,seam_dense=study.altered(288,.14,scale,bottom,spread);low,seam_low=study.altered(96,.14,scale,bottom,spread);row=[];views=[]
  if key!='middle':
   study.obj(HERE/f'source-spread-{key}.obj',dense);study.obj(HERE/f'production-spread-{key}.obj',low)
  for mode,tile,mask,enabled in [('neutral',plain,empty,False),('painted',coat,regions,True)]:
   eye=[-.75,-.65,.35];im,visible,stats,detail=study.art.render(low,tile,ground,eye,mask,enabled);im.save(HERE/f'spread-{key}-{mode}.png');row.append(im);views.append(dict(mode=mode,eye=eye,visiblePixels=int(visible.sum()),imageSha256=png_sha(im)))
   if key=='middle' and mode=='painted':assert png_sha(im)==sha(HERE/'corner-small.png')
  pictures.append(row);records.append(dict(key=key,spreadParameter=spread,rawPeakAmount=.14,actualSourceWidthM=float(np.ptp(dense[0][:,0])),actualProductionWidthM=float(np.ptp(low[0][:,0])),sourceTriangles=len(dense[3]),productionTriangles=len(low[3]),periodicNormalErrors=[seam_dense,seam_low],correspondingGridApproximation=sampled_error(dense,low),views=views))
 W,H=study.art.fold.W,study.art.fold.H;sheet=Image.new('RGB',(W*3,H*2+270),(232,225,208));d=ImageDraw.Draw(sheet);d.text((26,20),'THE SPREAD OF A FOLD',font=study.art.font(36),fill=(54,59,52));d.text((28,77),'The same peak amount. Neutral form first, then the original painted coat.',font=study.art.font(23),fill=(80,85,74))
 for col,row in enumerate(pictures):
  d.text((col*W+22,130),['A tighter turn','The middle spread','A broader turn'][col],font=study.art.font(24),fill=(54,59,52))
  for r,im in enumerate(row):sheet.paste(im,(col*W,180+r*H))
 sheet.save(HERE/'the-spread-of-a-fold.png')
 result=dict(title='The Spread of a Fold',private=True,publicSelected=False,neutralRgbCode=neutral.tolist(),neutralRecipe='Round the arithmetic mean of the512x512 original vector-generated undercoat RGB chart. Pixel/chart weighted digital memory, not physical waste paint, pigment mixing or surface-area weighting.',samePeakAmount=.14,oneCommonBaselineScaleAndBottom=True,middlePaintedViewExactlyEarlierSmallTurn=True,sourceTriangleCount=13824,productionTriangleCount=4608,variants=records,limits=['Spread changes the original geometry; paint/light/camera are fixed in each row.','The chart mean is an authored digital neutral; it does not model turpentine, linseed oil, pigment or paint volume.','Simplification error is sampled at corresponding native grid vertices/edges only; no global physical tolerance or self-intersection proof.'])
 (HERE/'spread-record.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps(dict(neutral=neutral.tolist(),variants=[dict(key=r['key'],maxGridErrorM=r['correspondingGridApproximation']['maxCorrespondingGridErrorM']) for r in records])))
if __name__=='__main__':main()

