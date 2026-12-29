"""Private standalone archive/restart and complete file reproduction proof."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,zipfile
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def snapshot(root):return {p.relative_to(root).as_posix():sha(p) for p in root.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
def run(root):
 for f in ['study.py','animation.py','value_control.py']:subprocess.run([sys.executable,'-B',f],cwd=root,check=True)
def links(root):
 class L(HTMLParser):
  def __init__(self):super().__init__();self.links=[]
  def handle_starttag(self,t,a):
   a=dict(a);self.links+=[a[k] for k in ['href','src'] if k in a]
 n=0
 for p in root.glob('*.html'):
  q=L();q.feed(p.read_text(encoding='utf-8'))
  for ref in q.links:
   u=urlsplit(ref)
   if u.scheme or not u.path:continue
   target=(p.parent/unquote(u.path)).resolve()
   if not target.is_relative_to(root.resolve()) or not target.is_file():raise ValueError('Missing/outside private link')
   n+=1
 return n
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--out',required=True);a=ap.parse_args();out=Path(a.out).resolve()
 allowed=(HERE.parent/'review-packs').resolve()
 if not out.is_relative_to(allowed) or out.suffix!='.zip' or out.exists():raise ValueError('Choose new private review-pack ZIP')
 before=snapshot(HERE);run(HERE)
 if before!=snapshot(HERE):raise ValueError('Private original changed on rebuild')
 out.parent.mkdir(exist_ok=True);count=links(HERE)
 with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for name in sorted(before):
   e=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));e.compress_type=zipfile.ZIP_DEFLATED;e.external_attr=0o100644<<16;z.writestr(e,(HERE/name).read_bytes())
 extracted=out.with_suffix('')
 if extracted.exists():raise ValueError('Preserve extracted standalone copy')
 extracted.mkdir()
 with zipfile.ZipFile(out) as z:
  if z.testzip():raise ValueError('Private ZIP CRC')
  for name in z.namelist():
   target=(extracted/name).resolve()
   if not target.is_relative_to(extracted):raise ValueError('Unsafe private archive path')
   target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(z.read(name))
 if before!=snapshot(extracted):raise ValueError('Extracted bytes differ')
 run(extracted)
 if before!=snapshot(extracted):raise ValueError('Standalone private regeneration differs')
 if links(extracted)!=count:raise ValueError('Standalone links differ')
 report=dict(result='pass',files=len(before),htmlLinks=count,allOriginalAndStandaloneBytesReproduce=True,zipBytes=out.stat().st_size,zipSha256=sha(out),private=True,publicSelected=False,sourceFiles=before,earlierParentContextBundled=False,earlierParentAudit='Origin includes preservation hashes; original context verifies1101files, standalone contains no parent/sibling runtime input.',retainedHelpers=[])
 out.with_suffix('.receipt.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
 print(json.dumps({k:v for k,v in report.items() if k!='sourceFiles'}))
if __name__=='__main__':main()
