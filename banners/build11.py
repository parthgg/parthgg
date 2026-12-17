exec(open('build10.py').read())
fw3=f"""
<div style="position:absolute;inset:0;background:var(--cream)"></div>
<img src="assets/finisher_art_3x.jpg" style="position:absolute;left:0;top:0;width:960px;height:720px">
<div class="an" style="position:absolute;left:250px;width:460px;top:56px;text-align:center;font-size:124px;line-height:1;color:var(--cream);letter-spacing:.01em;text-shadow:5px 6px 0 #06241a"><span class="it">Finisher</span></div>
<div style="position:absolute;left:250px;width:460px;top:196px;text-align:center;font-weight:800;font-size:15px;letter-spacing:.3em;color:var(--lime);padding-left:.3em">YOUR RUN. THEIR LIFE.</div>
<div style="position:absolute;left:0;right:0;bottom:0;height:240px;background:var(--cream)"></div>
<div style="position:absolute;left:44px;right:44px;bottom:0;height:240px;display:flex;align-items:center;justify-content:space-between">
 <img src="assets/RunFurever-3D-wordmark-transparent.png" style="width:150px">
 <div style="text-align:center"><div class="an" style="color:var(--ink);font-size:46px;letter-spacing:.04em;line-height:1.05;white-space:nowrap">I Finished Run Furever</div><div style="font-weight:800;font-size:13px;letter-spacing:.2em;color:var(--ink);margin-top:10px;white-space:nowrap">20 DEC 2026 · LEISURE VALLEY, CHANDIGARH</div></div>
 <div style="width:160px;height:132px;background:#fff;border-radius:14px;display:flex;align-items:center;justify-content:center"><img src="assets/FureverYouthFoundation-original-transparent.png" style="height:122px"></div>
</div>
"""
out['02C-Finisher-Wall-8x8ft']=doc(96,96,fw3,title='Finisher Wall')
meta={}
for k,(h,Wx,Hx) in out.items():
    open(f'{k}.html','w').write(h);meta[k]=(Wx,Hx)
json.dump(meta,open('meta.json','w'))
