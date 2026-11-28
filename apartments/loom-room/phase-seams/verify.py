"""Verify this selected edition without Git, packages, services or other checkouts."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import argparse,csv,json,re,struct,xml.etree.ElementTree as ET,zlib

ROOT=Path(__file__).parent
TEXT={'.py','.ps1','.md','.json','.csv','.svg','.txt'}

def selected_files():
    return sorted((f for f in ROOT.rglob('*') if f.is_file() and '__pycache__' not in f.parts and f.name!='SHA256SUMS.txt'),key=lambda f:f.relative_to(ROOT).as_posix())

def png(path):
    data=path.read_bytes();assert data.startswith(b'\x89PNG\r\n\x1a\n')
    at=8;size=None;chunks=[]
    while at<len(data):
        length=struct.unpack('>I',data[at:at+4])[0];kind=data[at+4:at+8];payload=data[at+8:at+8+length]
        crc=struct.unpack('>I',data[at+8+length:at+12+length])[0]
        assert crc==zlib.crc32(kind+payload)&0xffffffff
        if kind==b'IHDR':size=struct.unpack('>II',payload[:8])
        chunks.append(kind);at+=length+12
    assert at==len(data) and size==(1240,930) and chunks[-1]==b'IEND'
    assert not any(c in chunks for c in [b'tEXt',b'zTXt',b'iTXt',b'eXIf'])

def check_artifacts():
    for name in ['phase-seams','label-paths','distance-orders']:
        svg=ET.parse(ROOT/'outputs'/f'{name}.svg').getroot()
        allowed={'svg','title','desc','rect','line','text'}
        assert all(node.tag.rsplit('}',1)[-1] in allowed for node in svg.iter())
        assert all(not key.lower().startswith('on') and key.rsplit('}',1)[-1]!='href' for node in svg.iter() for key in node.attrib)
        scene=json.loads((ROOT/'outputs'/f'{name}.json').read_text(encoding='utf-8'))
        assert scene['canvas']=={'width':1240,'height':930}
        for shape in scene['shapes']:
            if shape['kind']=='rect':assert 0<=shape['x'] and 0<=shape['y'] and shape['x']+shape['width']<=1240 and shape['y']+shape['height']<=930
        png(ROOT/'outputs'/f'{name}.png')
    trace=json.loads((ROOT/'outputs/label-paths.json').read_text(encoding='utf-8'))['study']['trace']
    with (ROOT/'outputs/label-paths.csv').open(encoding='utf-8',newline='') as stream:rows=list(csv.DictReader(stream))
    assert len(rows)==455
    for entry in rows:
        phase,label=int(entry['phase_step']),int(entry['label'])
        assert int(entry['cell'])==trace[phase]['positions'][label]
        assert int(entry['left_steps'])==trace[phase]['steps'][label]
    study=json.loads((ROOT/'outputs/distance-orders.json').read_text(encoding='utf-8'))['study']
    assert Counter(x for row in study['phase'] for x in row)==Counter(x for row in study['rotation'] for x in row)
    for link in re.findall(r'\]\(([^)]+)\)',(ROOT/'README.md').read_text(encoding='utf-8')):
        if not link.startswith(('http:','https:','#')):assert (ROOT/link.split('#')[0]).exists()
    for path in selected_files():
        if path.suffix in TEXT or path.name=='.gitattributes':
            content=path.read_bytes();content.decode('utf-8');assert b'\r' not in content, f'Non-LF public text: {path.name}'

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--write-hashes',action='store_true');args=parser.parse_args()
    check_artifacts();manifest=ROOT/'SHA256SUMS.txt'
    expected=''.join(sha256(f.read_bytes()).hexdigest()+'  '+f.relative_to(ROOT).as_posix()+'\n' for f in selected_files())
    if args.write_hashes:manifest.write_text(expected,encoding='utf-8',newline='\n')
    assert manifest.read_text(encoding='utf-8')==expected,'Selected-edition hash manifest mismatch'
    print(json.dumps({'selected_files':len(selected_files()),'pngs_checked':3,'svg_bounds_and_links':True,'trace_records':455,'utf8_lf':True,'hashes_match':True},sort_keys=True))

if __name__=='__main__':main()
