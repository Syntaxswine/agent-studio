"""Move the sample grid on one original analytic fold; keep the same production budget."""
from pathlib import Path
import hashlib,importlib.util,json
import numpy as np
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('own_selected_analytic_turn',HERE/'fold_basis.py');turn=importlib.util.module_from_spec(spec);spec.loader.exec_module(turn)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def model(rows,phase,scale,bottom):
    u,v=np.meshgrid(np.linspace(0,1,rows+1)+phase/rows,np.linspace(0,1,25),indexing='ij');t=2*np.pi*u;p=2*np.pi*v
    radius=1+.13*np.cos(3*t)+.035*np.cos(t+.8);width=.20*(1+.65*np.cos(t-.6)+.20*np.sin(2*t)+.12*np.cos(3*t));twist=.5*t+.60*np.sin(t+.8)-.18*np.sin(2*t);thickness=.040*(1+.40*np.sin(t+1.6))
    radial=width*np.cos(p)*np.cos(twist)-thickness*np.sin(p)*np.sin(twist);axial=width*np.cos(p)*np.sin(twist)+thickness*np.sin(p)*np.cos(twist);band=radius+radial;x=band*np.cos(t)*.94;z=band*np.sin(t)+.06*np.sin(2*t);y=axial+.18*np.sin(2*t)+.10*np.sin(3*t);angle=np.deg2rad(15);pos=np.stack([x,y*np.cos(angle)-z*np.sin(angle),y*np.sin(angle)+z*np.cos(angle)],axis=2);faces=[]
    for i in range(rows):
        for j in range(24):
            k=i*25+j;faces.extend([[k,k+1,k+25],[k+1,k+26,k+25]])
    mesh=[pos.reshape(-1,3),np.zeros((pos.size//3,3)),np.stack([u,v],axis=2).reshape(-1,2),np.array(faces)]
    uu,vv=mesh[2].T;t=2*np.pi*uu;q=2*np.pi*(vv+.5*uu);bump=np.exp((np.cos(t-2.15)-1)/.035)
    mesh[0][:,0]+=.14*.20*bump*np.cos(q+.4);mesh[0][:,1]+=.14*bump*(.55*np.cos(q)+.25*np.sin(2*q));mesh[0][:,2]+=.14*.50*bump*np.sin(q-.6)
    mesh[0][:,2]-=bottom;mesh[0]*=scale;seam=turn.art.fold.periodic_normals(mesh)
    tri=mesh[0][mesh[3]];assert np.all(np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)>1e-12)
    return mesh,seam
def correspondence(dense,coarse,phase):
    count=len(dense[0])//25;fine=dense[0].reshape(count,25,3);low=coarse[0].reshape(97,25,3);u=dense[2].reshape(count,25,2)[:,0,0];cell=u*96-phase;wrapped=cell<0;cell[wrapped]+=96
    a=np.minimum(np.floor(cell).astype(int),95);weight=cell-a;j=np.broadcast_to(np.arange(25),(count,25)).copy();j[wrapped]=(j[wrapped]+12)%24
    p0=low[a[:,None],j];p1=low[(a+1)[:,None],j];linear=p0*(1-weight[:,None,None])+p1*weight[:,None,None];e=np.linalg.norm(fine-linear,axis=2);at=np.unravel_index(e.argmax(),e.shape)
    return dict(sampledVertices=int(e.size),maximumM=float(e.max()),rmsM=float(np.sqrt(np.mean(e**2))),maximumAtDenseRowAndSection=list(map(int,at)),wrappedDenseRows=int(wrapped.sum()),
                definition='Fixed dense vertices versus matching-v production longitudinal-edge interpolation. For u below the shifted seam use u+1,v+1/2; no spatial nearest-surface, Hausdorff, all-surface or manufacturing bound.')
def rendered(mesh,coat,regions,eye,target,height,enabled):
    visible,n,uv,view=turn.art.fold.buffers(mesh,eye=eye,target=target,orthographicHeightM=height);colour,_,_=turn.art.shade(n,uv,view,coat,regions,enabled)
    image=np.broadcast_to(np.array([150,138,142],np.uint8),(turn.art.fold.H,turn.art.fold.W,3)).copy();image[visible]=colour;return Image.fromarray(image)
def main():
    book=json.loads((HERE/'provenance.json').read_text());base=turn.basis.model(288);scale=.24/float(np.ptp(base[0][:,0]));bottom=float(base[0][:,2].min());dense,seam=model(288,0,scale,bottom)
    turn.obj(HERE/'source.obj',dense);assert sha(HERE/'source.obj')==book['earlierSelectedSourceObjSha256']
    coat,_=turn.art.undercoat();coat.save(HERE/'undercoat-regenerated.png');(HERE/'materials.mtl').write_text('newmtl own-undercoat\nKd 1 1 1\nillum 2\nmap_Kd undercoat-regenerated.png\n',encoding='utf-8',newline='\n')
    plain=Image.new('RGB',(512,512),(150,138,142));empty=Image.new('L',(512,512));regions=turn.art.mask(json.loads((HERE/'glaze.json').read_text())['periodicChartPolygons'])
    wholeEye=[-.75,-.65,.35];wholeTarget=[0,0,.15];detailTarget=dense[0].reshape(289,25,3)[99,12];direction=turn.art.fold.unit(np.array(wholeEye));detailEye=detailTarget+direction*.60;rows=[];records=[]
    for phase in [0,.25,.5,.75]:
        key=str(phase).replace('.','p');mesh,error=model(96,phase,scale,bottom);turn.obj(HERE/('production-'+key+'.obj'),mesh)
        if phase==0:assert sha(HERE/('production-'+key+'.obj'))==book['earlierSelectedProductionObjSha256']
        pair=[rendered(mesh,plain,empty,wholeEye,wholeTarget,.43,False),rendered(mesh,coat,regions,detailEye,detailTarget,.12,True)]
        for name,im in zip(['neutral','crease'],pair):im.save(HERE/(name+'-'+key+'.png'))
        records.append(dict(phaseFraction=phase,sourceTriangles=len(dense[3]),productionTriangles=len(mesh[3]),productionObj='production-'+key+'.obj',productionObjSha256=sha(HERE/('production-'+key+'.obj')),productionBounds=dict(min=mesh[0].min(0).tolist(),max=mesh[0].max(0).tolist()),seamNormalError=error,correspondence=correspondence(dense,mesh,phase)));rows.append(pair)
    W,H=turn.art.fold.W,turn.art.fold.H;sheet=Image.new('RGB',(4*W,2*H+290),(232,225,208));draw=ImageDraw.Draw(sheet)
    draw.text((26,20),'WHERE THE EDGES FALL',font=turn.art.font(38),fill=(54,59,52));draw.text((28,77),'One unchanged analytic fold. Four ways to place the same 4,608 production triangles.',font=turn.art.font(24),fill=(80,85,74))
    for i,pair in enumerate(rows):
        draw.text((i*W+20,132),'Grid phase '+str(records[i]['phaseFraction']),font=turn.art.font(24),fill=(54,59,52))
        for j,im in enumerate(pair):sheet.paste(im,(i*W,180+j*H))
        draw.text((i*W+18,2*H+202),'Sampled max '+f'{records[i]["correspondence"]["maximumM"]*1000:.4f}'+' mm',font=turn.art.font(23),fill=(54,59,52))
    sheet.save(HERE/'where-the-edges-fall.png')
    record=dict(title='Where the Edges Fall',private=True,publicSelected=False,analyticSculptChanged=False,denseSourceObjByteIdentical=True,phaseZeroProductionObjByteIdentical=True,commonScale=scale,commonRawBottom=bottom,sourceTriangles=len(dense[3]),productionTriangles=4608,
                phaseMeaning='Fraction of a single production longitudinal row interval. Position and paint are resampled from the same analytic u/v surface; no world rotation, per-variant resize or floor correction.',fixedWholeCamera=dict(eye=wholeEye,target=wholeTarget,orthographicHeightM=.43),fixedDetailCamera=dict(eye=detailEye.tolist(),target=detailTarget.tolist(),orthographicHeightM=.12),variants=records,lowestSampledMaximumPhase=min(records,key=lambda r:r['correspondence']['maximumM'])['phaseFraction'],
                limits=['The finite comparison samples corresponding grid edges; it is not global nearest surface/Hausdorff/manufacturing evidence.','Repositioning samples changes finite production bounds, normals, silhouette and texture interpolation slightly; only the underlying analytic form/paint and count are held.','No physical handling, self-intersection, game reuse, renderer/provider, performance or publication claim.'])
    (HERE/'record.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps(dict(result='pass',sourceTriangles=len(dense[3]),productionTriangles=4608,phaseZeroMatches=True,errors=[dict(phase=r['phaseFraction'],maximumM=r['correspondence']['maximumM'],rmsM=r['correspondence']['rmsM']) for r in records])))
if __name__=='__main__':main()
