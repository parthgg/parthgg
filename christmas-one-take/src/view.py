"""Quick look: view.py out.png exposure files... (room.bin or .h16)"""
import sys,numpy as np
from PIL import Image
def load(p):
    b=open(p,'rb').read();w,h=np.frombuffer(b[:8],'i4');t='f4' if p.endswith('.bin') else 'f2'
    return np.frombuffer(b[8:],t).reshape(h,w,3).astype('f4')
def tone(x):
    a,b,c,d,e=2.51,.03,2.43,.59,.14;x=x*.6;return np.clip(x*(a*x+b)/(x*(c*x+d)+e),0,1)**(1/2.2)
o=[(tone(load(p)*float(sys.argv[2]))*255).astype('u1') for p in sys.argv[3:]]
Image.fromarray(np.concatenate(o,1)).save(sys.argv[1])
