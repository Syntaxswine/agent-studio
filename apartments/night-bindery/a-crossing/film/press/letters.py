"""A hand for the film. Ink paths in pen units, measured up from the baseline."""
import numpy as np
import cv2

# All the marks in the two poems, including a single upturned apostrophe.
# Adjacent knots are joined by a cardinal spline. A pen can retrace a stroke.
G={}
def glyph(ch,advance,*paths):
    G[ch]=(advance,[np.array(p,dtype=float).reshape(-1,2) for p in paths])

glyph(' ',20)
glyph('a',36,[28,34,24,42,15,41,5,29,2,14,4,4,11,2,20,11,27,27,29,41,28,29,27,10,30,1,36,3])
glyph('b',36,[3,4,5,28,7,56,6,73,3,71,2,55,3,31,4,9,8,24,16,39,25,43,31,38,32,25,25,11,14,3,6,3,4,6])
glyph('c',33,[29,33,27,42,20,43,10,37,3,23,3,10,9,2,19,1,31,9])
glyph('d',38,[28,34,21,41,12,38,4,27,2,14,6,3,14,2,23,12,28,30,31,57,30,74,28,66,27,39,28,11,32,1,36,4])
glyph('e',33,[2,19,12,20,23,25,28,34,24,41,16,41,6,32,2,18,6,5,17,1,30,8])
glyph('f',27,[28,68,23,75,16,74,10,63,9,45,10,19,12,-10,9,-19,5,-15,5,4,8,24],[0,39,11,41,26,43])
glyph('g',38,[29,34,24,41,14,39,6,29,3,15,7,4,15,4,25,17,31,40,30,26,30,1,29,-16,23,-28,11,-31,2,-26,3,-19,13,-12,29,-7,39,0])
glyph('h',37,[4,1,4,22,5,55,3,74,2,65,4,33,5,9,8,20,17,37,25,41,30,36,30,18,31,5,35,1])
glyph('i',15,[5,41,5,23,6,4,11,1],[5,60,4,57,6,58,6,60])
glyph('k',37,[4,1,4,30,6,65,4,72,3,47,4,22],[30,42,19,31,6,20,12,22,24,12,31,2,36,1])
glyph('l',17,[8,14,4,33,5,65,8,75,11,71,10,54,5,22,6,6,11,1,16,3])
glyph('m',54,[2,41,4,27,4,3,7,19,14,38,21,41,25,34,25,14,25,4,29,24,36,38,43,40,48,31,48,11,52,1])
glyph('n',37,[2,39,4,26,4,1,6,18,16,36,24,42,30,37,30,25,30,8,34,1])
glyph('o',36,[22,41,14,41,6,33,2,18,5,6,14,1,25,5,32,20,30,35,22,42,16,38])
glyph('p',36,[2,43,4,25,6,1,6,-24,4,-28,3,-11,5,12,10,30,18,40,26,42,32,34,31,20,25,10,14,4,5,5])
glyph('q',37,[29,32,24,42,14,39,6,30,3,15,5,5,13,2,23,12,30,36,30,43,29,11,30,-26,33,-30,39,-21])
glyph('r',27,[2,42,4,26,5,2,6,17,11,33,19,42,26,40])
glyph('s',30,[27,36,24,42,15,42,6,36,5,29,13,23,24,17,26,9,19,2,8,1,2,6])
glyph('t',26,[11,65,10,46,10,20,12,5,18,2,25,8],[-1,40,11,42,26,43])
glyph('u',37,[3,40,3,16,5,4,12,2,21,11,28,29,29,41,28,26,29,7,34,1])
glyph('v',35,[2,42,9,20,14,3,18,3,25,21,32,42])
glyph('w',51,[2,39,7,15,12,1,20,20,24,35,26,21,31,3,37,4,45,26,48,42])
glyph('y',37,[2,41,5,18,10,5,16,3,25,16,30,36,29,43,29,20,28,-8,23,-24,10,-30,2,-26,3,-19,15,-11,36,0])
glyph('A',48,[-1,0,10,30,21,61,26,72,30,68,33,42,39,11,44,-1],[4,24,26,26,45,28])
glyph('H',50,[6,69,5,36,4,5,6,-1],[42,73,41,52,41,20,43,0],[1,31,21,34,45,35])
glyph('I',26,[-2,69,12,70,27,72],[13,70,12,48,12,18,11,2],[-2,1,10,1,26,3])
glyph('N',53,[4,0,5,39,4,71,13,58,31,21,45,1,45,34,44,72])
glyph('S',44,[41,58,36,68,24,71,11,65,5,55,8,45,22,36,36,26,38,13,27,3,15,0,4,3,2,11])
glyph('T',46,[-6,67,14,69,31,70,50,72],[23,69,22,39,22,14,23,0])
glyph('.',12,[3,2,6,4,8,1,5,-1,3,1,6,3])
glyph(',',13,[6,4,9,1,7,-6,1,-14])
glyph('’',12,[5,74,7,69,5,61,1,56])

def spline(a):
    p=np.concatenate((a[:1],a,a[-1:]))
    pieces=[]
    for i in range(len(a)-1):
        a0,b,c,d=p[i:i+4]
        t=np.linspace(0,1,max(3,int(np.linalg.norm(c-b)/1.9)),endpoint=False)[:,None]
        pieces.append(b+(c-a0)*.42*t+((c-b)*3-(c-a0)*.84-(d-b)*.42)*t**2+
                      ((b-c)*2+(c-a0)*.42+(d-b)*.42)*t**3)
    return np.concatenate((*pieces,p[-1:]))
STROKES={c:(w,[spline(m) for m in paths]) for c,(w,paths) in G.items()}
def typeset(line,seed):
    rng=np.random.default_rng(seed)
    cursor=0
    marks=[]
    for c in line:
        advance,paths=STROKES[c]
        slope=rng.uniform(.023,.145)
        sx,sy=rng.uniform(.93,1.055,2)
        dy=rng.normal(0,1.55)+2.2*np.sin(cursor*.016+seed)
        rot=rng.normal(0,.035)
        for path in paths:
            x,y=path.T
            xx=cursor+sx*x+y*slope
            yy=-sy*y+rot*x+dy
            marks.append(np.column_stack((xx,yy)))
        cursor+=advance*sx+rng.uniform(3.2,6.4)
    return marks,cursor-4.8

# Core and the two wild, lighter passes of the pen are distinct channels.
# In the projector each channel is displaced independently at every frame.
W,H=2700,1080
TEX_Y=128
TEX_H=606
SS=2
def writing(screen,side,turn):
    a=np.zeros((TEX_H*SS,W*SS),dtype=np.uint8)
    b=np.zeros_like(a)
    extents=[]
    for row,stanza in enumerate(screen):
        voice=side^row
        center=(623 if row==0 else 2077)
        seed=183+(5-turn if row else turn)*40+voice*900
        words=[typeset(text,seed+i) for i,text in enumerate(stanza)]
        size=min(1.114,945/max(w for _,w in words))
        for k,(marks,width) in enumerate(words):
            baseline=292+(row+k)*125
            rng=np.random.default_rng(seed+k)
            left=center-size*width/2+rng.uniform(-10,10)
            rise=rng.uniform(-.009,.009)
            paths=[]
            for mark in marks:
                x,y=(mark*size).T
                y+=rise*(x-width*size/2)+baseline-TEX_Y
                x+=left
                j=rng.uniform(.1,2.9)
                x+=.46*np.sin(y*.23+j)+.28*np.sin((y+x)*.7+j)
                y+=.38*np.sin(x*.19+j)+.25*np.sin((x-y)*.49+j)
                pts=np.stack((x,y),axis=1)
                paths.append(pts)
                def stroke(dest,p,w,value):
                    coords=(p*(SS*16)).round().astype(np.int32)
                    cv2.polylines(dest,[coords],False,int(value),w,cv2.LINE_AA,4)
                stroke(a,pts,rng.integers(4,7).item(),rng.uniform(215,255))
                # Needle lines keep little gaps between repeated sweeps.
                for sweep in (1,-1):
                    phase=rng.uniform(-2,2)
                    off=np.stack((np.sin(y*.071+phase)+np.cos(x*.09+phase),
                                  np.sin(x*.066-phase)+np.cos(y*.118+phase)),axis=1)
                    p=pts+off*rng.uniform(.72,1.65)+rng.uniform(0.35,1.75)*sweep
                    stroke(b,p,rng.integers(1,3).item(),rng.uniform(125,230))
            allpts=np.concatenate(paths)
            lo=allpts.min(axis=0);hi=allpts.max(axis=0)
            assert lo[1]>6 and hi[1]<TEX_H-6, (lo,hi)
            assert lo[0]>40 and hi[0]<W-40
            extents.append([round(x) for x in (*lo,*hi)])
    return cv2.merge([a,b]),extents
