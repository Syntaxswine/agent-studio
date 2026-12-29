
"""Portable private replay; no public upload or server."""
from pathlib import Path
import hashlib,json,subprocess,sys,zipfile
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 out=BASE/'review-packs/what-the-brush-carries-private-20261129.zip';replay=BASE/'portable-replays/what-the-brush-carries-private-20261129'
 if out.exists() or replay.exists():raise ValueError('Preserve named previous outputs')
 files=sorted(p for p in HERE.rglob('*') if p.is_file() and '__pycache__' not in p.parts);hashes={p.relative_to(HERE).as_posix():sha(p) for p in files};out.parent.mkdir(exist_ok=True)
 with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for p in files:
   info=zipfile.ZipInfo(p.relative_to(HERE).as_posix(),date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,p.read_bytes())
 with zipfile.ZipFile(out) as z:
  if z.testzip() is not None or set(z.namelist())!=set(hashes):raise ValueError('Portable CRC/file set')
  replay.mkdir(parents=True)
  for name in z.namelist():
   p=(replay/name).resolve()
   if not p.is_relative_to(replay.resolve()):raise ValueError('Unsafe ZIP member')
   p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(name))
 for name,digest in hashes.items():
  if sha(replay/name)!=digest:raise ValueError('Portable copy mismatch')
 run=subprocess.run([sys.executable,'-B',str(replay/'check.py')],cwd=replay,capture_output=True,text=True,check=True)
 result=json.loads(run.stdout.splitlines()[-1])
 for name,digest in hashes.items():
  if sha(replay/name)!=digest:raise ValueError('Portable regeneration drift')
 receipt=dict(result='pass',sourceStudy=str(HERE),zip=str(out),zipSha256=sha(out),zipBytes=out.stat().st_size,files=len(files),everyExtractedByteReproduced=True,replay=result,private=True,publicSelected=False,retainedHelpers=[])
 out.with_suffix('.receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');print(json.dumps(receipt))
if __name__=='__main__':main()
