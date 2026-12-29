from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse,unquote
import hashlib,json,subprocess,sys
import numpy as np
from PIL import Image
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;NAMES=['what-i-used-most-v1','what-i-used-most-ground-controls-v1']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(v,m):
    if not v:raise ValueError(m)
def snap(path):return {p.relative_to(path).as_posix():sha(p) for p in path.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
class Links(HTMLParser):
    def __init__(self,owner):super().__init__();self.owner=owner;self.count=0
    def handle_starttag(self,tag,attrs):
        for key,value in attrs:
            if key in ['src','href'] and value:
                u=urlparse(value);p=(self.owner.parent/unquote(u.path)).resolve();need(not u.scheme and not u.netloc and p.is_relative_to(BASE.resolve()) and p.is_file(),'Missing/outside local private link');self.count+=1
def pixel_control(a,b,pair,record):
    foreground=~np.any(a!=b,axis=2);need(hashlib.sha256(foreground.tobytes()).hexdigest()==record['maskSha256'],'Held foreground visibility changed');need(hashlib.sha256(a[foreground].tobytes()).hexdigest()==pair['foregroundPixelSha256'],'Painted pixels changed');need(np.array_equal(a[foreground],b[foreground]),'Foreground differs');need(np.all(b[~foreground]==pair['commonGroundRgbCode']),'Common ground is not common');need(np.all(a[~foreground]==np.rint(pair['ownResidueRgbCode']).astype(np.uint8)),'Own ground differs');return foreground
def main():
    reports=[];links=0
    for name in NAMES:
        folder=BASE/name;before=snap(folder);run=subprocess.run([sys.executable,'-B','study.py'],cwd=folder,capture_output=True,text=True);need(run.returncode==0,run.stderr);need(before==snap(folder),'Private study changed on exact rebuild');reports.append(dict(study=name,allSavedFilesReproduced=len(before)))
        for html in folder.glob('*.html'):p=Links(html);p.feed(html.read_text(encoding='utf-8'));links+=p.count
    rec=json.loads((BASE/NAMES[1]/'record.json').read_text());origin=json.loads((BASE/NAMES[1]/'origin.json').read_text());prior=json.loads((BASE/NAMES[0]/'record.json').read_text());need(sha(BASE/NAMES[0]/'record.json')==origin['sourceRecordSha256'] and [r['imageSha256'] for r in prior['canvases']]==origin['expectedNativeCanvasHashes'],'Preceding native study identity drift');neg=[]
    for pair in rec['pairs']:
        i=pair['allocation'];a=np.array(Image.open(BASE/NAMES[1]/f'own-ground-{i}.png').convert('RGB'));b=np.array(Image.open(BASE/NAMES[1]/f'common-ground-{i}.png').convert('RGB'));mask=pixel_control(a,b,pair,rec)
        if i==1:
            mutant=b.copy();row,col=np.argwhere(mask)[0];mutant[row,col,0]^=1
            try:pixel_control(a,mutant,pair,rec)
            except ValueError:neg.append(dict(case='one-changed-painted-pixel',result='refused'))
            else:raise ValueError('Changed painted pixel accepted')
    p=Links(HERE/'index.html');p.feed((HERE/'index.html').read_text(encoding='utf-8'));selection=json.loads((HERE/'selection.json').read_text());need(all(sha(BASE/s['folder']/'record.json')==s['recordSha256'] for s in selection['studies']),'Selected private record identity drift');result=dict(result='pass',studies=reports,allStudyFilesReproduced=sum(s['allSavedFilesReproduced'] for s in reports),studyRelativeLinks=links,bookRelativeLinks=p.count,independentPixelPairsVerified=4,negativeCases=neg,private=True,publicSelected=False,retainedHelpers=[]);(HERE/'check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps(result))
if __name__=='__main__':main()
