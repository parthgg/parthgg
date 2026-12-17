exec(open('build8.py').read())
def sq(i,x,y,w,h):
    f=PARTNERS[i][0]
    if f.startswith('Aminobae'):
        inner=f'<div class="chip" style="padding:3px 7px;border-radius:5px"><img src="assets/{f}.png" style="height:{h*.46:.0f}px"></div>'
    else:
        inner=f'<img src="assets/{f}.png" style="max-width:76%;max-height:88%;object-fit:contain">'
    return f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:var(--cream);border-radius:9px;display:flex;align-items:center;justify-content:center">{inner}</div>'
tw,th,gp=150,54,14;y0=175
tiles=''.join(sq(i,70,y0+k*(th+gp),tw,th) for k,i in enumerate([0,1,2,3,4]))+''.join(sq(i,1440-70-tw,y0+k*(th+gp),tw,th) for k,i in enumerate([8,5,6,7,9]))
bd9=f"""
<img src="assets/city_tall_4x.jpg" style="position:absolute;left:0;top:0;width:1440px;height:1080px">
{tiles}
<div style="position:absolute;left:420px;width:600px;top:52px;text-align:center">
 <div style="width:176px;height:148px;margin:0 auto;background:#fff;border-radius:14px;display:flex;align-items:center;justify-content:center"><img src="assets/FureverYouthFoundation-original-transparent.png" style="height:132px"></div>
 <div style="font-weight:800;letter-spacing:.42em;font-size:16px;color:var(--cream);padding-left:.42em;margin-top:6px">PRESENTS</div>
 <img src="assets/RunFurever-3D-wordmark-transparent.png" style="width:290px;margin-top:10px">
</div>
<div class="an" style="position:absolute;left:0;right:0;top:468px;text-align:center;font-size:84px;line-height:1;color:var(--lime);white-space:nowrap"><span class="it">A community marathon</span></div>
<div style="position:absolute;left:0;right:0;top:566px;text-align:center;font-weight:800;font-size:28px;letter-spacing:.34em;color:var(--cream);padding-left:.34em">YOUR RUN. THEIR LIFE.</div>
"""
out['01H-Stage-Backdrop-12x9ft-HQ']=doc(144,108,bd9,title='Stage Backdrop')
meta={}
for k,(h,Wx,Hx) in out.items():
    open(f'{k}.html','w').write(h);meta[k]=(Wx,Hx)
json.dump(meta,open('meta.json','w'))
# ---- 12 x 6 ft version, upscaled art ----
S=1440/1774
ys=[(88,137),(153,202),(220,269),(286,335),(354,402)]
def boxlogos2(ids,x0,x1):
    h=''
    for i,(a,b) in zip(ids,ys):
        f=PARTNERS[i][0];X=x0*S;Y=a*S;Wd=(x1-x0)*S;Hh=(b-a)*S
        if f.startswith('Aminobae'):
            inner=f'<div class="chip" style="padding:3px 6px;border-radius:5px"><img src="assets/{f}.png" style="height:{Hh*.5:.0f}px"></div>'
        else:
            inner=f'<img src="assets/{f}.png" style="max-width:76%;max-height:92%;object-fit:contain">'
        h+=f'<div style="position:absolute;left:{X:.1f}px;top:{Y:.1f}px;width:{Wd:.1f}px;height:{Hh:.1f}px;display:flex;align-items:center;justify-content:center;background:var(--cream);border-radius:8px">{inner}</div>'
    return h
bd6=f"""
<div style="position:absolute;inset:0;background:#013b1d"></div>
<img src="assets/city_flat_4x.jpg" style="position:absolute;left:0;top:0;width:1440px;height:720px">
{boxlogos2([0,1,2,3,4],91,261)}{boxlogos2([8,5,6,7,9],1511,1682)}
<div style="position:absolute;left:470px;width:500px;top:8px;text-align:center">
 <div style="width:118px;height:96px;margin:0 auto;background:#fff;border-radius:10px;display:flex;align-items:center;justify-content:center"><img src="assets/FureverYouthFoundation-original-transparent.png" style="height:86px"></div>
 <div style="font-weight:800;letter-spacing:.42em;font-size:12px;color:var(--cream);padding-left:.42em;margin-top:5px">PRESENTS</div>
 <img src="assets/RunFurever-3D-wordmark-transparent.png" style="width:180px;margin-top:3px">
</div>
<div class="an" style="position:absolute;left:0;right:0;top:250px;text-align:center;font-size:60px;line-height:1;color:var(--lime);white-space:nowrap"><span class="it">A community marathon</span></div>
<div style="position:absolute;left:0;right:0;top:314px;text-align:center;font-weight:800;font-size:20px;letter-spacing:.34em;color:var(--cream);padding-left:.34em">YOUR RUN. THEIR LIFE.</div>
"""
out['01I-Stage-Backdrop-12x6ft-HQ']=doc(144,72,bd6,title='Stage Backdrop')
meta={}
for k,(h,Wx,Hx) in out.items():
    open(f'{k}.html','w').write(h);meta[k]=(Wx,Hx)
json.dump(meta,open('meta.json','w'))
