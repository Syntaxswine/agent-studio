"""Project both sides of A Crossing against the 122-frame room loop."""
from pathlib import Path
import argparse, sys, os, time, json, math, subprocess, datetime
import cv2
import moderngl as gl
import numpy as np
import imageio_ffmpeg
from letters import writing

ROOT=Path(__file__).resolve().parent
FILM=(2700,1080)
PAPER=(600,940)
FPS=24
SPAN=122
FRAMES=6*SPAN
SECS=FRAMES/FPS
def read(file):
    return (ROOT/file).read_text(encoding='utf-8')

def paint(ctx,shape,channels=4,dt='f2',pixels=None,wrap=False):
    t=ctx.texture(shape,channels,dtype=dt,data=pixels)
    t.repeat_x=t.repeat_y=wrap
    t.filter=(gl.LINEAR,gl.LINEAR)
    return t

def bind(prog,tex,**args):
    for i,(name,image) in enumerate(tex.items()):
        image.use(location=i)
        prog[name].value=i
    for k,v in args.items():
        if k in prog: prog[k].value=v

class Stage:
    def __init__(self,side):
        self.side=side
        self.face=1.-2.*side
        self.ed=json.loads(read('score.json'))['sides'][side]
        self.name=self.ed['name']
        ctx=self.ctx=gl.create_standalone_context(require=330)
        self.noise=paint(ctx,(256,256),4,'f1',np.random.default_rng(187).integers(0,256,(256,256,4),dtype='u1').tobytes(),True)
        self.plate=paint(ctx,FILM,3,'f1')
        self.ink=paint(ctx,(5400,1212),2,'f1')
        self.turn=None
        self.paper=paint(ctx,PAPER)
        self.resolved=ctx.framebuffer([self.paper])
        samples=min(4,ctx.max_samples)
        self.ms=ctx.framebuffer([ctx.renderbuffer(PAPER,4,samples=samples,dtype='f2')],
            ctx.depth_renderbuffer(PAPER,samples=samples))
        self.full=paint(ctx,FILM)
        self.bloom=paint(ctx,FILM)
        self.gate=ctx.framebuffer([self.full,self.bloom])
        self.stock=ctx.framebuffer([paint(ctx,FILM,4,'f1')])
        data=np.zeros((2,72,2),'f4')
        for n in self.ed['notes']:
            data[n['track'],n['tick']]=(1.+n['midi'],n['hold'])
        self.notes=paint(ctx,(72,2),2,'f4',data.tobytes())
        self.leaf=ctx.program(vertex_shader=read('leaf.vert'),fragment_shader=read('leaf.frag'))
        self.room=ctx.program(vertex_shader=read('plane.vert'),fragment_shader=read('room.frag'))
        self.expose=ctx.program(vertex_shader=read('plane.vert'),fragment_shader=read('expose.frag'))
        cols=96
        rows=256
        u,v=np.meshgrid(np.linspace(-1.,1.,cols+1),np.linspace(0.,1.,rows+1))
        uv=np.stack([u,v],axis=-1).astype('f4')
        ii=np.arange((rows+1)*(cols+1)).reshape(rows+1,cols+1)[:-1,:-1].ravel()
        ix=(ii[:,None]+np.array([0,1,cols+1,1,cols+2,cols+1])).astype('u4')
        self.figure=ctx.vertex_array(self.leaf,[(ctx.buffer(uv.tobytes()),'2f','coords')],ctx.buffer(ix.tobytes()))
        self.stage=ctx.vertex_array(self.room,[])
        self.finish=ctx.vertex_array(self.expose,[])
        print(self.name,ctx.info['GL_RENDERER'],flush=True)

    def frame(self,plates,frame):
        ctx=self.ctx
        turn,f=divmod(frame,SPAN)
        if turn!=self.turn:
            letters,extents=writing(self.ed['screens'][turn],self.side,turn)
            self.ink.write(letters.tobytes())
            self.ink.build_mipmaps()
            self.turn=turn
        self.plate.write(plates[SPAN-1-f if self.side else f])
        t=(frame+.5)/FPS
        angle=math.tau*(t/SECS)*self.face
        energy=tuple(max(math.exp(-5.*((t-n['at'])%SECS)) for n in self.ed['notes'] if n['track']==k) for k in [0,1])
        self.ms.use()
        self.ms.clear(0.,0.,0.,0.,depth=1.)
        ctx.enable(gl.DEPTH_TEST)
        bind(self.leaf,dict(notes=self.notes,noiseMap=self.noise,hand=self.ink),
             angle=angle,face=self.face,beat=(frame+.5)*12/SPAN-.5,
             inkLevel=min(1.,(f+.5)/9.,(SPAN-.5-f)/9.))
        self.figure.render(gl.TRIANGLES)
        ctx.disable(gl.DEPTH_TEST)
        ctx.copy_framebuffer(self.resolved,self.ms)
        # Test the unexposed material. Even one invalid highlight could
        # illuminate a much larger part of the stage in the bloom pass.
        hdr=np.frombuffer(self.paper.read(),dtype='f2').astype('f4')
        assert hdr.max()<8. and hdr.min()>-.1, ('leaf exposure',frame)
        self.gate.use()
        bind(self.room,dict(plate=self.plate,hand=self.ink,paper=self.paper,noiseMap=self.noise),
              frame=float(frame),face=self.face,time=t,angle=angle,energy=energy,localFrame=f+.5)
        self.stage.render(gl.TRIANGLES,vertices=3)
        self.bloom.build_mipmaps()
        self.stock.use()
        bind(self.expose,dict(full=self.full,bloom=self.bloom,noiseMap=self.noise),frame=float(frame))
        self.finish.render(gl.TRIANGLES,vertices=3)
        return self.stock.read(components=3,alignment=1)

def plates(path):
    src=cv2.VideoCapture(str(path))
    try:
        assert src.isOpened(), 'Cannot open room loop'
        assert abs(src.get(cv2.CAP_PROP_FPS)-FPS)<.01
        frames=[]
        while True:
            ok,img=src.read()
            if not ok:break
            assert img.shape[:2]==FILM[::-1]
            frames.append(cv2.cvtColor(img,cv2.COLOR_BGR2RGB).tobytes())
        assert len(frames)==SPAN
        return frames
    finally:
        src.release()

def film(art,back,out,codec):
    target=out/(art.name+'.mp4')
    title="A Crossing — A passenger "+art.name.replace('-',' ')
    exe=imageio_ffmpeg.get_ffmpeg_exe()
    enc=(['-c:v','libx264','-crf','16','-preset','fast','-threads','10'] if codec=='cpu'
         else ['-c:v','h264_nvenc','-preset','p6','-tune','hq','-rc','vbr','-cq','16','-b:v','0','-spatial-aq','1'])
    cmd=[exe,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','2700x1080','-framerate','24',
         '-i','pipe:0','-i',str(ROOT/(art.name+'.wav')),'-map','0:v:0','-map','1:a:0',
         '-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p',
         *enc,'-g','122','-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709',
         '-color_primaries','bt709','-c:a','aac','-ar','48000','-b:a','256k','-movflags','+faststart',
         '-metadata','title='+title,str(target)]
    started=time.monotonic()
    now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
    meta={'purpose':'Encode '+title,'owner':'A Crossing film','executable':exe,
        'port':None,'started':now(),'expiry':'end of 732 frames or first error',
        'stop':'close parent pipe and wait','source':'make.py'}
    log=ROOT/'proof'/('encoder-'+art.name+'.json')
    flags=getattr(subprocess,'CREATE_NO_WINDOW',0)
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,creationflags=flags)
    try:
        meta['pid']=proc.pid
        if sys.platform=='win32':
            meta['created']=subprocess.check_output(['powershell.exe','-NoProfile','-Command',
                f'(Get-Process -Id {proc.pid}).StartTime.ToUniversalTime().ToString("o")'],creationflags=flags,text=True).strip()
        log.write_text(json.dumps(meta,indent=2),encoding='utf-8')
        for i in range(FRAMES):
            proc.stdin.write(art.frame(back,i))
            if (i+1)%SPAN==0:print(f'{i+1} frames, {time.monotonic()-started:.2f}s',flush=True)
    finally:
        try:
            proc.stdin.close()
        finally:
            meta.update(returned=proc.wait(),finished=now())
            log.write_text(json.dumps(meta,indent=2),encoding='utf-8')
    if proc.returncode:raise RuntimeError('encoding failed')
    print(target.name,target.stat().st_size,'bytes',flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('plate',type=Path)
    parser.add_argument('--output',type=Path,default=ROOT/'films')
    parser.add_argument('--side',choices=[0,1],type=int)
    parser.add_argument('--stills',type=int,nargs='+')
    parser.add_argument('--codec',choices=['cpu','gpu'],default='cpu')
    a=parser.parse_args()
    cv2.setNumThreads(4)
    (ROOT/'proof').mkdir(exist_ok=True)
    back=plates(a.plate)
    for side in ([a.side] if a.side is not None else [0,1]):
        art=Stage(side)
        try:
            if a.stills:
                for f in a.stills:
                    rgb=np.frombuffer(art.frame(back,f),dtype='u1').reshape(1080,2700,3)
                    dest=ROOT/'proof'/(art.name+str(f))
                    cv2.imwrite(str(dest)+'.png',cv2.resize(rgb[:,:,::-1],(1620,648),interpolation=cv2.INTER_AREA))
                    cv2.imwrite(str(dest)+'_full.png',rgb[:,:,::-1])
            else:
                a.output.mkdir(exist_ok=True,parents=True)
                film(art,back,a.output,a.codec)
        finally:
            art.ctx.release()
            del art
