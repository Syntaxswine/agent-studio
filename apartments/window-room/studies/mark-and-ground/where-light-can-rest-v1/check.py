"""Self-contained private replay and boundary controls for the virtual light study."""
from pathlib import Path
from html.parser import HTMLParser
import hashlib,json,subprocess,sys
import numpy as np
from PIL import Image
import study
HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def snap():return {p.relative_to(HERE).as_posix():sha(p) for p in HERE.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
def main():
 before=snap();subprocess.run([sys.executable,'-B',str(HERE/'study.py')],cwd=HERE,check=True);need(snap()==before,'Private replay byte drift')
 o=json.loads((HERE/'origin.json').read_text(encoding='utf-8'));record=json.loads((HERE/'record.json').read_text(encoding='utf-8'))
 for f in o['unchangedInputs']+record['inputs']:need(sha(HERE/f['path'])==f['sha256'],'Fixed private input drift')
 need(record['originalFold']['triangles']==4608 and not record['originalFold']['geometryChanged'] and record['newReceiver']['triangles']==2,'Scene identity changed')
 fold=study.load_fold();scene=study.add_receiver(fold,o);pr=o['projector'];light=study.raster(scene,pr['eyeM'],pr['targetM'],pr['orthographicHeightM'],pr['mapSize'],pr['mapSize'])
 c=o['cameras'][0]['view'];v=study.raster(scene,c['eyeNativeM'],c['targetNativeM'],c['orthographicHeightM'],study.old.W,study.old.H);s=study.light_selection(v,light,o);chart=np.array(Image.open(HERE/'signal-chart.png').convert('RGB'))
 off=study.shade(v,s,chart,0);on=study.shade(v,s,chart,1);study.validate_change(v,s,off,on);neg=[]
 for amount in [-.01,1.01,float('nan')]:
  try:study.shade(v,s,chart,amount)
  except ValueError:neg.append('signal-outside-declared-range-'+str(amount))
  else:raise ValueError('Invalid signal strength accepted')
 for height in [0,-1,float('nan')]:
  try:study.raster(None,None,None,height,10,10)
  except ValueError:neg.append('invalid-framing-'+str(height))
  else:raise ValueError('Invalid framing accepted')
 allowed=np.zeros_like(v['visible']);allowed[v['visible']]=s['lit']
 bad=on.copy();y,x=np.argwhere(~allowed)[0];bad[y,x,0]^=1
 try:study.validate_change(v,s,off,bad)
 except ValueError:neg.append('changed-unilluminated-pixel')
 else:raise ValueError('Unlit pixel edit accepted')
 try:study.validate_change(v,s,off,off)
 except ValueError:neg.append('signal-present-but-no-visible-change')
 else:raise ValueError('Empty signal comparison accepted')
 bypass=dict(s);bypass['lit']=s['inside'].copy();bad=study.shade(v,bypass,chart,1)
 try:study.validate_change(v,s,off,bad)
 except ValueError:neg.append('occluded-surfaces-incorrectly-illuminated')
 else:raise ValueError('Shadow bypass accepted')
 for row in record['views']:
  for image in row['images']:need(sha(HERE/image['path'])==image['sha256'],'Saved image/GIF drift')
  allowed=np.array(Image.open(HERE/f"{row['pose']}-light-mask.png"))>0;frames=[]
  with Image.open(HERE/f"{row['pose']}-pulse.gif") as gif:
   need(gif.n_frames==8,'GIF frame count')
   for i in range(gif.n_frames):gif.seek(i);frames.append(np.array(gif.convert('RGB')))
  need(all(not np.any(np.any(frame!=frames[0],axis=2)&~allowed) for frame in frames),'Decoded GIF changes unlit pixels')
  need(row['occludedReceiverPixels']>0 and row['litReceiverPixels']>0 and row['litFoldPixels']>0,'Receiver/fold visibility controls')
  need(row['priorNativeSamplesAndFullPixelsReproduced'] and row['foldFootprintUnchangedWithReceiver'],'Prior native geometry/pixel controls')
 checked=missing=0
 for f in o['frozenEarlierPrivateFiles']:
  p=HERE.parent/f['path']
  if not p.exists():missing+=1;continue
  need(sha(p)==f['sha256'],'Earlier private artifact changed');checked+=1
 class Links(HTMLParser):
  def __init__(self):super().__init__();self.paths=[]
  def handle_starttag(self,t,attrs):
   for k,value in attrs:
    if k in ['src','href'] and value:self.paths.append(value)
 links=0
 for p in HERE.glob('*.html'):
  parser=Links();parser.feed(p.read_text(encoding='utf-8'))
  for value in parser.paths:
   target=(p.parent/value).resolve();need(':' not in value and target.is_relative_to(HERE.resolve()) and target.is_file(),'Missing/outside private link '+value);links+=1
 need(snap()==before,'Controls changed saved source/output bytes')
 print(json.dumps(dict(result='pass',privateFilesReproduced=len(before),htmlLinks=links,refusals=neg,earlierPrivateFilesVerified=checked,earlierParentFilesAbsentInStandalone=missing,originalFoldTriangles=4608,newReceiverTriangles=2,views=2,framesPerGif=8,fixedPaletteUnlitPixelsExact=True,private=True,publicSelected=False,retainedHelpers=[])))
if __name__=='__main__':main()
