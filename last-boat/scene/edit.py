import sys,os,glob,subprocess,numpy as np
from PIL import Image
sys.path.insert(0,'work');from grade import grade
from concurrent.futures import ProcessPoolExecutor
src,fps,OW,OH,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
D={'S1':11.8,'S3':6.4,'S4':6.8,'S5':6.6};O=['S1','S3','S4','S5'];X=.4;G=src+'_g/';os.makedirs(G,exist_ok=True)
def g(p):
    q=G+os.path.basename(p)
    if not os.path.exists(q) or os.path.getmtime(q)<os.path.getmtime(p):grade(p,q,*((.8,0) if 'S1' in p or 'S5' in p else (1.3,1.2)))
if __name__=='__main__':
    with ProcessPoolExecutor(4) as e:list(e.map(g,sorted(glob.glob(src+'/*.png'))))
    st={};t=0
    for s in O:st[s]=t;t+=D[s]-X
    T=t+X;N=round(T*fps)
    ti=Image.open('out/title.png').resize((OW,OH),Image.LANCZOS);ta=np.asarray(ti).astype(float)/255
    def fr(s,i):
        n=round(D[s]*fps)-1;return np.asarray(Image.open(f'{G}{s}_{min(max(i,0),n):04d}.png').resize((OW,OH),Image.LANCZOS)).astype(float)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{OW}x{OH}','-r',str(fps),'-i','-','-i','out/score.wav','-c:v','libx264','-crf','17','-preset','slow','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',out],stdin=subprocess.PIPE)
    for k in range(N):
        t=k/fps;a=None
        for s in O:
            u=t-st[s]
            if -1e-6<=u<D[s]:
                f=fr(s,round(u*fps))
                if a is None:a=f
                else:w=min(1,u/X);w=w*w*(3-2*w);a=a*(1-w)+f*w+30*np.sin(np.pi*w)*np.array([1,.94,.9])  # bloom of fog in the dissolve
        u=t-st['S5']-4.75
        if u>0:q=min(1,u/.6)*min(1,max(0,(1.85-u)/.35));m=ta[...,3:]*q;a=a*(1-m)+ta[...,:3]*255*m
        p.stdin.write(np.clip(a,0,255).astype('uint8').tobytes())
    p.stdin.close();p.wait();print(out,T)
