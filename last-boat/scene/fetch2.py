import json,os,urllib.request as U,sys
from concurrent.futures import ThreadPoolExecutor as P
R='/tmp/claude-0/s/405145028845/scratchpad/assets/'
def get(u,p):
    if os.path.exists(p): return
    os.makedirs(os.path.dirname(p),exist_ok=True)
    q=U.Request(u,headers={'User-Agent':'asset-fetch/1.0'})
    d=U.urlopen(q,timeout=90).read(); open(p,'wb').write(d)
def files(a): return json.loads(U.urlopen(U.Request('https://api.polyhaven.com/files/'+a,headers={'User-Agent':'asset-fetch/1.0'}),timeout=60).read())
jobs=[]
def tex(a,r='2k'):
    f=files(a)
    for k in f:
        if k in('Diffuse','diffuse','nor_gl','Rough','Displacement') or k.lower() in('diff','rough','disp'):
            if r in f[k] and 'jpg' in f[k][r]: jobs.append((f[k][r]['jpg']['url'],f'{R}tex/{a}/{k.lower()}.jpg'))
def hdr(a,r='2k'): jobs.append((files(a)['hdri'][r]['hdr']['url'],f'{R}hdr/{a}.hdr'))
def mod(a,r='1k'):
    g=files(a)['gltf'][r]['gltf']; jobs.append((g['url'],f'{R}mod/{a}/{a}.gltf'))
    for k,v in g['include'].items(): jobs.append((v['url'],f'{R}mod/{a}/{k}'))
def safe(f,a):
    try: f(a)
    except Exception as e: print('ERR',a,e)
with P(8) as p:
    pass
    pass
    for a in 'lifebuoy life_jacket shrub_01 weed_plant_02 stationery_supplies'.split(): p.submit(safe,mod,a)
def g(j):
    try:get(*j)
    except Exception as e:print('ERR',j[1],e)
with P(12) as p: list(p.map(g,jobs))
print(len(jobs))
