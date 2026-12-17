exec(open('build3.py').read())
def tile2(i,w,h):
    f,n,r=PARTNERS[i]
    inner=(f'<div class="chip" style="max-width:70%;max-height:62%"><img src="assets/{f}.png"></div>' if f.startswith('Aminobae') else f'<img src="assets/{f}.png" style="max-width:80%;max-height:100%;object-fit:contain">')
    return f'<div style="width:{w}px;height:{h}px;background:var(--cream);border-radius:14px;display:flex;flex-direction:column;align-items:center;padding:10px 10px 8px;box-sizing:border-box"><div style="flex:1;min-height:0;display:flex;align-items:center;justify-content:center;width:100%">{inner}</div><div style="font-weight:800;font-size:12px;letter-spacing:.14em;color:var(--ink);text-transform:uppercase;margin-top:4px">{r}</div></div>'
left=[0,1,2,3,4];right=[5,6,7,8,9]
def col(ids,x):
    return f'<div style="position:absolute;left:{x}px;top:70px;display:flex;flex-direction:column;gap:14px">'+''.join(tile2(i,320,(150 if i==0 else 118)) for i in ids)+'</div>'
hand='<path d="M32 72 L32 40 Q32 34 37 34 Q42 34 42 40 L42 22 Q42 16 47 16 Q52 16 52 22 L52 18 Q52 12 57 12 Q62 12 62 18 L62 30 Q62 24 66 24 Q70 24 70 30 L70 56 Q70 72 56 74 L44 74 Q34 74 28 62 L18 46 Q15 40 20 38 Q25 36 28 42 L32 50 Z"/><rect x="43" y="74" width="14" height="66"/><rect x="34" y="132" width="32" height="8"/>'
eiffel='<path d="M30 0 L33 30 L38 60 L48 110 L56 140 L46 140 L40 118 L30 100 L20 118 L14 140 L4 140 L12 110 L22 60 L27 30 Z"/><path d="M24 60 H36 M19 85 H41 M15 110 H45" stroke="#06241a" stroke-width="2"/>'
court='<path d="M0 60 L0 26 Q55 -2 110 26 Q165 -2 220 26 L220 60Z"/>'+''.join(f'<rect x="{x}" y="30" width="3" height="30" fill="#06241a" opacity=".45"/>' for x in range(14,210,14))
arches=''.join(f'<path d="M{x} 50 V26 Q{x+16} 4 {x+32} 26 V50Z"/>' for x in (0,40,80))
def tree(x,y,s,c): return f'<g transform="translate({x},{y}) scale({s})" fill="{c}"><rect x="-3" y="0" width="6" height="40"/><circle cx="0" cy="-8" r="26"/><circle cx="-18" cy="6" r="18"/><circle cx="18" cy="6" r="18"/></g>'
sky=f"""
<svg style="position:absolute;left:0;top:760px" width="1440" height="320" viewBox="0 0 1440 320">
 <defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a6b47"/><stop offset="1" stop-color="#06241a"/></linearGradient></defs>
 <path d="M0 150 Q120 110 240 140 T480 120 T720 140 T960 115 T1200 140 T1440 120 V320 H0Z" fill="#124d35"/>
 <g fill="#2fa06b" opacity=".95"><g transform="translate(395,20) scale(1.6)">{hand}</g>
  <g transform="translate(560,90)  scale(2.1)">{court}</g>
  <g transform="translate(1000,0) scale(1.75)">{eiffel}</g>
  <g transform="translate(900,125) scale(1.0)">{arches}</g></g>
 <path d="M0 200 Q180 170 360 200 T720 200 T1080 195 T1440 200 V320 H0Z" fill="#0d4430"/>
 {tree(120,150,1,'#1a6b47')}{tree(1000,170,.8,'#15573b')}{tree(1190,150,1.1,'#1a6b47')}{tree(1380,160,1,'#15573b')}{tree(520,185,.7,'#15573b')}{tree(1290,175,.7,'#1a6b47')}
 <path d="M0 262 Q300 232 700 250 T1440 240 V320 H0Z" fill="#06241a"/>
 <path d="M0 270 Q300 240 700 258 T1440 248" fill="none" stroke="#C8F31D" stroke-width="3" stroke-dasharray="14 12" opacity=".6"/>
 <g fill="none" stroke="#C8F31D" stroke-width="2" opacity=".55"><path d="M400 230 q20 -10 40 0 t40 0"/><path d="M700 236 q20 -10 40 0 t40 0"/></g>
</svg>
<img src="assets/line_dog_lime.svg" style="position:absolute;left:34px;top:788px;width:330px">
<img src="assets/line_cat_cream.svg" style="position:absolute;left:1090px;top:822px;width:270px">
"""
bd2=f"""
<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 55%,#1d7048 0%,#0b3a26 55%,#06241a 100%)"></div>
{pawsvg(430,610,120,-14,.07)}{pawsvg(900,640,120,16,.07)}
{col(left,40)}{col(right,1080)}
<div style="position:absolute;left:400px;width:640px;top:56px;text-align:center">
 <div style="display:flex;align-items:center;justify-content:center;gap:24px"><div class="tile" style="width:200px;height:96px;border-radius:14px"><img src="assets/FureverYouthFoundation-original-transparent.png" style="max-width:92%;max-height:92%"></div><div style="font-weight:800;letter-spacing:.42em;font-size:24px;color:var(--cream)">PRESENTS</div></div>
 <img src="assets/RunFurever-3D-wordmark-transparent.png" style="width:340px;margin-top:16px">
 <div style="font-weight:800;letter-spacing:.38em;font-size:20px;color:var(--lime);margin-top:6px">A COMMUNITY MARATHON</div>
 <div class="an" style="font-size:112px;line-height:1.0;color:var(--cream);margin-top:6px"><span class="it">Your run.</span><br><span class="it lime">Their life.</span></div>
 <div style="margin-top:12px;font-weight:800;font-size:22px;letter-spacing:.12em;line-height:1.45;color:var(--cream)"><span style="color:var(--lime)">SUN 20 DEC 2026</span><br>EIFFEL TOWER · LEISURE VALLEY<br>SECTOR 10 · CHANDIGARH</div>
</div>
{sky}
"""
out['01B-Stage-Backdrop-12x9ft-skyline']=doc(144,108,bd2,title='Stage Backdrop')
meta={}
for k,(h,Wx,Hx) in out.items():
    open(f'{k}.html','w').write(h);meta[k]=(Wx,Hx)
json.dump(meta,open('meta.json','w'))
