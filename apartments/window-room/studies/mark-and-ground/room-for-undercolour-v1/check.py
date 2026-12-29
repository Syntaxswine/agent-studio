from pathlib import Path
import hashlib,json,subprocess,sys,xml.etree.ElementTree as ET
HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    names=['coat-opened.svg','coat-opened.png','coat-unbroken.png','front-unbroken.png','shoulder-unbroken.png','front-opened.png','shoulder-opened.png','room-for-undercolour.png','coat-comparison.png','paint-trace.json','index.html'];before={n:sha(HERE/n) for n in names};subprocess.run([sys.executable,'-B',str(HERE/'study.py')],cwd=HERE,check=True);assert before=={n:sha(HERE/n) for n in names};trace=json.loads((HERE/'paint-trace.json').read_text(encoding='utf-8'));assert trace['changedPixels']==4564 and trace['everyChangedPixelInsideAuthoredGapAndOriginalBlueMask'] and trace['allRevealedPixelsExactlyPriorUndercoat'] and trace['unbrokenNativeViewsByteIdenticalToPriorSelection'];ET.parse(HERE/'coat-opened.svg');provenance=json.loads((HERE/'provenance.json').read_text(encoding='utf-8'))
    for f in provenance['copiedOwnInputs']:assert sha(HERE/f['copiedFile'])==f['sha256']
    old=HERE.parent/'the-width-we-carry-v1';local=0
    if old.exists():
        for f in provenance['priorWholePieceFiles']:assert sha(old/f['path'])==f['sha256'];local+=1
    report=dict(result='pass',regeneratedArtifactBytesUnchanged=len(names),everyChangedPixelInsideOriginalBlueAndAuthoredOpenings=True,openedPixelsExactlyOriginalVectorUndercoat=True,unbrokenViewsMatchPreviousSelection=True,copiedOwnSourceInputsVerified=len(provenance['copiedOwnInputs']),priorPiecePolicy='When available locally, all51 original files are checked. The portable bundle has the seven exact copied original sources; it does not claim a missing parent comparison.',private=True,publicSelected=False)
    (HERE/'checks.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps(dict(**report,localParentFilesActuallyVerified=local)))
if __name__=='__main__':main()
