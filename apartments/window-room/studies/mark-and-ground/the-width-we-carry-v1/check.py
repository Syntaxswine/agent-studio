from pathlib import Path
import hashlib,importlib.util,json,subprocess,sys,xml.etree.ElementTree as ET
import numpy as np
HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    names=['coat-chart.png','coat-metric.png','coat-chart.svg','coat-metric.svg','front-chart.png','front-metric.png','shoulder-chart.png','shoulder-metric.png','the-width-we-carry.png','paint-charts.png','measurements.json','index.html','coat-chosen.png','coat-chosen.svg','front-chosen.png','shoulder-chosen.png','a-width-i-choose.png','chosen-width.json'];before={n:sha(HERE/n) for n in names};subprocess.run([sys.executable,'-B',str(HERE/'study.py')],cwd=HERE,check=True);subprocess.run([sys.executable,'-B',str(HERE/'chosen_width.py')],cwd=HERE,check=True);assert before=={n:sha(HERE/n) for n in names}
    spec=importlib.util.spec_from_file_location('own_width_check',HERE/'study.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);r=json.loads((HERE/'measurements.json').read_text(encoding='utf-8'));data=m.ribbon_data();errors=[]
    for station,c,n in zip(r['measurements'],data['centres'],data['normals']):
        v=m.arc(c,n,station['leftChartOffset'],1024)+m.arc(c,-n,station['rightChartOffset'],1024);errors.append(abs(v-.012))
    assert max(errors)<2e-5 and r['geometrySourceTriangles']==13824 and r['geometryProductionTriangles']==4608
    # Meaningful controls: chart distance need not be physical distance; zero span is zero arc.
    lo,hi=r['metric']['fixedChartControlWidthRangeM'];assert hi-lo>.001 and m.arc(data['centres'][0],data['normals'][0],0)==0
    for p in HERE.glob('*.svg'):ET.parse(p)
    prior=HERE.parent/'an-uneven-edge-v1';provenance=json.loads((HERE/'provenance.json').read_text(encoding='utf-8'))
    for f in provenance['exactCopiedOwnInputs']:assert sha(HERE/f['copiedFile'])==f['sha256']
    local_count=0
    if prior.exists():
        for f in provenance['priorPrivateFiles']:assert sha(prior/f['path'])==f['sha256'];local_count+=1
    chosen=json.loads((HERE/'chosen-width.json').read_text(encoding='utf-8'));assert chosen['maxSampledTargetErrorM']<2e-5 and chosen['actualSampledWidthRangeM'][1]-chosen['actualSampledWidthRangeM'][0]>.02
    output=dict(result='pass',regeneratedArtifactHashesUnchanged=len(names),sourceProductionTriangles=[13824,4608],sampledWidth1024ChordMaxErrorM=max(errors),fixedChartWidthVariesByM=hi-lo,zeroSpanArcIsZero=True,copiedOwnSourceInputsVerified=5,priorWholeStudyComparison='When available locally, all61 parent files are checked; portable rebuild uses the five exact copied original sources and does not claim a missing parent comparison.',private=True,publicSelected=False)
    (HERE/'checks.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps(dict(**output,localParentFilesActuallyVerified=local_count)))
if __name__=='__main__':main()
