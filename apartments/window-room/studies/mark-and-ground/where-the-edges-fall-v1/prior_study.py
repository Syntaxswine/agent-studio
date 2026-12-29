"""An Uneven Edge: original authored broad stroke outlines on an original native fold."""
from pathlib import Path
import hashlib,importlib.util,json,platform
import numpy as np
import PIL
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent
def load(name,file):
    spec=importlib.util.spec_from_file_location(name,HERE/file);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
fold=load('own_functions','original_fold.py');form=load('own_new_form','native_form.py')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def font(n):return ImageFont.load_default(size=n)
def outline(stroke,variable):
    centres=np.array(stroke['centres'],dtype=float);widths=np.array(stroke['halfWidths'],dtype=float)
    if not variable:widths[:]=widths.mean()
    tangent=np.empty_like(centres);tangent[1:-1]=centres[2:]-centres[:-2];tangent[0]=centres[1]-centres[0];tangent[-1]=centres[-1]-centres[-2];normal=fold.unit(np.stack([-tangent[:,1],tangent[:,0]],axis=1))
    left=np.array(stroke['leftFactors']) if variable else np.ones(len(centres));right=np.array(stroke['rightFactors']) if variable else np.ones(len(centres));return np.concatenate([centres+normal*(widths*left)[:,None],(centres-normal*(widths*right)[:,None])[::-1]])
def painted_tile(strokes,palette,ground,variable=False,broken=False):
    image=Image.new('RGB',(512,512),tuple(int(v) for v in np.rint(ground)));svg=['<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512"><rect width="512" height="512" fill="rgb'+str(tuple(int(v) for v in np.rint(ground)))+'"/>'];gaps_union=np.zeros((512,512),dtype=bool);records=[]
    for index,stroke in enumerate(strokes):
        polygon=outline(stroke,variable);mask=Image.new('L',(512,512));d=ImageDraw.Draw(mask);colour=palette[stroke['paletteIndex']];copies=[];gap_paths=[]
        for dx in [-1,0,1]:
            for dy in [-1,0,1]:
                points=[((x+dx)*512,(y+dy)*512) for x,y in polygon];d.polygon(points,fill=255);copies.append(points)
        before=np.array(mask)>0
        if broken:
            for gap in stroke['gaps']:
                for dx in [-1,0,1]:
                    for dy in [-1,0,1]:
                        points=[((x+dx)*512,(y+dy)*512) for x,y in gap['points']];d.polygon(points,fill=0);gap_paths.append(points)
        after=np.array(mask)>0;gaps_union|=before&~after;alpha=np.rint(np.array(mask,dtype=float)*stroke['opacity']).astype(np.uint8);layer=Image.new('RGBA',image.size,tuple(int(v) for v in colour)+(0,));layer.putalpha(Image.fromarray(alpha));image=Image.alpha_composite(image.convert('RGBA'),layer).convert('RGB')
        svg.append(f'<defs><mask id="stroke-{index}" maskUnits="userSpaceOnUse" x="0" y="0" width="512" height="512">')
        for points in copies:svg.append('<polygon points="'+' '.join(f'{x:.6f},{y:.6f}' for x,y in points)+'" fill="white"/>')
        for points in gap_paths:svg.append('<polygon points="'+' '.join(f'{x:.6f},{y:.6f}' for x,y in points)+'" fill="black"/>')
        svg.append('</mask></defs><rect width="512" height="512" fill="rgb'+str(tuple(int(v) for v in colour))+'" opacity="'+str(stroke['opacity'])+'" mask="url(#stroke-'+str(index)+')"/>');records.append(dict(stroke=stroke['name'],outline=polygon.tolist(),coveredTilePixels=int(after.sum()),removedByBroadGapsPixels=int((before&~after).sum())))
    return image,'\n'.join(svg+['</svg>'])+'\n',gaps_union,records
def meshes():
    dense,low=form.model(288),form.model(96);scale=.30/float(np.ptp(dense[0][:,0]));bottom=float(dense[0][:,2].min())
    for mesh in [dense,low]:mesh[0][:,2]-=bottom;mesh[0]*=scale;fold.periodic_normals(mesh)
    return dense,low
def native_picture(mesh,tile,ground,eye):
    visible,n,uv,view=fold.buffers(mesh,eye=eye);coords=np.column_stack([uv[:,0]%1,(uv[:,1]+.5*uv[:,0])%1]);texture=np.array(tile,dtype=float)/255;paint=texture[np.floor(coords[:,1]*512).astype(int)%512,np.floor(coords[:,0]*512).astype(int)%512];light=np.maximum(0,n@fold.unit(np.array([-.5,-.7,1.])));reflection=np.maximum(0,n@fold.unit(np.array([.8,-.5,.3])))**18;colour=np.rint(np.clip(paint*(.65+.30*light)[:,None]+.055*reflection[:,None],0,1)*255).astype(np.uint8);image=np.broadcast_to(np.rint(ground).astype(np.uint8),(fold.H,fold.W,3)).copy();image[visible]=colour;return Image.fromarray(image),visible,colour
def main():
    origin=json.loads((HERE/'origin.json').read_text());strokes=json.loads((HERE/'strokes.json').read_text())['strokes'];palette=np.array(origin['paletteRgbCode'],dtype=float);ground=np.array(origin['rememberedResidueRgbCode'],dtype=float);dense,low=meshes();fold.obj(HERE/'source.obj',dense);fold.obj(HERE/'production.obj',low);tiles=[];trace=[];gap_mask=None
    stages=[('even','Even width',False,False),('uneven','Uneven width',True,False),('broken','Letting the ground through',True,True)]
    for key,label,variable,broken in stages:
        tile,svg,gaps,record=painted_tile(strokes,palette,ground,variable,broken);tile.save(HERE/f'skin-{key}.png');(HERE/f'skin-{key}.svg').write_text(svg,encoding='utf-8',newline='\n');tiles.append(tile);trace.append(dict(stage=key,marks=record));
        if broken:gap_mask=gaps
    changed=np.any(np.array(tiles[1])!=np.array(tiles[2]),axis=2)
    if np.any(changed&~gap_mask) or changed.sum()<500:raise ValueError('Broken coat changes escaped the original broad gap mask or were too small')
    pictures=[];foreground=[]
    for tile,(key,label,*_) in zip(tiles,stages):
        im,mask,colour=native_picture(low,tile,ground,[.16,-1,.35]);im.save(HERE/f'fold-{key}.png');pictures.append(im);foreground.append(dict(stage=key,visibleMaskSha256=hashlib.sha256(mask.tobytes()).hexdigest(),foregroundSha256=hashlib.sha256(colour.tobytes()).hexdigest()))
    back,_,_=native_picture(low,tiles[2],ground,[-.16,1,.35]);back.save(HERE/'fold-broken-back.png')
    if len({r['visibleMaskSha256'] for r in foreground})!=1:raise ValueError('The geometry/camera changed between coats')
    sheet=Image.new('RGB',(fold.W*3,fold.H+270),(232,225,208));d=ImageDraw.Draw(sheet);d.text((26,20),'AN UNEVEN EDGE',font=font(39),fill=(54,59,52));d.text((28,77),'The same fold and palette. Long authored marks change width, then leave broad gaps for earlier colour.',font=font(23),fill=(80,85,74))
    for i,(im,stage) in enumerate(zip(pictures,stages)):sheet.paste(im,(i*fold.W,140));d.text((i*fold.W+24,fold.H+163),stage[1],font=font(25),fill=(54,59,52))
    sheet.save(HERE/'an-uneven-edge.png')
    shoulder=[]
    for tile,(key,label,*_) in zip(tiles,stages):
        im,_,_=native_picture(low,tile,ground,[.8,-.55,.44]);im.save(HERE/f'shoulder-{key}.png');shoulder.append(im)
    turns=Image.new('RGB',(fold.W*3,fold.H+270),(232,225,208));draw=ImageDraw.Draw(turns);draw.text((26,20),'WHERE THE MARKS TURN',font=font(39),fill=(54,59,52));draw.text((28,77),'The same three coats from one oblique view. The mark directions stay on the form.',font=font(23),fill=(80,85,74))
    for i,(im,stage) in enumerate(zip(shoulder,stages)):turns.paste(im,(i*fold.W,140));draw.text((i*fold.W+24,fold.H+163),stage[1],font=font(25),fill=(54,59,52))
    turns.save(HERE/'where-the-marks-turn.png');contact=Image.new('RGB',(1536,690),(232,225,208));d=ImageDraw.Draw(contact);d.text((22,18),'ORIGINAL BROAD STROKE CHARTS / PERIODIC u,q /512px',font=font(27),fill=(54,59,52))
    for i,(tile,stage) in enumerate(zip(tiles,stages)):contact.paste(tile,(i*512,88));d.text((i*512+16,622),stage[1],font=font(23),fill=(54,59,52))
    contact.save(HERE/'stroke-charts.png');(HERE/'paint-trace.json').write_text(json.dumps(dict(profile='original-authored-variable-width-vector-strokes',stages=trace,brokenChangesPixels=int(changed.sum()),allBrokenChangesInsideBroadGapMask=True,pixelNoiseUsed=False),indent=2)+'\n',encoding='utf-8',newline='\n')
    outputs=[HERE/name for name in ['source.obj','production.obj','an-uneven-edge.png','stroke-charts.png','fold-broken-back.png','paint-trace.json','where-the-marks-turn.png','shoulder-even.png','shoulder-uneven.png','shoulder-broken.png']]+[HERE/f'{prefix}-{key}.{ext}' for key,*_ in stages for prefix,ext in [('skin','png'),('skin','svg'),('fold','png')]]
    record=dict(title='An Uneven Edge',sourceTriangles=len(dense[3]),productionTriangles=len(low[3]),sourceBounds=dict(min=dense[0].min(0).tolist(),max=dense[0].max(0).tolist()),productionBounds=dict(min=low[0].min(0).tolist(),max=low[0].max(0).tolist()),paletteRgbCode=origin['paletteRgbCode'],undercoatRgbCode=origin['rememberedResidueRgbCode'],strokeCount=len(strokes),stages=foreground,shoulderComparisonEyeM=[.8,-.55,.44],controls=dict(geometryCameraLightAndBackgroundFixed=True,paletteFixed=True,strokeDirectionPathsFixed=True,widthAndCoverageIntentionallyChange=True,brokenChangesConfinedToAuthoredGaps=True,noPixelNoise=True),method='Original authored periodic vector outlines with separate left/right widths. Broad gap masks remove a new coat so its prior layers remain. Native UV u,q wraps around the half-turn fold. All textures are generated in memory from these vectors; no saved raster is an input.',limits=['Chosen RGB-code alpha and illustrative shading, not physical pigment, solvent, optical or calibrated-perception evidence.','Width and covered paint area intentionally change; these are not equal-area or equal-paint-quantity controls.','The geometry is an original earlier fold held fixed, not a new manufacturing or source-silhouette guarantee.'],inputs={key:dict(path=name,sha256=sha(HERE/name)) for key,name in [('program','study.py'),('nativeForm','native_form.py'),('nativeFunctions','original_fold.py'),('origin','origin.json'),('strokes','strokes.json')]},outsideInputs=dict(rasterInputs=[],photographs=[],externalArtwork=[],gamePayload=[]),runtimeObserved=dict(python=platform.python_version(),numpy=np.__version__,pillow=PIL.__version__),private=True,publicSelected=False,outputs={p.name:sha(p) for p in outputs})
    (HERE/'record.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n')
    (HERE/'README.md').write_text('''# An Uneven Edge

The earlier fields had very smooth boundaries. I wanted a mark that carried a direction without making both its sides agree. I kept the fold, palette, camera, light and remembered neutral, and authored seven long paths with unequal widths on their two sides.

The first coat uses even width. The second lets each mark swell, narrow and lean. The third keeps the same uneven outlines but removes broad unequal notches of the new coat, leaving earlier colour present. The retained first draft was too parallel; several current marks cross the fold instead. Its invalid numeric SVG ground was also corrected before selection. There is no small pixel-noise layer. The marks and their gaps are editable vectors, not copied paint samples.

Width and covered paint area deliberately change, so this is a study of mark shape and layering, not an equal-quantity colour experiment. The undercoat is the recorded RGB-code residue from my earlier original work. Alpha compositing and illustrative light are digital art choices, not physical pigment or solvent behavior.

The original native fold stays fixed: dense13,824 triangles and simplified4,608, with their actual bounds recorded separately. No supplied photographs, outside artwork, saved raster inputs or game assets are used. The generated SVG/PNG charts are outputs of the authored vector data.

Open index.html directly. Run `python -B study.py` to regenerate or `python -B check.py` for saved-byte and layered-coverage controls. This is private original work, not selected for public Studio publication. Browser layout is unclaimed.
''',encoding='utf-8',newline='\n')
    (HERE/'index.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>An Uneven Edge</title><style>body{max-width:2200px;margin:auto;padding:28px;background:#e8e1d0;color:#363b34;font:24px/1.65 Georgia}img{width:100%;height:auto}p{max-width:1500px}a{color:#5b6155}.small{max-width:900px}@media print{body{font-size:12pt;padding:0}}</style><h1>An Uneven Edge</h1><p>A mark can keep its direction without making both sides agree.</p><a href="an-uneven-edge.png"><img src="an-uneven-edge.png" alt="One original fold with even-width long marks, asymmetrical varied-width marks, then broad gaps revealing earlier colour"></a><p>The same seven paths and palette cross the same fold. Width and coverage intentionally change. The last coat leaves broad openings for the layers underneath, without adding a small noise pattern.</p><a href="where-the-marks-turn.png"><img src="where-the-marks-turn.png" alt="The same three coats viewed across the shoulder of the original fold"></a><a href="stroke-charts.png"><img src="stroke-charts.png" alt="Three original editable vector stroke charts, showing even widths, uneven widths and broad gaps"></a><p><a href="fold-even.png">Even width</a> ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â· <a href="fold-uneven.png">Uneven width</a> ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â· <a href="fold-broken.png">The broken coat</a> ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â· <a href="fold-broken-back.png">The back of the broken coat</a></p><a href="fold-broken-back.png"><img class="small" src="fold-broken-back.png" alt="Back native view of the same broken coat"></a><a href="the-size-of-a-mark.png"><img src="the-size-of-a-mark.png" alt="Original vector marks repeated once, twice and four times on the unchanged native form"></a><p><a href="mark-scale.json">Mark-to-form ratio controls</a> Ã‚Â· <a href="mark_scale.py">Editable scale study</a></p><details><summary>Editable sources and controls</summary><p><a href="revisions/first-parallel-marks/review.html">Retained first parallel-mark draft</a> ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â· <a href="reflection.md">Direction, width and scale</a> · <a href="strokes.json">Authored paths, widths and gaps</a> ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â· <a href="skin-broken.svg">Broken-coat SVG</a> ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â· <a href="skin-uneven.svg">Uneven SVG</a> ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â· <a href="skin-even.svg">Even SVG</a> ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â· <a href="paint-trace.json">Coverage trace</a> ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â· <a href="record.json">Origin and measurements</a> ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â· <a href="README.md">Reflection</a> ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â· <a href="study.py">Editable program</a> ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â· <a href="native_form.py">Original native form</a> ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â· <a href="original_fold.py">Original native functions</a> ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â· <a href="source.obj">Dense source</a> ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â· <a href="production.obj">Simplified form</a> ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â· <a href="check.py">Reproduction check</a></p></details><p>Private original work, not selected for public Studio publication. RGB-code alpha and illustrative light are art rules, not physical pigment, solvent or calibrated-perception evidence. No photographs, saved raster inputs, outside artwork or game payload. No server/account required; browser layout unclaimed.</p></html>\n''',encoding='utf-8',newline='\n');print(json.dumps(dict(title=record['title'],strokeCount=len(strokes),brokenPixels=int(changed.sum()),sourceProduction=[len(dense[3]),len(low[3])],private=True)))
if __name__=='__main__':main()
