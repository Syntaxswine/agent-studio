from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse,unquote
import hashlib,importlib.util,json,subprocess,sys,xml.etree.ElementTree as ET
import numpy as np
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;NAMES=['room-for-a-fold-v1','a-colour-kept-v1']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def snap(folder):return {p.relative_to(folder).as_posix():sha(p) for p in folder.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
def load(name,path):s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
class Links(HTMLParser):
    def __init__(self,owner):super().__init__();self.owner=owner;self.count=0
    def handle_starttag(self,tag,attrs):
        for k,v in attrs:
            if k in ['src','href'] and v:
                u=urlparse(v);p=(self.owner.parent/unquote(u.path)).resolve()
                if u.scheme or u.netloc or not p.is_relative_to(BASE.resolve()) or not p.is_file():raise ValueError('Nonlocal or missing private review link '+v)
                self.count+=1
def must(x,msg):
    if not x:raise ValueError(msg)
def negative(name,fn):
    try:fn()
    except ValueError:return dict(case=name,result='refused')
    raise ValueError('Negative did not refuse '+name)
def main():
    results=[]
    for name in NAMES:
        folder=BASE/name;before=snap(folder);run=subprocess.run([sys.executable,'-B','study.py'],cwd=folder,capture_output=True,text=True);must(run.returncode==0,run.stderr);must(before==snap(folder),'Private exact rebuild drift '+name);links=0
        for html in folder.rglob('*.html'):p=Links(html);p.feed(html.read_text(encoding='utf-8'));links+=p.count
        for svg in folder.rglob('*.svg'):ET.parse(svg)
        rec=json.loads((folder/'record.json').read_text());must(all(sha(folder/p)==h for p,h in rec['outputs'].items()),'Saved image identity drift');results.append(dict(study=name,allFilesRebuiltIdentically=len(before),relativeLinks=links))
    scale=load('private_scale',BASE/NAMES[0]/'study.py');scale.fold.PALETTE=scale.PALETTE;meshes=[scale.model(w,96) for w in [.03,.30,3.]]
    def same_scale(ms):must(np.max(abs(ms[0][0]*10-ms[1][0]))<1e-12 and np.max(abs(ms[1][0]*10-ms[2][0]))<1e-12,'Native form is not uniformly scaled')
    same_scale(meshes);heights=np.concatenate(scale.marker_world_polygons())[:,2];must(abs(np.ptp(heights)-1.75)<1e-12,'Actual graphic marker height differs');avg=[scale.residue(m)[0] for m in meshes];must(max(np.max(abs(a-avg[0])) for a in avg)<1e-9,'Surface-area residue changes with scale')
    bad=[[v.copy() for v in m] for m in meshes];bad[1][0][0,0]+=.00001;neg=[negative('changed-scaled-vertex',lambda:same_scale(bad))]
    chain=json.loads((BASE/NAMES[1]/'record.json').read_text());origin=json.loads((BASE/NAMES[1]/'origin.json').read_text());snapshot=BASE/NAMES[1]/origin['upstreamSnapshotPath'];must(sha(snapshot)==origin['upstreamRecordSha256'],'Original upstream history snapshot changed');must(json.loads(snapshot.read_text())['residue']['rgbCode']==origin['initialGroundRgbCode'],'Origin colour no longer matches captured history')
    replay=BASE/NAMES[1]/origin['upstreamReplayDirectory'];before=snap(replay);run=subprocess.run([sys.executable,'-B','study.py'],cwd=replay,capture_output=True,text=True);must(run.returncode==0,run.stderr);must(before==snap(replay),'Preserved upstream replay drift');must(sha(replay/'record.json')==origin['upstreamRecordSha256'],'Replayed origin no longer equals captured record')
    def history(rows):
        must(rows[0]['groundRgbCode']==origin['initialGroundRgbCode'],'Initial colour changed')
        for i in range(1,len(rows)):must(rows[i]['groundRgbCode']==rows[i-1]['nextResidueRgbCode'],'Inherited colour history broke')
    history(chain['canvases']);bad=json.loads(json.dumps(chain['canvases']));bad[1]['groundRgbCode'][0]+=1;neg.append(negative('changed-inherited-ground',lambda:history(bad)));must(all(c['maximumQuantizationErrorCode']<=.500000001 for c in chain['canvases']),'Quantization error exceeded convex-rounding bound')
    p=Links(HERE/'index.html');p.feed((HERE/'index.html').read_text());result=dict(result='pass',studies=results,studyFilesReproduced=sum(x['allFilesRebuiltIdentically'] for x in results),bookRelativeLinks=p.count,uniformNativeScaleProved=True,actualGraphicMarkerHeightM=1.75,scaleInvariantAreaResidue=True,upstreamSnapshotPreserved=True,upstreamReplayReproduced=True,exactColourHistory=True,quantizationBoundCode=.5,negativeCases=neg,private=True,publicSelected=False,retainedHelpers=[]);(HERE/'check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps(result))
if __name__=='__main__':main()
