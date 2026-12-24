"""Assemble 60 fps from the rendered frames, grade, add glow and grain, encode."""
import cv2, numpy as np, subprocess, glob, os
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__))); from interp import between
cv2.setNumThreads(1); F=sorted(int(os.path.basename(p)[:4]) for p in glob.glob('../build/final/*.png')); assert F[0]==0 and F[-1]==1200 and max(np.diff(F))<=4,'frames missing'
def load(n):
    a=cv2.imread(f'../build/final/{n:04d}.png'); return a if a.shape[1]==1080 else cv2.resize(a,(1080,1350),interpolation=cv2.INTER_LANCZOS4)
def pair(q):
    a,b=q; A=load(a); return [A]+(between(A,load(b),[(i-a)/(b-a) for i in range(a+1,b)]) if b-a>1 else [])
vf="[0:v]format=gbrp,hqdn3d=.8:.8:3:3,unsharp=5:5:0.45,curves=all='0/0 0.25/0.235 0.6/0.68 0.85/0.94 1/1',split[a][b];[b]curves=all='0/0 0.72/0 1/0.75',gblur=sigma=22[g];[a][g]blend=all_mode=screen:all_opacity=0.4,vignette=PI/6.5,noise=alls=4:allf=t,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]"
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1350','-r','60','-i','-','-i','../build/real.wav','-filter_complex',vf,'-map','[v]','-map','1:a','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','slow','-crf','18','-c:a','aac','-b:a','256k','-t','20','-movflags','+faststart','../santas-crm-realistic.mp4'],stdin=subprocess.PIPE)
prs=list(zip(F,F[1:])); n=0
with ThreadPoolExecutor(4) as ex:
    for i in range(0,len(prs),16):
        for fr in ex.map(pair,prs[i:i+16]):
            for f in fr: p.stdin.write(f.tobytes()); n+=1
p.stdin.close(); p.wait(); print(n,'frames, exit',p.returncode)
