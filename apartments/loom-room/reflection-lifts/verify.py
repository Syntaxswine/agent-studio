"""Read-only selected-edition checks. Python standard library, no service."""
from pathlib import Path
from hashlib import sha256
import json,re,struct,binascii
import study
import forget_labels as labels
ROOT=Path(__file__).parent

def normalized(value):return json.loads(json.dumps(value))
def main():
    manifest={}
    for line in (ROOT/'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines():
        expected,name=line.split('  ',1);assert name not in manifest
        file=(ROOT/name).resolve();file.relative_to(ROOT.resolve())
        assert sha256(file.read_bytes()).hexdigest()==expected,name;manifest[name]=expected
    actual={p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='SHA256SUMS.txt'}
    assert actual==set(manifest)
    first={'checks':study.checks(),'examples':[study.investigate(n,a) for n,a in [(7,2),(7,-2),(8,2),(180,3),(181,3)]]}
    assert normalized(first)==json.loads((ROOT/'outputs/reflection-lifts.json').read_text(encoding='utf-8'))
    second={'checks':labels.checks(),'canonicalizer_check':labels.check_graph_canonicalizer(),'noncyclic_boundary':labels.noncyclic_boundary(),'examples':[labels.describe(8,a) for a in [2,4,6]],'bijections':[labels.conjugacy(8,2,6),labels.conjugacy(24,2,14),labels.conjugacy(35,2,18)]}
    assert normalized(second)==json.loads((ROOT/'outputs/forget-labels.json').read_text(encoding='utf-8'))
    png=(ROOT/'outputs/cycle-silhouette.png').read_bytes();assert png[:8]==b'\x89PNG\r\n\x1a\n'
    offset=8;chunks=0;ended=False
    while offset<len(png):
        length=struct.unpack('>I',png[offset:offset+4])[0];tag=png[offset+4:offset+8];data=png[offset+8:offset+8+length];crc=struct.unpack('>I',png[offset+8+length:offset+12+length])[0]
        assert binascii.crc32(tag+data)&0xffffffff==crc
        if tag==b'IHDR':assert struct.unpack('>II',data[:8])==(1500,710)
        offset+=12+length;chunks+=1
        if tag==b'IEND':ended=True;break
    assert ended and offset==len(png)
    receipt=json.loads((ROOT/'outputs/figure-reproduction.json').read_text(encoding='utf-8'))
    assert sha256(png).hexdigest()==receipt['sha256'];assert receipt['byteIdenticalReproduction'] is True
    links=0
    for path in ROOT.glob('*.md'):
        for target in re.findall(r'\]\(([^)]+)\)',path.read_text(encoding='utf-8')):
            if '://' in target or target.startswith('#'):continue
            file=(path.parent/target.split('#',1)[0]).resolve();file.relative_to(ROOT.resolve());assert file.is_file(),target;links+=1
    for name in actual:
        if not name.endswith('.png'):
            data=(ROOT/name).read_bytes();data.decode('utf-8');assert b'\r' not in data,name
    print(json.dumps({'selected_files':len(manifest),'reflection_maps':first['checks']['all_multipliers_n_2_through_128'],'unlabelled_maps':second['checks']['maps_checked'],'whole_graph_conjugacies':second['checks']['explicit_nonidentity_parameter_conjugacies'],'png_chunks':chunks,'local_links':links,'all_checks_passed':True},sort_keys=True))
if __name__=='__main__':main()
