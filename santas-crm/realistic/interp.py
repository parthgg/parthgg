import cv2, numpy as np
import threading; _tl=threading.local()  # the flow object keeps internal buffers, so each thread needs its own
def _flow(a,b):
    if not hasattr(_tl,'d'): _tl.d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); _tl.d.setFinestScale(0); _tl.d.setVariationalRefinementIterations(8)
    return _tl.d.calc(cv2.cvtColor(a,6),cv2.cvtColor(b,6),None)
def between(a,b,ks):
    """frames at fractions ks between rendered neighbours a and b"""
    H,W=a.shape[:2]; X,Y=np.meshgrid(np.arange(W,dtype='f4'),np.arange(H,dtype='f4')); f,g=_flow(a,b),_flow(b,a)
    wp=lambda im,u:cv2.remap(im,X+u[...,0],Y+u[...,1],cv2.INTER_LANCZOS4 if im.dtype==np.uint8 else 1,borderMode=cv2.BORDER_REPLICATE); o=[]
    # confidence: does going there and back return to the same place?
    ca=np.linalg.norm(f+wp(g,f),axis=2); cb=np.linalg.norm(g+wp(f,g),axis=2)
    for k in ks:
        fa=-k*wp(f,-k*f); fb=-(1-k)*wp(g,-(1-k)*g); A=wp(a,fa).astype('f4'); B=wp(b,fb).astype('f4')
        wa=(1-k)*np.exp(-wp(ca,fa)*.7)+1e-4; wb=k*np.exp(-wp(cb,fb)*.7)+1e-4; w=cv2.GaussianBlur(wa/(wa+wb),(0,0),1.2)[...,None]
        o.append(np.clip(A*w+B*(1-w)+.5,0,255).astype('u1'))
    return o
