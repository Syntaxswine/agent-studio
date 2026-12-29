"""Read-only publication checks for selected original artwork and source notebooks."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import hashlib,json,re,ast,math,xml.etree.ElementTree as ET
from PIL import Image
ROOT=Path(__file__).resolve().parent
COLLECTIONS=('mark-and-ground','common-colour-v1','delayed-field-v1')

def require(value,message):
 if not value:raise ValueError(message)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 selection=json.loads((ROOT/'public-selection.json').read_text(encoding='utf-8'));counts=dict(selectedFiles=0,images=0,svg=0,python=0,htmlLinks=0,objects=0);missing=[];materials=[]
 for row in selection['files']+selection.get('supplementalFiles',[]):
  p=ROOT/row['path'];require(p.is_file() and sha(p)==row['sha256'] and p.stat().st_size==row['bytes'],'Selected file identity: '+row['path']);counts['selectedFiles']+=1
  if p.suffix.lower() in ['.png','.gif','.jpg','.jpeg']:
   require(row['originalSha256']==row['sha256'],'Artwork media must remain byte-exact');im=Image.open(p);im.verify();counts['images']+=1
 paths=[r['path'] for r in selection['files']+selection.get('supplementalFiles',[])]
 require(len(paths)==len(set(paths)),'Selection paths must be distinct')
 actual={p.relative_to(ROOT).as_posix() for name in COLLECTIONS for p in (ROOT/'studies'/name).rglob('*') if p.is_file()}
 require(actual=={p for p in paths if p.startswith('studies/')},'Complete selected notebook closure')
 class Links(HTMLParser):
  def __init__(self):super().__init__();self.refs=[]
  def handle_starttag(self,tag,attrs):self.refs.extend(v for k,v in attrs if k in ['href','src'] and v)
 for p in (p for name in COLLECTIONS for p in (ROOT/'studies'/name).rglob('*')):
  if not p.is_file():continue
  require(not p.name.startswith(('work-note','allocation-start','private-review','private-index')) and p.suffix not in ['.log','.pyc','.zip'],'Private operational/replay file excluded: '+str(p))
  if p.suffix.lower() in ['.py','.json','.md','.txt','.html','.svg','.obj','.mtl','.mjs']:
   text=p.read_text(encoding='utf-8');require(not re.search(r'C:[/\\]|file:///|/Users/',text),'Private machine location: '+str(p))
   if p.suffix=='.py':ast.parse(text,filename=str(p));counts['python']+=1
   if p.suffix=='.json':json.loads(text)
   if p.suffix=='.svg':ET.fromstring(text);counts['svg']+=1
   if p.suffix=='.html':
    q=Links();q.feed(text)
    for target in q.refs:
     u=urlsplit(target)
     if u.scheme or u.netloc or not u.path:continue
     dest=(p.parent/unquote(u.path)).resolve()
     if not(dest.is_relative_to(ROOT.resolve()) and dest.is_file()):missing.append(dict(page=p.relative_to(ROOT).as_posix(),target=target))
     counts['htmlLinks']+=1
   if p.suffix=='.md':
    for target in re.findall(r'\]\(([^)]+)\)',text):
     u=urlsplit(target)
     if u.scheme or u.netloc or not u.path:continue
     dest=(p.parent/unquote(u.path)).resolve()
     if not(dest.is_relative_to(ROOT.resolve()) and dest.is_file()):missing.append(dict(page=p.relative_to(ROOT).as_posix(),target=target))
     counts['htmlLinks']+=1
   if p.suffix=='.obj':
    nv=0
    for line in text.splitlines():
     w=line.split()
     if not w:continue
     if w[0] in ['v','vn','vt']:require(all(math.isfinite(float(x)) for x in w[1:]),'Finite OBJ data');nv+=w[0]=='v'
     if w[0]=='mtllib':
      for target in w[1:]:
       if not(p.parent/target).is_file():materials.append(dict(mesh=p.relative_to(ROOT).as_posix(),missingMaterial=target))
    require(nv>0,'Actual OBJ positions');counts['objects']+=1
 require(not missing,'Broken relative links: '+json.dumps(missing[:20]))
 require(not materials,'Missing OBJ material libraries: '+json.dumps(materials))
 print(json.dumps(dict(result='passed selected-file/media/source/link checks',**counts,geometryOnlyMaterialReferences=materials,limits='Historical numerical records keep their own scopes; this check makes no physical or browser-layout claim')))
if __name__=='__main__':main()
