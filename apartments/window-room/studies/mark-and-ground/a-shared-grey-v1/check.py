from pathlib import Path
from html.parser import HTMLParser
import hashlib,importlib.util,json,subprocess,sys,xml.etree.ElementTree as ET
import numpy as np
from PIL import Image
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('shared_grey_study',HERE/'study.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    dense=m.fold.model(288);low=m.fold.model(96);scale=.30/float(np.ptp(dense[0][:,0]));floor=float(dense[0][:,2].min())
    for mesh in [dense,low]:mesh[0][:,2]-=floor;mesh[0]*=scale
    m.fold.periodic_normals(low);visible,*_=m.fold.buffers(low)
    images=[np.array(Image.open(HERE/(n+'.png')).convert('RGB')) for n in ['warm','cool','violet','field']];grey=np.array(Image.open(HERE/'one-grey.png').convert('L'))
    if not all(np.array_equal(m.grey(im),grey) and np.array_equal(im[visible],images[0][visible]) for im in images):raise ValueError('Saved image controls differ')
    bad=images[1].copy();point=tuple(np.argwhere(~visible)[0]);bad[point][1]+=2
    if np.array_equal(m.grey(bad),grey):raise ValueError('Saved control does not refuse a changed pixel')
    ET.parse(HERE/'field-background.svg')
    record=json.loads((HERE/'record.json').read_text(encoding='utf-8'))
    if any(sha(HERE/p)!=digest for p,digest in record['outputs'].items()) or sha(HERE/'field-background.svg')!=record['controls']['composedField']['backgroundSvgSha256']:raise ValueError('Output digest drift')
    class Links(HTMLParser):
        def __init__(self):super().__init__();self.refs=[]
        def handle_starttag(self,tag,attrs):self.refs.extend(v for k,v in attrs if k in ('src','href'))
    links=Links();links.feed((HERE/'index.html').read_text(encoding='utf-8'))
    for ref in links.refs:
        path=(HERE/ref).resolve()
        if not path.is_relative_to(HERE.resolve()) or not path.is_file():raise ValueError('Missing/outside local link')
    target=HERE/'reproduced-v1'
    if target.exists():raise ValueError('Preserve fixed reproduction')
    target.mkdir()
    for name in ['study.py','original_fold.py']:(target/name).write_bytes((HERE/name).read_bytes())
    run=subprocess.run([sys.executable,'-B','study.py'],cwd=target,capture_output=True,text=True);(target/'run.log').write_text(run.stdout+run.stderr,encoding='utf-8')
    if run.returncode:raise ValueError('Self-contained reproduction failed')
    selected=['study.py','original_fold.py','warm.png','cool.png','violet.png','field.png','one-grey.png','a-shared-grey.png','field-background.svg','README.md','index.html','record.json']
    if any((HERE/p).read_bytes()!=(target/p).read_bytes() for p in selected):raise ValueError('Exact rebuild drift')
    r=dict(result='pass',savedForegroundIdentical=True,fourSavedImagesShareOneGrey=True,realPixelMutationRefused=True,parsedVectorBackground=True,relativeLinks=len(links.refs),reproducedFiles={p:sha(HERE/p) for p in selected},private=True,publicSelected=False,gameInput=False,retainedHelpers=[])
    (HERE/'check.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps(dict(result='pass',savedImages=4,identicalGrey=True,reproducedFiles=len(selected),relativeLinks=len(links.refs))))
if __name__=='__main__':main()
