"""A quiet native look around the selected fold; no per-frame mesh or palette change."""
from pathlib import Path
import hashlib,importlib.util,json,math
import numpy as np
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('own_turn_source',HERE/'study.py');study=importlib.util.module_from_spec(spec);spec.loader.exec_module(study)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 base=study.basis.model(288);scale=.24/float(np.ptp(base[0][:,0]));bottom=float(base[0][:,2].min());dense,_=study.altered(288,.14,scale,bottom,.035);low,_=study.altered(96,.14,scale,bottom,.035);coat,ground=study.art.undercoat();regions=study.art.mask(json.loads((HERE/'glaze.json').read_text())['periodicChartPolygons'])
 W,H=540,630;study.art.fold.W=W;study.art.fold.H=H;target=(dense[0].min(0)+dense[0].max(0))/2;angles=np.linspace(-65,15,25);eyes=[];required=[]
 for angle in angles:
  a=np.deg2rad(angle);eye=target+np.array([np.sin(a),-np.cos(a),.20]);forward=study.art.fold.unit(target-eye);right=study.art.fold.unit(np.cross(forward,[0.,0.,1.]));up=np.cross(right,forward);rel=dense[0]-target;required.append(max(2*np.max(np.abs(rel@up)),2*np.max(np.abs(rel@right))*H/W));eyes.append(eye)
 height=float(max(required)*1.12);frames=[];records=[]
 for angle,eye in zip(angles,eyes):
  visible,n,uv,view=study.art.fold.buffers(low,eye=eye,target=target,orthographicHeightM=height);colour,stats,detail=study.art.shade(n,uv,view,coat,regions,True);canvas=np.broadcast_to(np.rint(ground).astype(np.uint8),(H,W,3)).copy();canvas[visible]=colour;im=Image.fromarray(canvas)
  frame=Image.new('RGB',(W,H+100),(232,225,208));d=ImageDraw.Draw(frame);d.text((18,17),'A SMALL TURN',font=study.art.font(29),fill=(54,59,52));frame.paste(im,(0,70));frames.append(frame);records.append(dict(yawDeg=float(angle),eye=eye.tolist(),visiblePixels=int(visible.sum())))
 atlas=Image.new('RGB',(W*5,(H+100)*5),(232,225,208))
 for i,frame in enumerate(frames):atlas.paste(frame,((i%5)*W,(i//5)*(H+100)))
 palette=atlas.quantize(colors=224,method=Image.Quantize.MEDIANCUT);indexed=[im.quantize(palette=palette,dither=Image.Dither.NONE) for im in frames];sequence=indexed+indexed[-2:0:-1];duration=[100]*len(sequence);duration[0]=650;duration[len(frames)-1]=650
 sequence[0].save(HERE/'a-small-turn.gif',save_all=True,append_images=sequence[1:],duration=duration,loop=0,disposal=2,optimize=False)
 sheet=Image.new('RGB',(W*3,(H+100)*2),(232,225,208))
 for i,index in enumerate([0,4,9,14,19,24]):sheet.paste(frames[index],((i%3)*W,(i//3)*(H+100)))
 sheet.save(HERE/'selected-turn-keyframes.png')
 with Image.open(HERE/'a-small-turn.gif') as gif:
  assert gif.n_frames==len(sequence)
  for i in range(gif.n_frames):gif.seek(i);gif.load()
 record=dict(result='pass',private=True,publicSelected=False,chosenAmount=.14,chosenSpread=.035,sourceTriangles=13824,productionTriangles=4608,targetM=target.tolist(),orthographicHeightM=height,framingRule='One common camera height chosen from all dense projected bounds plus12percent margin. Geometry scale is fixed.',geometryAndPaintAndLightFixed=True,oneSharedPalette=True,paletteColours=224,dither=False,forwardNativePoses=25,encodedFrames=len(sequence),views=records,gifSha256=sha(HERE/'a-small-turn.gif'),limits=['Finite chosen camera poses and reversed return, not realtime rendering or optical measurement.','GIF quantization is separate from native RGB stills. No physical bending, pigment or manufacturing claim.'])
 (HERE/'turn-record.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps({k:record[k] for k in ['result','orthographicHeightM','forwardNativePoses','encodedFrames','gifSha256']}))
if __name__=='__main__':main()

