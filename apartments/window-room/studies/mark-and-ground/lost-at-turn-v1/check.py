"""Verify saved-pixel controls and exact self-contained rebuild of my private study."""
from pathlib import Path
from html.parser import HTMLParser
import hashlib,importlib.util,json,subprocess,sys
import numpy as np
from PIL import Image
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('lost_at_turn_study',HERE/'study.py');study=importlib.util.module_from_spec(spec);spec.loader.exec_module(study)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    dense=study.model(288);mesh=study.model(96);scale=.30/float(np.ptp(dense[0][:,0]));floor=float(dense[0][:,2].min())
    for m in [dense,mesh]:m[0][:,2]-=floor;m[0]*=scale
    study.periodic_normals(mesh);visible,*_=study.buffers(mesh)
    saved=[np.array(Image.open(HERE/(name+'.png')).convert('RGB')) for name,_ in study.GROUNDS]
    if not all(np.array_equal(saved[0][visible],im[visible]) for im in saved[1:]):raise ValueError('Saved foreground pixel mismatch')
    if not all(np.all(im[~visible]==np.array(ground)) for im,(_,ground) in zip(saved,study.GROUNDS)):raise ValueError('Only the background may change')
    # A deliberate object-pixel mutation must fail the same comparison.
    bad=saved[1].copy();point=np.argwhere(visible)[len(np.argwhere(visible))//2];bad[tuple(point)][0]^=1
    if np.array_equal(saved[0][visible],bad[visible]):raise ValueError('Mutation did not refuse')
    class Links(HTMLParser):
        def __init__(self):super().__init__();self.refs=[]
        def handle_starttag(self,tag,attrs):self.refs.extend(v for k,v in attrs if k in ('href','src'))
    links=Links();links.feed((HERE/'index.html').read_text(encoding='utf-8'))
    for ref in links.refs:
        p=(HERE/ref).resolve()
        if not p.is_relative_to(HERE.resolve()) or not p.is_file():raise ValueError('Missing/outside link '+ref)
    files=['study.py','source.obj','production.obj','dark.png','near.png','pale.png','lost-at-the-turn.png','record.json','README.md','index.html']
    target=HERE/'reproduced-v1'
    if target.exists():raise ValueError('Preserve previous reproduction; choose a new directory')
    target.mkdir();(target/'study.py').write_bytes((HERE/'study.py').read_bytes())
    result=subprocess.run([sys.executable,'-B','study.py'],cwd=target,capture_output=True,text=True)
    (target/'run.log').write_text(result.stdout+result.stderr,encoding='utf-8')
    if result.returncode:raise ValueError('Reproduction failed')
    if any((HERE/p).read_bytes()!=(target/p).read_bytes() for p in files):raise ValueError('Exact reproduction drift')
    receipt=dict(result='pass',savedForegroundPixelsIdentical=True,onlyBackgroundChanged=True,actualObjectPixelMutationRefused=True,
       relativeLinks=len(links.refs),reproducedFiles={p:sha(HERE/p) for p in files},private=True,publicSelected=False,gameInput=False,retainedHelpers=[])
    (HERE/'check.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(dict(result='pass',identicalSavedForeground=True,objectPixelNegativeRefused=True,reproducedFiles=len(files),relativeLinks=len(links.refs))))
if __name__=='__main__':main()
