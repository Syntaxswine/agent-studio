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
    # My retained half-turn closed elliptical tube, unchanged since Fold Directions.
    u,v=np.meshgrid(np.linspace(0,1,rows+1),np.linspace(0,1,25),indexing='ij')
    t=2*math.pi*u;p=2*math.pi*v
    radius=1+.035*np.sin(3*t+2)+.016*np.sin(11*t+.4)
    width=.145*(.92+.08*np.cos(5*t+2));twist=t*.5
    radial=width*np.cos(p)*np.cos(twist)-.045*np.sin(p)*np.sin(twist)
    axial=width*np.cos(p)*np.sin(twist)+.045*np.sin(p)*np.cos(twist)
    band=radius+radial;x=band*np.cos(t)*.96;z=band*np.sin(t)*1.03
    y=axial+.30*np.sin(2*t+1.2);tilt=math.radians(21)
    pos=np.stack([x,y*np.cos(tilt)-z*np.sin(tilt),y*np.sin(tilt)+z*np.cos(tilt)],axis=2)
    da=np.gradient(pos,axis=0);db=np.gradient(pos,axis=1);normal=unit(np.cross(da,db))
    faces=[]
    for i in range(rows):
        for j in range(24):
            q=i*25+j;faces.extend([[q,q+25,q+1],[q+1,q+25,q+26]])
    return [pos.reshape(-1,3),normal.reshape(-1,3),np.stack([u,v],axis=2).reshape(-1,2),np.array(faces)]

def periodic_normals(mesh):
    rows=len(mesh[0])//25-1;grid=mesh[0].reshape(rows+1,25,3)
    du=np.empty_like(grid);du[1:-1]=grid[2:]-grid[:-2]
    du[0,:24]=grid[1,:24]-np.roll(grid[-2,:24],-12,axis=0)
    du[-1,:24]=np.roll(du[0,:24],-12,axis=0);du[:,24]=du[:,0]
    dv=np.empty_like(grid);dv[:,:24]=np.roll(grid[:,:24],-1,axis=1)-np.roll(grid[:,:24],1,axis=1);dv[:,24]=dv[:,0]
    n=unit(np.cross(du,dv));mesh[1]=n.reshape(-1,3)
    return float(np.max(np.abs(n[-1,:24]-np.roll(n[0,:24],-12,axis=0))))

def obj(path,mesh):
    p,n,uv,f=mesh;lines=['# Lost at the Turn / private original retained form / metres']
    lines+=['v '+' '.join(f'{v:.9f}' for v in row) for row in p]
    lines+=['vt '+' '.join(f'{v:.9f}' for v in row) for row in uv]
    lines+=['vn '+' '.join(f'{v:.9f}' for v in row) for row in n]
    lines+=['f '+' '.join(f'{int(k+1)}/{int(k+1)}/{int(k+1)}' for k in face) for face in f]
    path.write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')

def buffers(mesh):
    pos,norm,uv,faces=mesh;eye=np.array([.16,-1,.35]);target=np.array([0,0,.15])
    forward=unit(target-eye);right=unit(np.cross(forward,np.array([0.,0.,1.])));up=np.cross(right,forward)
    relative=pos-target
    screen=np.stack([relative@right/.43*H+W/2,H/2-relative@up/.43*H,relative@forward],axis=1)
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

def main():
    dense=model(288);low=model(96);scale=.30/float(np.ptp(dense[0][:,0]));floor=float(dense[0][:,2].min())
    for mesh in [dense,low]:mesh[0][:,2]-=floor;mesh[0]*=scale
    shape=hashlib.sha256(np.asarray(low[0],dtype='<f8').tobytes()).hexdigest()
    if shape!='7cf4a9dfd752a739fa51da71b71ddb9bb973a74f30cfdf49535844b0df0c0acd':raise ValueError('Retained form changed')
    joins=[periodic_normals(m) for m in [dense,low]]
    if max(joins)>1e-12 or len(low[3])*3!=len(dense[3]):raise ValueError('Source/reduction/seam failure')
    obj(HERE/'source.obj',dense);obj(HERE/'production.obj',low)
    visible,n,uv,view=buffers(low);rgb=foreground(n,uv,view)
    # The same foreground array is used literally in all three pictures.
    edge=visible & ~(np.roll(visible,1,0)&np.roll(visible,-1,0)&np.roll(visible,1,1)&np.roll(visible,-1,1))
    edge_col=np.zeros((H,W,3));edge_col[visible]=rgb;edge_luma=edge_col[edge]@np.array([.2126,.7152,.0722])
    counts=[];images=[]
    for name,ground in GROUNDS:
        image=np.broadcast_to(np.array(ground,dtype=np.uint8),(H,W,3)).copy();image[visible]=rgb
        if not np.array_equal(image[visible],rgb):raise ValueError('Foreground changed with the ground')
        Image.fromarray(image).save(HERE/(name+'.png'));images.append(image)
        delta=np.abs(edge_luma-np.array(ground)@np.array([.2126,.7152,.0722]))
        counts.append(dict(ground=name,rgb8=ground,silhouetteSamples=len(delta),withinEightEncodedLumaUnits=int(np.sum(delta<8)),medianEncodedLumaDifference=float(np.median(delta))))
    sheet=Image.new('RGB',(W*3,H+205),(235,230,212));d=ImageDraw.Draw(sheet)
    d.text((30,16),'LOST AT THE TURN',font=font(38),fill=(54,60,54));d.text((32,70),'One fold, one skin, one light. Only the surrounding ground changes.',font=font(24),fill=(74,79,71))
    for i,((name,_),image) in enumerate(zip(GROUNDS,images)):
        sheet.paste(Image.fromarray(image),(i*W,110));d.text((i*W+28,H+128),{'dark':'Held against the dark','near':'The ground lends an edge','pale':'Cut from the pale'}[name],font=font(24),fill=(56,65,56))
    sheet.save(HERE/'lost-at-the-turn.png')
    record=dict(title='Lost at the Turn',kind='private original native geometry / colour-context study',geometry=dict(sourceTriangles=len(dense[3]),productionTriangles=len(low[3]),retainedProductionVerticesSha256=shape,outsideWidthM=.30,sourceProductionBoundsMaxDifferenceM=float(np.max(np.abs(np.r_[dense[0].min(0)-low[0].min(0),dense[0].max(0)-low[0].max(0)]))),normalJoinMaximumDifference=max(joins)),
        changingParameter='Background RGB only; foreground pixels, camera, native mesh, palette, projection and illustrative light remain exact',
        controls=dict(paletteRgb8=PALETTE.tolist(),imageSize=[W,H],orthographicHeightM=.43,eye=[.16,-1,.35],target=[0,0,.15]),
        checks=dict(identicalForegroundPixels=True,sameSilhouette=True,encodedLumaEdgeCounts=counts),
        inputs=['My original retained half-turn geometry and native raster method, copied self-contained; no raster image inputs'],
        limits=['Eight encoded-luma units is a descriptive code-space threshold, not calibrated perception or a promise that an edge disappears.','Illustrative flat RGB background and shading; no physical optics, colour adaptation, pigment or solvent simulation.','No cast shadows, antialiasing or self-reflections. The 30cm scale is fictional authored scale.'],
        private=True,publicSelected=False,gameInput=False,outputs={p.name:sha(p) for p in sorted(HERE.glob('*.png'))+sorted(HERE.glob('*.obj'))})
    (HERE/'record.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n')
    note='# Lost at the Turn\n\nI wanted the surroundings to do some of the drawing. The same broad neutral-colour fold sits on three grounds. Its form, camera, painted patches and light remain fixed; the foreground pixels are literally identical. Against the middle ground a few stretches become quiet and other edges remain firm. I like the interruption more than a continuous outline.\n\nThis is an illustrative native colour-context experiment, not calibrated perception or physical paint. The local encoded-luma counts describe the image values only. Dense 13,824-triangle source and one-third 4,608-triangle production form are retained, with a fictional authored width of30cm.\n\nRun `python -B study.py` with Python3.12, NumPy2.3.5 and Pillow13. No external files, photographs, ImageGen or game payloads are required. The work and notes stay private.\n'
    (HERE/'README.md').write_text(note,encoding='utf-8',newline='\n')
    html='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Lost at the Turn</title><style>body{max-width:2100px;margin:auto;padding:24px;background:#ebe6d4;color:#363d35;font:21px/1.6 Georgia}img{width:100%;height:auto}a{color:#5c6258}</style><h1>Lost at the Turn</h1><p>Private original study. The surroundings take a turn at drawing the edge.</p><a href="lost-at-the-turn.png"><img src="lost-at-the-turn.png" alt="Same folded ring on dark, near-value and pale grounds"></a><p>Only the ground changes. All visible object pixels are identical. The quiet stretches are a relation between colours, not a softened or erased mesh.</p><p><a href="dark.png">Dark</a> · <a href="near.png">Near-value</a> · <a href="pale.png">Pale</a> · <a href="record.json">Controls and limits</a> · <a href="study.py">Editable program</a> · <a href="source.obj">Dense source</a> · <a href="production.obj">Production mesh</a> · <a href="README.md">Notes</a></p></html>\n'
    (HERE/'index.html').write_text(html,encoding='utf-8',newline='\n')
    print(json.dumps(dict(title=record['title'],sourceTriangles=len(dense[3]),productionTriangles=len(low[3]),sameForeground=True,edgeCounts=counts,private=True)))

if __name__=='__main__':main()
