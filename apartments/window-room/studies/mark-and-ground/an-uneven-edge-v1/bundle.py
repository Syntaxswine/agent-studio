"""Portable private native/vector study; historical draft retained as unselected."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,zipfile
HERE=Path(__file__).resolve().parent
def sha(data):return hashlib.sha256(data).hexdigest()
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--out',required=True);args=parser.parse_args();out=Path(args.out).resolve()
    if out.exists() or out.suffix!='.zip':raise ValueError('Preserve previous private packs')
    run=subprocess.run([sys.executable,'-B',str(HERE/'check.py')],cwd=HERE,capture_output=True,text=True)
    if run.returncode:raise ValueError(run.stdout+run.stderr)
    files={p.relative_to(HERE).as_posix():p.read_bytes() for p in HERE.rglob('*') if p.is_file() and p.name!='fixed-source.json'}
    fixed=dict(title='An Uneven Edge',private=True,publicSelected=False,resources={p:sha(data) for p,data in sorted(files.items())},retainedDraft='revisions/first-parallel-marks is historical/unselected, with its original known SVG issue and additive archival notice.');files['fixed-source.json']=(json.dumps(fixed,indent=2)+'\n').encode();out.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
        for name,data in sorted(files.items()):
            info=zipfile.ZipInfo(name,(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;archive.writestr(info,data)
    with zipfile.ZipFile(out) as archive:
        if archive.testzip() is not None or any(archive.read(name)!=data for name,data in files.items()):raise ValueError('Private ZIP CRC/bytes drift')
    print(json.dumps(dict(result='pass',zip=str(out),sha256=sha(out.read_bytes()),resources=len(files)-1,portableFiles=len(files),private=True,publicSelected=False)))
if __name__=='__main__':main()
