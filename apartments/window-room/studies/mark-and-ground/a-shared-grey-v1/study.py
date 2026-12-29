"""Private original colour-context study with a deliberately lossy grey operator."""
from pathlib import Path
import hashlib,importlib.util,json,platform
import numpy as np
import PIL
from PIL import Image,ImageDraw,ImageFont

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('original_private_fold_snapshot',HERE/'original_fold.py');fold=importlib.util.module_from_spec(spec);spec.loader.exec_module(fold)
GROUNDS=[('warm',(160,140,124)),('cool',(124,140,160)),('violet',(150,132,150))]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def grey(rgb):
    codes=rgb.astype(np.uint16)
    return ((codes[...,0]+2*codes[...,1]+codes[...,2])//4).astype(np.uint8)
def font(n):return ImageFont.load_default(size=n)

def main():
    dense=fold.model(288);low=fold.model(96);scale=.30/float(np.ptp(dense[0][:,0]));floor=float(dense[0][:,2].min())
    for mesh in [dense,low]:mesh[0][:,2]-=floor;mesh[0]*=scale
    geom=hashlib.sha256(np.asarray(low[0],dtype='<f8').tobytes()).hexdigest()
    if geom!='7cf4a9dfd752a739fa51da71b71ddb9bb973a74f30cfdf49535844b0df0c0acd':raise ValueError('Retained form changed')
    fold.periodic_normals(low);visible,n,uv,view=fold.buffers(low);foreground=fold.foreground(n,uv,view)
    versions=[];records=[]
    for name,colour in GROUNDS:
        im=np.broadcast_to(np.array(colour,dtype=np.uint8),(fold.H,fold.W,3)).copy();im[visible]=foreground
        Image.fromarray(im).save(HERE/(name+'.png'));versions.append(im)
        records.append(dict(name=name,groundRgb8=colour,greyNumerator=colour[0]+2*colour[1]+colour[2],greyCode=(colour[0]+2*colour[1]+colour[2])//4,foregroundSha256=hashlib.sha256(im[visible].tobytes()).hexdigest()))
    greys=[grey(im) for im in versions]
    if not all(np.array_equal(versions[0][visible],im[visible]) for im in versions[1:]):raise ValueError('Foreground changed')
    if not all(np.array_equal(greys[0],g) for g in greys[1:]):raise ValueError('Whole-image grey equality failed')
    if any(np.array_equal(versions[0],im) for im in versions[1:]):raise ValueError('Colour grounds did not differ')
    # The shadow of this control: changing one green code at the first exterior
    # pixel breaks the equality when it advances this operator's quantizer.
    outside=tuple(np.argwhere(~visible)[0]);bad=versions[1].copy();bad[outside][1]+=2
    if np.array_equal(grey(bad),greys[0]):raise ValueError('Grey equality fails to refuse a real mutation')
    Image.fromarray(greys[0]).save(HERE/'one-grey.png')
    # A separate authored composition uses broad opaque colour fields rather
    # than three uniform grounds. The exact grey control still discards them.
    fields=[dict(colourName='cool',points=[(-80,240),(78,200),(162,207),(281,340),(430,365),(760,292),(770,920),(-100,920)]),
        dict(colourName='violet',points=[(423,-70),(780,-60),(785,920),(643,888),(555,664),(567,541),(417,464),(348,421),(382,282),(351,156)])]
    bg=Image.new('RGB',(fold.W,fold.H),GROUNDS[0][1]);draw=ImageDraw.Draw(bg);cols=dict(GROUNDS)
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{fold.W}" height="{fold.H}"><rect width="{fold.W}" height="{fold.H}" fill="rgb{GROUNDS[0][1]}"/>']
    for field in fields:
        colour=cols[field['colourName']];draw.polygon(field['points'],fill=colour);svg.append('<polygon points="'+' '.join(f'{x},{y}' for x,y in field['points'])+'" fill="rgb'+str(colour)+'"/>')
    composed=np.array(bg);composed[visible]=foreground
    if not np.array_equal(grey(composed),greys[0]):raise ValueError('Composed field changed the whole-grey control')
    Image.fromarray(composed).save(HERE/'field.png');(HERE/'field-background.svg').write_text('\n'.join(svg+['</svg>'])+'\n',encoding='utf-8',newline='\n')
    W,H=fold.W,fold.H;sheet=Image.new('RGB',(W*3,H+205),(235,230,212));d=ImageDraw.Draw(sheet)
    d.text((30,16),'A SHARED GREY',font=font(38),fill=(54,60,54));d.text((32,70),'Three surrounding colours. The same ring pixels, and one deliberately simple grey score.',font=font(23),fill=(74,79,71))
    for i,((name,_),im) in enumerate(zip(GROUNDS,versions)):
        sheet.paste(Image.fromarray(im),(i*W,110));d.text((i*W+28,H+128),{'warm':'Warm ground','cool':'Cool ground','violet':'Violet ground'}[name],font=font(25),fill=(56,65,56))
    sheet.save(HERE/'a-shared-grey.png')
    outputs={p.name:sha(p) for p in sorted(HERE.glob('*.png'))}
    record=dict(title='A Shared Grey',kind='private original native geometry / colour-context study',
        geometry=dict(sourceTriangles=len(dense[3]),productionTriangles=len(low[3]),retainedProductionVerticesSha256=geom,fictionalAuthoredWidthM=.30),
        inputs=dict(originalSelfContainedCodeSnapshot=dict(path='original_fold.py',sha256=sha(HERE/'original_fold.py')),rasterImages=[],externalArt=[],privatePhotographs=[],gamePayloads=[]),
        controls=dict(operator='floor((R+2G+B)/4) on unsigned 8-bit code values',grounds=records,wholeGreyImagesByteIdentical=True,savedForegroundPixelsIdentical=True,colourImagesDiffer=True,onePixelMutationRefused=True,
            composedField=dict(points=fields,foregroundPixelsIdentical=True,wholeGreyImageAlsoIdentical=True,editableBackground='field-background.svg',backgroundSvgSha256=sha(HERE/'field-background.svg'),svgAntialiasingNotClaimedByteIdentical=True)),
        limits=['The chosen grey operator is an art control, not calibrated luminance, perception, pigment mixing or a claim of isoluminance.','Hue and context still matter to the colour picture; the arithmetic intentionally discards them.','Same retained native fold, palette, orthographic camera and illustrative light; no geometry or paint changed.'],
        runtimeObserved=dict(python=platform.python_version(),numpy=np.__version__,pillow=PIL.__version__),outputs=outputs,private=True,publicSelected=False,gameInput=False)
    (HERE/'record.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n')
    note='# A Shared Grey\n\nI wanted to see what a grey comparison throws away. Three grounds surround the same fold: warm, cool and violet. They each total564 under R+2G+B, so my deliberately simple conversion gives the whole three pictures the exact same grey pixels. Their colour pictures remain different.\n\nThis is not a claim that the grounds have the same perceived brightness. The formula is a chosen digital control, not calibrated luminance. What interests me is the gap: a comparison can say two things are equal because it has decided not to keep the part that differs.\n\nThe original folded tube stays at its fictional30cm width and one-third production complexity. Geometry, painted colour, camera and light remain fixed. The upper cool fold is where I look first; its relationship to each large surrounding field changes without another stroke on the object.\n\nRun `python -B study.py` with the recorded Python, NumPy and Pillow versions. `original_fold.py` is a self-contained snapshot of my own geometry/render functions with its old output-producing main removed. No raster reference, supplied photograph, external artwork or game data is used. This piece stays private.\n'
    (HERE/'README.md').write_text(note,encoding='utf-8',newline='\n')
    html='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>A Shared Grey</title><style>body{max-width:2100px;margin:auto;padding:25px;background:#ebe6d4;color:#363d35;font:21px/1.6 Georgia}img{width:100%;height:auto}.grey{max-width:690px}a{color:#5c6258}</style><h1>A Shared Grey</h1><p>Three colour grounds; one lossy arithmetic description.</p><a href="a-shared-grey.png"><img src="a-shared-grey.png" alt="Warm, cool and violet grounds surrounding an identical original folded ring"></a><p>R+2G+B is564 in all three grounds. Under floor((R+2G+B)/4), the entire images become this one identical grey picture. That does not make their colour experience equal, or establish calibrated brightness.</p><a href="one-grey.png"><img class="grey" src="one-grey.png" alt="One common grey conversion for all three colour images"></a><p><a href="warm.png">Warm</a> · <a href="cool.png">Cool</a> · <a href="violet.png">Violet</a> · <a href="record.json">Controls and limits</a> · <a href="README.md">Notes</a> · <a href="study.py">Editable program</a> · <a href="original_fold.py">Original native geometry/render functions</a></p></html>\n'
    insertion='<h2>One ground, three broad fields</h2><a href="field.png"><img class="grey" src="field.png" alt="Original ring surrounded by broad asymmetric warm, cool and violet fields"></a><p>The same common grey image also comes from this composition. Its coloured divisions disappear under the chosen arithmetic. <a href="field-background.svg">Editable original background SVG</a>.</p>'
    html=html.replace('<p><a href="warm.png">',insertion+'<p><a href="warm.png">')
    (HERE/'index.html').write_text(html,encoding='utf-8',newline='\n')
    print(json.dumps(dict(title=record['title'],identicalWholeGreyImages=True,identicalForeground=True,grounds=records,private=True)))
if __name__=='__main__':main()
