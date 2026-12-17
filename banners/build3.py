exec(open('build2.py').read())
for k in ['04A-Face-Wall-8x6ft-landscape','04B-Face-Wall-9x6ft-landscape','04C-Face-Wall-6x8ft-portrait','08-Refreshment-Flex-6x3ft','09-5K-Banner-4x2ft','10-10K-Banner-4x2ft','02-Finisher-Wall-8x6ft']: out.pop(k,None)

# ---- Finisher wall 8x6: angel-wing photo wall, person stands between wings ----
W,H=960,720
wl=wing(1.0)
fw=f"""
<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 62%,#1d7048 0%,#0b3a26 58%,#06241a 100%)"></div>
<div style="position:absolute;inset:0;background:repeating-conic-gradient(from 0deg at 50% 62%,rgba(200,243,29,.10) 0deg 6deg,transparent 6deg 15deg);-webkit-mask-image:radial-gradient(circle at 50% 62%,#000 0%,transparent 75%);mask-image:radial-gradient(circle at 50% 62%,#000 0%,transparent 75%)"></div>
{pawsvg(40,470,130,-15,.08)}{pawsvg(790,470,130,18,.08)}
<svg style="position:absolute;left:0;top:0" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
 <ellipse cx="480" cy="292" rx="92" ry="20" fill="none" stroke="#C8F31D" stroke-width="7" opacity=".95"/>
 <g fill="#C8F31D"><path d="M120 300l6 16 17 1-13 11 5 17-15-10-15 10 5-17-13-11 17-1z"/><path d="M840 300l6 16 17 1-13 11 5 17-15-10-15 10 5-17-13-11 17-1z"/><circle cx="210" cy="250" r="5"/><circle cx="760" cy="256" r="5"/><circle cx="300" cy="215" r="4"/><circle cx="670" cy="220" r="4"/></g>
 <g transform="translate(385,470)"><g transform="scale(-1,1)">{wl}</g></g>
 <g transform="translate(575,470)">{wl}</g>
</svg>
<div style="position:absolute;left:0;right:0;top:14px;text-align:center"><div style="font-weight:800;letter-spacing:.5em;font-size:16px;color:var(--cream)">RUN FUREVER</div>
<div class="an" style="font-size:196px;line-height:1;color:var(--lime);letter-spacing:.01em;text-shadow:5px 6px 0 #06241a"><span class="it">Finisher</span></div></div>
<div style="position:absolute;left:0;right:0;top:470px;text-align:center;font-weight:800;font-size:15px;letter-spacing:.34em;color:var(--cream);opacity:.0">STAND HERE</div>
<div style="position:absolute;left:0;right:0;bottom:0;height:132px;background:var(--cream)"></div>
<div style="position:absolute;left:34px;right:34px;bottom:0;height:132px;display:flex;align-items:center;justify-content:space-between">
 <img src="assets/RunFurever-3D-wordmark-transparent.png" style="width:120px">
 <div style="text-align:center"><div class="an" style="color:var(--ink);font-size:44px;letter-spacing:.05em">I Finished Run Furever</div><div style="font-weight:800;font-size:14px;letter-spacing:.24em;color:var(--ink);margin-top:4px">20 DEC 2026 · LEISURE VALLEY, CHANDIGARH</div></div>
 <div style="width:150px;height:78px" class="tile"><img src="assets/FureverYouthFoundation-original-transparent.png" style="max-width:95%;max-height:95%"></div>
</div>
"""
out['02-Finisher-Wall-8x6ft']=doc(96,72,fw,title='Finisher Wall')

# ---- Face wall 9x6, ~210 faces ----
def face2(cx,cy,d,kind,rim):
    r=d/2;ears=''
    if kind=='cat':
        ears=f'<path d="M{cx-r*.86},{cy-r*.35} L{cx-r*.78},{cy-r*1.22} L{cx-r*.18},{cy-r*.88}Z M{cx+r*.86},{cy-r*.35} L{cx+r*.78},{cy-r*1.22} L{cx+r*.18},{cy-r*.88}Z" fill="{rim}"/>'
    elif kind=='dog':
        ears=f'<ellipse cx="{cx-r*.95}" cy="{cy-r*.3}" rx="{r*.3}" ry="{r*.55}" transform="rotate(18 {cx-r*.95} {cy-r*.3})" fill="{rim}"/><ellipse cx="{cx+r*.95}" cy="{cy-r*.3}" rx="{r*.3}" ry="{r*.55}" transform="rotate(-18 {cx+r*.95} {cy-r*.3})" fill="{rim}"/>'
    return f'{ears}<circle cx="{cx}" cy="{cy}" r="{r}" fill="#FBF6E6" stroke="{rim}" stroke-width="3"/>'
Wd,Hd=1080,720;cols,rows=21,10;d=42;gx=8;gy=8;y0=158
x0=(Wd-(cols*d+(cols-1)*gx))/2;fs='';n=0
for rr in range(rows):
    for cc in range(cols):
        k=['plain','plain','cat','plain','dog','plain','plain'][(rr*2+cc*3)%7]
        rim='#C8F31D' if (rr+cc)%2==0 else '#F2E9D2'
        fs+=face2(x0+cc*(d+gx)+d/2,y0+rr*(d+gy)+d/2+6,d,k,rim);n+=1
print('faces',n)
fw3=f"""
<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 30%,#17603f 0%,#0b3a26 60%,#06241a 100%)"></div>
<div style="position:absolute;left:0;right:0;top:12px;text-align:center"><div style="font-weight:800;letter-spacing:.5em;font-size:15px;color:var(--cream)">RUN FUREVER</div>
<div class="an" style="font-size:84px;line-height:1.0;color:var(--lime)"><span class="it">Draw your face</span></div>
<div style="font-weight:800;letter-spacing:.26em;font-size:14px;color:var(--cream);margin-top:2px">PICK A MARKER · PICK A FACE · MAKE IT YOURS</div></div>
<svg style="position:absolute;left:0;top:0" width="{Wd}" height="{Hd}" viewBox="0 0 {Wd} {Hd}">{fs}</svg>
<div style="position:absolute;left:0;right:0;bottom:0;height:54px;background:var(--cream);display:flex;align-items:center;justify-content:center;gap:28px">
 <div class="an" style="color:var(--ink);font-size:26px;letter-spacing:.06em">Your run. Their life.</div><div style="width:3px;height:28px;background:var(--ink)"></div>
 <div style="font-weight:800;font-size:15px;letter-spacing:.24em;color:var(--ink)">@RUN.FUREVER</div></div>"""
out['04-Face-Wall-9x6ft-210faces']=doc(108,72,fw3,title='Face Wall')

# ---- Refreshment backdrop 8x6 ----
def rt(i,w,h):
    f,nm,r=PARTNERS[i]
    return f'<div style="width:{w}px;display:flex;flex-direction:column;gap:10px"><div style="height:{h}px">{logo(i)}</div><div style="text-align:center;font-weight:800;font-size:14px;letter-spacing:.14em;color:var(--lime);text-transform:uppercase">{r}</div></div>'
rb=f"""
<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 30%,#17603f 0%,#0b3a26 60%,#06241a 100%)"></div>
{pawsvg(30,380,170,-14,.06)}{pawsvg(790,70,150,16,.06)}{pawsvg(800,430,160,12,.06)}
<div style="position:absolute;left:0;right:0;top:20px;text-align:center"><div style="font-weight:800;letter-spacing:.5em;font-size:17px;color:var(--cream)">RUN FUREVER · FINISH LINE</div>
<div class="an" style="font-size:150px;line-height:1.0;color:var(--lime)"><span class="it">Refreshments</span></div>
<div style="font-weight:800;letter-spacing:.5em;font-size:22px;color:var(--cream);margin-top:4px">HYDRATE · REFUEL · RECOVER</div></div>
<div style="position:absolute;left:60px;right:60px;top:268px;display:flex;justify-content:space-between">{rt(2,270,170)}{rt(1,270,170)}{rt(3,270,170)}</div>
<div style="position:absolute;left:150px;right:150px;top:490px;display:flex;justify-content:space-around">{rt(4,270,120)}{rt(6,270,120)}</div>
<div style="position:absolute;left:0;right:0;bottom:0;height:54px;background:var(--cream);display:flex;align-items:center;justify-content:center;gap:26px">
 <div class="an" style="color:var(--ink);font-size:26px;letter-spacing:.06em">Your run. Their life.</div><div style="width:3px;height:26px;background:var(--ink)"></div>
 <div style="font-weight:800;font-size:14px;letter-spacing:.24em;color:var(--ink)">20 DEC 2026 · LEISURE VALLEY</div></div>
"""
out['08-Refreshment-Backdrop-8x6ft']=doc(96,72,rb,title='Refreshment Backdrop')

# ---- Distance banners portrait 2x4 ft with frame ----
def dist2(k):
    lime=(k=='5K');bg='#C8F31D' if lime else '#0b3a26';fg='#0b3a26' if lime else '#C8F31D';sub='#0b3a26' if lime else '#F2E9D2'
    art='line_dog' if lime else 'line_cat';n=k[:-1]
    return f"""
<div style="position:absolute;inset:0;background:{bg}"></div>
<div style="position:absolute;inset:8px;border:5px solid {fg};border-radius:18px"></div>
<div style="position:absolute;inset:20px;border:1.5px solid {fg};border-radius:12px;opacity:.7"></div>
{pawsvg(150,40,70,14,.10,fg)}
<div style="position:absolute;left:0;right:0;top:34px;text-align:center;font-weight:800;font-size:11px;letter-spacing:.42em;color:{sub};padding-left:.42em">RUN FUREVER</div>
<div class="an" style="position:absolute;left:0;right:0;top:50px;text-align:center;font-size:190px;line-height:1.0;color:{fg}"><span class="it">{n}</span></div>
<div class="an" style="position:absolute;left:0;right:0;top:246px;text-align:center;font-size:35px;line-height:1;letter-spacing:.07em;color:{sub}">Kilometres</div>
<div style="position:absolute;left:45px;top:284px;width:150px;height:150px;border-radius:50%;background:#F2E9D2;display:flex;align-items:center;justify-content:center;{'' if lime else 'box-shadow:0 0 0 4px #C8F31D'}"><img src="assets/{art}.svg" style="width:{140 if lime else 116}px"></div>
<div style="position:absolute;left:0;right:0;bottom:28px;text-align:center;font-weight:800;font-size:9.5px;letter-spacing:.24em;color:{sub};padding-left:.24em">20 DEC 2026 · CHANDIGARH</div>
"""
out['09-5K-Banner-2x4ft-portrait']=doc(24,48,dist2('5K'),title='5K Banner')
out['10-10K-Banner-2x4ft-portrait']=doc(24,48,dist2('10K'),title='10K Banner')
meta={}
for k,(h,Wx,Hx) in out.items():
    open(f'{k}.html','w').write(h);meta[k]=(Wx,Hx)
json.dump(meta,open('meta.json','w'))
