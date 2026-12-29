"""A chosen varying width on the same original folded surface."""
from pathlib import Path
import hashlib,importlib.util,json
import numpy as np
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('own_width_piece',HERE/'study.py');study=importlib.util.module_from_spec(spec);spec.loader.exec_module(study)
def main():
    data=study.ribbon_data();centres=data['centres'];normals=data['normals'];left=[];right=[];measured=[]
    for i,(c,n) in enumerate(zip(centres,normals)):
        s=i/(len(centres)-1);taper=.35+.65*np.sin(np.pi*s)**.45;full=(.008+.024*(.5+.5*np.sin(2*np.pi*(s-.12)))**2)*taper;share=.42+.14*np.sin(3*np.pi*s+.3);a=study.offset(c,n,full*share);b=study.offset(c,-n,full*(1-share));left.append(c+n*a);right.append(c-n*b);measured.append(dict(station=i,targetFullWidthM=float(full),targetLeftShare=float(share),sampledFullWidthM=study.arc(c,n,a,512)+study.arc(c,-n,b,512)))
    outline=np.concatenate([left,right[::-1]]);origin=json.loads((HERE/'origin.json').read_text());strokes=json.loads((HERE/'strokes.json').read_text())['strokes'];palette=np.array(origin['paletteRgbCode'],float);ground=np.array(origin['rememberedResidueRgbCode'],float);base,svg,_,_=study.prior.painted_tile(strokes,palette,ground,True,True);coat,mask=study.coat(base,outline);coat.save(HERE/'coat-chosen.png');(HERE/'coat-chosen.svg').write_text(study.chart_svg(svg,outline),encoding='utf-8',newline='\n');_,mesh=study.prior.meshes();pictures=[];views=[]
    for name,eye in [('front',[.16,-1,.35]),('shoulder',[.8,-.55,.44])]:
        im,visible,colours=study.prior.native_picture(mesh,coat,ground,eye);im.save(HERE/f'{name}-chosen.png');pictures.append(im);views.append(dict(name=name,eye=eye,visibleMaskSha256=hashlib.sha256(visible.tobytes()).hexdigest(),imageSha256=hashlib.sha256((HERE/f'{name}-chosen.png').read_bytes()).hexdigest()))
    W,H=study.prior.fold.W,study.prior.fold.H;sheet=Image.new('RGB',(W*2,H+260),(232,225,208));d=ImageDraw.Draw(sheet);d.text((24,20),'A WIDTH I CHOOSE',font=study.font(38),fill=(54,59,52));d.text((26,77),'The same path, with a broad shoulder and unequal edges. The measure leaves room for a choice.',font=study.font(22),fill=(80,85,74))
    for i,im in enumerate(pictures):sheet.paste(im,(i*W,140))
    sheet.save(HERE/'a-width-i-choose.png');maxerror=max(abs(r['targetFullWidthM']-r['sampledFullWidthM']) for r in measured);assert maxerror<2e-5
    result=dict(title='A Width I Choose',source='Original same centre path and fold, no new geometry',widthRecipe='Full width8..32mm before end taper; authored asymmetric side shares. Source code is the editable rule.',actualSampledWidthRangeM=[min(r['sampledFullWidthM'] for r in measured),max(r['sampledFullWidthM'] for r in measured)],maxSampledTargetErrorM=maxerror,samples=measured,outline=outline.tolist(),views=views,private=True,publicSelected=False,limits=['Sampled arcs along centre-normal chart rays, not a geodesic, manufacturing or physical brush model.','This varies width and paint quantity by choice. It is not an equal-coverage experiment.'])
    (HERE/'chosen-width.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps({k:v for k,v in result.items() if k not in ['samples','outline','views']}))
if __name__=='__main__':main()
