"""Check this small selected art packet, without a shared toolchain/server."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import hashlib,json,xml.etree.ElementTree as ET
from PIL import Image
ROOT=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    record=json.loads((ROOT/'record.json').read_text());assert record['publicSelected'] and not record['private'];assert record['sourceInput']['externalFiles']==[]
    assert record['exactRasterChecks']['overlapPixels']==70854 and len(record['exactRasterChecks']['pairRegions'])==6
    for name,digest in record['outputs'].items():assert sha(ROOT/name)==digest,(name,'output changed')
    for name in ['surface.png','second-light.png','second-light-plate.png']:
        with Image.open(ROOT/name) as im:assert im.size==((1480,700) if name.endswith('plate.png') else (1200,900));assert not im.info
    for name in ['surface.svg','second-light.svg']:
        tree=ET.parse(ROOT/name);ids=[e.attrib['id'] for e in tree.iter() if 'id' in e.attrib];assert len(ids)==len(set(ids))
        for e in tree.iter():
            for k,v in e.attrib.items():
                assert not k.endswith('href'),'External SVG input'
                if v.startswith('url(#'):assert v[5:-1] in ids,'Missing clip/mask'
    paths=set()
    class Links(HTMLParser):
        def handle_starttag(self,tag,attrs):
            for key,value in attrs:
                if key not in ['href','src'] or value.startswith('#'):continue
                url=urlsplit(value);assert not url.scheme and not url.netloc
                path=(ROOT/unquote(url.path)).resolve();assert path.is_relative_to(ROOT.resolve()) and path.is_file();paths.add(path.name)
    parser=Links();parser.feed((ROOT/'index.html').read_text())
    for name in ['study.py','record.json','README.md','index.html','surface.svg','second-light.svg']:
        text=(ROOT/name).read_text();assert all(term not in text for term in ['C:/','C:\\','codex-clipboard','generated_images','ROOT.parent','api_key'])
    print(json.dumps(dict(result='pass',outputHashes=5,parsedSvgFiles=2,relativeHtmlResources=len(paths),sourceInputs=0,serverNeeded=False)))
if __name__=='__main__':main()
