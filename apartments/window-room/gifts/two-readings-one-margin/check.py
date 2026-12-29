"""Read-only checks for the saved gift and its actual authored inventory."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import hashlib,json,math,xml.etree.ElementTree as ET
from PIL import Image
R=Path(__file__).resolve().parent
def require(ok,msg):
 if not ok:raise ValueError(msg)
def area(p):return abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:]+p[:1])))/2
def main():
 d=json.loads((R/'source.json').read_text(encoding='utf-8'));rec=json.loads((R/'record.json').read_text(encoding='utf-8'))
 require(len(d['pieces'])==12 and len(d['readings'])==2,'Original finite inventory')
 require(d['readings'][0]['places']!=d['readings'][1]['places'],'Distinct arrangements')
 for reading in d['readings']:
  require(len(reading['places'])==len(d['pieces']),'Each mark used once')
  for piece,(x,y,angle) in zip(d['pieces'],reading['places']):
   require(all(math.isfinite(z) for z in (x,y,angle)),'Finite proper placement')
   a=math.radians(angle);ca,sa=math.cos(a),math.sin(a)
   require(abs(ca*ca+sa*sa-1)<1e-14,'Proper unit rotation')
   transformed=[(x+u*ca-v*sa,y+u*sa+v*ca) for u,v in piece[2]]
   require(all(70<px<970 and 80<py<710 for px,py in transformed),'Authored marks fit the picture; none clipped away')
 areas=[area(p[2]) for p in d['pieces']];require(areas==rec['areaByPiece'],'Authored area inventory')
 def rgb(s):return [int(s[i:i+2],16) for i in (1,3,5)]
 mean=[round(sum(a*rgb(d['palette'][p[1]])[c] for a,p in zip(areas,d['pieces']))/sum(areas)) for c in range(3)]
 require(mean==rec['commonColourRGB'],'Collected colour from original marks')
 for name,row in rec['artifacts'].items():
  p=R/name;require(p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'] and p.stat().st_size==row['bytes'],'Saved identity: '+name)
 for name in ['room','between','weather']:
  im=Image.open(R/'views'/f'{name}.png');im.verify();root=ET.parse(R/'views'/f'{name}.svg').getroot();require(root.attrib['viewBox']=='0 0 1200 820','SVG dimensions')
  clips={e.attrib.get('id'):e for e in root.iter() if e.tag.endswith('rect') and e.attrib.get('id') in ['first-reveal','reveal']}
  require(len(clips)==2 and float(clips['first-reveal'].attrib['width'])+float(clips['reveal'].attrib['width'])==900,'Complementary page regions; readings never overprint each other')
 class Links(HTMLParser):
  def __init__(self):super().__init__();self.refs=[]
  def handle_starttag(self,tag,attrs):self.refs.extend(v for k,v in attrs if k in ['src','href'] and v)
 parser=Links();text=(R/'index.html').read_text(encoding='utf-8');parser.feed(text);links=0
 for target in parser.refs:
  u=urlsplit(target)
  if u.scheme or u.netloc or not u.path:continue
  require((R/unquote(u.path)).resolve().is_file(),'Relative page link: '+target);links+=1
 for forbidden in ['fetch(','XMLHttpRequest','WebSocket','localStorage','sessionStorage','AudioContext']:
  require(forbidden not in text,'No implicit network/storage/audio: '+forbidden)
 print(json.dumps(dict(result='passed saved gift checks',artifacts=len(rec['artifacts']),pieces=12,readings=2,relativeLinks=links,margin=rec['commonColourHex'],scope='Original digital mark inventory and saved files; no physical, optical or recipient-code result')))
if __name__=='__main__':main()
