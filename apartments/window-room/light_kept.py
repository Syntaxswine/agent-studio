"""A Place for the Light: original UV-paint study selected for public sharing.
One retained form receives an invented window-path glaze, then the eye turns.
"""
from pathlib import Path
import hashlib,json,math,platform
import PIL
import numpy as np
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parent
HERE=ROOT/'work'/'light-kept'
BASE_COMMIT='8b2c357dfc9643c85dfcd033318118d1359d47f5'
from study import model,font,project,unit,smooth_rect,close_normals

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def texture(mesh):
    w,h=1025,513;u,v=np.meshgrid(np.linspace(0,1,w),np.linspace(0,1,h))
    grid=mesh[1].reshape(97,25,3)
    a=u*96;b=v*24;i=np.minimum(a.astype(int),95);j=np.minimum(b.astype(int),23)
    a=(a-i)[...,None];b=(b-j)[...,None]
    n=unit((1-a)*(1-b)*grid[i,j]+a*(1-b)*grid[i+1,j]+(1-a)*b*grid[i,j+1]+a*b*grid[i+1,j+1])
    fixed_view=unit(np.array([.16,-1,.20]));dot=n@fixed_view
    r=2*np.maximum(0,dot)[...,None]*n-fixed_view
    az=np.arctan2(r[...,0],-r[...,1]);el=np.arcsin(np.clip(r[...,2],-1,1))
    memory=np.zeros((*u.shape,3));cover=np.zeros_like(u)
    for k,angle in enumerate(np.linspace(-1.1,1.1,49)):
        delta=(az-angle+math.pi)%(2*math.pi)-math.pi
        window=smooth_rect(delta,.20,.025)*smooth_rect(el-.33,.55,.035)
        window*=np.clip(dot/.15,0,1)*(1-.55*np.exp(-.5*(delta/.017)**2))
        weight=window**3;t=k/48
        color=np.array([.13,.45,.63])*(1-t)+np.array([1.0,.65,.20])*t
        memory=np.maximum(memory,weight[...,None]*color);cover=np.maximum(cover,weight)
    q=v+.5*u
    scumble=.024*np.sin(2*math.pi*(19*u+7*q))+.013*np.sin(2*math.pi*(37*u-11*q))
    green=.16*np.clip(np.sin(2*math.pi*(3*u+q))+.3*np.sin(2*math.pi*(7*u-2*q)),0,1)
    base=np.array([.46,.25,.13])+scumble[...,None]
    base=base*(1-green[...,None])+np.array([.14,.27,.23])*green[...,None]
    trace=memory/np.maximum(cover[...,None],1e-9)
    rgb=base*(1-.73*cover[...,None])+trace*(.73*cover[...,None])
    pixels=np.uint8(np.rint(np.clip(rgb,0,1)*255))
    before=int(np.abs(pixels[:-1,-1].astype(int)-np.roll(pixels[:-1,0],-256,axis=0).astype(int)).max())
    wrap=int(np.abs(pixels[0].astype(int)-pixels[-1].astype(int)).max())
    if before>1 or wrap>1:raise AssertionError('Paint field does not identify the half-turn')
    # Duplicate endpoint texels explicitly after harmless final RGB quantization.
    pixels[:-1,-1]=np.roll(pixels[:-1,0],-256,axis=0);pixels[-1]=pixels[0]
    Image.fromarray(pixels).save(HERE/'light-kept-skin.png')
    return pixels,{'size':[w,h],'identifiedUJoinBeforeEndpointCopyMaximumCodeDifference':before,
      'vJoinBeforeEndpointCopyMaximumCodeDifference':wrap,'selectedUJoinMaximumCodeDifference':int(np.abs(pixels[:-1,-1].astype(int)-np.roll(pixels[:-1,0],-256,axis=0).astype(int)).max()),
      'selectedVJoinMaximumCodeDifference':int(np.abs(pixels[0].astype(int)-pixels[-1].astype(int)).max()),
      'borderPolicy':'Explicit duplicated U/V endpoint texels; u=1 maps to u=0,v+1/2; material clamps chart edges',
      'method':'49-view-direction window positions over an unoccluded fixed-direction surface-normal field, then RGB glaze; not physical exposure or chemical memory'}

def buffer(mesh,width,height,eye):
    pos,norm,uv,faces=mesh;target=np.array([0,0,.15]);eye=np.array(eye)
    screen=project(pos,eye,target,width,height,.43)
    depth=np.full((height,width),np.inf);ns=np.zeros((height,width,3));us=np.zeros((height,width,2))
    for face in faces:
        tri=screen[face];a,b,c=tri
        x0=max(0,int(np.floor(tri[:,0].min())));x1=min(width-1,int(np.ceil(tri[:,0].max())))
        y0=max(0,int(np.floor(tri[:,1].min())));y1=min(height-1,int(np.ceil(tri[:,1].max())))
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
        ns[y0:y1+1,x0:x1+1][mask]=unit(weights@norm[face])
        us[y0:y1+1,x0:x1+1][mask]=weights@uv[face];dest[mask]=z[mask]
    visible=np.isfinite(depth);n=ns[visible];view=unit(eye-target)
    n*=np.where(n@view>=0,1.,-1.)[:,None]
    return visible,n,us[visible],view

def render(mesh,skin,eye,size):
    width,height=size;visible,n,uv,view=buffer(mesh,width,height,eye)
    row=np.clip(np.rint(uv[:,1]*(skin.shape[0]-1)).astype(int),0,skin.shape[0]-1)
    col=np.clip(np.rint(uv[:,0]*(skin.shape[1]-1)).astype(int),0,skin.shape[1]-1)
    base=(skin[row,col]/255.)**2.2
    light=unit(np.array([-.6,-1.,.9]));diffuse=.32+.68*np.maximum(0,n@light)
    half=unit(light+view);gloss=.065*np.maximum(0,n@half)**48
    color=base*diffuse[:,None]+gloss[:,None]
    color=np.clip(color,0,1)**(1/2.2)
    yy=np.linspace(0,1,height)[:,None,None]
    rgb=np.broadcast_to(np.array([.047,.067,.078])[None,None,:]*(1-.18*yy),(height,width,3)).copy();rgb[visible]=color
    return Image.fromarray(np.uint8(np.rint(rgb*255)))

def topology(mesh):
    pos,n,uv,f=mesh
    _,inverse=np.unique(np.round(pos,9),axis=0,return_inverse=True);weld=inverse[f]
    edges=np.sort(np.concatenate([weld[:,[0,1]],weld[:,[1,2]],weld[:,[2,0]]]),axis=1)
    edges,count=np.unique(edges,axis=0,return_counts=True)
    if np.any(count!=2):raise AssertionError('Open or nonmanifold welded edge')
    euler=int(inverse.max()+1-len(edges)+len(f))
    volume=float(np.einsum('ij,ij->i',pos[f[:,0]],np.cross(pos[f[:,1]],pos[f[:,2]])).sum()/6)
    fn=unit(np.cross(pos[f[:,1]]-pos[f[:,0]],pos[f[:,2]]-pos[f[:,0]]))
    alignment=float(np.min(np.einsum('ij,ij->i',fn,unit(n[f].sum(axis=1)))))
    if euler!=0 or volume<=0 or alignment<.5:raise AssertionError('Orientation/topology changed')
    return {'weldedEulerCharacteristic':euler,'allWeldedEdgesHaveTwoFaces':True,'signedVolumeM3':volume,'minimumFaceNormalAlignment':alignment}

def obj(path,mesh):
    pos,n,uv,faces=mesh
    lines=['# A Place for the Light; imagined metres; original work selected for public sharing','mtllib light-kept.mtl','o light-kept','usemtl glaze']
    lines+=['v '+' '.join(f'{x:.8f}' for x in row) for row in pos]
    lines+=['vt '+' '.join(f'{x:.8f}' for x in row) for row in uv]
    lines+=['vn '+' '.join(f'{x:.8f}' for x in row) for row in n]
    lines+=['f '+' '.join(f'{int(k+1)}/{int(k+1)}/{int(k+1)}' for k in face) for face in faces]
    path.write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')

def main():
    HERE.mkdir(parents=True,exist_ok=True)
    dense=model(288,.5);low=model(96,.5);scale=.30/float(np.ptp(dense[0][:,0]));floor=float(dense[0][:,2].min())
    for mesh in [dense,low]:mesh[0][:,2]-=floor;mesh[0]*=scale
    shape=hashlib.sha256(np.asarray(low[0],dtype='<f8').tobytes()).hexdigest()
    if shape!='7cf4a9dfd752a739fa51da71b71ddb9bb973a74f30cfdf49535844b0df0c0acd':raise AssertionError('Retained form changed')
    joins=[close_normals(mesh) for mesh in [dense,low]]
    topo=[topology(mesh) for mesh in [dense,low]]
    skin,paint=texture(low)
    for name,mesh in [('source',dense),('production',low)]:obj(HERE/f'light-kept-{name}.obj',mesh)
    (HERE/'light-kept.mtl').write_text('newmtl glaze\nKd 1 1 1\nNs 24\nillum 2\nmap_Kd -clamp on light-kept-skin.png\n',encoding='utf-8',newline='\n')
    width,height=690,820;sheet=Image.new('RGB',(width*3,1080),(12,20,24));draw=ImageDraw.Draw(sheet)
    draw.text((35,22),'A PLACE FOR THE LIGHT',font=font(43,True),fill=(225,212,184))
    draw.text((38,82),'The passing window becomes paint. The eye turns; the trace stays.',font=font(24),fill=(161,184,180))
    views=[([.16,-1,.35],'WHERE IT BEGAN'),([-.70,-.78,.35],'FROM THE SIDE'),([.73,-.75,.35],'WHAT STAYS')]
    for i,(eye,caption) in enumerate(views):
        sheet.paste(render(low,skin,eye,(width,height)),(i*width,128))
        draw.text((i*width+32,970),caption,font=font(27,True),fill=(225,212,184))
    draw.text((38,1030),'Same 30 cm form / one-third production triangles / invented UV glaze, no physical light memory.',font=font(22),fill=(153,174,171))
    sheet.save(HERE/'light-kept.png')
    frames=[]
    for a in np.linspace(-.7,.7,17):frames.append(render(low,skin,[float(math.sin(a)),float(-math.cos(a)),.35],(420,520)))
    frames+=frames[-2:0:-1]
    frames[0].save(HERE/'light-kept.gif',save_all=True,append_images=frames[1:],duration=130,loop=0)
    with Image.open(HERE/'light-kept.gif') as im:frame_count=im.n_frames
    proof={'title':'A Place for the Light','kind':'original independently chosen UV/material study selected for public sharing','sourceTriangles':len(dense[3]),'productionTriangles':len(low[3]),'productionFraction':len(low[3])/len(dense[3]),'productionVerticesSha256':shape,'sourceOutsideWidthM':float(np.ptp(dense[0][:,0])),'productionOutsideWidthM':float(np.ptp(low[0][:,0])),'maximumBoundsDeviationM':float(np.max(np.abs(np.r_[dense[0].min(0)-low[0].min(0),dense[0].max(0)-low[0].max(0)]))),'geometryChanged':False,'uvChanged':False,'exportAdapter':'Uses the public Window Crossings outward face winding and periodic outward shading normals; positions/UVs/triangle counts unchanged','normalJoinMaximumDifferences':joins,'topology':topo,'paint':paint,'skinSha256':digest(HERE/'light-kept-skin.png'),'cameraAnimationFrames':frame_count,'changingParameter':'Camera azimuth only; baked paint and world light remain fixed','photoInputUsed':False,'imageGenInputUsed':False,'limits':['Invented RGB surface glaze from an unoccluded directional-normal field, not a measured exposure, optics or chemical response','No manufacturing, balance, collision, ray-tracing, self-shadow or self-reflection proof','Editable source uses the adjacent public study.py module and requirements.txt; supplied pictures need no runtime'],'publicSelection':True}
    proof.update({'publicSourceBaseCommit':BASE_COMMIT,'geometrySource':'study.py:model and study.py:close_normals',
      'sourceSha256':{'study.py':digest(ROOT/'study.py'),'light_kept.py':digest(ROOT/'light_kept.py')},
      'environment':{'python':platform.python_version(),'numpy':np.__version__,'Pillow':PIL.__version__},
      'fontNote':'Uses available system fonts; text layout may vary on another system',
      'artifacts':{name:digest(HERE/name) for name in ['light-kept-source.obj','light-kept-production.obj','light-kept.mtl','light-kept-skin.png','light-kept.png','light-kept.gif']}})
    (HERE/'measurements.json').write_text(json.dumps(proof,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(proof))
if __name__=='__main__':main()
