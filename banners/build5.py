exec(open('build4.py').read())
bd3=f"""
<div style="position:absolute;inset:0;background:#074022"></div>
<div style="position:absolute;left:0;right:0;top:0;height:560px;background:radial-gradient(ellipse at 50% 38%,rgba(40,130,85,.55) 0%,rgba(7,64,34,0) 70%)"></div>
{pawsvg(430,610,120,-14,.07)}{pawsvg(900,640,120,16,.07)}
<img src="assets/city_art.png" style="position:absolute;left:0;bottom:0;width:1440px;-webkit-mask-image:linear-gradient(to bottom,transparent 0,#000 14%);mask-image:linear-gradient(to bottom,transparent 0,#000 14%)">
{col(left,40)}{col(right,1080)}
<div style="position:absolute;left:400px;width:640px;top:56px;text-align:center">
 <div style="display:flex;align-items:center;justify-content:center;gap:24px"><div class="tile" style="width:200px;height:96px;border-radius:14px"><img src="assets/FureverYouthFoundation-original-transparent.png" style="max-width:92%;max-height:92%"></div><div style="font-weight:800;letter-spacing:.42em;font-size:24px;color:var(--cream)">PRESENTS</div></div>
 <img src="assets/RunFurever-3D-wordmark-transparent.png" style="width:340px;margin-top:16px">
 <div style="font-weight:800;letter-spacing:.38em;font-size:20px;color:var(--lime);margin-top:6px">A COMMUNITY MARATHON</div>
 <div class="an" style="font-size:112px;line-height:1.0;color:var(--cream);margin-top:6px"><span class="it">Your run.</span><br><span class="it lime">Their life.</span></div>
 <div style="margin-top:12px;font-weight:800;font-size:22px;letter-spacing:.12em;line-height:1.45;color:var(--cream)"><span style="color:var(--lime)">SUN 20 DEC 2026</span><br>EIFFEL TOWER · LEISURE VALLEY<br>SECTOR 10 · CHANDIGARH</div>
</div>
"""
out['01C-Stage-Backdrop-12x9ft-illustrated']=doc(144,108,bd3,title='Stage Backdrop')
meta={}
for k,(h,Wx,Hx) in out.items():
    open(f'{k}.html','w').write(h);meta[k]=(Wx,Hx)
json.dump(meta,open('meta.json','w'))
