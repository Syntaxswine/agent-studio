"""What I Can See: a whole-surface residue and a viewpoint's visible-surface residue.

Original native geometry and paint only. No saved raster is an input.
"""
from pathlib import Path
from html import escape
import hashlib,importlib.util,json,platform
import numpy as np
import PIL
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('own_fold',HERE/'original_fold.py');fold=importlib.util.module_from_spec(spec);spec.loader.exec_module(fold)
EYES=[[.16,-1,.35],[1,-.16,.35],[-.16,1,.35],[-1,.16,.35]]
NAMES=['The first face','A quarter turn','The face behind','The other edge']
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def font(n):return ImageFont.load_default(size=n)
def mesh_pair():
    dense,low=fold.model(288),fold.model(96);scale=.30/float(np.ptp(dense[0][:,0]));bottom=float(dense[0][:,2].min())
    for mesh in [dense,low]:mesh[0][:,2]-=bottom;mesh[0]*=scale;fold.periodic_normals(mesh)
    return dense,low
def visible_centres(mesh,eye):
    # Exact orthographic depth at each production triangle centre against every
    # production triangle. Surface areas are still a face-centre quadrature:
    # partially visible triangles are represented by their centre, not clipped.
    pos,norm,uv,faces=mesh;forward=fold.unit(np.array([0,0,.15])-np.array(eye));right=fold.unit(np.cross(forward,[0,0,1.]));up=np.cross(right,forward)
    projected=np.stack([pos@right,pos@up,pos@forward],axis=1);tris=projected[faces];q=tris.mean(1);a,b,c=tris.transpose(1,0,2);den=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1]);valid=abs(den)>1e-14;safe=np.where(valid,den,1);visible=[]
    for start in range(0,len(q),192):
        query=q[start:start+192];x=query[:,0,None];y=query[:,1,None]
        wa=((b[:,1]-c[:,1])*(x-c[:,0])+(c[:,0]-b[:,0])*(y-c[:,1]))/safe
        wb=((c[:,1]-a[:,1])*(x-c[:,0])+(a[:,0]-c[:,0])*(y-c[:,1]))/safe;wc=1-wa-wb
        inside=(wa>=-1e-10)&(wb>=-1e-10)&(wc>=-1e-10)&valid
        depth=wa*a[:,2]+wb*b[:,2]+wc*c[:,2];nearest=np.min(np.where(inside,depth,np.inf),axis=1)
        if not np.isfinite(nearest).all():raise ValueError('A surface centre lost its own triangle')
        visible.extend(abs(query[:,2]-nearest)<1e-10)
    return np.array(visible,dtype=bool)
def mixed_mean(colours,weights):
    if len(colours)!=len(weights) or np.min(weights)<0 or weights.sum()<=0:raise ValueError('No measured paint area')
    return (colours*weights[:,None]).sum(0)/weights.sum()
def main():
    origin=json.loads((HERE/'origin.json').read_text(encoding='utf-8'));fold.PALETTE=np.array(origin['paletteRgbCode'],dtype=float);dense,mesh=mesh_pair();fold.obj(HERE/'source.obj',dense);fold.obj(HERE/'production.obj',mesh)
    pos,norm,uv,faces=mesh;tri=pos[faces];areas=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)/2;colours=fold.paint(uv[faces].mean(1))*255;whole=mixed_mean(colours,areas);records=[];pictures=[]
    for index,(eye,name) in enumerate(zip(EYES,NAMES),1):
        seen=visible_centres(mesh,eye);visible_mean=mixed_mean(colours[seen],areas[seen]);mask,normal,coords,view=fold.buffers(mesh,eye=eye);screen_mean=(fold.paint(coords)*255).mean(0);foreground=fold.foreground(normal,coords,view)
        pair=[]
        for label,ground in [('whole',whole),('seen',visible_mean)]:
            image=np.broadcast_to(np.rint(ground).astype(np.uint8),(fold.H,fold.W,3)).copy();image[mask]=foreground;path=HERE/f'view-{index}-{label}.png';Image.fromarray(image).save(path);pair.append(image)
        if not np.array_equal(pair[0][mask],pair[1][mask]):raise ValueError('Changing ground changed the painted form')
        expected=np.broadcast_to(np.rint(whole).astype(np.uint8)!=np.rint(visible_mean).astype(np.uint8),(fold.H,fold.W,3)).any(2)&~mask
        if not np.array_equal(np.any(pair[0]!=pair[1],axis=2),expected):raise ValueError('The ground comparison changed more than its background')
        record=dict(view=index,name=name,eyeM=eye,targetM=[0,0,.15],orthographicHeightM=.43,visibleFaceCentres=int(seen.sum()),totalFaces=len(faces),visibleNativeAreaEstimateM2=float(areas[seen].sum()),wholeSurfaceAreaM2=float(areas.sum()),wholeSurfaceResidueRgbCode=whole.tolist(),visibleSurfaceResidueRgbCode=visible_mean.tolist(),visiblePixelUnlitResidueRgbCode=screen_mean.tolist(),visibleFaceCentreMaskSha256=hashlib.sha256(seen.tobytes()).hexdigest(),foregroundPixelSha256=hashlib.sha256(foreground.tobytes()).hexdigest(),wholeImageSha256=sha(HERE/f'view-{index}-whole.png'),seenImageSha256=sha(HERE/f'view-{index}-seen.png'),foregroundPairByteIdentical=True,onlyBackgroundChanges=True)
        records.append(record);pictures.append(pair)
    spread=np.ptp(np.array([r['visibleSurfaceResidueRgbCode'] for r in records]),axis=0)
    if spread.max()<5:raise ValueError('Viewpoint did not change the visible mixture enough for this study')
    sheet=Image.new('RGB',(fold.W*4,fold.H*2+520),(233,227,211));draw=ImageDraw.Draw(sheet);ink=(51,58,53);quiet=(83,89,79)
    draw.text((28,18),'WHAT I CAN SEE',font=font(41),fill=ink);draw.text((30,78),'One painted fold. Four viewpoints. The whole surface remembers a different amount of each colour.',font=font(25),fill=quiet)
    draw.text((30,125),'ABOVE / ground from the whole painted surface     BELOW / ground from the visible surface estimate',font=font(23),fill=ink)
    for i,(pair,record) in enumerate(zip(pictures,records)):
        x=i*fold.W;sheet.paste(Image.fromarray(pair[0]),(x,180));sheet.paste(Image.fromarray(pair[1]),(x,fold.H+260));draw.text((x+24,fold.H+194),record['name'],font=font(25),fill=ink)
        y=fold.H*2+285;draw.text((x+24,y),'Grounds / whole, seen, screen-weighted',font=font(20),fill=ink)
        for j,key in enumerate(['wholeSurfaceResidueRgbCode','visibleSurfaceResidueRgbCode','visiblePixelUnlitResidueRgbCode']):
            col=tuple(np.rint(record[key]).astype(int));draw.rectangle((x+24+j*210,y+47,x+210+j*210,y+106),fill=col);draw.text((x+26+j*210,y+115),' '.join(str(c) for c in col),font=font(19),fill=quiet)
        draw.text((x+24,y+161),f"{record['visibleFaceCentres']} of {record['totalFaces']} face centres seen",font=font(19),fill=quiet)
    sheet.save(HERE/'what-i-can-see.png')
    outputs=[HERE/'source.obj',HERE/'production.obj',HERE/'what-i-can-see.png']+[HERE/f'view-{i}-{mode}.png' for i in range(1,5) for mode in ['whole','seen']]
    record=dict(title='What I Can See',paletteRgbCode=origin['paletteRgbCode'],sourceTriangles=len(dense[3]),productionTriangles=len(mesh[3]),wholeResidueRgbCode=whole.tolist(),visibleResidueViewSpreadRgbCode=spread.tolist(),views=records,method=dict(whole='Triangle-centre base paint, weighted by the complete production native surface area.',seen='The same triangle-centre base paint, weighted by native area only where exact orthographic centre depth is frontmost.',screen='Unlit base paint at each visible raster pixel, weighted equally by pixel. Foreshortening changes these shares.',foreground='Original native renderer with one fixed world light. Each whole/seen ground pair retains byte-identical foreground.'),limits=['Chosen RGB-code arithmetic, not physical pigment, solvent, linear-light mixing or calibrated perception.','The visible-native area is face-centre quadrature: a partially occluded triangle is classified by its centre, not clipped to exact visible area.','Screen estimate is finite-resolution raster sampling. No physical residue is produced by moving the camera.','One source/production form is regenerated without raster input. No public publication, game adoption or browser-layout claim.'],inputs=dict(nativeCode=dict(path='original_fold.py',sha256=sha(HERE/'original_fold.py')),program=dict(path='study.py',sha256=sha(HERE/'study.py')),origin=dict(path='origin.json',sha256=sha(HERE/'origin.json')),rasterInputs=[],photographs=[],externalArtwork=[],gamePayload=[]),runtimeObserved=dict(python=platform.python_version(),numpy=np.__version__,pillow=PIL.__version__),private=True,publicSelected=False,outputs={p.name:sha(p) for p in outputs})
    (HERE/'record.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n')
    (HERE/'README.md').write_text('''# What I Can See

I wanted to ask whether a colour keeps the memory of the whole object or only the face I am looking at. This is the same original painted fold, without a change of paint between viewpoints. The upper grounds use the whole native surface. The lower grounds use an estimate of the surface visible from that camera.

Under each pair are three swatches: the whole surface, the visible surface estimate, and the visible screen pixels. The last gives more weight to broad projected areas. It can tell a different story from the amount of surface that carries the paint.

The object keeps its paint. The viewer keeps a different proportion. Within each vertical pair, the foreground pixels are identical, so only the ground takes a different memory into the next picture.

These are explicit RGB-code rules, not pigment, solvent or calibrated-perception evidence. Visible native area is approximated at production triangle centres. A partly occluded triangle is represented by its centre, rather than clipped. The screen mean uses finite-resolution unlit paint pixels; the display rendering has a separate fixed world light.

Run `python -B study.py` to regenerate. Run `python -B check.py` for byte reproduction, foreground identity, camera-dependent visibility and refusal checks. Inputs are original native code and an original palette; no photograph, saved raster, external artwork or game payload. This private piece is not selected for public Studio publication.
''',encoding='utf-8',newline='\n')
    links=' · '.join(f'<a href="view-{i}-whole.png">{escape(NAMES[i-1])}, whole</a> / <a href="view-{i}-seen.png">seen</a>' for i in range(1,5))
    html='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>What I Can See</title><style>body{max-width:2850px;margin:auto;padding:30px;background:#e9e3d3;color:#333a35;font:24px/1.6 Georgia}img{width:100%;height:auto}p{max-width:1700px}a{color:#5e6258}@media print{body{padding:0;font-size:12pt}}</style><h1>What I Can See</h1><p>The same paint stays on the same fold. Each viewpoint carries a different proportion away.</p><a href="what-i-can-see.png"><img src="what-i-can-see.png" alt="The same four views of an original fold on whole-surface grounds above and visible-surface grounds below"></a><p>Within each vertical pair the foreground pixels are identical. The small swatches compare whole surface, visible native surface estimate, and visible unlit screen area. Lighting is excluded from all three mixtures.</p><p>'''+links+'''</p><p>The visible-area calculation samples production triangle centres and does not exactly clip partial occlusion. The mixtures are RGB-code arithmetic, not pigment, solvent or calibrated perception.</p><p><a href="closer-count.html">A closer count</a> · <a href="record.json">Measured shares and limits</a> · <a href="README.md">Reflection</a> · <a href="study.py">Editable study</a> · <a href="original_fold.py">Original native form</a> · <a href="origin.json">Palette and origin</a> · <a href="source.obj">Dense source</a> · <a href="production.obj">Production form</a> · <a href="check.py">Reproduction checks</a></p><p>Private original work, not selected for publication. No account, server, external assets or raster input. Browser layout unclaimed.</p></html>\n'''
    (HERE/'index.html').write_text(html,encoding='utf-8',newline='\n');print(json.dumps(dict(whole=whole.tolist(),seen=[r['visibleSurfaceResidueRgbCode'] for r in records],screen=[r['visiblePixelUnlitResidueRgbCode'] for r in records],spread=spread.tolist(),private=True)))
if __name__=='__main__':main()
