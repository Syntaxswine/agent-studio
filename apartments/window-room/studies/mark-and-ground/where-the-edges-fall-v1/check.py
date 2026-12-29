from pathlib import Path
import hashlib,json,subprocess,sys
import xml.etree.ElementTree as ET
HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    files=[p for p in HERE.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name not in ['checks.json','portable-source.json']]
    before={p.relative_to(HERE).as_posix():sha(p) for p in files}
    for name in ['study.py','scan.py','selection.py']:subprocess.run([sys.executable,'-B',str(HERE/name)],cwd=HERE,check=True,capture_output=True)
    assert before=={p.relative_to(HERE).as_posix():sha(p) for p in files}
    provenance=json.loads((HERE/'provenance.json').read_text());r=json.loads((HERE/'record.json').read_text());selection=json.loads((HERE/'selection.json').read_text());scan=json.loads((HERE/'phase-scan.json').read_text())
    for item in provenance['copiedOwnInputs']:assert sha(HERE/item['copied'])==item['sha256']
    assert sha(HERE/'source.obj')==provenance['earlierSelectedSourceObjSha256'] and sha(HERE/'production-0.obj')==provenance['earlierSelectedProductionObjSha256']
    assert all(v['sourceTriangles']==13824 and v['productionTriangles']==4608 for v in r['variants'])
    assert scan['probeVertices']==57625 and len(scan['records'])==16 and selection['selectedPhase']==.6875
    assert selection['denserProbeCandidateM']<selection['denserProbePhaseZeroM'] and selection['seamCoordinateMaxErrorM']<1e-12 and selection['oneIntervalCycleErrorM']<1e-12
    ET.parse(HERE/'phase-scan.svg')
    older=0
    for item in provenance['olderPrivateFiles']:
        p=HERE.parent/item['folder']/item['path']
        if p.exists():assert sha(p)==item['sha256'];older+=1
    result=dict(result='pass',allSourceAndDerivedFilesByteIdentical=len(before),copiedOwnSourceInputs=len(provenance['copiedOwnInputs']),unchangedDenseAndPhaseZeroObj=True,sourceProductionTriangles=[13824,4608],fourNativePhaseComparisons=True,denserProbeVertices=57625,selectedPhase=.6875,halfTurnSeamAndOneIntervalCycleChecked=True,earlierPrivatePolicy='Verify all209 earlier saved files when locally present; portable proof certifies its copied own sources and derived artifacts.',private=True,publicSelected=False)
    (HERE/'checks.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps(dict(**result,earlierPrivateFilesActuallyVerified=older)))
if __name__=='__main__':main()
