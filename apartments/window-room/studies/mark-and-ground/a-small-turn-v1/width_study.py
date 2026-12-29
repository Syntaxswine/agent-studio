"""The Width We Carry: original surface arc-width study on my unchanged fold."""
from pathlib import Path
from html import escape
import hashlib,importlib.util,json,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('own_prior_marks',HERE/'prior_study.py');prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def font(n):return ImageFont.load_default(size=n)
def surface(u,q):
    u,q=np.broadcast_arrays(np.asarray(u,float),np.asarray(q,float));t=2*np.pi*u;p=2*np.pi*(q-.5*u)
    radius=1+.10*np.cos(2*t)-.08*np.sin(3*t+.5);width=.24*(1+.45*np.sin(t+1.7)+.18*np.sin(3*t)-.17*np.sin(2*t));twist=.5*t+.55*np.sin(t-.7)+.22*np.sin(2*t);thickness=.045*(1+.4*np.cos(t+1))
    radial=width*np.cos(p)*np.cos(twist)-thickness*np.sin(p)*np.sin(twist);axial=width*np.cos(p)*np.sin(twist)+thickness*np.sin(p)*np.cos(twist);band=radius+radial;x=band*np.cos(t)*.92;z=band*np.sin(t)*.98+.08*np.sin(2*t);y=axial+.26*np.sin(2*t+1.2)+.15*np.sin(3*t-.4);a=np.deg2rad(16);pos=np.stack([x,y*np.cos(a)-z*np.sin(a),y*np.sin(a)+z*np.cos(a)],axis=-1)
    raw=prior.form.model(288)[0] if not hasattr(surface,'scale') else None
    if raw is not None:surface.scale=.30/float(np.ptp(raw[:,0]));surface.bottom=float(raw[:,2].min())
    pos[...,2]-=surface.bottom;return pos*surface.scale
def jacobian(c):
    d=1e-5;return np.column_stack([(surface(*(c+[d,0]))-surface(*(c-[d,0])))/(2*d),(surface(*(c+[0,d]))-surface(*(c-[0,d])))/(2*d)])
def arc(c,direction,amount,samples=128):
    t=np.linspace(0,amount,samples+1);ps=surface(c[0]+t*direction[0],c[1]+t*direction[1]);return float(np.linalg.norm(np.diff(ps,axis=0),axis=1).sum())
def offset(c,direction,target):
    lo,hi=0.,.01
    while arc(c,direction,hi)<target:
        hi*=2
        if hi>2:raise ValueError('Width bracket escaped authored chart')
    for _ in range(36):
        mid=(lo+hi)/2
        if arc(c,direction,mid)<target:lo=mid
        else:hi=mid
    return (lo+hi)/2
def ribbon_data():
    u=np.linspace(.045,.875,80);q=.68+.065*np.sin(2*np.pi*(u-.1));centres=np.column_stack([u,q]);tangents=np.column_stack([np.ones(len(u)),.065*2*np.pi*np.cos(2*np.pi*(u-.1))]);normals=[];pairs=[];orth=[];half=.006
    for c,t in zip(centres,tangents):
        J=jacobian(c);g=J.T@J;gt=g@t;n=np.array([-gt[1],gt[0]]);n/=np.linalg.norm(n);normal=J@n;tangent=J@t;orth.append(abs(float(normal@tangent))/(np.linalg.norm(normal)*np.linalg.norm(tangent)));normals.append(n);pairs.append([offset(c,n,half),offset(c,-n,half)])
    normals=np.array(normals);pairs=np.array(pairs);fixed=float(np.mean(pairs[len(pairs)//2]));metric_left=centres+normals*pairs[:,0,None];metric_right=centres-normals*pairs[:,1,None];chart_left=centres+normals*fixed;chart_right=centres-normals*fixed;measure=[]
    for i,(c,n,pair) in enumerate(zip(centres,normals,pairs)):
        measured=arc(c,n,pair[0],512)+arc(c,-n,pair[1],512);control=arc(c,n,fixed,512)+arc(c,-n,fixed,512);measure.append(dict(station=i,u=float(c[0]),q=float(c[1]),fixedChartFullWidthM=control,surfaceArcFullWidthM=measured,leftChartOffset=float(pair[0]),rightChartOffset=float(pair[1])))
    return dict(centres=centres,tangents=tangents,normals=normals,metric=np.concatenate([metric_left,metric_right[::-1]]),chart=np.concatenate([chart_left,chart_right[::-1]]),targetFullWidthM=2*half,fixedChartHalfSpan=fixed,measurements=measure,maxCentreOrthogonalityError=float(max(orth)))
def coat(base,polygon):
    mask=Image.new('L',base.size);d=ImageDraw.Draw(mask)
    for du in [-1,0,1]:
        for dq in [-1,0,1]:d.polygon([((u+du)*512,(q+dq)*512) for u,q in polygon],fill=255)
    alpha=Image.fromarray(np.rint(np.array(mask)*.82).astype(np.uint8));layer=Image.new('RGBA',base.size,(95,132,153,0));layer.putalpha(alpha);return Image.alpha_composite(base.convert('RGBA'),layer).convert('RGB'),mask
def chart_svg(base_svg,polygon):
    shapes=[]
    for du in [-1,0,1]:
        for dq in [-1,0,1]:shapes.append('<polygon points="'+' '.join(f'{(u+du)*512:.6f},{(q+dq)*512:.6f}' for u,q in polygon)+'" fill="#5f8499" opacity=".82"/>')
    return base_svg.replace('</svg>','\n'.join(shapes)+'\n</svg>')
def main():
    origin=json.loads((HERE/'origin.json').read_text());strokes=json.loads((HERE/'strokes.json').read_text())['strokes'];palette=np.array(origin['paletteRgbCode'],float);ground=np.array(origin['rememberedResidueRgbCode'],float);dense,mesh=prior.meshes();data=ribbon_data();base,base_svg,_,_=prior.painted_tile(strokes,palette,ground,True,True);pictures=[];reports=[]
    # Analytic continuation must agree with the original dense authored samples.
    uv=dense[2];exact=surface(uv[:,0],uv[:,1]+.5*uv[:,0]);agreement=float(np.max(abs(exact-dense[0])));assert agreement<1e-14
    for key in ['chart','metric']:
        tile,mask=coat(base,data[key]);tile.save(HERE/f'coat-{key}.png');(HERE/f'coat-{key}.svg').write_text(chart_svg(base_svg,data[key]),encoding='utf-8',newline='\n');delta=np.any(np.array(tile)!=np.array(base),axis=2);assert not np.any(delta&(np.array(mask)==0));views=[]
        for name,eye in [('front',[.16,-1,.35]),('shoulder',[.8,-.55,.44])]:
            im,visible,colours=prior.native_picture(mesh,tile,ground,eye);im.save(HERE/f'{name}-{key}.png');views.append(im)
        pictures.append(views);reports.append(dict(mode=key,changedPixels=int(delta.sum()),changesOnlyInsideAuthoredRibbon=True))
    sheet=Image.new('RGB',(prior.fold.W*2,prior.fold.H*2+260),(232,225,208));d=ImageDraw.Draw(sheet);d.text((24,20),'THE WIDTH WE CARRY',font=font(38),fill=(54,59,52));d.text((26,77),'One unchanged fold and one centre path. Its surface turns beneath the width of a mark.',font=font(23),fill=(80,85,74))
    for col,views in enumerate(pictures):
        d.text((col*prior.fold.W+22,126),['A fixed chart half-span','A 12mm sampled surface-arc width'][col],font=font(23),fill=(54,59,52))
        for row,im in enumerate(views):sheet.paste(im,(col*prior.fold.W,175+row*prior.fold.H))
    sheet.save(HERE/'the-width-we-carry.png');chart=Image.new('RGB',(1024,680),(232,225,208));d=ImageDraw.Draw(chart);d.text((20,18),'THE SAME PATH IN ITS PAINT CHART',font=font(28),fill=(54,59,52))
    for i,key in enumerate(['chart','metric']):chart.paste(Image.open(HERE/f'coat-{key}.png'),(i*512,82));d.text((i*512+16,620),['Fixed chart span','Width follows sampled surface arc'][i],font=font(22),fill=(54,59,52))
    chart.save(HERE/'paint-charts.png');measure=data['measurements'];widths=[m['surfaceArcFullWidthM'] for m in measure];control=[m['fixedChartFullWidthM'] for m in measure];need_error=max(abs(w-data['targetFullWidthM']) for w in widths);assert need_error<2e-5 and data['maxCentreOrthogonalityError']<1e-8
    record=dict(title='The Width We Carry',authoredSourceWidthM=.30,geometrySourceTriangles=len(dense[3]),geometryProductionTriangles=len(mesh[3]),geometryPositionsNormalsFacesAndCameraFixed=True,sourceAnalyticGridAgreementM=agreement,metric=dict(targetFullWidthM=data['targetFullWidthM'],measuredSurfaceWidthRangeM=[min(widths),max(widths)],fixedChartControlWidthRangeM=[min(control),max(control)],maxTargetErrorM=need_error,maxCentreTangentOrthogonalityError=data['maxCentreOrthogonalityError'],sampling='80 centre stations;128-chord bisection per side;512-chord independent per-station width audit',definition='Sampled surface arc along straight chart rays initially physically perpendicular to the centre tangent. Not a shortest geodesic, brush-pressure model or proof between all stations.'),ribbonCentres=data['centres'].tolist(),controlOutline=data['chart'].tolist(),surfaceArcOutline=data['metric'].tolist(),measurements=measure,layerControls=reports,private=True,publicSelected=False,photographInputs=[],savedRasterInputs=[],gameInputs=[],limits=['Authored metres on an original procedural form, not a manufactured ring or physical measurement.','12mm controls sampled surface arc, not projected screen width or equal paint quantity.','Same original vector undercoat, palette, geometry, camera and illustrative light. Digital RGB-code alpha, not pigment or solvent physics.','Finite chart texture and station interpolation can add edge discretization; surface width between stations is not certified.','Widths are measured on the original analytic authored surface; the simplified native render is illustrative and not separately width-certified.'])
    (HERE/'measurements.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n')
    (HERE/'index.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>The Width We Carry</title><style>body{max-width:1700px;margin:auto;padding:28px;background:#e8e1d0;color:#363b34;font:24px/1.65 Georgia}img{width:100%;height:auto}p{max-width:1350px}a{color:#5b6155}@media print{body{font-size:12pt}}</style><h1>The Width We Carry</h1><p>I wanted the width to belong to the surface, even where the fold narrows and turns.</p><a href="the-width-we-carry.png"><img src="the-width-we-carry.png" alt="Fixed chart span versus sampled12mm surface-arc stroke width on the same original fold, from two views"></a><a href="a-width-i-choose.png"><img src="a-width-i-choose.png" alt="The same original fold with deliberately varied asymmetric blue mark width"></a><p>I kept a third version with a broad shoulder, tapered ends and unequal edges. The measured comparison is a guide for a choice, not a requirement to make every mark even.</p><p><a href="chosen_width.py">Chosen-width source</a> | <a href="chosen-width.json">Chosen width measurements</a> | <a href="coat-chosen.svg">Chosen coat SVG</a> | <a href="revisions/back-facing-path-v1/index.html">Retained back-facing first draft</a></p><p>The blue mark follows the same centre path in both columns. On the left its chart half-span stays fixed. On the right I let that span change until the two sampled arcs across the surface total12mm. The outlines change, while the form stays still.</p><a href="paint-charts.png"><img src="paint-charts.png" alt="Editable paint charts for the two width treatments"></a><p>A constant width on the surface still changes its apparent width when seen obliquely. That is part of the form turning; this study does not try to remove it. Width and covered paint quantity differ deliberately.</p><p><a href="measurements.json">Actual sampled widths and limits</a> | <a href="coat-chart.svg">Fixed-chart SVG</a> | <a href="coat-metric.svg">Surface-arc SVG</a> | <a href="study.py">Editable study</a> | <a href="reflection.md">Reflection</a> | <a href="check.py">Reproduction check</a></p><p>Private original work, not selected for public Studio publication. The fold is authored300mm across; these are digital surface distances, not a made object, brush-pressure simulation or physical pigment experiment. No photographs, outside artwork, saved raster inputs or game assets. No server, account or CDN; browser layout unclaimed.</p></html>\n''',encoding='utf-8',newline='\n')
    print(json.dumps(dict(title=record['title'],metric=record['metric'],private=True)))
if __name__=='__main__':main()
