"""One original native ring and paint field; only the surrounding RGB ground changes."""
from pathlib import Path
import hashlib,importlib.util,json
import numpy as np
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('own_fixed_turn_for_blue',HERE/'fold_basis.py');turn=importlib.util.module_from_spec(spec);spec.loader.exec_module(turn)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    controls=json.loads((HERE/'grounds.json').read_text());provenance=json.loads((HERE/'provenance.json').read_text())
    base=turn.basis.model(288);scale=.24/float(np.ptp(base[0][:,0]));bottom=float(base[0][:,2].min())
    dense,_=turn.altered(288,.14,scale,bottom,.035);low,_=turn.altered(96,.14,scale,bottom,.035)
    for name,mesh,oldhash in [('source',dense,provenance['oldSourceObjSha256']),('production',low,provenance['oldProductionObjSha256'])]:
        turn.obj(HERE/(name+'.obj'),mesh);assert sha(HERE/(name+'.obj'))==oldhash
    coat,_=turn.art.undercoat();coat.save(HERE/'undercoat-regenerated.png')
    mean=np.array(coat,float).mean((0,1));assert np.rint(mean).astype(int).tolist()==controls['grounds'][0]['rgb']
    (HERE/'materials.mtl').write_text('newmtl own-undercoat\nKd 1 1 1\nillum 2\nmap_Kd undercoat-regenerated.png\n',encoding='utf-8',newline='\n')
    regions=turn.art.mask(json.loads((HERE/'glaze.json').read_text())['periodicChartPolygons'])
    W,H=turn.art.fold.W,turn.art.fold.H;pictures=[];poses=[]
    for pose in controls['poses']:
        visible,n,uv,view=turn.art.fold.buffers(low,eye=pose['eye']);colour,stats,_=turn.art.shade(n,uv,view,coat,regions,True)
        row=[];viewrecords=[];reference=None
        Image.fromarray(visible.astype(np.uint8)*255).save(HERE/(pose['id']+'-silhouette.png'))
        for ground in controls['grounds']:
            image=np.broadcast_to(np.array(ground['rgb'],np.uint8),(H,W,3)).copy();image[visible]=colour
            if reference is None:reference=image[visible].copy()
            assert np.array_equal(reference,image[visible])
            assert np.all(image[~visible]==np.array(ground['rgb']))
            im=Image.fromarray(image);name=pose['id']+'-'+ground['id']+'.png';im.save(HERE/name);row.append(im)
            viewrecords.append(dict(groundId=ground['id'],image=name,imageSha256=sha(HERE/name),foregroundRgbSha256=hashlib.sha256(image[visible].tobytes()).hexdigest(),foregroundPixels=int(visible.sum()),maximumForegroundRgbDelta=0))
        composed=controls['selectedComposedGround'];field=Image.new('RGB',(W,H),tuple(composed['baseRgb']));brush=ImageDraw.Draw(field)
        for patch in composed['polygons']:brush.polygon([(u*W,v*H) for u,v in patch['points']],fill=tuple(patch['rgb']))
        image=np.array(field);image[visible]=colour;assert np.array_equal(reference,image[visible])
        kept=Image.fromarray(image);name=pose['id']+'-kept.png';kept.save(HERE/name)
        viewrecords.append(dict(groundId='kept',image=name,imageSha256=sha(HERE/name),foregroundRgbSha256=hashlib.sha256(image[visible].tobytes()).hexdigest(),foregroundPixels=int(visible.sum()),maximumForegroundRgbDelta=0))
        pictures.append(row);poses.append(dict(pose=pose,glazeStats=stats,oneIdenticalNativeMaskAndForegroundAcrossGrounds=True,views=viewrecords))
    sheet=Image.new('RGB',(W*3,H*3+330),(232,225,208));draw=ImageDraw.Draw(sheet)
    draw.text((26,20),'A ROOM FOR BLUE',font=turn.art.font(38),fill=(54,59,52))
    draw.text((28,77),'One form, one painted coat, one light. Only the broad surrounding ground changes.',font=turn.art.font(24),fill=(80,85,74))
    for col,ground in enumerate(controls['grounds']):
        draw.text((col*W+22,132),ground['label'],font=turn.art.font(24),fill=(54,59,52))
        for row,images in enumerate(pictures):sheet.paste(images[col],(col*W,180+row*H))
    sheet.save(HERE/'a-room-for-blue.png')
    hero=Image.new('RGB',(W*3,H+230),(232,225,208));draw=ImageDraw.Draw(hero)
    draw.text((26,20),'ONE BLUE / THREE ROOMS',font=turn.art.font(36),fill=(54,59,52))
    draw.text((28,77),'The same object pixels in each panel. The light and the painted blue do not change.',font=turn.art.font(23),fill=(80,85,74))
    for i,im in enumerate(pictures[1]):hero.paste(im,(i*W,150))
    hero.save(HERE/'one-blue-three-rooms.png')
    draft=json.loads((HERE/'draft-comparison-identities.json').read_text())
    for item in draft['ownUniformDrafts']:assert sha(HERE/item['path'])==item['sha256']
    (HERE/'composed-ground.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 1 1" preserveAspectRatio="none"><rect width="1" height="1" fill="rgb('+','.join(map(str,controls['selectedComposedGround']['baseRgb']))+')"/>'+''.join('<polygon points="'+' '.join(str(u)+','+str(v) for u,v in patch['points'])+'" fill="rgb('+','.join(map(str,patch['rgb']))+')"/>' for patch in controls['selectedComposedGround']['polygons'])+'</svg>\n',encoding='utf-8',newline='\n')
    record=dict(title='A Room for Blue',private=True,publicSelected=False,geometryChanged=False,undercoatRegeneratedFromOwnVectors=True,paintLightAndViewFixedPerPose=True,objectPixelsIdenticalAcrossGrounds=True,composedGround=controls['selectedComposedGround'],nineUniformDraftsByteIdentical=True,bodyOrManufacturingClaim=False,
                sourceTriangles=len(dense[3]),productionTriangles=len(low[3]),sourceObjExactlyPriorSelection=True,productionObjExactlyPriorSelection=True,
                originalCoatMeanRgbCode=mean.tolist(),roundedRememberedGroundRgb=np.rint(mean).astype(int).tolist(),
                grounds=[dict(**g,weightedRgbCodeBrightness=float(np.dot(np.array(g['rgb']),[.2126,.7152,.0722]))) for g in controls['grounds']],
                poses=poses,limits=['The grounds are uniform RGB fields, not physical rooms, reflected illumination or a calibrated display.','Equal object pixels are an encoding fact; changes in their appearance are a personal visual observation, not a measured human response.','The remembered ground is an arithmetic chart-pixel mean, not physical waste paint or surface-area/pigment weighting.','OBJ/MTL includes the own diffuse undercoat only. The chosen nonphysical view glaze is retained in Python; no physical optical or fabrication claim.','No saved raster/photo, outside artwork, game source, stock material or remote input is used.'])
    (HERE/'record.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(dict(result='pass',nativeViews=12,unchangedSourceAndProductionObj=True,foregroundRgbDelta=0,backgrounds=4,sourceTriangles=len(dense[3]),productionTriangles=len(low[3]))))
if __name__=='__main__':main()
