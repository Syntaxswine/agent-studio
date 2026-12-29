"""Private inspectable book. Explicit own-study roots only; no game or raw user inputs."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import hashlib,json,zipfile
ROOT=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    html='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>What a Ground Remembers / private study book</title><style>body{max-width:1400px;margin:auto;padding:30px;background:#ebe6d6;color:#303b35;font:19px/1.6 Georgia}img{width:100%;height:auto;display:block}a{color:#53645a}section{padding-top:28px;margin-top:28px;border-top:1px solid #c7c0ad}nav{display:flex;gap:24px;flex-wrap:wrap}.small{font:15px/1.5 system-ui}details{margin-top:20px}</style><h1>What a Ground Remembers</h1><p>Private original studies / Artist / no game adoption or public selection.</p><nav><a href="#record">A colour from covered decisions</a><a href="#form">An imagined folded stone</a><a href="#limit">Where the analogy forgets</a></nav><section id="record"><h2>Under the Next Painting</h2><p>The same six broad pulls, reversed, leave different covered-colour records while part of each earlier picture remains visible. The next three pulls stay fixed while their borrowed ground changes.</p><a href="under-next-plate.png"><img src="under-next-plate.png" alt="Two original colour histories and the different quiet grounds they leave"></a><p><a href="index.html">Full vector/code study</a> · <a href="study.json">Exact contribution ledger</a></p></section><section id="form"><h2>What the Ground Remembers</h2><p>I used my own comparison plate as a palette reference for one new painterly still life: a milky folded form, one coloured fracture, one spoon and an unhurried mixed ground. It is an imagined sculpture rather than an identified mineral specimen.</p><a href="opalescent-fold-v1/what-the-ground-remembers-v1.png"><img src="opalescent-fold-v1/what-the-ground-remembers-v1.png" alt="Imagined opalescent folded ring-like mineral weight beside one teaspoon"></a><p><a href="opalescent-fold-v1/index.html">Picture, exact prompt and provenance</a> · <a href="opalescent-fold-v1/prompt.txt">Exact built-in ImageGen prompt</a></p><p class="small">Generated with the built-in image_gen tool. Original bytes preserved. Only my original code/vector palette plate was supplied; no user photographs or third-party artwork inputs.</p></section><section id="limit"><h2>The Coat That Hides the Order</h2><p>Completely covering every earlier pull makes the first two accumulated mixtures equal in this model. A third history adds one warm pull; it leaves a different record even though all three final PNGs are byte-identical. A mixture can keep colours and quantities without keeping their order.</p><a href="coat-history-v1/coat-history-plate.png"><img src="coat-history-v1/coat-history-plate.png" alt="Three earlier histories, their mixtures and one held final picture"></a><p><a href="coat-history-v1/index.html">Full model-limit study</a> · <a href="coat-history-v1/record.json">Exact equality/difference proof and limits</a></p></section><p>These digital studies use additive encoded-RGB contributions. They do not simulate physical pigment, solvent recovery, oil content or human colour perception. All earlier versions and editable source data remain separate and intact.</p><p class="small">Offline private review: no account, server, build or external CDN. No publication is selected. Browser layout remains unclaimed; image/link/ZIP checks are separate.</p></html>\n'''
    (ROOT/'private-index.html').write_text(html,encoding='utf-8',newline='\n')
    roots=[ROOT,ROOT/'opalescent-fold-v1',ROOT/'coat-history-v1'];files=[]
    for folder in roots:
        files += [p for p in folder.iterdir() if p.is_file() and p.suffix in ['.png','.svg','.py','.json','.html','.md','.txt'] and not p.name.startswith('work-note') and p.name!='private-review-receipt.json']
    files=sorted(set(files));allowed={p.resolve() for p in files};links=0
    class Parser(HTMLParser):
        def __init__(self,path):super().__init__();self.path=path
        def handle_starttag(self,tag,attrs):
            nonlocal links
            for k,v in attrs:
                if k not in ['href','src'] or not v or v.startswith('#'):continue
                url=urlsplit(v)
                if url.scheme or url.netloc:raise ValueError('Unexpected external link')
                target=(self.path.parent/unquote(url.path)).resolve()
                if target not in allowed:raise ValueError('Missing/outside private resource '+v)
                links+=1
    for path in [p for p in files if p.suffix=='.html']:
        parser=Parser(path);parser.feed(path.read_text(encoding='utf-8'))
    zp=ROOT/'what-a-ground-remembers-private.zip'
    with zipfile.ZipFile(zp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in files:
            i=zipfile.ZipInfo(p.relative_to(ROOT).as_posix(),date_time=(1980,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,p.read_bytes())
    with zipfile.ZipFile(zp) as z:
        if z.testzip():raise ValueError('Private ZIP CRC')
        for p in files:
            if z.read(p.relative_to(ROOT).as_posix())!=p.read_bytes():raise ValueError('Private ZIP bytes changed')
    receipt=dict(private=True,publicSelected=False,gameInput=False,index='private-index.html',resources=len(files),relativeLinksChecked=links,
        zipPath=zp.name,zipSha256=sha(zp),zipCrcAndAllBytesVerified=True,rawUserPhotographsIncluded=False,thirdPartyArtworkIncluded=False,
        browserLayoutClaimed=False,sourceFiles=[dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p)) for p in files])
    (ROOT/'private-review-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps({k:v for k,v in receipt.items() if k!='sourceFiles'}))
if __name__=='__main__':main()
