exec(open('build.py').read())
# --- Sponsor wall 8 x 7 ft (960x840) ---
def stile2(i,h):
    f,n,r=PARTNERS[i]
    return f'<div style="display:flex;flex-direction:column;gap:8px;height:{h}px"><div style="flex:1;min-height:0">{logo(i)}</div><div style="height:34px;text-align:center;font-weight:800;font-size:13px;line-height:1.25;letter-spacing:.1em;color:var(--lime);text-transform:uppercase">{r}</div></div>'
sp2=f"""
<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 15%,#17603f 0%,#0b3a26 65%,#06241a 100%)"></div>
{pawsvg(40,300,150,-14,.06)}{pawsvg(760,560,150,16,.06)}
<div style="position:absolute;left:36px;right:36px;top:24px;height:110px;display:flex;align-items:center;justify-content:space-between">
 <img src="assets/RunFurever-3D-wordmark-transparent.png" style="width:170px">
 <div style="text-align:center"><div style="font-weight:800;letter-spacing:.42em;font-size:15px;color:var(--cream)">THANK YOU TO OUR</div><div class="an" style="font-size:84px;line-height:1.05;color:var(--lime)"><span class="it">Partners</span></div></div>
 <div style="width:180px;height:90px"><div class="tile"><img src="assets/FureverYouthFoundation-original-transparent.png" style="max-width:94%;max-height:94%"></div></div></div>
<div style="position:absolute;left:36px;right:36px;top:160px;height:150px;display:flex;gap:20px;align-items:stretch">
 <div style="flex:0 0 270px">{logo(0)}</div>
 <div style="flex:1;border:3px solid var(--lime);border-radius:14px;display:flex;flex-direction:column;justify-content:center;padding:0 30px"><div class="an" style="font-size:56px;line-height:1.1;color:var(--lime);letter-spacing:.04em">Official Sponsor</div><div style="font-weight:800;font-size:17px;letter-spacing:.2em;color:var(--cream)">SCOTT EDIL · COMPLEMENTING LIFE</div></div></div>
<div style="position:absolute;left:36px;right:36px;top:345px;display:grid;grid-template-columns:repeat(5,1fr);gap:18px">{''.join(stile2(i,190) for i in range(1,6))}</div>
<div style="position:absolute;left:36px;right:36px;top:580px;display:grid;grid-template-columns:repeat(4,1fr);gap:18px;padding:0 100px">{''.join(stile2(i,180) for i in range(6,10))}</div>
<div style="position:absolute;left:0;right:0;bottom:0;height:44px;background:var(--cream);display:flex;align-items:center;justify-content:center;font-weight:800;font-size:15px;letter-spacing:.3em;color:var(--ink)">YOUR RUN. THEIR LIFE. · 20 DEC 2026 · CHANDIGARH</div>
"""
out['05-Sponsor-Wall-8x7ft']=doc(96,84,sp2,title='Sponsor Wall')
del out['05-Sponsor-Wall-5x3ft']
# --- Face wall variants ---
def facewall(Wd,Hd,cols,rows,tsize,d=84,gx=24,gy=20,y0=215):
    x0=(Wd-(cols*d+(cols-1)*gx))/2;fs=''
    for rr in range(rows):
        for cc in range(cols):
            k=['plain','cat','dog','plain'][(rr*3+cc)%4]
            rim='#C8F31D' if (rr+cc)%2==0 else '#F2E9D2'
            fs+=face(x0+cc*(d+gx)+d/2,y0+rr*(d+gy)+d/2+8,d,k,rim)
    return f"""
<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 30%,#17603f 0%,#0b3a26 60%,#06241a 100%)"></div>
<div style="position:absolute;left:0;right:0;top:20px;text-align:center"><div style="font-weight:800;letter-spacing:.5em;font-size:18px;color:var(--cream)">RUN FUREVER</div>
<div class="an" style="font-size:{tsize}px;line-height:1.02;color:var(--lime)"><span class="it">Draw your face</span></div>
<div style="font-weight:800;letter-spacing:.26em;font-size:17px;color:var(--cream);margin-top:6px">PICK A MARKER · PICK A FACE · MAKE IT YOURS</div></div>
<svg style="position:absolute;left:0;top:0" width="{Wd}" height="{Hd}" viewBox="0 0 {Wd} {Hd}">{fs}</svg>
<div style="position:absolute;left:0;right:0;bottom:0;height:66px;background:var(--cream);display:flex;align-items:center;justify-content:center;gap:28px">
 <div class="an" style="color:var(--ink);font-size:30px;letter-spacing:.06em">Your run. Their life.</div><div style="width:3px;height:32px;background:var(--ink)"></div>
 <div style="font-weight:800;font-size:16px;letter-spacing:.24em;color:var(--ink)">@RUN.FUREVER</div></div>"""
del out['04-Make-Your-Face-Wall-8x6ft']
out['04A-Face-Wall-8x6ft-landscape']=doc(96,72,facewall(960,720,8,4,104),title='Face Wall')
out['04B-Face-Wall-9x6ft-landscape']=doc(108,72,facewall(1080,720,9,4,112),title='Face Wall')
out['04C-Face-Wall-6x8ft-portrait']=doc(72,96,facewall(720,960,6,6,84),title='Face Wall')
meta={}
for k,(h,W,H) in out.items():
    open(f'{k}.html','w').write(h);meta[k]=(W,H)
json.dump(meta,open('meta.json','w'))
