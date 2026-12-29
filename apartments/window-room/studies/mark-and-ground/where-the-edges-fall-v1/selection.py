"""Keep one denser-probe candidate beside the earlier production grid."""
from pathlib import Path
import hashlib,importlib.util,json
import numpy as np
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('own_phase_selection',HERE/'study.py');s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
def main():
    scan=json.loads((HERE/'phase-scan.json').read_text());phase=scan['lowestProbedMaximumPhase'];base=s.turn.basis.model(288);scale=.24/float(np.ptp(base[0][:,0]));bottom=float(base[0][:,2].min());dense,_=s.model(288,0,scale,bottom);candidate,_=s.model(96,phase,scale,bottom);original,_=s.model(96,0,scale,bottom)
    s.turn.obj(HERE/'production-candidate.obj',candidate);coat,_=s.turn.art.undercoat();regions=s.turn.art.mask(json.loads((HERE/'glaze.json').read_text())['periodicChartPolygons']);images=[]
    for name,mesh in [('original',original),('candidate',candidate)]:
        im=s.rendered(mesh,coat,regions,[-.75,-.65,.35],[0,0,.15],.43,True);im.save(HERE/(name+'-painted.png'));images.append(im)
    detailTarget=dense[0].reshape(289,25,3)[99,12];eye=detailTarget+s.turn.art.fold.unit(np.array([-.75,-.65,.35]))*.6;s.rendered(candidate,coat,regions,eye,detailTarget,.12,True).save(HERE/'candidate-crease.png')
    W,H=s.turn.art.fold.W,s.turn.art.fold.H;sheet=Image.new('RGB',(W*2,H+210),(232,225,208));d=ImageDraw.Draw(sheet);d.text((24,20),'AN EDGE IN THE SAME BUDGET',font=s.turn.art.font(36),fill=(54,59,52));d.text((26,75),'Original grid / denser-probe candidate. Both have4,608 triangles.',font=s.turn.art.font(23),fill=(80,85,74))
    for i,im in enumerate(images):sheet.paste(im,(W*i,140))
    sheet.save(HERE/'an-edge-in-the-same-budget.png')
    seamErrors=[]
    for value in [0,.25,.5,.6875,.75,1.]:
        m,_=s.model(96,value,scale,bottom);p=m[0].reshape(97,25,3);j=(np.arange(25)+12)%24;seamErrors.append(float(np.linalg.norm(p[0]-p[-1,j],axis=1).max()))
    assert max(seamErrors)<1e-12
    plus,_=s.model(96,1,scale,bottom);e0=s.correspondence(dense,original,0)['maximumM'];e1=s.correspondence(dense,plus,1)['maximumM'];assert abs(e0-e1)<1e-12
    chosen=next(r for r in scan['records'] if r['phaseFraction']==phase)
    selection=dict(title='An Edge in the Same Budget',private=True,publicSelected=False,selectedPhase=phase,selectionStatus='Private candidate beside unchanged earlier selection; not global optimality or a replacement of the saved old piece.',sourceTriangles=13824,productionTriangles=4608,coarseSourceProbePhaseZeroM=e0,denserProbePhaseZeroM=scan['records'][0]['maximumM'],denserProbeCandidateM=chosen['maximumM'],denserProbeVertices=scan['probeVertices'],seamCoordinateMaxErrorM=max(seamErrors),oneIntervalCycleErrorM=abs(e0-e1),sourceObjSha256=s.sha(HERE/'source.obj'),productionObjSha256=s.sha(HERE/'production-candidate.obj'),
        limitation='Only longitudinal correspondence at25 section parameters and finite analytic probes. No all-surface/Hausdorff/manufacturing/body/physical or game claim.')
    (HERE/'selection.json').write_text(json.dumps(selection,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps(selection))
if __name__=='__main__':main()
