import sys,os,shutil,subprocess,numpy as np,cv2
cl=lambda x,a=0,b=1:min(max(x,a),b);ss=lambda x:x*x*(3-2*x)
def story(sc,t):
    if sc=='S1':return min(t,9)
    u=cl((t-.2)/6.3);return cl(9.3*(1-(.55*u+.45*ss(u))),0,9)
J={sc:[i for i in range(n) if 3.42<story(sc,i/24)<3.74] for sc,n in(('S1',298),('S5',192))};print(J,flush=True)
if __name__=='__main__':
    P=[]
    for m in('boat','map'):
        c=' && '.join(f"python3 -u work/film.py {sc} 24 540 960 16 out/fold_{m} {','.join(f'{i/24:.5f}' for i in v)}" for sc,v in J.items())
        P.append(subprocess.Popen(c,shell=True,env={**os.environ,'FOLDPASS':m,'SUB':'0'},stdout=open(f'out/fold_{m}.log','w'),stderr=subprocess.STDOUT))
    assert not any([p.wait() for p in P])
    os.makedirs('out/fin_dark',exist_ok=True)
    for sc,v in J.items():
        for i in v:
            f=f'{sc}_{i:04d}.png';a,b=[cv2.imread(f'out/fold_{m}/{f}',-1) for m in('boat','map')]
            k=ss(cl((story(sc,i/24)-3.42)/.32))
            if not os.path.exists('out/fin_dark/'+f):shutil.copy('out/fin/'+f,'out/fin_dark/'+f)
            o=cv2.imread('out/fin/'+f,-1);assert o.shape==a.shape and o.dtype==a.dtype
            cv2.imwrite('out/fin/'+f,np.rint(a*(1-k)+b*k).astype(a.dtype));print(f,round(k,2))
