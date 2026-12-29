"""Selected private vector/native controls. The retained first draft stays historical."""
from pathlib import Path
from html.parser import HTMLParser
import hashlib,importlib.util,json,re,subprocess,sys,xml.etree.ElementTree as ET
import numpy as np
from PIL import Image
HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
class Links(HTMLParser):
    def __init__(self):super().__init__();self.refs=[]
    def handle_starttag(self,tag,attrs):self.refs.extend(v for k,v in attrs if k in ['href','src'] and v)
def main():
    record=json.loads((HERE/'record.json').read_text());origin=json.loads((HERE/'origin.json').read_text());assert record['private'] and not record['publicSelected']
    for ref in record['inputs'].values():assert sha(HERE/ref['path'])==ref['sha256']
    for key in ['rasterInputs','photographs','externalArtwork','gamePayload']:assert record['outsideInputs'][key]==[]
    for name,digest in record['outputs'].items():assert sha(HERE/name)==digest
    assert sha(HERE/'revisions/first-parallel-marks/record.json')==origin['retainedFirstDraftRecordSha256']
    for svg in HERE.glob('skin-*.svg'):
        ET.parse(svg);text=svg.read_text();assert 'np.' not in text and '<image' not in text
        colours=re.findall(r'rgb\(([^)]+)\)',text)
        for colour in colours:
            numbers=[float(x) for x in colour.split(',')];assert len(numbers)==3 and all(0<=x<=255 for x in numbers)
        assert len(set(re.findall(r'<mask id="([^"]+)"',text)))==7
    spec=importlib.util.spec_from_file_location('native_vector_study',HERE/'study.py');study=importlib.util.module_from_spec(spec);spec.loader.exec_module(study);data=json.loads((HERE/'strokes.json').read_text());palette=np.array(origin['paletteRgbCode'],float);ground=np.array(origin['rememberedResidueRgbCode'],float);full,_,_,_=study.painted_tile(data['strokes'],palette,ground,True,False);broken,_,gaps,_=study.painted_tile(data['strokes'],palette,ground,True,True);diff=np.any(np.array(full)!=np.array(broken),axis=2);assert not np.any(diff&~gaps) and diff.sum()>500
    changed=np.array(broken).copy();outside=np.argwhere(~gaps)[0];changed[tuple(outside)][0]^=1;assert np.any(np.any(changed!=np.array(full),axis=2)&~gaps),'Control failed to expose off-gap repaint'
    links=0
    for page in HERE.rglob('*.html'):
        p=Links();p.feed(page.read_text())
        for ref in p.refs:
            target=(page.parent/ref).resolve();assert target.is_relative_to(HERE) and target.is_file(),ref;links+=1
    before={p.relative_to(HERE).as_posix():sha(p) for p in HERE.rglob('*') if p.is_file()}
    for name in ['study.py','mark_scale.py']:
        run=subprocess.run([sys.executable,'-B',str(HERE/name)],cwd=HERE,capture_output=True,text=True)
        if run.returncode:raise ValueError(run.stdout+run.stderr)
    after={p.relative_to(HERE).as_posix():sha(p) for p in HERE.rglob('*') if p.is_file()};assert before==after,'Saved selected or draft bytes drifted'
    if (HERE/'fixed-source.json').exists():fixed=json.loads((HERE/'fixed-source.json').read_text());assert fixed['resources']=={k:v for k,v in after.items() if k!='fixed-source.json'}
    print(json.dumps(dict(result='pass',allStudyAndRetainedDraftFiles=len(after),relativeLinks=links,primarySvgValid=True,wholeNativeReproductionUnchanged=True,brokenChangesConfinedToBroadGaps=True,offGapRepaintControlRefused=True,oneChartControlByteIdentical=True,private=True,publicSelected=False)))
if __name__=='__main__':main()
