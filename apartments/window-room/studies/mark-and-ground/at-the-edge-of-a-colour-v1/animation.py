
"""Private moving collage with fixed geometry/masks/light and per-family tonal RMS."""
from pathlib import Path
import json,math
import numpy as np
from PIL import Image
import study as s
import projection_basis as p
HERE=Path(__file__).resolve().parent
def main():
 o=json.loads((HERE/'origin.json').read_text(encoding='utf-8'));chart=np.array(Image.open(HERE/'signal-chart.png').convert('RGB'));labels=np.array(Image.open(HERE/'colour-labels.png'))
 phases=[2*math.pi*i/8 for i in range(8)];candidates=[s.charts(chart,labels,o,phase=t)[1] for t in phases]
 sigma=[min(c[i]['addedLinearRgbRms'] for c in candidates) for i in range(5)]
 b=json.loads((HERE/'basis-origin.json').read_text(encoding='utf-8'));scene=p.add_receiver(p.load_fold(),b);pr=b['projector'];projector=p.raster(scene,pr['eyeM'],pr['targetM'],pr['orthographicHeightM'],pr['mapSize'],pr['mapSize'])
 camera=next(c['view'] for c in b['cameras'] if c['view']['pose']=='turn');view=p.raster(scene,camera['eyeNativeM'],camera['targetNativeM'],camera['orthographicHeightM'],p.old.W,p.old.H);selection=p.light_selection(view,projector,b)
 (HERE/'frames').mkdir(exist_ok=True);rows=[];frames={'edge':[],'interior':[]}
 for n,t in enumerate(phases):
  result,stats=s.charts(chart,labels,o,phase=t,fixed_sigma=sigma)
  for i in range(5):
   if abs(stats[i]['addedLinearRgbRms']-sigma[i])>1e-12:raise ValueError('Animation RMS changed')
  for k in frames:
   im=Image.fromarray(p.shade(view,selection,result[k],1));path=HERE/'frames'/f'{k}-{n:02d}.png';im.save(path);frames[k].append(im)
   rows.append(dict(mode=k,phaseIndex=n,path=path.relative_to(HERE).as_posix(),sha256=s.sha(path)))
 # Same palette across both GIF previews; exact PNG frames remain authoritative.
 small=[im.resize((im.width//2,im.height//2),Image.Resampling.BOX) for k in frames for im in frames[k]]
 strip=Image.new('RGB',(small[0].width*4,small[0].height*4))
 for i,im in enumerate(small):strip.paste(im,((i%4)*im.width,(i//4)*im.height))
 palette=strip.quantize(colors=256,method=Image.Quantize.MEDIANCUT)
 for k in frames:
  gifs=[im.quantize(palette=palette,dither=Image.Dither.NONE) for im in frames[k]]
  gifs[0].save(HERE/f'{k}-drift.gif',save_all=True,append_images=gifs[1:],duration=230,loop=0,optimize=False,disposal=2)
 strip.save(HERE/'drift-frames.png')
 s.dump(HERE/'animation-record.json',dict(result='pass',phases=8,frameDurationMs=230,fixedPerFamilyAddedLinearRgbRms=sigma,geometryCameraLightMasksAndSignalStrengthUnchanged=True,allPrequantizedChartFamilyRgbMeansFixed=True,frames=rows,gifs=[dict(path=f'{k}-drift.gif',sha256=s.sha(HERE/f'{k}-drift.gif')) for k in frames],limits=['Exact PNG frames retained. GIF previews share one256-colour palette and introduce additional quantization.','The static comparison uses its own per-family safe amplitudes; animation uses the common safe amplitude across all phases.','View-weighted and perceived brightness are not controlled. No electric apparatus/frequency or optical calibration claim.']))
 html=(HERE/'index.html').read_text(encoding='utf-8')
 block='<h2>Images passing behind the marks</h2><figure><img src="edge-drift.gif" alt="Edge-weighted image drift"><figcaption>Edge-weighted image drift. Object, masks, light and signal strength stay still.</figcaption></figure><figure><img src="interior-drift.gif" alt="Interior-weighted image drift"><figcaption>Interior-weighted drift with the same per-family added-signal RMS. GIF palette is a preview; exact PNG frames are retained.</figcaption></figure><p><a href="animation-record.json">Animation controls</a> · <a href="drift-frames.png">All eight phases</a></p>'
 html=html.replace('</main></html>',block+'</main></html>');(HERE/'index.html').write_text(html,encoding='utf-8',newline='\n')
 print(json.dumps(dict(result='pass',phases=8,modeCount=2,frames=16,geometryChanged=False)))
if __name__=='__main__':main()
