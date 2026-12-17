import os,json
src=open('build20.py').read()
exec(src[:src.index("o={}")])
def tile3(i):
    f=PARTNERS[i][0]
    if f.startswith('Aminobae'):
        inner=f'<div style="background:#000;border-radius:8px;padding:6px 10px;display:flex"><img src="assets/{f}.png" style="height:38px"></div>'
    else:
        inner=f'<img src="assets/{f}.png" style="max-width:72%;max-height:70%;object-fit:contain">'
    return f'<div style="width:160px;height:120px;background:var(--cream);border-radius:14px;display:flex;align-items:center;justify-content:center">{inner}</div>'
def pillar12(ids,art):
    tiles=''.join(tile3(i) for i in ids)
    return f"""{BG}{pawsvg(20,1010,150,-15,.06)}{pawsvg(90,560,120,18,.05)}
<div style="position:absolute;left:0;right:0;top:34px;text-align:center;font-weight:800;font-size:16px;letter-spacing:.34em;color:var(--lime);padding-left:.34em">OUR PARTNERS</div>
<div style="position:absolute;left:40px;top:100px;display:flex;flex-direction:column;gap:56px">{tiles}</div>
<img src="assets/{art}" style="position:absolute;left:60px;top:985px;width:120px">
<div style="position:absolute;left:0;right:0;bottom:18px;text-align:center;font-weight:800;font-size:14px;letter-spacing:.2em;color:var(--cream);padding-left:.2em">@RUN.FUREVER</div>"""
pL=pillar12([0,1,2,3,4],'line_dog_lime.svg');pR=pillar12([8,5,6,7,9],'line_cat_cream.svg')
header=f'''{BG}{pawsvg(520,-20,110,12,.06)}{pawsvg(1020,120,100,-14,.06)}
<div style="position:absolute;left:60px;top:55px;width:170px;height:130px;background:#fff;border-radius:12px;display:flex;align-items:center;justify-content:center"><img src="assets/FureverYouthFoundation-original-transparent.png" style="height:110px"></div>
<img src="assets/RunFurever-3D-wordmark-transparent.png" style="position:absolute;left:50%;top:50%;height:150px;transform:translate(-50%,-50%)">
<div class="an" style="position:absolute;right:70px;top:62px;text-align:right;font-size:52px;line-height:1.0;color:var(--lime)"><span class="it">Your run.</span><br><span class="it">Their life.</span></div>'''
o={}
o['14A-Gate-Header-12x2ft']=doc(144,24,header,title='Gate Header')
o['14B-Gate-Pillar-Left-2x10ft']=doc(24,120,pL,title='Pillar L')
o['14C-Gate-Pillar-Right-2x10ft']=doc(24,120,pR,title='Pillar R')
comp=f"""<div style="position:absolute;inset:0;background:repeating-conic-gradient(#d4d4d4 0 25%,#efefef 0 50%) 0 0/40px 40px"></div>
<div style="position:absolute;left:240px;top:240px;width:960px;height:1200px;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:30px;letter-spacing:.3em;color:#8a8a8a">OPENING 8 × 10 FT</div>
<div style="position:absolute;left:0;top:0;width:1440px;height:240px;overflow:hidden">{header}</div>
<div style="position:absolute;left:0;top:240px;width:240px;height:1200px;overflow:hidden">{pL}</div>
<div style="position:absolute;right:0;top:240px;width:240px;height:1200px;overflow:hidden">{pR}</div>"""
o['14-Flex-Gate-12x12ft-assembled']=doc(144,144,comp,title='Flex Gate 12x12')
m=json.load(open('meta.json'));sub={}
for k,(h,W,H) in o.items():
    open(k+'.html','w').write(h);m[k]=[W,H];sub[k]=[W,H]
json.dump(m,open('meta.json','w'));json.dump(sub,open('/tmp/m11.json','w'))
