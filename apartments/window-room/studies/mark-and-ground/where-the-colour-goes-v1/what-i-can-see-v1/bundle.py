"""Portable private native study; preserves previous named outputs."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,zipfile
HERE=Path(__file__).resolve().parent
def sha(data):return hashlib.sha256(data).hexdigest()
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--out',required=True);args=parser.parse_args();out=Path(args.out).resolve()
    if out.exists() or out.suffix!='.zip':raise ValueError('Choose a new named private ZIP')
    run=subprocess.run([sys.executable,'-B',str(HERE/'check.py')],cwd=HERE,capture_output=True,text=True)
    if run.returncode:raise ValueError(run.stdout+run.stderr)
    files={p.name:p.read_bytes() for p in HERE.iterdir() if p.is_file() and p.name!='fixed-source.json'}
    fixed=dict(title='What I Can See',private=True,publicSelected=False,resources={name:sha(data) for name,data in sorted(files.items())},sourceInputs='Original native geometry and palette, no raster inputs, photographs, external artwork or game payload.')
    files['fixed-source.json']=(json.dumps(fixed,indent=2)+'\n').encode();out.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
        for name,data in sorted(files.items()):
            info=zipfile.ZipInfo(name,(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;archive.writestr(info,data)
    with zipfile.ZipFile(out) as archive:
        if archive.testzip() is not None or any(archive.read(k)!=v for k,v in files.items()):raise ValueError('Portable bytes/CRC differ')
    print(json.dumps(dict(result='pass',zip=str(out),sha256=sha(out.read_bytes()),resources=len(files)-1,portableFiles=len(files),private=True,publicSelected=False)))
if __name__=='__main__':main()
