from pathlib import Path
import math,json,sys
from PIL import Image,ImageChops,ImageDraw,ImageFont
r=Path(__file__).resolve().parent;names=['umber-paper','blue-paper','violet-paper'];states=[]
for phase in [0,1/3,2/3]:
 out=Image.new('RGB',(1200,1200),(220,211,193));offsets=[]
 for i,name in enumerate(names):
  x=round(125*math.sin(2*math.pi*(phase+i/3)));y=round(85*math.cos(2*math.pi*(phase+i/3)));offsets.append([x,y])
  sheet=ImageChops.offset(Image.open(r/'sheets'/(name+'.png')),x,y);mask=Image.open(r/'sheets'/(name+'-mask.png')).point(lambda p:round(p*.74))
  out=Image.composite(sheet,out,mask)
 path='phase-'+str(len(states))+'.png';out.save(r/path);states.append(dict(phase=phase,sourceOffsets=offsets,path=path))
poster=Image.new('RGB',(1800,674),(220,211,193));d=ImageDraw.Draw(poster);font=ImageFont.load_default(size=24);d.text((24,20),'THE PAPER MOVES  /  constant exposure, unchanged cuts',font=font,fill=(47,52,51))
for i,row in enumerate(states):poster.paste(Image.open(r/row['path']).resize((570,570)),(15+i*600,80))
poster.save(r/'contact.png');(r/'study.json').write_text(json.dumps(dict(title='The paper moves',sourceImages=3,maskShapeChanged=False,opacity=.74,states=states,method='Cyclic translations of three separate original image fields behind still asymmetric masks',physicalProjectionModel=False,gameInputsUsed=False,publicSelection=False),indent=2)+'\n',encoding='utf-8')
print('Three private source-motion phases built')
