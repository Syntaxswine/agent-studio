from pathlib import Path
from html.parser import HTMLParser
from collections import Counter
from urllib.parse import urlparse,unquote
import hashlib,importlib.util,json,subprocess,sys,xml.etree.ElementTree as ET
import numpy as np
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;names=['borrowed-edge-v1','borrowed-edge-raked-v1','opening-held-low-v1']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def snap(folder):return {p.relative_to(folder).as_posix():sha(p) for p in folder.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
class Links(HTMLParser):
    def __init__(self,owner):super().__init__();self.owner=owner;self.count=0
    def handle_starttag(self,tag,attrs):
        for k,v in attrs:
            if k in ['src','href'] and v:
                url=urlparse(v)
                if url.scheme or url.netloc:raise ValueError('External link in private book')
                path=(self.owner.parent/unquote(url.path)).resolve()
                if not path.is_relative_to(BASE.resolve()) or not path.is_file():raise ValueError('Missing/outside private link '+v)
                self.count+=1
def main():
    reports=[];foreground=[];total=0
    for name in names:
        folder=BASE/name;before=snap(folder);run=subprocess.run([sys.executable,'-B','study.py'],cwd=folder,capture_output=True,text=True)
        if run.returncode:raise ValueError(run.stderr)
        if name=='opening-held-low-v1':subprocess.run([sys.executable,'-B','turn_views.py'],cwd=folder,capture_output=True,text=True,check=True)
        if before!=snap(folder):raise ValueError('Private study rebuild drift '+name)
        rec=json.loads((folder/'record.json').read_text());f=[x['foregroundSha256'] for x in rec['grounds']]
        if len(set(f))!=1:raise ValueError('Context foreground changed')
        foreground.append(f[0]);total+=len(before)
        for svg in folder.glob('*.svg'):ET.parse(svg)
        links=0
        for html in folder.glob('*.html'):
            parser=Links(html);parser.feed(html.read_text(encoding='utf-8'));links+=parser.count
        reports.append(dict(study=name,allFilesRebuiltIdentically=len(before),relativeLinks=links))
    if foreground[0]!=foreground[1] or foreground[0]==foreground[2]:raise ValueError('Old retained fold / new wider form distinction failed')
    folder=BASE/names[-1];spec=importlib.util.spec_from_file_location('new_private_native',folder/'original_fold.py');native=importlib.util.module_from_spec(spec);spec.loader.exec_module(native);mesh=native.model(96);pos=mesh[0];edges=Counter()
    for tri in pos[mesh[3]]:
        for a,b in zip(tri,np.roll(tri,-1,axis=0)):edges[tuple(sorted((tuple(np.round(a,9)),tuple(np.round(b,9)))))]+=1
    if not all(n==2 for n in edges.values()):raise ValueError('New native surface has a nonclosed welded edge')
    parser=Links(HERE/'index.html');parser.feed((HERE/'index.html').read_text(encoding='utf-8'))
    result=dict(result='pass',private=True,studies=reports,studyFilesRebuiltIdentically=total,bookRelativeLinks=parser.count,oldTwoStudiesShareExactForeground=True,newFormHasDifferentForeground=True,newNativeClosedWeldedEdges=True,retainedHelpers=[],publicSelected=False)
    (HERE/'check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps(result))
if __name__=='__main__':main()
