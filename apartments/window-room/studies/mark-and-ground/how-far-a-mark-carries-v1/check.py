"""Private self-contained replay and semantic boundary controls."""
from pathlib import Path
from html.parser import HTMLParser
import hashlib,json,subprocess,sys
import numpy as np
from PIL import Image
import study
HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def require(v,m):
 if not v:raise ValueError(m)
def snap():return {p.relative_to(HERE).as_posix():sha(p) for p in HERE.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
def main():
 before=snap();subprocess.run([sys.executable,'-B',str(HERE/'study.py')],cwd=HERE,check=True);require(snap()==before,'Private byte regeneration drift')
 o=json.loads((HERE/'origin.json').read_text(encoding='utf-8'));record=json.loads((HERE/'record.json').read_text(encoding='utf-8'))
 chart=np.array(Image.open(HERE/'broad-chart.png').convert('RGB'));fine=np.array(Image.open(HERE/'fine-chart.png').convert('RGB'));study.validate_chart(chart,fine)
 for r in record['inputs']+o['unchangedInputs']:require(sha(HERE/r['path'])==r['sha256'],'Immutable private input drift')
 for name in ['broad-uv.png','fine-uv.png']:study.validate_chart(chart,np.array(Image.open(HERE/name).convert('RGB')))
 require(record['geometry']['triangles']==4608 and not record['geometry']['scaleChanged'],'Original fold identity changed')
 negatives=[]
 for factor in [2,0,-1,5.0,float('nan')]:
  try:study.periodic_chart(chart,factor)
  except ValueError:negatives.append('invalid-nonbijective-or-undeclared-factor-'+str(factor))
  else:raise ValueError('Invalid factor accepted')
 bad=fine.copy();bad[0,0,0]^=1
 try:study.validate_chart(chart,bad)
 except ValueError:negatives.append('changed-chart-colour-count')
 else:raise ValueError('Histogram mutation accepted')
 masks={}
 for row in record['views']:
  visible=np.array(Image.open(HERE/row['mask']['path']))>0;images=[np.array(Image.open(HERE/v['path']).convert('RGB')) for v in row['images']]
  study.validate_pair(*images,visible);masks[(row['pose'],row['framing'])]=visible
  for entry,canvas in zip(row['images'],images):require(sha(HERE/entry['path'])==entry['sha256'] and hashlib.sha256(canvas.tobytes()).hexdigest()==entry['decodedPixelSha256'],'Native pixels differ')
  if row['framing']=='near':require(np.array_equal(images[0],np.array(Image.open(HERE/f"control-before-change-{row['pose']}.png").convert('RGB'))),'Previous full broad view differs')
  if row['pose']=='front' and row['framing']=='near':
   y,x=np.argwhere(~visible)[0];bad=images[1].copy();bad[y,x,0]^=1
   try:study.validate_pair(images[0],bad,visible)
   except ValueError:negatives.append('changed-empty-ray')
   else:raise ValueError('Empty ray mutation accepted')
 for height in [0,-1,float('nan')]:
  try:study.render(None,None,None,height)
  except ValueError:negatives.append('invalid-framing-'+str(height))
  else:raise ValueError('Invalid framing accepted')
 require(masks[('front','far')].sum()<masks[('front','near')].sum(),'Wider framing did not reduce screen occupancy')
 checked=missing=0
 for f in o['frozenEarlierPrivateFiles']:
  p=HERE.parent/f['path']
  if not p.exists():missing+=1;continue
  require(sha(p)==f['sha256'],'Earlier private piece changed');checked+=1
 class Links(HTMLParser):
  def __init__(self):super().__init__();self.paths=[]
  def handle_starttag(self,tag,attrs):
   for k,v in attrs:
    if k in ['href','src'] and v:self.paths.append(v)
 links=0
 for p in HERE.glob('*.html'):
  parser=Links();parser.feed(p.read_text(encoding='utf-8'))
  for value in parser.paths:
   target=(p.parent/value).resolve();require(':' not in value and target.is_relative_to(HERE.resolve()) and target.is_file(),'Private link missing/outside '+value);links+=1
 require('map_Kd broad-uv.png' in (HERE/'materials.mtl').read_text(encoding='utf-8'),'Default material must be broad selected coat')
 print(json.dumps(dict(result='pass',privateFilesByteReproduced=len(before),htmlLinks=links,meaningfulRefusals=negatives,earlierPrivateFilesVerified=checked,earlierParentFilesAbsentInStandalone=missing,triangleCount=4608,private=True,publicSelected=False,retainedHelpers=[])))
if __name__=='__main__':main()
