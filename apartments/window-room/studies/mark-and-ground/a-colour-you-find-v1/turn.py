"""A short original turn; camera motion only, not a material-physics model."""
from pathlib import Path
import hashlib,importlib.util,json,math
import numpy as np
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('own_colour_turn',HERE/'study.py');study=importlib.util.module_from_spec(spec);spec.loader.exec_module(study)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 controls=json.loads((HERE/'glaze.json').read_text());regions=study.mask(controls['periodicChartPolygons']);coat,ground=study.undercoat();_,mesh=study.width.prior.meshes();study.fold.W=540;study.fold.H=630
 frames=[];records=[];angles=np.linspace(-32,96,33)
 for angle in angles:
  a=math.radians(float(angle));eye=[math.sin(a),-math.cos(a),.35];im,visible,record,detail=study.render(mesh,coat,ground,eye,regions,True)
  frame=Image.new('RGB',(540,730),(232,225,208));d=ImageDraw.Draw(frame);d.text((20,16),'A COLOUR YOU FIND',font=study.font(28),fill=(54,59,52));frame.paste(im,(0,70));frames.append(frame);records.append(dict(yawDeg=float(angle),eye=eye,visiblePixels=record['visiblePixels'],meanMaskedResponse=record['meanMaskedResponse']))
 # One palette shared by every frame avoids a palette change masquerading as light.
 atlas=Image.new('RGB',(540*6,730*6),(232,225,208))
 for i,frame in enumerate(frames):atlas.paste(frame,((i%6)*540,(i//6)*730))
 common=atlas.quantize(colors=224,method=Image.Quantize.MEDIANCUT)
 indexed=[frame.quantize(palette=common,dither=Image.Dither.NONE) for frame in frames]
 sequence=indexed+indexed[-2:0:-1];durations=[90]*len(sequence);durations[0]=750;durations[len(frames)-1]=750
 sequence[0].save(HERE/'turning-colour.gif',save_all=True,append_images=sequence[1:],duration=durations,loop=0,disposal=2,optimize=False)
 still=Image.new('RGB',(540*4,730*2),(232,225,208));chosen=[0,4,8,12,16,20,26,32]
 for i,index in enumerate(chosen):still.paste(frames[index],((i%4)*540,(i//4)*730))
 still.save(HERE/'turning-keyframes.png')
 with Image.open(HERE/'turning-colour.gif') as gif:
  assert gif.n_frames==len(sequence);size=gif.size;actual_durations=[]
  for i in range(gif.n_frames):gif.seek(i);actual_durations.append(gif.info['duration'])
 report=dict(title='A Colour You Find / short turn',yawSamplesDeg=[float(a) for a in angles],framesForward=len(frames),encodedFrames=len(sequence),encodedSize=list(size),durationsMs=actual_durations,commonPaletteColours=224,allFramesUseOnePalette=True,dither=False,cameraMotionOnly=True,lightFixed=True,geometryFixed=True,glazeRuleFixed=True,recordedViews=records,private=True,publicSelected=False,limits=['A finite33-pose illustrated orbit, reversed on return; not realtime rendering or an exact continuous optics demonstration.','GIF palette quantization is an output encoding choice; native RGB stills remain available.','No image has been used as an input to the underlying form, source paint or material response.'])
 (HERE/'turn.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
 print(json.dumps(dict(result='pass',frames=report['encodedFrames'],size=report['encodedSize'],gifSha256=sha(HERE/'turning-colour.gif'))))
if __name__=='__main__':main()

