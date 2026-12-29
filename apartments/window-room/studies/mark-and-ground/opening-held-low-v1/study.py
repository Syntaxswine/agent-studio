"""Opening Held Low: an original native fold against two broad vector grounds."""
from pathlib import Path
import hashlib,importlib.util,json,platform
import numpy as np
import PIL
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('my_original_fold',HERE/'original_fold.py');fold=importlib.util.module_from_spec(spec);spec.loader.exec_module(fold)
PALETTE=np.array([[181,165,136],[138,144,151],[161,135,151],[216,199,161]],dtype=float)
GROUND=(214,206,186);COOL=(121,124,139);WARM=(174,148,112);LILAC=(153,137,154)

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def font(n):return ImageFont.load_default(size=n)

def ground(shift):
    W,H=fold.W,fold.H;im=Image.new('RGB',(W,H),GROUND);d=ImageDraw.Draw(im);svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="rgb{GROUND}"/>'];records=[]
    fields=[dict(name='long cool turn',colour=COOL,points=[(-80,920),(-55,480),(19,315),(56,147),(140,67),(230,120),(263,251),(395,349),(373,460),(503,710),(433,901)],shift=True),
        dict(name='broken ochre rise',colour=WARM,points=[(765,-55),(459,-30),(429,90),(473,231),(586,333),(603,436),(739,554),(775,926),(678,890),(602,726),(484,631),(442,528),(362,505),(316,390),(369,287),(341,140),(370,-35)],shift=False),
        dict(name='lilac foot',colour=LILAC,points=[(-70,883),(100,714),(203,698),(324,731),(486,663),(557,725),(608,898)],shift=False)]
    for field in fields:
        points=[(x+(shift if field['shift'] else 0),y) for x,y in field['points']];colour=field['colour'];d.polygon(points,fill=colour);svg.append('<polygon points="'+' '.join(f'{x},{y}' for x,y in points)+'" fill="rgb'+str(colour)+'"/>');records.append(dict(name=field['name'],colour=colour,points=points))
    # A few broad translucent scumbles keep the large fields dominant.
    # Each is an unequal hand-authored polygon, not evenly mixed pixel noise.
    scumbles=[dict(name='cool dry turn',colour=(166,163,166),alpha=58,shift=True,points=[(12,711),(65,555),(92,372),(118,245),(146,172),(168,164),(156,240),(128,374),(110,544),(66,673),(34,719)]),
        dict(name='ochre broken lift',colour=(206,183,147),alpha=78,shift=False,points=[(398,-40),(427,8),(429,103),(478,216),(492,301),(552,382),(570,423),(551,412),(518,387),(478,327),(459,244),(403,127),(399,54),(382,3)]),
        dict(name='violet foot skim',colour=(183,167,177),alpha=69,shift=False,points=[(84,803),(158,768),(203,757),(275,779),(331,767),(443,708),(481,712),(437,740),(372,779),(304,802),(237,789),(180,785),(111,820)])]
    for mark in scumbles:
        points=[(x+(shift if mark['shift'] else 0),y) for x,y in mark['points']];layer=Image.new('RGBA',im.size,(0,0,0,0));draw=ImageDraw.Draw(layer);draw.polygon(points,fill=(*mark['colour'],mark['alpha']));im=Image.alpha_composite(im.convert('RGBA'),layer).convert('RGB')
        svg.append('<polygon points="'+' '.join(f'{x},{y}' for x,y in points)+'" fill="rgb'+str(mark['colour'])+'" opacity="'+str(mark['alpha']/255)+'"/>');records.append(dict(name=mark['name'],colour=mark['colour'],alpha=mark['alpha'],points=points))
    bristles=[([(39,605),(88,487),(113,371),(135,277)],GROUND,3,True),([(58,631),(108,530),(145,441)],GROUND,2,True),([(473,173),(492,272),(536,349)],GROUND,4,False),([(496,205),(522,313)],GROUND,2,False),([(360,756),(402,744),(459,716)],GROUND,3,False)]
    d=ImageDraw.Draw(im)
    for points,colour,width,moves in bristles:
        points=[(x+(shift if moves else 0),y) for x,y in points];d.line(points,fill=colour,width=width);svg.append('<path d="M'+' L'.join(f'{x},{y}' for x,y in points)+'" fill="none" stroke="rgb'+str(colour)+'" stroke-width="'+str(width)+'"/>')
    return np.array(im),'\n'.join(svg+['</svg>'])+'\n',records

def main():
    dense=fold.model(288);low=fold.model(96);scale=.30/float(np.ptp(dense[0][:,0]));bottom=float(dense[0][:,2].min())
    for mesh in [dense,low]:mesh[0][:,2]-=bottom;mesh[0]*=scale
    geom=hashlib.sha256(np.asarray(low[0],dtype='<f8').tobytes()).hexdigest()
    # The UV closure welds one half-turn across the longitudinal seam.
    dense_grid=dense[0].reshape(289,25,3);low_grid=low[0].reshape(97,25,3)
    retained_error=float(np.max(np.abs(dense_grid[::3]-low_grid)))
    join_error=float(np.max(np.abs(low_grid[-1,:24]-np.roll(low_grid[0,:24],-12,axis=0))))
    tris=low[0][low[3]];volume=float(np.einsum('ij,ij->i',tris[:,0],np.cross(tris[:,1],tris[:,2])).sum()/6)
    if retained_error>1e-12 or join_error>1e-12 or volume<=0:raise ValueError('New fold retained samples, join or outward orientation failed')
    geometry_extra=dict(retainedSourceRowErrorM=retained_error,halfTurnJoinErrorM=join_error,signedVolumeM3=volume,maximumBoundsChangeM=float(np.max(np.abs(np.r_[dense[0].min(0),dense[0].max(0)]-np.r_[low[0].min(0),low[0].max(0)]))))
    (HERE/'geometry-check.json').write_text(json.dumps(geometry_extra,indent=2)+'\n',encoding='utf-8',newline='\n')
    seam=fold.periodic_normals(low);fold.PALETTE=PALETTE;visible,n,uv,view=fold.buffers(low);colour=fold.foreground(n,uv,view);versions=[];records=[]
    for name,shift in [('passing',0),('held-aside',160)]:
        bg,svg,fields=ground(shift);bg[visible]=colour;versions.append(bg);Image.fromarray(bg).save(HERE/(name+'.png'));(HERE/(name+'-ground.svg')).write_text(svg,encoding='utf-8',newline='\n')
        records.append(dict(name=name,coolFieldShiftPixels=shift,vectorFields=fields,foregroundSha256=hashlib.sha256(bg[visible].tobytes()).hexdigest(),imageSha256=sha(HERE/(name+'.png')),backgroundSvgSha256=sha(HERE/(name+'-ground.svg'))))
    if not np.array_equal(versions[0][visible],versions[1][visible]):raise ValueError('Foreground changed between contexts')
    if np.array_equal(versions[0],versions[1]):raise ValueError('Field shift had no effect')
    # This is a pixel-preservation control, not a perceptual brightness metric.
    test=versions[1].copy();inside=tuple(np.argwhere(visible)[0]);test[inside][0]^=1
    mutation_refused=not np.array_equal(versions[0][visible],test[visible])
    if not mutation_refused:raise ValueError('Changed foreground was not detected')
    fold.obj(HERE/'production.obj',low)
    sheet=Image.new('RGB',(fold.W*2,fold.H+200),(235,230,212));d=ImageDraw.Draw(sheet);d.text((28,18),'OPENING HELD LOW',font=font(38),fill=(54,60,54));d.text((30,70),'A wider asymmetric fold; broad fields pass behind the same new form.',font=font(23),fill=(74,79,71))
    for i,(record,image) in enumerate(zip(records,versions)):
        sheet.paste(Image.fromarray(image),(i*fold.W,110));d.text((i*fold.W+28,fold.H+132),'Field passing' if i==0 else 'Field held aside',font=font(24),fill=(54,60,54))
    sheet.save(HERE/'borrowed-edge.png')
    record=dict(title='Opening Held Low',kind='private original native fold / broad vector field study',selectedComposition='passing',
        geometry=dict(sourceTriangles=len(dense[3]),productionTriangles=len(low[3]),productionFraction=len(low[3])/len(dense[3]),productionVerticesSha256=geom,fictionalWidthM=.30,periodicNormalJoinError=seam),
        sourceCode=dict(path='original_fold.py',sha256=sha(HERE/'original_fold.py')),program=dict(path='study.py',sha256=sha(HERE/'study.py')),paletteRgb8=PALETTE.astype(int).tolist(),grounds=records,
        controls=dict(foregroundPixelsIdentical=True,colourImagesDiffer=True,changedForegroundPixelRefused=mutation_refused,geometryCameraLightFixed=True),
        limits=['Original digital geometry and vector paint; not physical pigment mixing, calibrated colour or simulated opal.','The matching edge is an artistic reading, not a measured equivalence of perceived colour.','New palette for this personal study only; no game material is changed.'],
        runtimeObserved=dict(python=platform.python_version(),numpy=np.__version__,pillow=PIL.__version__),photographInputs=[],rasterInputs=[],externalArtInputs=[],gameInputs=[],private=True,publicSelected=False,
        outputs={p.name:sha(p) for p in [HERE/n for n in ['passing.png','held-aside.png','borrowed-edge.png']]})
    (HERE/'record.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n')
    note='# Opening Held Low\n\nI wanted a large surrounding field to participate in the fold, rather than sit behind it. A cool grey stroke passes behind the metal; then the same stroke moves aside. The exact same painted fold pixels remain in both pictures.\n\nThis is a study of an edge I can lose and find through context. I kept the marks long, unequal and asymmetrical. In this second ground I let three broad translucent scumbles break the flat fields, with sparse long ground-revealing gaps. The large patches still carry the picture. The ochre field turns one way; the violet foot turns another. I am choosing the passing version as the piece and keeping the shifted one as a question beside it.\n\nThe thirty-centimetre width is fictional authoring scale, inherited from my own retained fold. This wider new native form has13824 source /4608 production triangles. Every third source row remains in production; the band width and half-turn trajectory are newly authored here. The camera and illustrative lighting stay fixed. No photographs, raster references, game data, physical pigment model or calibrated brightness claim are involved.\n\nRun `python -B study.py` with the versions in record.json. The vector grounds and original native functions are editable, and production.obj keeps the measured form. This study remains private and unselected for public Studio publication.\n'
    (HERE/'README.md').write_text(note,encoding='utf-8',newline='\n')
    html='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Opening Held Low</title><style>body{max-width:1450px;margin:auto;padding:26px;background:#ebe6d4;color:#363d35;font:21px/1.6 Georgia}img{width:100%;height:auto}.piece{max-width:690px}a{color:#5c6258}</style><h1>Opening Held Low</h1><p>A wider fold holds the opening lower; colour fields still take part in its edge.</p><a href="passing.png"><img class="piece" src="passing.png" alt="Original folded ring with long asymmetric ochre, cool grey and violet fields"></a><p>I am keeping this passing field as the piece. The field moves aside below; every visible fold pixel stays the same.</p><a href="borrowed-edge.png"><img src="borrowed-edge.png" alt="Same original folded ring pixels against two differently placed broad colour fields"></a><p><a href="held-aside.png">Shifted question</a> · <a href="passing-ground.svg">Passing vector ground</a> · <a href="held-aside-ground.svg">Shifted vector ground</a> · <a href="record.json">Controls and limits</a> · <a href="README.md">Notes</a> · <a href="study.py">Editable program</a> · <a href="original_fold.py">Original native functions</a> · <a href="production.obj">New30cm native form</a></p></html>\n'
    (HERE/'index.html').write_text(html,encoding='utf-8',newline='\n');print(json.dumps(dict(title=record['title'],source=len(dense[3]),production=len(low[3]),sameForeground=True,private=True)))
if __name__=='__main__':main()
