"""Private native-study controls and exact artifact regeneration."""
from pathlib import Path
from html.parser import HTMLParser
import hashlib,importlib.util,json,subprocess,sys
import numpy as np
from PIL import Image
HERE=Path(__file__).resolve().parent
def sha(data):return hashlib.sha256(data).hexdigest()
def require_same(data,wanted):
    if sha(data)!=wanted:raise ValueError('Saved art bytes changed')
def require_view_change(masks):
    if len(set(masks))<2:raise ValueError('Camera-independent visibility substituted')
class Links(HTMLParser):
    def __init__(self):super().__init__();self.links=[]
    def handle_starttag(self,tag,attrs):
        for key,value in attrs:
            if key in ['src','href'] and value:self.links.append(value)
def main():
    record=json.loads((HERE/'record.json').read_text());origin=json.loads((HERE/'origin.json').read_text());need=lambda value,message:None if value else (_ for _ in ()).throw(ValueError(message))
    need(record['private'] and not record['publicSelected'],'Publication selection changed')
    for key in ['photographs','rasterInputs','externalArtwork','gamePayload']:need(record['inputs'][key]==[],'Unexpected outside input')
    for key in ['nativeCode','program','origin']:
        ref=record['inputs'][key];require_same((HERE/ref['path']).read_bytes(),ref['sha256'])
    require_same((HERE/'original_fold.py').read_bytes(),origin['nativeCodeSha256'])
    for path,digest in record['outputs'].items():require_same((HERE/path).read_bytes(),digest)
    p=Links();p.feed((HERE/'index.html').read_text());
    for link in p.links:need(not link.startswith(('http:','https:','/')) and (HERE/link).resolve().is_relative_to(HERE) and (HERE/link).is_file(),'Nonportable link '+link)
    spec=importlib.util.spec_from_file_location('visible_study',HERE/'study.py');study=importlib.util.module_from_spec(spec);spec.loader.exec_module(study)
    study.fold.PALETTE=np.array(origin['paletteRgbCode'],dtype=float);dense,mesh=study.mesh_pair();need(len(dense[3])==13824 and len(mesh[3])==4608,'Source/production ratio changed')
    checked_pairs=0
    for view in record['views']:
        mask,n,uv,forward=study.fold.buffers(mesh,eye=view['eyeM']);a=np.array(Image.open(HERE/f"view-{view['view']}-whole.png"));b=np.array(Image.open(HERE/f"view-{view['view']}-seen.png"));need(np.array_equal(a[mask],b[mask]),'Foreground changed with the ground')
        need(sha(a[mask].tobytes())==view['foregroundPixelSha256'],'Saved foreground differs from native render record')
        expected=np.broadcast_to(np.rint(view['wholeSurfaceResidueRgbCode']).astype(np.uint8)!=np.rint(view['visibleSurfaceResidueRgbCode']).astype(np.uint8),a.shape).any(2)&~mask
        need(np.array_equal(np.any(a!=b,axis=2),expected),'Unexpected altered pixels');checked_pairs+=1
        need(0<view['visibleFaceCentres']<view['totalFaces'],'Visibility did not exclude hidden paint')
    hashes=[v['visibleFaceCentreMaskSha256'] for v in record['views']];require_view_change(hashes)
    need(np.max(abs(np.mean(np.array(origin['paletteRgbCode']),axis=0)-np.array(record['wholeResidueRgbCode'])))>1,'Equal-share substitute indistinguishable')
    negatives=[]
    try:require_view_change([hashes[0]]*4)
    except ValueError:negatives.append('camera-independent visible-surface substitution refused')
    else:raise ValueError('Constant visibility accepted')
    image=bytearray((HERE/'view-1-whole.png').read_bytes());image[-16]^=1
    try:require_same(bytes(image),record['outputs']['view-1-whole.png'])
    except ValueError:negatives.append('one-byte saved-image mutation refused')
    else:raise ValueError('Image mutation accepted')
    files={p.name:sha(p.read_bytes()) for p in HERE.iterdir() if p.is_file() and p.name!='fixed-source.json'}
    for program in ['study.py','closer_count.py']:
        run=subprocess.run([sys.executable,'-B',str(HERE/program)],cwd=HERE,capture_output=True,text=True)
        if run.returncode:raise ValueError(run.stdout+run.stderr)
    after={p.name:sha(p.read_bytes()) for p in HERE.iterdir() if p.is_file() and p.name!='fixed-source.json'}
    need(files==after,'Regeneration drifted saved study bytes')
    if (HERE/'fixed-source.json').exists():
        fixed=json.loads((HERE/'fixed-source.json').read_text());need(fixed['resources']==files,'Portable manifest differs from actual bytes')
    print(json.dumps(dict(result='pass',studyFiles=len(files),relativeLinks=len(p.links),sameForegroundComparisons=checked_pairs,reproducedAllStudyBytes=True,negativeCases=negatives,private=True,publicSelected=False)))
if __name__=='__main__':main()
