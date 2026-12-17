exec(open('build5.py').read())
def tile3(i,w,h,tag=None):
    f,n,r=PARTNERS[i]
    inner=(f'<div class="chip" style="max-width:66%;max-height:58%"><img src="assets/{f}.png"></div>' if f.startswith('Aminobae') else f'<img src="assets/{f}.png" style="max-width:78%;max-height:100%;object-fit:contain">')
    return f'<div style="width:{w}px;height:{h}px;background:var(--cream);border-radius:10px;display:flex;flex-direction:column;align-items:center;padding:6px 6px 5px;box-sizing:border-box"><div style="flex:1;min-height:0;display:flex;align-items:center;justify-content:center;width:100%">{inner}</div><div style="font-weight:800;font-size:9px;letter-spacing:.12em;color:var(--ink);text-transform:uppercase;margin-top:3px;white-space:nowrap">{tag or r}</div></div>'
def block(wide,rest,x):
    return f'<div style="position:absolute;left:{x}px;top:34px;width:400px;display:flex;flex-direction:column;gap:14px">{tile3(wide,400,104)}<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px">'+''.join(tile3(i,193,96) for i in rest)+'</div></div>'

def tile4(i,w,h,tag=None):
    f,n,r=PARTNERS[i]
    inner=(f'<div class="chip" style="max-width:60%;max-height:56%"><img src="assets/{f}.png"></div>' if f.startswith('Aminobae') else f'<img src="assets/{f}.png" style="max-width:62%;max-height:68%;object-fit:contain">')
    cap=f'<div style="font-weight:800;font-size:8px;letter-spacing:.14em;color:var(--ink);margin-top:2px">{tag}</div>' if tag else ''
    return f'<div style="width:{w}px;height:{h}px;background:var(--cream);border-radius:9px;display:flex;flex-direction:column;align-items:center;justify-content:center;box-sizing:border-box">{inner}{cap}</div>'
def block(wide,rest,x,tag=None):
    return f'<div style="position:absolute;left:{x}px;top:70px;width:300px;display:flex;flex-direction:column;gap:12px">{tile4(wide,300,80,tag)}<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px">'+''.join(tile4(i,144,66) for i in rest)+'</div></div>'
bd4=f"""
<div style="position:absolute;inset:0;background:#074022"></div>
<div style="position:absolute;left:0;right:0;top:0;height:420px;background:radial-gradient(ellipse at 50% 40%,rgba(40,130,85,.55) 0%,rgba(7,64,34,0) 70%)"></div>
<img src="assets/city_art.png" style="position:absolute;left:0;bottom:0;width:1440px;-webkit-mask-image:linear-gradient(to bottom,transparent 0,#000 14%);mask-image:linear-gradient(to bottom,transparent 0,#000 14%)">
{block(0,[1,2,3,4],70,'OFFICIAL SPONSOR')}{block(8,[5,6,7,9],1070)}
<div style="position:absolute;left:440px;width:560px;top:16px;text-align:center">
 <div style="position:relative;height:86px;display:flex;align-items:center;justify-content:center"><div style="position:absolute;left:50%;top:50%;width:280px;height:104px;transform:translate(-50%,-50%);background:radial-gradient(ellipse at center,rgba(242,233,210,.95) 0%,rgba(242,233,210,.85) 45%,rgba(242,233,210,0) 72%)"></div><img src="assets/FureverYouthFoundation-original-transparent.png" style="position:relative;height:76px"></div>
 <div style="font-weight:800;letter-spacing:.42em;font-size:15px;color:var(--cream);margin-top:2px;padding-left:.42em">PRESENTS</div>
 <img src="assets/RunFurever-3D-wordmark-transparent.png" style="width:270px;margin-top:8px">
 <div class="an" style="font-size:52px;line-height:1.0;color:var(--lime);margin-top:12px;letter-spacing:.02em;white-space:nowrap"><span class="it">A community marathon</span></div>
 <div style="font-weight:800;font-size:24px;letter-spacing:.3em;color:var(--cream);margin-top:6px;padding-left:.3em">YOUR RUN. THEIR LIFE.</div>
</div>
"""
out['01E-Stage-Backdrop-12x6ft-clean']=doc(144,72,bd4,title='Stage Backdrop')
meta={}
for k,(h,Wx,Hx) in out.items():
    open(f'{k}.html','w').write(h);meta[k]=(Wx,Hx)
json.dump(meta,open('meta.json','w'))
