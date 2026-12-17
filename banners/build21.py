import os,json
src=open('build20.py').read()
exec(src[:src.index("o={}")])
def tile2(i):
    f=PARTNERS[i][0]
    if f.startswith('Aminobae'):
        inner=f'<div style="background:#000;border-radius:8px;padding:7px 10px;display:flex"><img src="assets/{f}.png" style="height:44px"></div>'
    else:
        inner=f'<img src="assets/{f}.png" style="max-width:80%;max-height:80%;object-fit:contain">'
    return f'<div style="width:120px;height:120px;background:var(--cream);border-radius:14px;display:flex;align-items:center;justify-content:center;flex:none">{inner}</div>'
order=[0,1,2,3,4,8,5,6,7,9]
bottom=f"""{BG}{pawsvg(30,120,110,-14,.06)}{pawsvg(1290,100,100,16,.06)}
<div style="position:absolute;left:0;right:0;top:20px;text-align:center;font-weight:800;font-size:17px;letter-spacing:.4em;color:var(--lime);padding-left:.4em">OUR PARTNERS</div>
<div style="position:absolute;left:0;right:0;top:56px;display:flex;justify-content:center;gap:16px">{''.join(tile2(i) for i in order)}</div>
<div style="position:absolute;left:0;right:0;bottom:12px;text-align:center;font-weight:800;font-size:13px;letter-spacing:.24em;color:var(--cream);padding-left:.24em">@RUN.FUREVER</div>"""
side=f"""{BG}{pawsvg(70,40,110,14,.06)}{pawsvg(40,520,130,-16,.06)}
<div style="position:absolute;left:30px;top:70px;width:180px;height:180px;border-radius:50%;background:var(--cream);display:flex;align-items:center;justify-content:center"><img src="assets/line_dog.svg" style="width:160px"></div>
<div style="position:absolute;left:30px;top:280px;width:180px;height:180px;border-radius:50%;background:var(--cream);display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 0 transparent"><img src="assets/line_cat.svg" style="width:150px"></div>
<div class="an" style="position:absolute;left:0;right:0;top:500px;text-align:center;font-size:40px;line-height:1.0;color:var(--lime)"><span class="it">Run<br>Furever</span></div>
<div style="position:absolute;left:0;right:0;top:600px;text-align:center;font-weight:800;font-size:12px;letter-spacing:.2em;color:var(--cream);padding-left:.2em">@RUN.FUREVER</div>"""
o={}
o['12A-Gate-C-Top-12x2ft']=doc(144,24,header,title='Gate Top')
o['12B-Gate-C-Bottom-12x2ft']=doc(144,24,bottom,title='Gate Bottom')
o['12C-Gate-C-Side-2x6ft']=doc(24,72,side,title='Gate Side')
comp=f"""<div style="position:absolute;inset:0;background:repeating-conic-gradient(#d4d4d4 0 25%,#efefef 0 50%) 0 0/40px 40px"></div>
<div style="position:absolute;left:240px;top:240px;width:1200px;height:720px;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:30px;letter-spacing:.3em;color:#8a8a8a">OPENING 10 × 6 FT</div>
<div style="position:absolute;left:0;top:0;width:1440px;height:240px;overflow:hidden">{header}</div>
<div style="position:absolute;left:0;top:240px;width:240px;height:720px;overflow:hidden">{side}</div>
<div style="position:absolute;left:0;top:960px;width:1440px;height:240px;overflow:hidden">{bottom}</div>"""
o['12-Flex-Gate-C-Shape-12x10ft-assembled']=doc(144,120,comp,title='Flex Gate C')
m=json.load(open('meta.json'));sub={}
for k,(h,W,H) in o.items():
    open(k+'.html','w').write(h);m[k]=[W,H];sub[k]=[W,H]
json.dump(m,open('meta.json','w'));json.dump(sub,open('/tmp/m9.json','w'))
