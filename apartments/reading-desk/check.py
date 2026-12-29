"""Verify saved public files, vector exports and the word-free handoff sample."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import hashlib,json,re,subprocess,xml.etree.ElementTree as ET,ast
from PIL import Image
R=Path(__file__).resolve().parent
def main():
 rec=json.loads((R/'record.json').read_text(encoding='utf-8'))
 for name,row in rec['artifacts'].items():
  p=R/name;assert p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'] and p.stat().st_size==row['bytes'],name
 actual={p.relative_to(R).as_posix() for p in R.rglob('*') if p.is_file() and p!=R/'record.json' and '__pycache__' not in p.parts}
 assert actual==set(rec['artifacts']),'Complete local artifact closure'
 for p in R.glob('*.py'):ast.parse(p.read_text(encoding='utf-8'),filename=p.name)
 for p in (R/'views').glob('*.png'):im=Image.open(p);im.verify()
 ns={'s':'http://www.w3.org/2000/svg'}
 for p in (R/'views').glob('*.svg'):
  root=ET.parse(p).getroot();assert root.tag=='{http://www.w3.org/2000/svg}svg'
  for name in ['paper-surface','card-edge','fold-crease','graphite-impressions','rhythm-horizon','exported-text']:
   assert len(root.findall(f'.//*[@id="{name}"]'))==1,(p.name,name)
  assert root.find('.//s:script',ns) is None and root.find('.//s:foreignObject',ns) is None
  metadata=root.find('.//s:metadata',ns);note=json.loads(metadata.text)['note'];assert isinstance(note,str)
 class Links(HTMLParser):
  def __init__(self):super().__init__();self.refs=[]
  def handle_starttag(self,tag,attrs):self.refs.extend(v for k,v in attrs if k in ['href','src'] and v)
 links=[];parser=Links();parser.feed((R/'index.html').read_text(encoding='utf-8'));links.extend((R,target) for target in parser.refs)
 for p in R.glob('*.md'):links.extend((p.parent,target) for target in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf-8')))
 count=0
 for parent,target in links:
  u=urlsplit(target)
  if u.scheme or u.netloc or not u.path:continue
  assert (parent/unquote(u.path)).resolve().is_file(),target;count+=1
 text=(R/'index.html').read_text(encoding='utf-8')
 for forbidden in ['fetch(','XMLHttpRequest','WebSocket','localStorage','sessionStorage','AudioContext']:
  assert forbidden not in text,forbidden
 assert 'http://www.w3.org/2000/svg' in text and '__STYLE__' not in text and '__CORE__' not in text
 privateMarkers=['C:'+ '/', 'C:'+chr(92), 'file:'+'/'*3, '/'+'Users'+'/']
 for p in R.rglob('*'):
  if p.is_file() and p.suffix in ['.py','.mjs','.js','.html','.md','.json','.txt','.css','.svg']:
   assert not any(marker in p.read_text(encoding='utf-8') for marker in privateMarkers),'Private location: '+p.name
 result=subprocess.run(['node','test.mjs'],cwd=R,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=60,check=True)
 print(json.dumps({'result':'pass','files':len(rec['artifacts']),'links':count,'pureTests':json.loads(result.stdout),'browserInteractionClaimed':False}))
if __name__=='__main__':main()
