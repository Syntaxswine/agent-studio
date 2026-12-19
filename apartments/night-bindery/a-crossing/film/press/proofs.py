"""Check a complete pair of rendered films and pull the two opening stills."""
from pathlib import Path
import numpy as np
import cv2, imageio_ffmpeg, subprocess, wave, sys, json
root=Path(__file__).resolve().parent
out=Path(sys.argv[1]) if len(sys.argv)>1 else root/'films'
film=json.loads((root/'score.json').read_text(encoding='utf8'))
rate=48000
flags=getattr(subprocess,'CREATE_NO_WINDOW',0)

def soundtrack(video,stem):
    with wave.open(str(root/(stem+'.wav')),'rb') as w:
        assert w.getnchannels()==2 and w.getframerate()==rate
        ref=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype('f4').reshape(-1,2)/32768
    raw=subprocess.check_output([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-xerror','-i',str(video),'-vn','-f','f32le','pipe:1'],creationflags=flags)
    heard=np.frombuffer(raw,'<f4').reshape(-1,2)
    assert len(ref)==1464000 and 0<=len(heard)-len(ref)<1024
    peak=np.max(abs(heard))
    assert peak<1.
    heard=heard[:len(ref)]
    coeff=[np.corrcoef(ref[:,k],heard[:,k])[0,1] for k in (0,1)]
    assert min(coeff)>.995
    print(stem,'audio',len(heard),'frames', 'peak',round(float(peak),4),'correlation',np.round(coeff,6))
def decode(side):
    edition=film['sides'][side]
    stem=edition['name']
    video=out/(stem+'.mp4')
    soundtrack(video,stem)
    capture=cv2.VideoCapture(str(video))
    assert capture.isOpened() and abs(capture.get(cv2.CAP_PROP_FPS)-24)<.0001
    seen=[]
    wave=[]
    count=0
    try:
        while True:
            ok,bgr=capture.read()
            if not ok:break
            assert bgr.shape==(1080,2700,3)
            # Look both for missing captions and for a lost registration.
            def white(piece):return int(np.count_nonzero(piece[:,:,1]>188))
            near=bgr[151:614,50:1100]
            far=bgr[277:730,1595:2650]
            seen.append((white(near),white(far)))
            wave.append(cv2.resize(bgr[880:1075,120:920,1],(50,13),interpolation=cv2.INTER_AREA))
            if count==[47,45][side]:
                still=out/(stem+'.jpg')
                # Pull the cover through the tagged BT.709 conversion.
                subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-y','-ss',str(count/24),'-i',str(video),'-frames:v','1',
                    '-vf','scale=in_color_matrix=bt709:out_color_matrix=bt601,format=yuvj444p','-q:v','2',str(still)],check=True,creationflags=flags)
            count+=1
    finally:
        capture.release()
    assert count==732
    arr=np.array(seen).reshape(6,122,2)
    print(stem,count,'decoded frames, minimum bright pixels on each set of lines',arr[:,11:111].min(axis=1).tolist())
    assert arr[:,11:111].min()>4000
    assert arr[:,0].max()<1000
    return np.asarray(wave,dtype='f4')
cv2.setNumThreads(4)
a,b=decode(0),decode(1)
same=np.abs(a-b).mean()
reverse=np.abs(a-b[::-1]).mean()
print('water comparison, forward vs reflected time', round(float(same),3),round(float(reverse),3))
assert reverse<same*.15
