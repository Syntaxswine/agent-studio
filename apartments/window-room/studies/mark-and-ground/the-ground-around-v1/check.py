"""Replay and boundary controls for a private constant-foreground study."""
from pathlib import Path
import copy,hashlib,json,subprocess,sys
from html.parser import HTMLParser
import numpy as np
from PIL import Image
import study
HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def require(v,m):
 if not v:raise ValueError(m)
def snap():return {p.relative_to(HERE).as_posix():sha(p) for p in HERE.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
def main():
 before=snap();subprocess.run([sys.executable,'-B',str(HERE/'study.py')],cwd=HERE,check=True);require(snap()==before,'Private regeneration drift')
 origin=json.loads((HERE/'origin.json').read_text());record=json.loads((HERE/'record.json').read_text());rows=study.fields(origin);require(rows==record['fields'],'Field recipe changed')
 require(record['geometry']['triangles']==4608 and not record['geometry']['geometryAltered'],'Original fold changed')
 for f in record['inputs']+origin['unchangedInputs']:require(sha(HERE/f['path'])==f['sha256'],'Unchanged input drift')
 negatives=[];foreBytes=[]
 for v in record['views']:
  visible=np.array(Image.open(HERE/v['mask']['path']))>0;require(sha(HERE/v['mask']['path'])==v['mask']['sha256'],'Mask drift')
  canvases=[np.array(Image.open(HERE/r['image']).convert('RGB')) for r in v['images']];foreground=canvases[0][visible].copy();study.validate_pixels(visible,foreground,canvases,rows)
  require(hashlib.sha256(foreground.tobytes()).hexdigest()==v['foregroundPixelSha256'],'Foreground hash differs')
  for im,canvas in zip(v['images'],canvases):
   require(sha(HERE/im['image'])==im['sha256'],'Native image drift');require(hashlib.sha256(canvas[visible].tobytes()).hexdigest()==im['objectPixelSha256'],'Object control drift')
  original=np.array(Image.open(HERE/v['originalFullControl']['path']).convert('RGB'));control=next(c for c in origin['previousNativeControls'] if c['pose']==v['pose'])
  require(hashlib.sha256(original.tobytes()).hexdigest()==control['previousRgbPixelSha256'],'Previous full control differs')
  require(np.array_equal(original[visible],foreground),'Prior foreground not preserved')
  require(sha(HERE/v['comparison']['path'])==v['comparison']['sha256'],'Comparison drift')
  foreBytes.append(int(foreground.nbytes))
  if v['pose']=='front':
   bad=[a.copy() for a in canvases];y,x=np.argwhere(visible)[0];bad[1][y,x,0]^=1
   try:study.validate_pixels(visible,foreground,bad,rows)
   except ValueError:negatives.append('one-foreground-code-value-change')
   else:raise ValueError('Foreground change accepted')
   bad=[a.copy() for a in canvases];y,x=np.argwhere(~visible)[0];bad[1][y,x,0]^=1
   try:study.validate_pixels(visible,foreground,bad,rows)
   except ValueError:negatives.append('undeclared-empty-ray-colour-change')
   else:raise ValueError('Background drift accepted')
 for name,amount in [('negative-direction',-.01),('overfull-direction',1.01),('nan-direction',float('nan'))]:
  try:study.fields(origin,amount)
  except ValueError:negatives.append(name)
  else:raise ValueError('Invalid direction accepted')
 bad=copy.deepcopy(origin);bad['chosenLinearBrightnessWeights']=[1,1,1]
 try:study.fields(bad)
 except ValueError:negatives.append('unnormalized-control-weights')
 else:raise ValueError('Bad weights accepted')
 bad=copy.deepcopy(origin);bad['tintStocksRgbCode']['warm']=[255,0,255]
 try:study.fields(bad,1)
 except ValueError:negatives.append('out-of-gamut-no-auto-clipping')
 else:raise ValueError('Out-of-gamut field accepted')
 checked=missing=0
 for f in origin['frozenEarlierPrivateFiles']:
  p=HERE.parent/f['path']
  if not p.exists():missing+=1;continue
  require(sha(p)==f['sha256'],'Earlier private piece changed');checked+=1
 class Links(HTMLParser):
  def __init__(self):super().__init__();self.paths=[]
  def handle_starttag(self,tag,attrs):
   for k,v in attrs:
    if k in ['href','src'] and v and not v.startswith('#'):self.paths.append(v)
 links=0
 for p in HERE.glob('*.html'):
  parser=Links();parser.feed(p.read_text(encoding='utf-8'))
  for value in parser.paths:
   target=(p.parent/value).resolve();require(':' not in value and target.is_relative_to(HERE.resolve()) and target.is_file(),'Missing/outside private resource '+value);links+=1
 require('map_Kd r50-forward-uv.png' in (HERE/'materials.mtl').read_text() and (HERE/'r50-forward-uv.png').is_file(),'Original coat reference')
 print(json.dumps(dict(result='pass',allPrivateFilesByteReproduced=len(before),htmlLinks=links,meaningfulRefusals=negatives,originalPrivateFilesVerified=checked,earlierParentFilesAbsentInStandalone=missing,poses=2,grounds=3,foregroundByteCounts=foreBytes,private=True,publicSelected=False,retainedHelpers=[])))
if __name__=='__main__':main()
