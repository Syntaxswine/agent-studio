from pathlib import Path
import argparse,hashlib,json,subprocess,sys,zipfile
HERE=Path(__file__).resolve().parent
def sha(data):return hashlib.sha256(data).hexdigest()
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--out',required=True);args=parser.parse_args();out=Path(args.out).resolve()
    if out.exists() or out.suffix!='.zip':raise ValueError('Keep previous private packages')
    run=subprocess.run([sys.executable,'-B',str(HERE/'check.py')],cwd=HERE,capture_output=True,text=True)
    if run.returncode:raise ValueError(run.stdout+run.stderr)
    files={p.relative_to(HERE).as_posix():p.read_bytes() for p in HERE.rglob('*') if p.is_file() and p.name!='fixed-source.json'}
    fixed=dict(title='Where the Colour Goes',private=True,publicSelected=False,resources={p:sha(d) for p,d in sorted(files.items())});files['fixed-source.json']=(json.dumps(fixed,indent=2)+'\n').encode();out.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
        for name,data in sorted(files.items()):
            info=zipfile.ZipInfo(name,(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;archive.writestr(info,data)
    with zipfile.ZipFile(out) as archive:assert archive.testzip() is None and all(archive.read(k)==v for k,v in files.items())
    print(json.dumps(dict(result='pass',zip=str(out),sha256=sha(out.read_bytes()),resources=len(files)-1,portableFiles=len(files),private=True,publicSelected=False)))
if __name__=='__main__':main()
