"""Private original fold study: unchanged foreground on three different grounds.

Self-contained native geometry/program. No photograph, raster reference, image
provider, game payload, physical pigment model or calibrated colour measurement.
"""
from pathlib import Path
from html import escape
import hashlib,json,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont

HERE=Path(__file__).resolve().parent
W,H=690,840
PALETTE=np.array([[181,166,140],[145,155,151],[163,145,164],[213,203,176]],dtype=float)
GROUNDS=[('dark',(64,72,69)),('near',(142,145,132)),('pale',(220,214,195))]

def unit(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def font(n):return ImageFont.load_default(size=n)

def model(rows):
    # New wider asymmetric half-turn fold, developed from my own earlier tube.
    u,v=np.meshgrid(np.linspace(0,1,rows+1),np.linspace(0,1,25),indexing='ij')
    t=2*math.pi*u;p=2*math.pi*v
    radius=1+.07*np.cos(2*t)-.10*np.sin(3*t+.5)
    width=.19*(1+.42*np.sin(t+1.7)+.18*np.sin(3*t)-.20*np.sin(2*t));twist=t*.5+.35*np.sin(t-.7)+.18*np.sin(2*t)
    radial=width*np.cos(p)*np.cos(twist)-.06*np.sin(p)*np.sin(twist)
    axial=width*np.cos(p)*np.sin(twist)+.06*np.sin(p)*np.cos(twist)
    band=radius+radial;x=band*np.cos(t)*.90;z=band*np.sin(t)*1.08+.035*np.sin(2*t)
    y=axial+.23*np.sin(2*t+1.2)+.12*np.sin(3*t-.4);tilt=math.radians(21)
    pos=np.stack([x,y*np.cos(tilt)-z*np.sin(tilt),y*np.sin(tilt)+z*np.cos(tilt)],axis=2)
    da=np.gradient(pos,axis=0);db=np.gradient(pos,axis=1);normal=-unit(np.cross(da,db))
    faces=[]
    for i in range(rows):
        for j in range(24):
            q=i*25+j;faces.extend([[q,q+1,q+25],[q+1,q+26,q+25]])
    return [pos.reshape(-1,3),normal.reshape(-1,3),np.stack([u,v],axis=2).reshape(-1,2),np.array(faces)]

def periodic_normals(mesh):
    rows=len(mesh[0])//25-1;grid=mesh[0].reshape(rows+1,25,3)
    du=np.empty_like(grid);du[1:-1]=grid[2:]-grid[:-2]
    du[0,:24]=grid[1,:24]-np.roll(grid[-2,:24],-12,axis=0)
    du[-1,:24]=np.roll(du[0,:24],-12,axis=0);du[:,24]=du[:,0]
    dv=np.empty_like(grid);dv[:,:24]=np.roll(grid[:,:24],-1,axis=1)-np.roll(grid[:,:24],1,axis=1);dv[:,24]=dv[:,0]
    n=-unit(np.cross(du,dv));mesh[1]=n.reshape(-1,3)
    return float(np.max(np.abs(n[-1,:24]-np.roll(n[0,:24],-12,axis=0))))

def obj(path,mesh):
    p,n,uv,f=mesh;lines=['# Opening Held Low / private original new fold / metres']
    lines+=['v '+' '.join(f'{v:.9f}' for v in row) for row in p]
    lines+=['vt '+' '.join(f'{v:.9f}' for v in row) for row in uv]
    lines+=['vn '+' '.join(f'{v:.9f}' for v in row) for row in n]
    lines+=['f '+' '.join(f'{int(k+1)}/{int(k+1)}/{int(k+1)}' for k in face) for face in f]
    path.write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')

def buffers(mesh,eye=None,target=None,orthographicHeightM=.43):
    pos,norm,uv,faces=mesh;eye=np.array([.16,-1,.35] if eye is None else eye);target=np.array([0,0,.15] if target is None else target)
    forward=unit(target-eye);right=unit(np.cross(forward,np.array([0.,0.,1.])));up=np.cross(right,forward)
    relative=pos-target
    screen=np.stack([relative@right/orthographicHeightM*H+W/2,H/2-relative@up/orthographicHeightM*H,relative@forward],axis=1)
    depth=np.full((H,W),np.inf);normal=np.zeros((H,W,3));coords=np.zeros((H,W,2))
    for face in faces:
        tri=screen[face];a,b,c=tri;x0=max(0,int(np.floor(tri[:,0].min())));x1=min(W-1,int(np.ceil(tri[:,0].max())))
        y0=max(0,int(np.floor(tri[:,1].min())));y1=min(H-1,int(np.ceil(tri[:,1].max())))
        if x0>x1 or y0>y1:continue
        den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(den)<1e-8:continue
        yy,xx=np.mgrid[y0:y1+1,x0:x1+1];xx=xx+.5;yy=yy+.5
        wa=((b[1]-c[1])*(xx-c[0])+(c[0]-b[0])*(yy-c[1]))/den
        wb=((c[1]-a[1])*(xx-c[0])+(a[0]-c[0])*(yy-c[1]))/den;wc=1-wa-wb
        z=wa*a[2]+wb*b[2]+wc*c[2];dest=depth[y0:y1+1,x0:x1+1]
        mask=(wa>=-1e-6)&(wb>=-1e-6)&(wc>=-1e-6)&(z<dest)
        if not mask.any():continue
        weights=np.stack([wa[mask],wb[mask],wc[mask]],axis=1)
        normal[y0:y1+1,x0:x1+1][mask]=unit(weights@norm[face]);coords[y0:y1+1,x0:x1+1][mask]=weights@uv[face];dest[mask]=z[mask]
    visible=np.isfinite(depth);n=normal[visible];view=-forward
    n*=np.where(n@view>=0,1.,-1.)[:,None]
    return visible,n,coords[visible],view

def paint(uv):
    u=uv[:,0];q=(uv[:,1]+.5*u)%1
    # Broad, uneven closed fields, carried around the half-turn chart.
    a=np.sin(2*math.pi*(u+.14*np.sin(2*math.pi*q)))
    b=np.cos(2*math.pi*(q+.22*np.sin(2*math.pi*u)))
    ix=np.where(a>.45,1,np.where(b>.35,2,0));ix=np.where((a<-.7)&(b<-.15),3,ix)
    return PALETTE[ix]/255

def foreground(n,uv,view):
    base=paint(uv);light=np.maximum(0,n@unit(np.array([-.5,-.7,1.])))
    # Deliberately modest value range; the background gets to take part.
    tone=.63+.33*light
    reflected=np.maximum(0,n@unit(np.array([.8,-.5,.3])))**20
    return np.uint8(np.rint(np.clip(base*tone[:,None]+.075*reflected[:,None],0,1)*255))
