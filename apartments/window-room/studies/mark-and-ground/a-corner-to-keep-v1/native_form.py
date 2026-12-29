"""My original shoulder/pocket model; no execution side effects."""
import math
import numpy as np
def model(rows):
    u,v=np.meshgrid(np.linspace(0,1,rows+1),np.linspace(0,1,25),indexing='ij');t=2*math.pi*u;p=2*math.pi*v
    radius=1+.10*np.cos(2*t)-.08*np.sin(3*t+.5);width=.24*(1+.45*np.sin(t+1.7)+.18*np.sin(3*t)-.17*np.sin(2*t));twist=.5*t+.55*np.sin(t-.7)+.22*np.sin(2*t);thickness=.045*(1+.4*np.cos(t+1))
    radial=width*np.cos(p)*np.cos(twist)-thickness*np.sin(p)*np.sin(twist);axial=width*np.cos(p)*np.sin(twist)+thickness*np.sin(p)*np.cos(twist)
    band=radius+radial;x=band*np.cos(t)*.92;z=band*np.sin(t)*.98+.08*np.sin(2*t);y=axial+.26*np.sin(2*t+1.2)+.15*np.sin(3*t-.4);tilt=math.radians(16)
    pos=np.stack([x,y*np.cos(tilt)-z*np.sin(tilt),y*np.sin(tilt)+z*np.cos(tilt)],axis=2);faces=[]
    for i in range(rows):
        for j in range(24):
            q=i*25+j;faces.extend([[q,q+1,q+25],[q+1,q+26,q+25]])
    return [pos.reshape(-1,3),np.zeros((pos.size//3,3)),np.stack([u,v],axis=2).reshape(-1,2),np.array(faces)]
