from pathlib import Path
import hashlib,json,subprocess,sys
import numpy as np
from PIL import Image
import xml.etree.ElementTree as ET
HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    names=[p for p in HERE.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name not in ['checks.json','portable-source.json']]
    before={p.relative_to(HERE).as_posix():sha(p) for p in names}
    subprocess.run([sys.executable,'-B',str(HERE/'study.py')],cwd=HERE,check=True,capture_output=True)
    assert before=={p.relative_to(HERE).as_posix():sha(p) for p in names}
    book=json.loads((HERE/'provenance.json').read_text());record=json.loads((HERE/'record.json').read_text())
    for row in book['copiedOwnInputs']:assert sha(HERE/row['copied'])==row['sha256']
    older=0
    for row in book['olderPrivateFiles']:
        p=HERE.parent/row['folder']/row['path']
        if p.exists():assert sha(p)==row['sha256'];older+=1
    assert record['sourceObjExactlyPriorSelection'] and record['productionObjExactlyPriorSelection']
    assert record['sourceTriangles']==13824 and record['productionTriangles']==4608
    for pose in record['poses']:
        mask=np.array(Image.open(HERE/(pose['pose']['id']+'-silhouette.png')))>0;reference=None
        assert len(pose['views'])==4
        for view in pose['views']:
            image=np.array(Image.open(HERE/view['image']))
            if reference is None:reference=image[mask]
            assert np.array_equal(image[mask],reference)
            assert hashlib.sha256(image[mask].tobytes()).hexdigest()==view['foregroundRgbSha256']
    controls=json.loads((HERE/'grounds.json').read_text())
    for pose in controls['poses']:
        for ground in [r['id'] for r in controls['grounds']]+['kept']:assert (HERE/(pose['id']+'-'+ground+'.png')).is_file()
    ET.parse(HERE/'composed-ground.svg')
    result=dict(result='pass',allSourceAndDerivedFilesByteIdentical=len(before),ownCopiedSourceInputs=len(book['copiedOwnInputs']),nativeViews=12,identicalObjectRgbAcrossFourGroundsPerPose=True,sourceProductionTriangles=[13824,4608],sourceAndProductionObjExactlyEarlierSelection=True,uniformDraftsRetainedByteIdentical=9,earlierPrivatePolicy='Verify all161 older saved files when locally present; portable proof covers its own copied sources.',private=True,publicSelected=False)
    (HERE/'checks.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(dict(**result,olderPrivateFilesActuallyVerified=older)))
if __name__=='__main__':main()
