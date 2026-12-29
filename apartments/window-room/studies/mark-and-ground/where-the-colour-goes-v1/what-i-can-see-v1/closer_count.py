"""A closer count of the same unchanged production surface.

Four equal-area quadrature cells per original triangle, not added mesh detail.
"""
from pathlib import Path
import hashlib,importlib.util,json
import numpy as np
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('observer_study',HERE/'study.py');study=importlib.util.module_from_spec(spec);spec.loader.exec_module(study)
def visibility(mesh,points,eye):
    pos,n,uv,faces=mesh;forward=study.fold.unit(np.array([0,0,.15])-np.array(eye));right=study.fold.unit(np.cross(forward,[0,0,1.]));up=np.cross(right,forward)
    basis=np.stack([right,up,forward],axis=1);tri=(pos@basis)[faces];queries=points@basis;a,b,c=tri.transpose(1,0,2);den=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1]);valid=abs(den)>1e-14;safe=np.where(valid,den,1);seen=[]
    for start in range(0,len(queries),192):
        query=queries[start:start+192];x=query[:,0,None];y=query[:,1,None]
        wa=((b[:,1]-c[:,1])*(x-c[:,0])+(c[:,0]-b[:,0])*(y-c[:,1]))/safe;wb=((c[:,1]-a[:,1])*(x-c[:,0])+(a[:,0]-c[:,0])*(y-c[:,1]))/safe;wc=1-wa-wb;inside=(wa>=-1e-10)&(wb>=-1e-10)&(wc>=-1e-10)&valid
        depth=wa*a[:,2]+wb*b[:,2]+wc*c[:,2];nearest=np.min(np.where(inside,depth,np.inf),axis=1)
        if not np.isfinite(nearest).all():raise ValueError('Surface sample lost its own support triangle')
        seen.extend(abs(query[:,2]-nearest)<1e-10)
    return np.array(seen,dtype=bool)
def check_fixture():
    p=np.array([[-1,0,0],[1,0,0],[0,0,2],[-1,.2,0],[1,.2,0],[0,.2,2.]],dtype=float);f=np.array([[0,1,2],[3,4,5]]);mesh=[p,np.zeros_like(p),np.zeros((6,2)),f];points=p[f].mean(1)
    a=visibility(mesh,points,[0,-1,.15]);b=visibility(mesh,points,[0,1,.15])
    if a.tolist()!=[True,False] or b.tolist()!=[False,True]:raise ValueError('Occlusion fixture did not reverse with the view')
    return dict(frontAndBackNearestSurfaceCheck=True,hiddenTriangleExclusion=True)
def main():
    fixture=check_fixture();origin=json.loads((HERE/'origin.json').read_text());prior=json.loads((HERE/'record.json').read_text());study.fold.PALETTE=np.array(origin['paletteRgbCode'],dtype=float);_,mesh=study.mesh_pair();pos,n,uv,faces=mesh;before=hashlib.sha256(pos.tobytes()+faces.tobytes()).hexdigest();tri=pos[faces];areas=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)/2
    coefficients=np.array([[2/3,1/6,1/6],[1/6,2/3,1/6],[1/6,1/6,2/3],[1/3,1/3,1/3]])
    sample=np.einsum('kj,ijc->ikc',coefficients,tri).reshape(-1,3);coords=np.einsum('kj,ijc->ikc',coefficients,uv[faces]).reshape(-1,2);weights=np.repeat(areas/4,4);paint=study.fold.paint(coords)*255;whole=study.mixed_mean(paint,weights)
    if abs(weights.sum()-areas.sum())>1e-12:raise ValueError('Quadrature changed total surface area')
    rows=[]
    for eye,previous in zip(study.EYES,prior['views']):
        coarse=visibility(mesh,tri.mean(1),eye)
        if hashlib.sha256(coarse.tobytes()).hexdigest()!=previous['visibleFaceCentreMaskSha256']:raise ValueError('Original centre visibility differs')
        seen=visibility(mesh,sample,eye);mixture=study.mixed_mean(paint[seen],weights[seen]);delta=mixture-np.array(previous['visibleSurfaceResidueRgbCode']);rows.append(dict(view=previous['view'],name=previous['name'],oneSamplePerFaceRgbCode=previous['visibleSurfaceResidueRgbCode'],fourSamplesPerFaceRgbCode=mixture.tolist(),differenceRgbCode=delta.tolist(),largestChannelDifference=float(abs(delta).max()),visibleAreaEstimateM2=float(weights[seen].sum()),visibleSamples=int(seen.sum()),totalSamples=len(sample)))
    if hashlib.sha256(pos.tobytes()+faces.tobytes()).hexdigest()!=before:raise ValueError('Numerical sampling changed the mesh')
    record=dict(title='A closer count',productionTriangles=len(faces),nativeMeshUnchanged=True,sourceOrProductionGeometryAdded=False,numericalSamplesPerProductionFace=4,totalNativeAreaM2=float(areas.sum()),fourSampleWholeSurfaceRgbCode=whole.tolist(),originalWholeSurfaceRgbCode=prior['wholeResidueRgbCode'],views=rows,fixtureChecks=fixture,method='Four equal-area coplanar subtriangle centres in each unchanged production triangle. Paint/occlusion sampled at those points; original production triangles remain the occluders. This refines a numerical estimate, not the asset mesh.',limits=['Four samples are not a convergence certificate or exact partial-occlusion integration.','RGB-code mixtures are descriptive numerical controls, not physical pigment or perception.','The selected art above retains the original one-centre grounds; this supplement does not silently replace them.'],private=True,publicSelected=False)
    (HERE/'closer-count.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n')
    cells=[]
    for row in rows:
        cols=[]
        for key in ['oneSamplePerFaceRgbCode','fourSamplesPerFaceRgbCode']:
            numbers=np.rint(row[key]).astype(int);col=' '.join(str(n) for n in numbers);cols.append('<td style="background:rgb('+col+');color:#1e2925;padding:30px">'+col+'</td>')
        cells.append('<tr><th>'+row['name']+'</th>'+''.join(cols)+'<td>'+f"{row['largestChannelDifference']:.4f}"+'</td></tr>')
    html='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>A closer count</title><style>body{max-width:1100px;margin:auto;padding:28px;background:#e9e3d3;color:#333a35;font:22px/1.6 Georgia}td,th{text-align:left;padding:20px;border-bottom:1px solid #c5c4b5}a{color:#5e6258}</style><h1>A closer count</h1><p>I checked whether the visible-surface mixture was mostly an accident of counting once per triangle. Here I divided each triangle into four equal-area sampling cells, without changing the native mesh or the selected pictures.</p><table><thead><tr><th>View</th><th>One centre</th><th>Four centres</th><th>Largest RGB-code change</th></tr></thead><tbody>'''+''.join(cells)+'''</tbody></table><p>This is a refinement check, not an exact visible-area or physical-pigment claim. Partly occluded triangles and paint boundaries are still sampled. The whole production form remains4,608triangles.</p><p><a href="index.html">Return to the pictures</a> · <a href="closer-count.json">Full measurements</a> · <a href="closer_count.py">Editable count</a></p><p>Private original work, not selected for public Studio publication. No photographs, raster inputs, external artwork or game payload.</p></html>\n'''
    (HERE/'closer-count.html').write_text(html,encoding='utf-8',newline='\n');print(json.dumps(dict(result='pass',samples=len(sample),meshUnchanged=True,largestChannelChanges=[r['largestChannelDifference'] for r in rows],fixtureChecks=fixture)))
if __name__=='__main__':main()
