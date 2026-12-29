"""A Colour Kept: each digital painting leaves the ground for the next one."""
from pathlib import Path
import colorsys,hashlib,importlib.util,json,platform
import numpy as np
import PIL
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('own_native_fold',HERE/'original_fold.py');fold=importlib.util.module_from_spec(spec);spec.loader.exec_module(fold)
HUES=[34.,176.,292.,78.];HISTORY_SHARE=.12
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def font(n):return ImageFont.load_default(size=n)
def palette(h,previous):
    # A digital hue construction, not pigment-wheel or reflectance simulation.
    raw=np.array([colorsys.hsv_to_rgb(((h+offset)%360)/360,sat,value) for offset,sat,value in [(0,.17,.70),(150,.16,.64),(210,.20,.65),(0,.08,.87)]])*255
    return raw,np.rint((1-HISTORY_SHARE)*raw+HISTORY_SHARE*previous).clip(0,255)
def measure_residue(mesh):
    p,n,uv,f=mesh;t=p[f];area=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)/2;rgb=fold.paint(uv[f].mean(1))*255
    return np.sum(area[:,None]*rgb,axis=0)/area.sum()
def main():
    origin=json.loads((HERE/'origin.json').read_text(encoding='utf-8'));dense=fold.model(288);low=fold.model(96);factor=.30/float(np.ptp(dense[0][:,0]));bottom=float(dense[0][:,2].min())
    for m in [dense,low]:m[0][:,2]-=bottom;m[0]*=factor
    fold.periodic_normals(low);visible,n,uv,view=fold.buffers(low);previous=np.array(origin['initialGroundRgbCode'],dtype=float);records=[];pictures=[]
    p0,n0,uv0,f0=low;tri0=p0[f0];areas=np.linalg.norm(np.cross(tri0[:,1]-tri0[:,0],tri0[:,2]-tri0[:,0]),axis=1)/2
    for i,hue in enumerate(HUES):
        ground=previous.copy();raw,paint=palette(hue,ground);fold.PALETTE=paint;foreground=fold.foreground(n,uv,view);im=np.broadcast_to(np.rint(ground).astype(np.uint8),(fold.H,fold.W,3)).copy();im[visible]=foreground;path=HERE/f'canvas-{i+1}.png';Image.fromarray(im).save(path);pictures.append(Image.fromarray(im));previous=measure_residue(low)
        centres=fold.paint(uv0[f0].mean(1))*255;weights=np.array([areas[np.all(abs(centres-colour)<1e-9,axis=1)].sum()/areas.sum() for colour in paint]);unrounded=(1-HISTORY_SHARE)*(weights@raw)+HISTORY_SHARE*ground;quantization_error=float(np.max(abs(previous-unrounded)))
        if quantization_error>.500000001 or abs(weights.sum()-1)>1e-12:raise ValueError('Painted-area/history quantization bound failed')
        # A no-history counterfactual is kept as a numeric control, not selected art.
        no_history=np.rint(raw);delta=float(np.max(abs(paint-no_history)))
        if delta<=0:raise ValueError('History share made no palette change')
        records.append(dict(canvas=i+1,baseHueDegrees=hue,hueOffsetsDegrees=[0,150,210],groundFrom='previous canvas residue' if i else origin['initialGroundFrom'],groundRgbCode=ground.tolist(),uncontaminatedPaletteRgbCode=raw.tolist(),paintedPaletteRgbCode=paint.astype(int).tolist(),historyShare=HISTORY_SHARE,paintedAreaFractions=weights.tolist(),unroundedResidueRgbCode=unrounded.tolist(),maximumQuantizationErrorCode=quantization_error,nextResidueRgbCode=previous.tolist(),maxCodeChangeAgainstNoHistoryPalette=delta,imageSha256=sha(path)))
    if not all(records[i]['groundRgbCode']==records[i-1]['nextResidueRgbCode'] for i in range(1,len(records))):raise ValueError('Colour history chain broke')
    sheet=Image.new('RGB',(fold.W*4,fold.H+260),(235,230,212));d=ImageDraw.Draw(sheet);d.text((30,18),'A COLOUR KEPT',font=font(39),fill=(54,60,54));d.text((32,74),'Each painted surface leaves a digital residue. That residue becomes the next ground and12% of its paint.',font=font(23),fill=(74,79,71))
    for i,(im,rec) in enumerate(zip(pictures,records)):
        x=i*fold.W;sheet.paste(im,(x,120));d.text((x+25,fold.H+138),f"Canvas{rec['canvas']} / base hue{rec['baseHueDegrees']:.0f}°",font=font(24),fill=(54,60,54));rgb=tuple(int(v) for v in np.rint(rec['nextResidueRgbCode']));d.rectangle((x+25,fold.H+184,x+140,fold.H+224),fill=rgb);d.text((x+158,fold.H+187),'left for the next',font=font(19),fill=(74,79,71))
    sheet.save(HERE/'a-colour-kept.png')
    record=dict(title='A Colour Kept',kind='Private original native geometry / digital paint-history study',geometry=dict(sourceTriangles=len(dense[3]),productionTriangles=len(low[3]),widthSourceM=.30,productionVerticesSha256=hashlib.sha256(np.asarray(low[0],dtype='<f8').tobytes()).hexdigest()),canvases=records,controls=dict(exactHistoryChain=True,noHistoryPaletteDiffersInEveryCanvas=True,geometryCameraAndLightFixed=True),
        method='Face-centre paint RGB-code samples weighted by native production triangle area. Next ground uses that mean; next palette mixes12% of it with newly authored low-saturation HSV hues H,H+150,H+210.',
        limits=['RGB-code arithmetic, not physical pigment mixing, solvent chemistry, linear-light colour science or calibrated perception.','Face-centre area sampling is a chosen digital approximation where paint boundaries cross triangles.','Native form/camera/light are fixed; foreground pixels intentionally change with paint.'],
        inputs=dict(nativeCode=dict(path='original_fold.py',sha256=sha(HERE/'original_fold.py')),program=dict(path='study.py',sha256=sha(HERE/'study.py')),origin=dict(path='origin.json',sha256=sha(HERE/'origin.json')),rasterImages=[],photographs=[],externalArtwork=[],gamePayload=[]),runtimeObserved=dict(python=platform.python_version(),numpy=np.__version__,pillow=PIL.__version__),private=True,publicSelected=False,outputs={p.name:sha(p) for p in [HERE/f'canvas-{i}.png' for i in range(1,5)]+[HERE/'a-colour-kept.png']})
    (HERE/'record.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n')
    note='# A Colour Kept\n\nI wanted the colour left by one picture to become part of making the next. I keep the fold, camera and light still, choose a new low-saturation hue family, and let twelve percent of the preceding digital residue into its paint. The residue is also the next ground.\n\nThe hue construction uses H,H+150,H+210 in a digital HSV model. The mixture samples each production face centre and weights its paint RGB code values by actual native surface area. That is an explicit arithmetic choice, not physical pigment or calibrated colour science. It is an approximation at paint boundaries.\n\nThe first ground was left by my Room for a Fold study; origin.json preserves the numeric starting colour and that record identity. These pictures use original native geometry and fresh procedural paint, without a photograph, saved raster input or game payload. Every canvas deliberately changes its foreground paint.\n\nThe earlier colour does not disappear when I choose the next one. It comes along a little. I like that as a way of keeping history without making all four pictures the same.\n\nRun `python -B study.py` with the versions in record.json. This study stays private and is not selected for public Studio publication.\n'
    (HERE/'README.md').write_text(note,encoding='utf-8',newline='\n')
    html='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>A Colour Kept</title><style>body{max-width:2850px;margin:auto;padding:28px;background:#ebe6d4;color:#363d35;font:24px/1.6 Georgia}img{width:100%;height:auto}a{color:#5c6258}</style><h1>A Colour Kept</h1><p>What the previous picture leaves becomes part of making the next.</p><a href="a-colour-kept.png"><img src="a-colour-kept.png" alt="Four native folded forms with changing neutral hue families and inherited digital grounds"></a><p><a href="canvas-1.png">Canvas1</a> · <a href="canvas-2.png">Canvas2</a> · <a href="canvas-3.png">Canvas3</a> · <a href="canvas-4.png">Canvas4</a></p><p>New low-saturation digital hue families H,H+150,H+210. Twelve percent of the previous area-weighted RGB-code residue enters each new palette; the same residue forms its ground. The shape, camera and illustrative light stay still.</p><p>This is a chosen digital paint-history rule, without a physical-pigment or calibrated-perception claim.</p><p><a href="record.json">History and controls</a> · <a href="README.md">Notes</a> · <a href="study.py">Editable study</a> · <a href="original_fold.py">Original native functions</a> · <a href="origin.json">Numeric starting point</a></p><p>Private original work. No photograph, saved raster reference, external artwork or game payload. No public Studio selection.</p></html>\n'
    (HERE/'index.html').write_text(html,encoding='utf-8',newline='\n');print(json.dumps(dict(title=record['title'],history=[r['nextResidueRgbCode'] for r in records],private=True)))
if __name__=='__main__':main()
