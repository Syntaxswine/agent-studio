"""Private portable snapshot, with file hashes rather than an invented Git identity."""
from pathlib import Path
import argparse,hashlib,json,zipfile
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;DIRS=['what-i-used-most-v1','what-i-used-most-ground-controls-v1','emphasis-and-ground-v1']
def sha(data):return hashlib.sha256(data).hexdigest()
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--out',required=True);args=parser.parse_args();p=(BASE/args.out).resolve();allowed=(BASE/'review-packs').resolve()
    if not p.is_relative_to(allowed) or p.suffix!='.zip' or p.exists():raise ValueError('Choose a new private review-packs ZIP path')
    files={f.relative_to(BASE).as_posix():f.read_bytes() for d in DIRS for f in (BASE/d).rglob('*') if f.is_file() and '__pycache__' not in f.parts};manifest=dict(kind='private exact-file study snapshot; not a Git commit',entry='emphasis-and-ground-v1/index.html',resources=[dict(path=k,sha256=sha(v)) for k,v in sorted(files.items())],private=True,publicSelected=False,gamePayload=False)
    files['fixed-source.json']=(json.dumps(manifest,indent=2)+'\n').encode('utf-8');files['index.html']=b'<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=emphasis-and-ground-v1/index.html"><title>Emphasis and Ground</title><a href="emphasis-and-ground-v1/index.html">Open private review</a>\n';p.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(p,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name,data in sorted(files.items()):info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,data)
    with zipfile.ZipFile(p) as z:
        if z.testzip() is not None or any(z.read(k)!=v for k,v in files.items()):raise ValueError('Private ZIP CRC/byte mismatch')
    receipt=dict(result='pass',private=True,publicSelected=False,zipPath=str(p),zipSha256=sha(p.read_bytes()),sourceResourceFiles=len(manifest['resources']),allResourceBytesAndCrcVerified=True,entry=manifest['entry'],retainedHelpers=[]);p.with_suffix('.receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps(receipt))
if __name__=='__main__':main()
