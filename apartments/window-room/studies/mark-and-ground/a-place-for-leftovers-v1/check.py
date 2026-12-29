from pathlib import Path
from html.parser import HTMLParser
import hashlib,json,subprocess,sys
import numpy as np
from PIL import Image
HERE=Path(__file__).resolve().parent
class Links(HTMLParser):
    def __init__(self):super().__init__();self.refs=[]
    def handle_starttag(self,tag,attrs):self.refs.extend(v for k,v in attrs if k in ['href','src'])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    data=json.loads((HERE/'record.json').read_text());assert data['private'] and not data['publicSelected'];assert data['sourceTriangles']==13824 and data['productionTriangles']==4608
    for k in ['photographs','rasterInputs','externalArtwork','gamePayload']:assert data['inputs'][k]==[]
    for k in ['program','nativeFunctions','origin']:
        ref=data['inputs'][k];assert sha(HERE/ref['path'])==ref['sha256']
    for name,digest in data['outputs'].items():assert sha(HERE/name)==digest
    images=[np.array(Image.open(HERE/f'stage-{i}.png')) for i in [1,2,3]];ground=np.array(data['groundRgbCode']);masks=[np.any(image!=ground,axis=2) for image in images];assert all(np.array_equal(masks[0],m) for m in masks[1:]);assert len(set(data['foregroundPixelHashes']))==3
    p=Links();p.feed((HERE/'index.html').read_text())
    for ref in p.refs:assert (HERE/ref).resolve().is_relative_to(HERE) and (HERE/ref).is_file()
    before={p.name:sha(p) for p in HERE.iterdir() if p.is_file()}
    run=subprocess.run([sys.executable,'-B',str(HERE/'study.py')],capture_output=True,text=True,cwd=HERE)
    if run.returncode:raise ValueError(run.stdout+run.stderr)
    assert before=={p.name:sha(p) for p in HERE.iterdir() if p.is_file()}
    print(json.dumps(dict(result='pass',studyFiles=len(before),links=len(p.refs),allBytesReproduced=True,sameForegroundFootprint=True,threeDistinctPaintStages=True,private=True)))
if __name__=='__main__':main()
