"""What I Used Most: same four paint colours, different measured surface shares."""
from pathlib import Path
import hashlib,importlib.util,json,platform
import numpy as np
import PIL
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('own_fold',HERE/'original_fold.py');fold=importlib.util.module_from_spec(spec);spec.loader.exec_module(fold)
PERMUTATIONS=[[0,1,2,3],[3,0,1,2],[2,3,0,1],[1,2,3,0]]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def font(n):return ImageFont.load_default(size=n)
def fixed_palette(rows,original):
    if len(rows)!=4 or {tuple(r) for r in rows}!={tuple(r) for r in original}:raise ValueError('The same four colours must remain in use')
def main():
    origin=json.loads((HERE/'origin.json').read_text(encoding='utf-8'));palette=np.array(origin['paletteRgbCode'],dtype=float);dense=fold.model(288);low=fold.model(96);factor=.30/float(np.ptp(dense[0][:,0]));bottom=float(dense[0][:,2].min())
    for mesh in [dense,low]:mesh[0][:,2]-=bottom;mesh[0]*=factor;fold.periodic_normals(mesh)
    fold.obj(HERE/'source.obj',dense);fold.obj(HERE/'production.obj',low);visible,normal,uv,view=fold.buffers(low);p,n,coords,faces=low;tri=p[faces];areas=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)/2;centres=coords[faces].mean(1);records=[];pictures=[];area_fraction=[]
    for canvas,permutation in enumerate(PERMUTATIONS,1):
        paint=palette[permutation];fixed_palette(paint.tolist(),palette.tolist());fold.PALETTE=paint;face_colours=fold.paint(centres)*255;weights=np.array([areas[np.all(abs(face_colours-c)<1e-9,axis=1)].sum()/areas.sum() for c in paint]);residue=np.sum(areas[:,None]*face_colours,axis=0)/areas.sum()
        if abs(weights.sum()-1)>1e-12 or np.max(abs(weights@paint-residue))>1e-9:raise ValueError('Actual painted surface is not accounted for')
        colour_weights=np.zeros(4)
        for role,index in enumerate(permutation):colour_weights[index]=weights[role]
        im=np.broadcast_to(np.rint(residue).astype(np.uint8),(fold.H,fold.W,3)).copy();im[visible]=fold.foreground(normal,uv,view);path=HERE/f'canvas-{canvas}.png';Image.fromarray(im).save(path);pictures.append(Image.fromarray(im));area_fraction.append(colour_weights)
        records.append(dict(canvas=canvas,permutation=permutation,paintedPaletteRgbCode=paint.astype(int).tolist(),paletteRoleAreaFractions=weights.tolist(),originalColourAreaFractions=colour_weights.tolist(),residueRgbCode=residue.tolist(),imageSha256=sha(path)))
    if max(np.max(abs(area_fraction[0]-w)) for w in area_fraction[1:])<=.1:raise ValueError('The allocation did not materially change')
    equal=np.mean(palette,axis=0);spread=np.ptp(np.array([r['residueRgbCode'] for r in records]),axis=0)
    if spread.max()<20:raise ValueError('Area-weighted residue variation too small for this study')
    sheet=Image.new('RGB',(fold.W*4,fold.H+390),(235,230,212));d=ImageDraw.Draw(sheet);d.text((30,18),'WHAT I USED MOST',font=font(39),fill=(54,60,54));d.text((32,75),'The same four colours and the same form. Changing their surface shares changes the colour left behind.',font=font(23),fill=(74,79,71))
    for i,(im,record) in enumerate(zip(pictures,records)):
        x=i*fold.W;sheet.paste(im,(x,120));d.text((x+24,fold.H+139),f"Canvas {i+1} / ground from this surface",font=font(23),fill=(54,60,54));position=x+24
        for colour,fraction in zip(palette,record['originalColourAreaFractions']):
            width=(fold.W-48)*fraction;d.rectangle((position,fold.H+188,position+width,fold.H+232),fill=tuple(colour.astype(int)));position+=width
        text=' / '.join(f"{n} {100*w:.1f}%" for n,w in zip(origin['paletteNames'],record['originalColourAreaFractions']));d.text((x+24,fold.H+249),text,font=font(15),fill=(74,79,71));d.rectangle((x+24,fold.H+294,x+140,fold.H+336),fill=tuple(np.rint(equal).astype(int)));d.text((x+158,fold.H+299),'equal-share control stays the same',font=font(18),fill=(74,79,71))
    sheet.save(HERE/'what-i-used-most.png');files=[HERE/f'canvas-{i}.png' for i in range(1,5)]+[HERE/'what-i-used-most.png',HERE/'source.obj',HERE/'production.obj'];record=dict(title=origin['title'],geometry=dict(sourceTriangles=len(dense[3]),productionTriangles=len(low[3]),sourceBounds=dict(min=dense[0].min(0).tolist(),max=dense[0].max(0).tolist()),productionBounds=dict(min=low[0].min(0).tolist(),max=low[0].max(0).tolist()),productionVerticesSha256=hashlib.sha256(np.asarray(low[0],dtype='<f8').tobytes()).hexdigest(),widthSourceM=.30),originalPaletteRgbCode=palette.astype(int).tolist(),paletteNames=origin['paletteNames'],canvases=records,equalShareControlRgbCode=equal.tolist(),weightedResidueSpreadRgbCode=spread.tolist(),controls=dict(sameFourColours=True,geometryCameraLightFixed=True,allocationChanges=True,equalShareMeanInvariant=True,groundFromActualAreaWeightedPaint=True),method='Paint at production face centres weighted by actual native triangle area. Same four RGB-code colours, permuted across unchanged broad fields; the resulting mean is each canvas ground.',limits=['Chosen RGB-code arithmetic, not physical pigment, solvent, linear-light mixing or calibrated perception.','Face-centre sampling approximates painted areas where field boundaries cross triangles. The residue is independent of camera and illustrative lighting.','The same form/UV/camera/light stays fixed. Foreground pixels intentionally change with colour allocation.'],inputs=dict(nativeCode=dict(path='original_fold.py',sha256=sha(HERE/'original_fold.py')),program=dict(path='study.py',sha256=sha(HERE/'study.py')),origin=dict(path='origin.json',sha256=sha(HERE/'origin.json')),rasterInputs=[],photographs=[],externalArtwork=[],gamePayload=[]),runtimeObserved=dict(python=platform.python_version(),numpy=np.__version__,pillow=PIL.__version__),private=True,publicSelected=False,outputs={p.name:sha(p) for p in files})
    (HERE/'record.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n')
    (HERE/'README.md').write_text('''# What I Used Most

I wanted to keep the set of colours fixed and let their proportions do the work. The four versions use the same ochre, blue, violet and cream on the same fold, with each colour taking a different part of its surface. Each version leaves a different ground, even though no new paint colour is introduced.

The bar under each image follows the actual production surface-area sample. The small equal-share swatch is a counterfactual: it stays the same in every panel. My digital residue changes because of what occupies the surface, not because the list of colours changed.

I like that the neutral can keep a record of emphasis. What I used most gets to remain.

This is original private native work, with no photograph, raster reference, external artwork or game payload. The colour mixture is explicitly RGB-code arithmetic, not pigment, solvent or calibrated perception. Face-centre sampling approximates the boundaries of the painted areas.

Run `python -B study.py`, or `python -B check.py` to reproduce the saved files and controls. Exact dependency versions are recorded in record.json. Open index.html directly to review; no account, server or build is needed. This piece is not selected for public Studio publication.
''',encoding='utf-8',newline='\n')
    (HERE/'index.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>What I Used Most</title><style>body{max-width:2850px;margin:auto;padding:28px;background:#ebe6d4;color:#363d35;font:24px/1.6 Georgia}img{width:100%;height:auto}a{color:#5c6258}p{max-width:1550px}</style><h1>What I Used Most</h1><p>The same four colours. A different emphasis. A different colour left behind.</p><a href="what-i-used-most.png"><img src="what-i-used-most.png" alt="Four versions of my original fold with the same paint colours in different surface proportions, on their resulting digital residues"></a><p>The bars show the surface-area shares of ochre, blue, violet and cream. The small equal-share control swatch is identical across the four canvases. The shape, camera and illustrative light remain fixed.</p><p><a href="canvas-1.png">Canvas 1</a> · <a href="canvas-2.png">Canvas 2</a> · <a href="canvas-3.png">Canvas 3</a> · <a href="canvas-4.png">Canvas 4</a></p><p>This digital residue uses paint sampled at production face centres and weighted by native triangle area. It is a chosen RGB-code rule, not physical-pigment or calibrated-perception evidence.</p><p><a href="record.json">Proportions and controls</a> · <a href="README.md">Notes</a> · <a href="study.py">Editable study</a> · <a href="original_fold.py">Original native functions</a> · <a href="source.obj">Dense source</a> · <a href="production.obj">Production form</a> · <a href="origin.json">Original palette</a> · <a href="check.py">Reproduction checks</a></p><p>Private original work, unselected for public Studio publication. No photographs, saved raster input, external artwork or game payload. Browser layout is unclaimed.</p></html>\n''',encoding='utf-8',newline='\n');print(json.dumps(dict(title=origin['title'],weightedResidues=[r['residueRgbCode'] for r in records],equalShareControl=equal.tolist(),spread=spread.tolist(),private=True)))
if __name__=='__main__':main()
