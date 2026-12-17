exec(open('build7.py').read())
S=1440/1774
ys=[(88,137),(153,202),(220,269),(286,335),(354,402)]
def boxlogos(ids,x0,x1):
    h=''
    for i,(a,b) in zip(ids,ys):
        f=PARTNERS[i][0];X=x0*S;Y=a*S;Wd=(x1-x0)*S;Hh=(b-a)*S
        if f.startswith('Aminobae'):
            inner=f'<div class="chip" style="padding:3px 6px;border-radius:5px"><img src="assets/{f}.png" style="height:{Hh*.5:.0f}px"></div>'
        else:
            inner=f'<img src="assets/{f}.png" style="max-width:76%;max-height:92%;object-fit:contain">'
        h+=f'<div style="position:absolute;left:{X:.1f}px;top:{Y:.1f}px;width:{Wd:.1f}px;height:{Hh:.1f}px;display:flex;align-items:center;justify-content:center">{inner}</div>'
    return h
bd5=f"""
<div style="position:absolute;inset:0;background:#013b1d"></div>
<img src="assets/full_art_clean2.png" style="position:absolute;left:0;top:0;width:1440px;height:720px">
{boxlogos([0,1,2,3,4],91,261)}{boxlogos([8,5,6,7,9],1511,1682)}
<div style="position:absolute;left:470px;width:500px;top:6px;text-align:center">
 <div style="position:relative;height:96px;display:flex;align-items:center;justify-content:center"><img src="assets/FureverYouthFoundation-original-transparent.png" style="position:relative;height:92px"></div>
 <div style="font-weight:800;letter-spacing:.42em;font-size:13px;color:var(--cream);padding-left:.42em;margin-top:2px">PRESENTS</div>
 <img src="assets/RunFurever-3D-wordmark-transparent.png" style="width:190px;margin-top:4px">
</div>
<div class="an" style="position:absolute;left:0;right:0;top:246px;text-align:center;font-size:62px;line-height:1;color:var(--lime);white-space:nowrap"><span class="it">A community marathon</span></div>
<div style="position:absolute;left:0;right:0;top:312px;text-align:center;font-weight:800;font-size:21px;letter-spacing:.34em;color:var(--cream);padding-left:.34em">YOUR RUN. THEIR LIFE.</div>
"""
out['01F-Stage-Backdrop-12x6ft-final']=doc(144,72,bd5,title='Stage Backdrop')
meta={}
for k,(h,Wx,Hx) in out.items():
    open(f'{k}.html','w').write(h);meta[k]=(Wx,Hx)
json.dump(meta,open('meta.json','w'))
