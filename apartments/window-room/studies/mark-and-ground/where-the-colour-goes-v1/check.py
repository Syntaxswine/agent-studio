"""Offline private book: linked resources and unchanged native study replays."""
from pathlib import Path
from html.parser import HTMLParser
import hashlib,json,subprocess,sys
HERE=Path(__file__).resolve().parent
class Links(HTMLParser):
    def __init__(self):super().__init__();self.refs=[]
    def handle_starttag(self,tag,attrs):self.refs.extend(v for k,v in attrs if k in ['href','src'] and v)
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
    origin=json.loads((HERE/'origin.json').read_text());assert origin['private'] and not origin['publicSelected']
    for path,digest in origin['selectedOriginalFiles'].items():assert sha(HERE/path)==digest,path
    links=0
    for html in HERE.rglob('*.html'):
        p=Links();p.feed(html.read_text())
        for ref in p.refs:
            target=(html.parent/ref).resolve();assert not ref.startswith(('http:','https:','/')) and target.is_relative_to(HERE) and target.is_file(),ref
            links+=1
    before={p.relative_to(HERE).as_posix():sha(p) for p in HERE.rglob('*') if p.is_file()}
    results=[]
    for directory in ['a-place-for-leftovers-v1','what-i-can-see-v1']:
        run=subprocess.run([sys.executable,'-B',str(HERE/directory/'check.py')],cwd=HERE/directory,capture_output=True,text=True)
        if run.returncode:raise ValueError(run.stdout+run.stderr)
        results.append(json.loads(run.stdout))
    after={p.relative_to(HERE).as_posix():sha(p) for p in HERE.rglob('*') if p.is_file()}
    assert before==after,'Book replay drift'
    if (HERE/'fixed-source.json').exists():
        fixed=json.loads((HERE/'fixed-source.json').read_text());actual={p:d for p,d in after.items() if p!='fixed-source.json'};assert fixed['resources']==actual,'Portable manifest drift'
    print(json.dumps(dict(result='pass',bookFiles=len(after),allRelativeLinks=links,allOriginalStudyBytesPreserved=True,allReplayBytesUnchanged=True,studies=results,private=True,publicSelected=False)))
if __name__=='__main__':main()
