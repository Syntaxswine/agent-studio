from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote,urlsplit
import hashlib,json,subprocess,sys,tempfile,zipfile
HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
class Links(HTMLParser):
    def __init__(self):super().__init__();self.links=[]
    def handle_starttag(self,tag,attrs):
        for key,value in attrs:
            if key in ['href','src'] and value:self.links.append(value)
def check_links(root):
    count=0
    for html in root.rglob('*.html'):
        parser=Links();parser.feed(html.read_text(encoding='utf-8'))
        for ref in parser.links:
            parsed=urlsplit(ref)
            if parsed.scheme or parsed.netloc:raise ValueError('External private pack reference')
            p=(html.parent/unquote(parsed.path)).resolve()
            if not p.is_relative_to(root.resolve()) or not p.is_file():raise ValueError('Broken private pack reference '+ref)
            count+=1
    return count
def main():
    subprocess.run([sys.executable,'-B',str(HERE/'check.py')],cwd=HERE,check=True);out=HERE.parent/'review-packs/a-room-for-blue-private-20261129.zip';receipt=out.with_suffix('.portable-proof.json');out.parent.mkdir(exist_ok=True)
    if out.exists() or receipt.exists():raise ValueError('Preserve private fixed packs')
    files=[p for p in HERE.rglob('*') if p.is_file() and '__pycache__' not in p.parts];links=check_links(HERE);resources=[dict(path=p.relative_to(HERE).as_posix(),sha256=sha(p)) for p in sorted(files)];meta=dict(title='A Room for Blue',resources=resources,relativeLinks=links,private=True,publicSelected=False,scope='Self-contained original unchanged curved ring and vector coat, three uniform neutral grounds plus one original composed ground, twelve native views and editable form/background sources. No game payload or supplied photos.')
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in sorted(files):entry=zipfile.ZipInfo(p.relative_to(HERE).as_posix(),(1980,1,1,0,0,0));entry.compress_type=zipfile.ZIP_DEFLATED;z.writestr(entry,p.read_bytes())
        entry=zipfile.ZipInfo('portable-source.json',(1980,1,1,0,0,0));entry.compress_type=zipfile.ZIP_DEFLATED;z.writestr(entry,(json.dumps(meta,indent=2)+'\n').encode())
    with tempfile.TemporaryDirectory(prefix='private-room-blue-rebuild-') as temp:
        root=Path(temp)
        with zipfile.ZipFile(out) as z:
            if z.testzip() is not None:raise ValueError('ZIP CRC')
            z.extractall(root)
        before={p.relative_to(root).as_posix():sha(p) for p in root.rglob('*') if p.is_file()};subprocess.run([sys.executable,'-B',str(root/'check.py')],cwd=root,check=True);after={p.relative_to(root).as_posix():sha(p) for p in root.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
        if before!=after:raise ValueError('Private extracted byte drift')
        if check_links(root)!=links:raise ValueError('Private extracted links drift')
    result=dict(result='pass',zipPath=str(out),zipSha256=sha(out),sourceResources=len(files),portableFiles=len(before),relativeLinks=links,allExtractedBytesUnchangedAfterReproduction=True,zipCrcPass=True,private=True,publicSelected=False);receipt.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps(result))
if __name__=='__main__':main()
