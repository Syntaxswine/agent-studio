"""Original private vector/paint-ledger study. No physical pigment claim."""
from pathlib import Path
import json,hashlib,math,colorsys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def linear(c):
 c=np.asarray(c,float)/255
 return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def rgb(c):return np.uint8(np.rint(np.clip(np.where(c<=.0031308,12.92*c,1.055*c**(1/2.4)-.055),0,1)*255))
def main():
 N=700;angles=np.linspace(0,2*math.pi,160,endpoint=False)
 def outline(inner=False):
  pts=[]
  for t in angles:
   r=(.29 if inner else .42)*(1+.11*math.cos(t+.6)+.055*math.sin(3*t-1))
   x=.5+r*math.cos(t)*(1+.07*math.sin(t))
   y=.51+r*math.sin(t)*(.92 if inner else 1)
   if inner:x+=.025;y+=.012
   pts.append((x*N,y*N))
  return pts
 outer,inner=outline(),outline(True);mask=Image.new('L',(N,N));d=ImageDraw.Draw(mask);d.polygon(outer,fill=255);d.polygon(inner,fill=0)
 ring=np.asarray(mask)>0
 polygons=[
 [(.02,.20),(.55,.06),(.98,.25),(.88,.37),(.50,.26),(.05,.42)],
 [(.85,.10),(.99,.22),(.88,.82),(.66,.98),(.64,.78),(.80,.50)],
 [(.03,.62),(.21,.49),(.37,.77),(.73,.84),(.66,.98),(.24,.89)],
 [(.14,.12),(.37,.09),(.26,.56),(.35,.77),(.20,.86),(.04,.60)],
 [(.47,.04),(.70,.09),(.91,.47),(.84,.62),(.66,.38),(.30,.16)]]
 masks=[]
 for points in polygons:
  m=Image.new('L',(N,N));ImageDraw.Draw(m).polygon([(x*N,y*N) for x,y in points],fill=255);masks.append((np.asarray(m)>0)&ring)
 palette=np.array([[177,130,86],[107,124,125],[135,109,139],[192,181,137],[112,112,106]],np.uint8)
 cases=[('More warm paint',[0,0,3,2,1,4],palette),('More blue paint',[1,1,2,3,1,4],palette)]
 shifted=[]
 for c in palette:
  h,s,v=colorsys.rgb_to_hsv(*(c/255));shifted.append([round(x*255) for x in colorsys.hsv_to_rgb((h+.31)%1,s,v)])
 cases.append(('Another hue family',[0,0,3,2,1,4],np.array(shifted,np.uint8)))
 rows=[];plate=Image.new('RGB',(3*N,980),(230,224,208));draw=ImageDraw.Draw(plate);font=lambda n:ImageFont.load_default(size=n)
 draw.text((28,20),'WHAT THE PALETTE LEFT',font=font(36),fill=(49,56,52))
 draw.text((28,72),'A ground made from the paint consumed by each sequence of broad marks.',font=font(22),fill=(70,78,69))
 svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2100 980"><rect width="2100" height="980" fill="#e6e0d0"/>']
 for index,(label,sequence,colours) in enumerate(cases):
  consumed=np.zeros(5,dtype=np.int64)
  for position,colour_id in enumerate(sequence):consumed[colour_id]+=int(masks[position%5].sum())
  mixture=(consumed[:,None]*linear(colours)).sum(0)/consumed.sum()
  # The ground follows the measured paint ledger; no fixed grey is selected.
  ground=rgb(mixture)
  canvas=np.full((N,N,3),[230,224,208],np.uint8);canvas[ring]=ground
  for position,colour_id in enumerate(sequence):
   zone=masks[position%5]
   canvas[zone]=rgb(.76*linear(colours[colour_id])+.24*linear(canvas[zone]))
  image=Image.fromarray(canvas);image.save(HERE/f'field-{index}.png');plate.paste(image,(index*N,130))
  draw.text((index*N+28,855),label,font=font(25),fill=(49,56,52));draw.rectangle([index*N+28,902,index*N+98,942],fill=tuple(ground))
  draw.text((index*N+116,907),'Derived ground '+str(tuple(map(int,ground))),font=font(20),fill=(65,74,66))
  def path(points):return 'M'+' L'.join(f'{x+index*N:.4f},{y+130:.4f}' for x,y in points)+'Z'
  ringpath=path(outer)+path(inner)
  svg.append(f'<defs><clipPath id="ring-{index}"><path d="{ringpath}" clip-rule="evenodd"/></clipPath></defs><path d="{ringpath}" fill="rgb({int(ground[0])},{int(ground[1])},{int(ground[2])})" fill-rule="evenodd"/>')
  for position,colour_id in enumerate(sequence):
   points=[(x*N,y*N) for x,y in polygons[position%5]];c=colours[colour_id]
   svg.append(f'<path d="{path(points)}" fill="rgb({c[0]},{c[1]},{c[2]})" opacity=".76" clip-path="url(#ring-{index})"/>')
  rows.append(dict(label=label,sequence=sequence,paletteRgb8=colours.tolist(),measuredPaintPixelDeposits=consumed.tolist(),derivedGroundRgb8=ground.tolist(),prequantizedLinearMixture=mixture.tolist(),image=dict(path=f'field-{index}.png',sha256=sha(HERE/f'field-{index}.png'))))
 plate.save(HERE/'comparison.png');(HERE/'composition.svg').write_text(''.join(svg)+'</svg>\n',encoding='utf-8')
 if rows[0]['derivedGroundRgb8']==rows[1]['derivedGroundRgb8']:raise ValueError('Different paint use must move the derived ground')
 if rows[0]['measuredPaintPixelDeposits']!=rows[2]['measuredPaintPixelDeposits']:raise ValueError('Hue-family control holds paint use')
 (HERE/'record.json').write_text(json.dumps(dict(title='What the Palette Left',private=True,publicSelected=False,rows=rows,method='Actual masked deposit areas from each original vector mark, counted before later occlusion. Area-weighted linear RGB produces the ground.',controls=['One fixed original ring silhouette','Broad asymmetric marks','Same deposit sequence across the hue-family control'],limits=['A virtual colour accounting study, not pigment/solvent chemistry or measured optical mixing.','Covered paint deposits still count as consumed; this is not a final visible-pixel histogram.','PNG and SVG use different compositing spaces; their colours are not claimed identical.','No game image, photograph, outside artwork or public release.']),indent=2)+'\n',encoding='utf-8')
 (HERE/'index.html').write_text('<!doctype html><meta charset="utf-8"><title>What the Palette Left</title><style>body{background:#e6e0d0;color:#313834;font:23px/1.5 Georgia;max-width:1500px;margin:auto;padding:25px}img{max-width:100%;height:auto}</style><h1>What the Palette Left</h1><p>I let the marks leave their own neutral behind. More blue paint changes the ground; another hue family changes it again.</p><img src="comparison.png" alt="Three original broad-mark studies with grounds derived from their paint ledgers"><p><a href="composition.svg">Editable original vector drawing</a> | <a href="record.json">Colour accounting and limits</a></p><p>Private original study. Not selected for public release.</p>',encoding='utf-8')
 print(json.dumps(dict(result='pass',cases=3,grounds=[r['derivedGroundRgb8'] for r in rows],private=True)))
if __name__=='__main__':main()
