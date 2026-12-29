"""Exact selected helpers from my prior private brush study."""
import numpy as np
from PIL import Image,ImageDraw

def decode(c):
 c=np.asarray(c,dtype=float)/255
 return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)

def encode(c):
 c=np.clip(c,0,1);return np.where(c<=.0031308,12.92*c,1.055*c**(1/2.4)-.055)

def rgb(c):return np.uint8(np.rint(np.clip(encode(c),0,1)*255))

def outline(s):
 p=np.asarray(s['centres'],float);w=np.asarray(s['halfWidths']);t=np.empty_like(p);t[1:-1]=p[2:]-p[:-2];t[0]=p[1]-p[0];t[-1]=p[-1]-p[-2]
 n=np.column_stack([-t[:,1],t[:,0]]);n/=np.linalg.norm(n,axis=1)[:,None]
 return np.concatenate([p+n*(w*np.asarray(s['leftFactors']))[:,None],(p-n*(w*np.asarray(s['rightFactors']))[:,None])[::-1]])

def alpha_mask(s,size):
 im=Image.new('L',(size,size));d=ImageDraw.Draw(im);polygon=outline(s)
 for x in [-1,0,1]:
  for y in [-1,0,1]:d.polygon([((u+x)*size,(v+y)*size) for u,v in polygon],fill=255)
 for gap in s['gaps']:
  for x in [-1,0,1]:
   for y in [-1,0,1]:d.polygon([((u+x)*size,(v+y)*size) for u,v in gap['points']],fill=0)
 return np.uint8(np.rint(np.array(im,dtype=float)*s['opacity']))

def mixture(palette,units):
 if len(units)!=len(palette) or any(not isinstance(n,int) or n<0 for n in units) or sum(units)<=0:raise ValueError('Nonnegative actual deposit units required')
 # Integer accumulation first; fixed palette order makes the model exactly order-invariant.
 weights=np.asarray(units,dtype=float);weights/=weights.sum()
 return weights@palette
