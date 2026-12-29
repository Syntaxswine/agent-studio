"""Private mark/form ratio comparison; regenerate original vectors, not saved raster input."""
from pathlib import Path
import hashlib,importlib.util,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('own_study',HERE/'study.py');study=importlib.util.module_from_spec(spec);spec.loader.exec_module(study)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    origin=json.loads((HERE/'origin.json').read_text());strokes=json.loads((HERE/'strokes.json').read_text())['strokes'];palette=np.array(origin['paletteRgbCode'],float);ground=np.array(origin['rememberedResidueRgbCode'],float);_,mesh=study.meshes();tile,_,_,_=study.painted_tile(strokes,palette,ground,True,True);pictures=[];records=[];position_hash=hashlib.sha256(mesh[0].tobytes()).hexdigest();base_mask=None
    for repeat in [1,2,4]:
        # UV ratios change; no position, normal, face, camera or light changes.
        changed=[mesh[0],mesh[1],mesh[2]*repeat,mesh[3]];im,mask,colours=study.native_picture(changed,tile,ground,[.16,-1,.35]);im.save(HERE/f'mark-repeat-{repeat}.png');pictures.append(im)
        if base_mask is None:base_mask=mask
        if not np.array_equal(mask,base_mask) or hashlib.sha256(changed[0].tobytes()).hexdigest()!=position_hash:raise ValueError('Mark repetition altered form or camera')
        if repeat==1 and (HERE/'mark-repeat-1.png').read_bytes()!=(HERE/'fold-broken.png').read_bytes():raise ValueError('One-chart control changed the selected coat')
        records.append(dict(repeatsPerChartAxis=repeat,mathematicalWholeChartCopies=repeat**2,authoredMarksPerWholeChart=len(strokes)*repeat**2,geometryPositionsSha256=position_hash,visibleMaskSha256=hashlib.sha256(mask.tobytes()).hexdigest(),imageSha256=sha(HERE/f'mark-repeat-{repeat}.png')))
    sheet=Image.new('RGB',(study.fold.W*3,study.fold.H+270),(232,225,208));d=ImageDraw.Draw(sheet);font=lambda n:ImageFont.load_default(size=n);d.text((26,20),'THE SIZE OF A MARK',font=font(39),fill=(54,59,52));d.text((28,77),'The same form, palette and authored coat. Only the texture-to-form ratio changes.',font=font(23),fill=(80,85,74))
    for i,(im,repeat) in enumerate(zip(pictures,[1,2,4])):sheet.paste(im,(i*study.fold.W,140));d.text((i*study.fold.W+24,study.fold.H+163),f'{repeat} chart repeat'+('' if repeat==1 else 's')+' per axis',font=font(25),fill=(54,59,52))
    sheet.save(HERE/'the-size-of-a-mark.png');result=dict(title='The Size of a Mark',geometryPositionsFixed=True,geometryNormalsAndFacesFixed=True,cameraLightPaletteAndVectorRecipeFixed=True,uvRepetitionIntentionallyChanges=True,oneChartControlByteIdenticalToSelectedCoat=True,views=records,inputs={name:sha(HERE/name) for name in ['mark_scale.py','study.py','native_form.py','original_fold.py','origin.json','strokes.json']},outputs={name:sha(HERE/name) for name in ['the-size-of-a-mark.png','mark-repeat-1.png','mark-repeat-2.png','mark-repeat-4.png']},limits=['Chart-copy counts describe the authored periodic pattern, not a measured physical brush count or equal paint quantity.','RGB-code/illustrative rendering, not physical pigment, perception, body-touch or manufacturing evidence.'],private=True,publicSelected=False)
    (HERE/'mark-scale.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps(dict(result='pass',fixedPositionHash=position_hash,oneChartControlByteIdentical=True,repeats=[1,2,4],private=True)))
if __name__=='__main__':main()
