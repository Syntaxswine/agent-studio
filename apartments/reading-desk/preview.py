"""Raster previews of this study's own linear SVG subset; not browser screenshots."""
from pathlib import Path
import re,xml.etree.ElementTree as ET,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R=Path(__file__).resolve().parent;S=2
def rgba(col,alpha):
 if col=='none':return None
 if len(col)==4:col='#'+''.join(ch*2 for ch in col[1:])
 return tuple(int(col[i:i+2],16) for i in (1,3,5))+(round(255*alpha),)
def path_points(d):
 tokens=re.findall(r'[MmLlHhVvZz]|[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?',d)
 out=[];current=(0.,0.);start=current;cmd=None;i=0
 while i<len(tokens):
  if tokens[i].isalpha():cmd=tokens[i];i+=1
  if cmd in ['Z','z']:out.append(start);cmd=None;continue
  if cmd in ['M','m','L','l']:
   x,y=float(tokens[i]),float(tokens[i+1]);i+=2
   if cmd.islower():x+=current[0];y+=current[1]
   current=(x,y);out.append(current)
   if cmd in ['M','m']:start=current;cmd='l' if cmd=='m' else 'L'
  elif cmd in ['H','h']:
   x=float(tokens[i]);i+=1;current=(current[0]+x if cmd=='h' else x,current[1]);out.append(current)
  elif cmd in ['V','v']:
   y=float(tokens[i]);i+=1;current=(current[0],current[1]+y if cmd=='v' else y);out.append(current)
  else:raise ValueError('Preview encountered unsupported path data')
 return out
def font(family,size):
 name='cour.ttf' if 'Courier' in family else 'georgia.ttf'
 try:return ImageFont.truetype(name,max(1,round(size*S)))
 except OSError:return ImageFont.load_default(size=max(1,round(size*S)))
def raster(svg):
 root=ET.fromstring(svg);image=Image.new('RGBA',(800*S,512*S));edge=root.find('.//{http://www.w3.org/2000/svg}clipPath/{http://www.w3.org/2000/svg}polygon')
 mask=Image.new('L',image.size);ImageDraw.Draw(mask).polygon([(float(x)*S,float(y)*S) for x,y in re.findall(r'([-\d.]+),([-\d.]+)',edge.attrib['points'])],fill=255)
 def walk(node,target,inherited):
  tag=node.tag.split('}')[-1]
  if tag in ['defs','title','desc','metadata']:return
  style=dict(inherited)
  for key in ['fill','stroke','stroke-width','font-family','font-size','letter-spacing']:
   if key in node.attrib:style[key]=node.attrib[key]
  style['alpha']=inherited.get('alpha',1)*float(node.attrib.get('opacity',1))
  if tag in ['svg','g']:
   layer=Image.new('RGBA',target.size) if 'clip-path' in node.attrib else target
   for child in node:walk(child,layer,style)
   if layer is not target:
    clipped=Image.new('RGBA',target.size);clipped.paste(layer,(0,0),mask);target.alpha_composite(clipped)
   return
  layer=Image.new('RGBA',target.size);draw=ImageDraw.Draw(layer)
  fill=rgba(style.get('fill','#000000'),style['alpha']);stroke=rgba(style.get('stroke','none'),style['alpha']);width=max(1,round(float(style.get('stroke-width',1))*S))
  if tag in ['path','polygon']:
   pts=path_points(node.attrib['d']) if tag=='path' else [(float(x),float(y)) for x,y in re.findall(r'([-\d.]+),([-\d.]+)',node.attrib['points'])]
   pts=[(x*S,y*S) for x,y in pts]
   if fill and len(pts)>2:draw.polygon(pts,fill=fill)
   if stroke and len(pts)>1:draw.line(pts,fill=stroke,width=width,joint='curve')
  elif tag=='circle':
   x=float(node.attrib['cx'])*S;y=float(node.attrib['cy'])*S;r=float(node.attrib['r'])*S
   draw.ellipse((x-r,y-r,x+r,y+r),fill=fill,outline=stroke,width=width)
  elif tag=='text':
   f=font(style.get('font-family','Georgia'),float(style.get('font-size',18)));x=float(node.attrib.get('x',0))*S;y=float(node.attrib.get('y',0))*S
   text=''.join(node.itertext());spacing=float(style.get('letter-spacing',0))*S
   if spacing:
    for ch in text:draw.text((x,y),ch,font=f,fill=fill,anchor='ls');x+=draw.textlength(ch,font=f)+spacing
   else:draw.text((x,y),text,font=f,fill=fill,anchor='ls')
  else:raise ValueError('Preview encountered unsupported SVG node: '+tag)
  target.alpha_composite(layer)
 walk(root,image,{'fill':'#000000','stroke':'none','alpha':1,'font-size':'18','font-family':'Georgia'})
 return image.resize((800,512),Image.Resampling.LANCZOS)
def main():
 cards={}
 for name in ['first-card','inherited-card','written-card']:
  card=raster((R/'views'/f'{name}.svg').read_text(encoding='utf-8'));card.save(R/'views'/f'{name}.png');cards[name]=card
 desk=Image.new('RGB',(1280,1000));pix=desk.load()
 for y in range(1000):
  for x in range(1280):
   f=max(0,1-math.hypot((x-430)/1300,(y-180)/1300));pix[x,y]=(round(45+37*f),round(51+37*f),round(43+27*f))
 desk=desk.convert('RGBA');d=ImageDraw.Draw(desk)
 d.text((115,70),'Reading Desk',font=font('Georgia',22),fill='#dcd7bc');d.text((115,127),'The Echo Index',font=font('Georgia',14),fill='#bdc5ab')
 card=cards['written-card'].resize((1040,666),Image.Resampling.LANCZOS)
 shadow=Image.new('RGBA',desk.size);q=ImageDraw.Draw(shadow);q.rectangle((117,215,1158,883),fill=(10,22,15,100));shadow=shadow.filter(ImageFilter.GaussianBlur(18));desk.alpha_composite(shadow)
 back=Image.new('RGBA',card.size,'#b9b49b').rotate(-.8,resample=Image.Resampling.BICUBIC,expand=True)
 desk.alpha_composite(back,(117,192));desk.alpha_composite(card,(115,187))
 d=ImageDraw.Draw(desk);d.text((117,918),'The words stay with the writer. A trace can travel.',font=font('Georgia',11),fill='#cbd0bc')
 desk.convert('RGB').save(R/'views'/'desk.png')
 print('Three SVG-source card previews and one composition study rendered')
if __name__=='__main__':main()
