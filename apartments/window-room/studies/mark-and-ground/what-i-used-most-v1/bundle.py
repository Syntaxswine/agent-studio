from pathlib import Path
import argparse,hashlib,json,subprocess,sys,zipfile
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
def sha(data):return hashlib.sha256(data).hexdigest()
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--out',required=True);args=parser.parse_args();p=(BASE/'review-packs'/args.out).resolve()
    if not p.is_relative_to((BASE/'review-packs').resolve()) or p.suffix!='.zip' or p.exists():raise ValueError('Choose a new private ZIP name')
    files={f.relative_to(HERE).as_posix():f.read_bytes() for f in HERE.rglob('*') if f.is_file() and '__pycache__' not in f.parts};manifest=dict(kind='Private exact-file original study, not a Git commit',entry='index.html',resources=[dict(path=k,sha256=sha(v)) for k,v in sorted(files.items())],private=True,publicSelected=False,gamePayload=False);files['fixed-source.json']=(json.dumps(manifest,indent=2)+'\n').encode();p.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(p,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name,data in sorted(files.items()):info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,data)
    proof=BASE/'review-packs'/(p.stem+'-portable-proof')
    if proof.exists():raise ValueError('Preserve named private portable proof')
    proof.mkdir()
    with zipfile.ZipFile(p) as z:
        if z.testzip() is not None or any(z.read(k)!=v for k,v in files.items()):raise ValueError('Private ZIP byte/CRC drift')
        for name in z.namelist():
            if not (proof/name).resolve().is_relative_to(proof.resolve()):raise ValueError('Unsafe private ZIP path')
        z.extractall(proof)
    before={f.relative_to(proof).as_posix():sha(f.read_bytes()) for f in proof.rglob('*') if f.is_file()};run=subprocess.run([sys.executable,'-B','check.py'],cwd=proof,capture_output=True,text=True)
    if run.returncode:raise ValueError(run.stderr)
    after={f.relative_to(proof).as_posix():sha(f.read_bytes()) for f in proof.rglob('*') if f.is_file()}
    if before!=after:raise ValueError('Independent portable exact regeneration drift')
    receipt=dict(result='pass',zipPath=str(p),zipSha256=sha(p.read_bytes()),resourceFiles=len(manifest['resources']),allPortableFilesReproduced=len(before),allResourceBytesAndCrcVerified=True,portableCheck=json.loads(run.stdout),private=True,publicSelected=False,retainedHelpers=[]);p.with_suffix('.receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps(receipt))
if __name__=='__main__':main()
