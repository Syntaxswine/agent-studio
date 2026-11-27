"""Window Crossings: one folded form and a travelling reflected window.
Original independently chosen art/code, selected for public sharing.
The imagined dimensions and surface histories are not a fabrication model.
"""
from pathlib import Path
import hashlib,json,math,platform
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import PIL
OUT=Path(__file__).resolve().parent/'work'


def font(size,serif=False):
    names=['georgia.ttf','DejaVuSerif.ttf','LiberationSerif-Regular.ttf'] if serif else ['trebuc.ttf','DejaVuSans.ttf','LiberationSans-Regular.ttf']
    for name in names:
        try:return ImageFont.truetype(name,size)
        except OSError:pass
    return ImageFont.load_default(size=size)


def project(points,eye,target,width,height,span):
    forward=np.asarray(target,dtype=float)-np.asarray(eye,dtype=float)
    forward/=np.linalg.norm(forward)
    right=np.cross(forward,[0,0,1]);right/=np.linalg.norm(right)
    up=np.cross(right,forward);delta=points-np.asarray(target);scale=height/span
    return np.stack([width/2+delta@right*scale,height/2-delta@up*scale,delta@forward],axis=1)


def model(rows,turns):
    u,v=np.meshgrid(np.linspace(0,1,rows+1),np.linspace(0,1,25),indexing='ij')
    t=2*math.pi*u;p=2*math.pi*v
    radius=1+.035*np.sin(3*t+2)+.016*np.sin(11*t+.4)
    width=.145*(.92+.08*np.cos(5*t+2))
    twist=t*turns
    radial=width*np.cos(p)*np.cos(twist)-.045*np.sin(p)*np.sin(twist)
    axial=width*np.cos(p)*np.sin(twist)+.045*np.sin(p)*np.cos(twist)
    band=radius+radial
    x=band*np.cos(t)*.96;z=band*np.sin(t)*1.03
    y=axial+.30*np.sin(2*t+1.2)
    tilt=math.radians(21)
    pos=np.stack([x,y*np.cos(tilt)-z*np.sin(tilt),y*np.sin(tilt)+z*np.cos(tilt)],axis=2)
    da=np.gradient(pos,axis=0);db=np.gradient(pos,axis=1);normal=-np.cross(da,db)
    normal/=np.maximum(np.linalg.norm(normal,axis=2)[...,None],1e-12)
    faces=[]
    for i in range(rows):
        for j in range(24):
            q=i*25+j;faces.extend([[q,q+25,q+1],[q+1,q+25,q+26]])
    return [pos.reshape(-1,3),normal.reshape(-1,3),np.stack([u,v],axis=2).reshape(-1,2),np.array(faces)[:,[0,2,1]]]

def save_obj(path,models):
    lines=['# Window Crossings; imagined metres','mtllib window-room.mtl']
    offset=1
    for i,(pos,norm,uv,faces) in enumerate(models):
        lines.extend([f'o section-turn-{i}','usemtl copper'])
        lines.extend('v '+' '.join(f'{x:.8f}' for x in row) for row in pos)
        lines.extend('vt '+' '.join(f'{x:.8f}' for x in row) for row in uv)
        lines.extend('vn '+' '.join(f'{x:.8f}' for x in row) for row in norm)
        lines.extend('f '+' '.join(f'{int(k+offset)}/{int(k+offset)}/{int(k+offset)}' for k in face) for face in faces)
        offset+=len(pos)
    path.write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')

def delta(value,centre):return (value-centre+.5)%1-.5

def skin(kind):
    # Endpoint-inclusive UV nodes make both periodic joins inspectable.
    yy,xx=np.mgrid[:513,:1025]
    u=xx/1024;w=(yy/512+.5*u)%1
    rng=np.random.default_rng(426)
    cloud=np.full_like(u,.5)
    for k in range(16):
        a=int(rng.integers(1,12));b=int(rng.integers(-7,8));phase=float(rng.uniform(0,2*math.pi))
        cloud+=(.14 if k<4 else .045)*np.sin(2*math.pi*(a*u+b*w)+phase)
    cloud=np.clip(cloud,0,1)
    recess=.5+.5*np.cos(2*math.pi*(w-.14))
    edge=np.maximum(0,np.abs(np.sin(2*math.pi*(w+.08)))-.72)/.28
    contact=(np.exp(-.5*(delta(u,.62)/.065)**2)+np.exp(-.5*(delta(u,.85)/.065)**2))
    contact*=.35+.65*np.exp(-.5*(delta(w,.23)/.22)**2)
    contact=np.clip(contact,0,1)
    if kind=='kept':patina=.08+.30*cloud*(.6+.4*recess);polish=.08*edge
    elif kind=='held':patina=(.12+.38*cloud*(.6+.4*recess))*(1-.68*contact);polish=.10*edge+.45*contact
    else:patina=.18+.75*cloud*(.65+.35*recess);polish=.035*edge
    patina=np.clip(patina,0,.93);polish=np.clip(polish,0,.70)
    copper=np.array([.64,.325,.15]);green=np.array([.12,.36,.31]);pale=np.array([.91,.76,.49])
    rgb=copper*(1-patina[...,None])+green*patina[...,None]
    rgb=rgb*(1-polish[...,None])+pale*polish[...,None]
    grain=np.zeros_like(u)
    for k in range(13):
        a=int(rng.integers(35,190));b=int(rng.integers(-87,88));phase=float(rng.uniform(0,2*math.pi))
        grain+=.0025*np.sin(2*math.pi*(a*u+b*w)+phase)
    brush=np.zeros_like(u)
    for k in range(85):
        uc,wc=rng.uniform(0,1,2);su=float(rng.uniform(.013,.045));sw=float(rng.uniform(.003,.011))
        slope=float(rng.uniform(-.6,.6));amount=float(rng.uniform(-.035,.045))
        du=delta(u,uc);dw=delta(w,wc)-slope*du
        brush+=amount*np.exp(-.5*((du/su)**2+(dw/sw)**2))
    rgb+=(grain+brush)[...,None]
    for base in [.20,.49,.77]:
        trace=base+.018*np.sin(2*math.pi*(3*u+base))
        line=np.exp(-.5*(delta(w,trace)/.0018)**2)
        rgb*=1-.085*line[...,None]
    rgba=np.concatenate([np.clip(rgb,0,1),np.ones((*u.shape,1))],axis=2)
    pixels=np.uint8(np.rint(rgba*255))
    aligned=np.roll(pixels[:512,0,:3],-256,axis=0)
    seam=np.abs(pixels[:512,-1,:3].astype(int)-aligned.astype(int))
    wrap=np.abs(pixels[0,:,:3].astype(int)-pixels[-1,:,:3].astype(int))
    if seam.max()>1 or wrap.max()>1:raise AssertionError('Paint chart did not close')
    return pixels/255,{'uHalfPeriodAlignedMaximumCodeDifference':int(seam.max()),'vJoinMaximumCodeDifference':int(wrap.max()),'textureNodes':[1025,513]}

def unit(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)

def close_normals(mesh):
    # The half-turn chart identifies opposite section nodes at the u join.
    # Central differences cross that identification, rather than stopping there.
    grid=mesh[0].reshape(len(mesh[0])//25,25,3)
    du=np.empty_like(grid)
    du[1:-1]=grid[2:]-grid[:-2]
    du[0,:24]=grid[1,:24]-np.roll(grid[-2,:24],-12,axis=0)
    du[-1,:24]=np.roll(du[0,:24],-12,axis=0)
    du[:,24]=du[:,0]
    dv=np.empty_like(grid)
    dv[:,:24]=np.roll(grid[:,:24],-1,axis=1)-np.roll(grid[:,:24],1,axis=1)
    dv[:,24]=dv[:,0]
    n=-unit(np.cross(du,dv))
    error=float(np.max(np.abs(n[-1,:24]-np.roll(n[0,:24],-12,axis=0))))
    if error>1e-12:raise AssertionError('Shading-normal join did not close')
    mesh[1]=n.reshape(-1,3)
    return error

def gbuffer(mesh,width,height):
    pos,normal,uv,faces=mesh
    eye=np.array([.16,-1,.35]);target=np.array([0,0,.15])
    screen=project(pos,eye,target,width,height,.43)
    z=np.full((height,width),np.inf)
    normals=np.zeros((height,width,3));coords=np.zeros((height,width,2))
    for face in faces:
        tri=screen[face];a,b,c=tri
        x0=max(0,int(np.floor(tri[:,0].min())));x1=min(width-1,int(np.ceil(tri[:,0].max())))
        y0=max(0,int(np.floor(tri[:,1].min())));y1=min(height-1,int(np.ceil(tri[:,1].max())))
        if x0>x1 or y0>y1:continue
        denom=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(denom)<1e-8:continue
        yy,xx=np.mgrid[y0:y1+1,x0:x1+1];xx=xx+.5;yy=yy+.5
        wa=((b[1]-c[1])*(xx-c[0])+(c[0]-b[0])*(yy-c[1]))/denom
        wb=((c[1]-a[1])*(xx-c[0])+(a[0]-c[0])*(yy-c[1]))/denom
        wc=1-wa-wb;depth=wa*a[2]+wb*b[2]+wc*c[2]
        dest=z[y0:y1+1,x0:x1+1]
        mask=(wa>=-1e-6)&(wb>=-1e-6)&(wc>=-1e-6)&(depth<dest)
        if not mask.any():continue
        weights=np.stack([wa[mask],wb[mask],wc[mask]],axis=1)
        normals[y0:y1+1,x0:x1+1][mask]=unit(weights@normal[face])
        coords[y0:y1+1,x0:x1+1][mask]=weights@uv[face]
        dest[mask]=depth[mask]
    visible=np.isfinite(z);n=normals[visible];v=unit(eye-target)
    n*=np.where(n@v>=0,1.,-1.)[:,None]
    return visible,n,coords[visible],v

def smooth_rect(a,half_width,softness):
    return 1/(1+np.exp(np.clip((np.abs(a)-half_width)/softness,-50,50)))

def shade(buffers,texture,angle):
    visible,n,uv,v=buffers
    height,width=visible.shape
    raw=texture[np.clip(np.rint(uv[:,1]*(texture.shape[0]-1)).astype(int),0,texture.shape[0]-1),
                np.clip(np.rint(uv[:,0]*(texture.shape[1]-1)).astype(int),0,texture.shape[1]-1),:3]
    base=(raw/255.)**2.2
    cosine=np.clip(n@v,0,1)
    r=2*cosine[:,None]*n-v
    azimuth=np.arctan2(r[:,0],-r[:,1]);elevation=np.arcsin(np.clip(r[:,2],-1,1))
    difference=(azimuth-angle+math.pi)%(2*math.pi)-math.pi
    # A lit window in a dark room, with a darker single mullion inside it.
    paint=np.clip((raw[:,1]/255.-.55*raw[:,0]/255.)/.26,0,1)
    window=smooth_rect(difference,.24,.03+.07*paint)*smooth_rect(elevation-.33,.55,.045+.09*paint)
    mullion=1-.55*np.exp(-.5*(difference/.017)**2)
    window*=mullion
    warm=np.maximum(0,-r[:,2])**2
    room=np.array([.045,.075,.090])+warm[:,None]*np.array([.18,.074,.022])
    environment=room+window[:,None]*np.array([1.9,2.1,2.2])
    # Artist-selected conductor-like tint; this is not a measured copper BRDF.
    tint=np.array([.92,.58,.32])
    f0=(.60*tint+.40*np.clip(base*1.5,0,1))*(1-.65*paint[:,None])
    fresnel=f0+(1-f0)*(1-cosine[:,None])**5
    diffuse=base*(.18+.28*paint+.10*np.abs(n@unit(np.array([-.6,-.7,1.]))))[:,None]
    color=diffuse+environment*fresnel
    color=color/(1+color)
    color=np.clip(color,0,1)**(1/2.2)
    yy=np.linspace(0,1,height)[:,None,None]
    rgb=np.broadcast_to(np.array([.062,.092,.105])[None,None,:]*(1-.18*yy),(height,width,3)).copy()
    rgb[visible]=color
    return Image.fromarray(np.uint8(np.rint(rgb*255)))


def main():
    OUT.mkdir(exist_ok=True)
    dense=model(288,.5);low=model(96,.5)
    scale=.30/float(np.ptp(dense[0][:,0]));floor=float(dense[0][:,2].min())
    for mesh in [dense,low]:mesh[0][:,2]-=floor;mesh[0]*=scale
    shape_hash=hashlib.sha256(np.asarray(low[0],dtype='<f8').tobytes()).hexdigest()
    if shape_hash!='7cf4a9dfd752a739fa51da71b71ddb9bb973a74f30cfdf49535844b0df0c0acd':raise AssertionError('Form identity changed')
    joins=[close_normals(mesh) for mesh in [dense,low]]
    rgba,paint_proof=skin('held')
    Image.fromarray(np.uint8(np.rint(rgba*255))).save(OUT/'copper-skin.png')
    texture=np.array(Image.open(OUT/'copper-skin.png').convert('RGB'))
    width,height=820,990;buffers=gbuffer(low,width,height)
    sheet=Image.new('RGB',(width*3,height+180),(16,24,28));d=ImageDraw.Draw(sheet)
    d.text((37,20),'WINDOW CROSSINGS',font=font(44,True),fill=(225,212,181))
    d.text((40,85),'One form and skin. The borrowed light moves.',font=font(25),fill=(164,187,181))
    for i,(caption,angle) in enumerate([('BEFORE THE FOLD',-.83),('ACROSS THE EDGE',-.06),('AFTER THE TURN',.68)]):
        sheet.paste(shade(buffers,texture,angle),(width*i,130))
        d.text((width*i+35,height+139),caption,font=font(27,True),fill=(225,212,181))
    sheet.save(OUT/'window-crossings.png')
    small=gbuffer(low,480,580)
    frames=[shade(small,texture,float(a)) for a in np.linspace(-1,1,37)]
    frames+=frames[-2:0:-1]
    frames[0].save(OUT/'window-crossings.gif',save_all=True,append_images=frames[1:],duration=90,loop=0)
    save_obj(OUT/'window-crossings-source.obj',[dense])
    save_obj(OUT/'window-crossings-production.obj',[low])
    (OUT/'window-room.mtl').write_text('newmtl copper\nKd 1 1 1\nmap_Kd copper-skin.png\n',encoding='utf-8',newline='\n')
    bounds=float(np.max(np.abs(np.r_[dense[0].min(axis=0)-low[0].min(axis=0),dense[0].max(axis=0)-low[0].max(axis=0)])))
    if len(dense[3])!=3*len(low[3]) or bounds>.001:raise AssertionError('Simplification changed')
    receipt={'title':'Window Crossings','imaginedOutsideWidthM':.30,
      'sourceTriangles':len(dense[3]),'productionTriangles':len(low[3]),'productionFraction':1/3,
      'method':'Every third longitudinal row retained; same section, UV chart and physical scale',
      'maximumSourceProductionBoundsDifferenceM':bounds,'productionVerticesSha256':shape_hash,
      'normalJoinMaximumDifferences':joins,'exportOrientation':'Outward face winding and matching outward shading normals; unchanged vertex/UV positions','paintJoin':paint_proof,
      'closedEllipticalTube':'A half-turn section identification; not a nonorientable Moebius band',
      'shader':'Illustrative reflected environment and conductor-like tint; no measured optical constants, ray tracing, occlusion, self-reflection or cast shadows',
      'painting':'Original periodic procedural skin; imagined contact/wear history, no specimen photographs used',
      'environment':{'python':platform.python_version(),'numpy':np.__version__,'Pillow':PIL.__version__},
      'fontNote':'Uses available system fonts; text layout may vary on another system',
      'artifacts':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='measurements.json'}}
    (OUT/'measurements.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(receipt))


if __name__=='__main__':main()
