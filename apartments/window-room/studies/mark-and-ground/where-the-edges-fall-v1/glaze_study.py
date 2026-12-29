"""A Colour You Find: an original view-response glaze on my unchanged fold."""
from pathlib import Path
from io import BytesIO
import hashlib,importlib.util,json,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('own_width_basis',HERE/'width_study.py');width=importlib.util.module_from_spec(spec);spec.loader.exec_module(width)
fold=width.prior.fold
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def png_sha(im):
 b=BytesIO();im.save(b,format='PNG');return hashlib.sha256(b.getvalue()).hexdigest()
def font(size):return ImageFont.load_default(size=size)
def smooth(a,b,x):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def mask(polygons):
 result=Image.new('L',(512,512));d=ImageDraw.Draw(result)
 for poly in polygons:
  for a in [-1,0,1]:
   for b in [-1,0,1]:d.polygon([((u+a)*512,(v+b)*512) for u,v in poly],fill=255)
 return result
def undercoat():
 origin=json.loads((HERE/'origin.json').read_text());strokes=json.loads((HERE/'strokes.json').read_text())['strokes'];ground=np.array(origin['rememberedResidueRgbCode'],float)
 base,svg,_,_=width.prior.painted_tile(strokes,np.array(origin['paletteRgbCode'],float),ground,True,True)
 outline=json.loads((HERE/'chosen-vector-source.json').read_text())['outline'];cut=mask([outline]);d=ImageDraw.Draw(cut)
 for gap in json.loads((HERE/'undercolour-vector-source.json').read_text())['actualChartGapPolygons']:
  for a in [-1,0,1]:
   for b in [-1,0,1]:d.polygon([((u+a)*512,(v+b)*512) for u,v in gap],fill=0)
 layer=Image.new('RGBA',base.size,(95,132,153,0));layer.putalpha(Image.fromarray(np.rint(np.array(cut)*.82).astype(np.uint8)));coat=Image.alpha_composite(base.convert('RGBA'),layer).convert('RGB')
 need=json.loads((HERE/'glaze-origin.json').read_text())['priorOpenedCoatSha256'];assert png_sha(coat)==need
 return coat,ground
def shade(n,uv,view,coat,regions,enabled=True):
 coords=np.column_stack([uv[:,0]%1,(uv[:,1]+.5*uv[:,0])%1]);ij=(np.floor(coords[:,1]*512).astype(int)%512,np.floor(coords[:,0]*512).astype(int)%512)
 base=np.array(coat,float)[ij]/255;lit=np.maximum(0,n@fold.unit(np.array([-.5,-.7,1.])));highlight=np.maximum(0,n@fold.unit(np.array([.8,-.5,.3])))**18
 baseline=np.clip(base*(.65+.30*lit)[:,None]+.055*highlight[:,None],0,1)
 incidence=np.clip(n@view if np.ndim(view)==1 else np.sum(n*view,axis=1),0,1);grazing=1-incidence
 centre=.32+.17*np.sin(2*np.pi*(coords[:,0]+.13*np.sin(2*np.pi*coords[:,1])));response=.76*np.exp(-((grazing-centre)/.21)**2)
 area=np.array(regions,float)[ij]/255;strength=response*area if enabled else np.zeros(len(n));phase=smooth(.05,.80,grazing)
 rose=np.array([186,145,151])/255;green=np.array([127,171,158])/255;glaze=(rose[None,:]*(1-phase[:,None])+green[None,:]*phase[:,None])*(.80+.18*lit)[:,None]
 colour=np.rint(np.clip(baseline*(1-strength[:,None])+glaze*strength[:,None],0,1)*255).astype(np.uint8)
 stats=dict(glazeRegionPixels=int((area>0).sum()),responseAboveHalfPixels=int((strength>.5).sum()),meanMaskedResponse=float(strength[area>0].mean()) if np.any(area>0) else 0.)
 return colour,stats,(area,strength,baseline,colour)
def render(mesh,coat,ground,eye,regions,enabled=True):
 visible,n,uv,view=fold.buffers(mesh,eye=eye);colour,stats,detail=shade(n,uv,view,coat,regions,enabled)
 image=np.broadcast_to(np.rint(ground).astype(np.uint8),(fold.H,fold.W,3)).copy();image[visible]=colour
 return Image.fromarray(image),visible,dict(visiblePixels=int(visible.sum()),**stats,viewDirection=view.tolist()),detail
def main():
 controls=json.loads((HERE/'glaze.json').read_text());regions=mask(controls['periodicChartPolygons']);regions.save(HERE/'glaze-regions.png')
 svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><rect width="512" height="512" fill="#222820"/>']
 for poly in controls['periodicChartPolygons']:
  for a in [-1,0,1]:
   for b in [-1,0,1]:svg.append('<polygon points="'+' '.join(f'{(u+a)*512:.5f},{(v+b)*512:.5f}' for u,v in poly)+'" fill="#bd9aa4"/>')
 (HERE/'glaze-regions.svg').write_text('\n'.join(svg+['</svg>'])+'\n',encoding='utf-8',newline='\n')
 coat,ground=undercoat();coat.save(HERE/'undercoat-regenerated.png');dense,mesh=width.prior.meshes();pictures=[];records=[];masks=[]
 for degrees in controls['orbitYawDeg']:
  a=math.radians(degrees);eye=[math.sin(a),-math.cos(a),.35];row=[]
  for enabled in [False,True]:
   im,visible,record,detail=render(mesh,coat,ground,eye,regions,enabled);label='glaze' if enabled else 'undercoat';name=f'yaw-{degrees:+04d}-{label}.png';im.save(HERE/name);row.append(im);masks.append(visible)
   if enabled:
    area,strength,baseline,colour=detail;expected=np.rint(baseline*255).astype(np.uint8);changed=np.any(expected!=colour,axis=1);assert not np.any(changed&(area==0));record.update(yawDeg=degrees,eye=eye,changedPixels=int(changed.sum()),changesOnlyInsideAuthoredRegions=True,image=name,imageSha256=sha(HERE/name));records.append(record)
  assert np.array_equal(masks[-2],masks[-1]);pictures.append(row)
 W,H=fold.W,fold.H;sheet=Image.new('RGB',(W*3,H*2+260),(232,225,208));d=ImageDraw.Draw(sheet);d.text((26,20),'A COLOUR YOU FIND',font=font(38),fill=(54,59,52));d.text((28,77),'The fold stays painted. A broad glaze arrives as the view turns.',font=font(25),fill=(80,85,74))
 for i,row in enumerate(pictures):
  x=(i%3)*W;y=(i//3)*H+165;sheet.paste(row[1],(x,y));d.text((x+20,y-38),str(controls['orbitYawDeg'][i])+' degrees',font=font(23),fill=(54,59,52))
 sheet.save(HERE/'a-colour-you-find.png')
 compare=Image.new('RGB',(W*2,H+200),(232,225,208));d=ImageDraw.Draw(compare);d.text((25,20),'THE UNDERCOAT STAYS',font=font(36),fill=(54,59,52));d.text((25,77),'One pose: original vector undercoat, then the angle-selective glaze.',font=font(22),fill=(80,85,74));compare.paste(pictures[2][0],(0,140));compare.paste(pictures[2][1],(W,140));compare.save(HERE/'one-pose-two-coats.png')
 record=dict(title='A Colour You Find',private=True,publicSelected=False,viewRule=controls,sourceTriangles=len(dense[3]),productionTriangles=len(mesh[3]),actualSourceWidthM=float(np.ptp(dense[0][:,0])),actualProductionWidthM=float(np.ptp(mesh[0][:,0])),undercoatMatchesPriorSelection=True,geometryLightBackgroundFixed=True,allSamePoseSilhouettesIdentical=True,changesOnlyInsideAuthoredBroadRegions=True,views=records,limits=['A chosen RGB-code view-response rule, not thin-film interference, opal mineralogy, physical pigment, calibrated light or energy-conserving reflectance.','The original renderer uses view-facing two-sided interpolated normals; no physical exterior-normal claim follows.','The surface colour field and authored region masks do not move. View angle changes response; visibility and projected width also change naturally.','Same authored300mm source, not a fabricated object; production width is separately recorded.'])
 (HERE/'record.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps({k:record[k] for k in ['title','sourceTriangles','productionTriangles','actualSourceWidthM','actualProductionWidthM','undercoatMatchesPriorSelection','views']}))
if __name__=='__main__':main()

