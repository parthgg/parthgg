import os,json
exec("\n".join(open("build.py").read().split("\n")[:48]))
BG='<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 30%,#17603f 0%,#0b3a26 62%,#06241a 100%)"></div>'
def tile(i):
    f=PARTNERS[i][0]
    if f.startswith('Aminobae'):
        inner=f'<div style="background:#000;border-radius:8px;padding:8px 12px;display:flex"><img src="assets/{f}.png" style="height:52px"></div>'
    else:
        inner=f'<img src="assets/{f}.png" style="max-width:78%;max-height:80%;object-fit:contain">'
    return f'<div style="width:200px;height:128px;background:var(--cream);border-radius:14px;display:flex;align-items:center;justify-content:center">{inner}</div>'
def pillar(ids,art):
    tiles=''.join(tile(i) for i in ids)
    return f"""{BG}{pawsvg(20,840,150,-15,.06)}{pawsvg(90,520,120,18,.05)}
<div style="position:absolute;left:0;right:0;top:30px;text-align:center;font-weight:800;font-size:16px;letter-spacing:.34em;color:var(--lime);padding-left:.34em">OUR PARTNERS</div>
<div style="position:absolute;left:20px;top:68px;display:flex;flex-direction:column;gap:20px">{tiles}</div>
<img src="assets/{art}" style="position:absolute;left:60px;top:790px;width:120px">
<div style="position:absolute;left:0;right:0;bottom:14px;text-align:center;font-weight:800;font-size:14px;letter-spacing:.2em;color:var(--cream);padding-left:.2em">@RUN.FUREVER</div>"""
header=f"""{BG}{pawsvg(520,-20,110,12,.06)}{pawsvg(1020,120,100,-14,.06)}
<div style="position:absolute;left:60px;top:50px;width:190px;height:140px;background:#fff;border-radius:12px;display:flex;align-items:center;justify-content:center"><img src="assets/FureverYouthFoundation-original-transparent.png" style="height:120px"></div>
<img src="assets/RunFurever-3D-wordmark-transparent.png" style="position:absolute;left:50%;top:14px;height:212px;transform:translateX(-50%)">
<div class="an" style="position:absolute;right:70px;top:48px;text-align:right;font-size:62px;line-height:1.0;color:var(--lime)"><span class="it">Your run.</span><br><span class="it">Their life.</span></div>"""
o={}
o['11A-Gate-Header-12x2ft']=doc(144,24,header,title='Gate Header')
o['11B-Gate-Pillar-Left-2x8ft']=doc(24,96,pillar([0,1,2,3,4],'line_dog_lime.svg'),title='Gate Pillar Left')
o['11C-Gate-Pillar-Right-2x8ft']=doc(24,96,pillar([8,5,6,7,9],'line_cat_cream.svg'),title='Gate Pillar Right')
# assembled preview 12x10
comp=f"""<div style="position:absolute;inset:0;background:repeating-conic-gradient(#d4d4d4 0 25%,#efefef 0 50%) 0 0/40px 40px"></div>
<div style="position:absolute;left:260px;top:260px;width:920px;height:920px;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:30px;letter-spacing:.3em;color:#8a8a8a">OPENING 8 × 8 FT</div>
<div style="position:absolute;left:0;top:0;width:1440px;height:240px;overflow:hidden">{header}</div>
<div style="position:absolute;left:0;top:240px;width:240px;height:960px;overflow:hidden">{pillar([0,1,2,3,4],'line_dog_lime.svg')}</div>
<div style="position:absolute;right:0;top:240px;width:240px;height:960px;overflow:hidden">{pillar([8,5,6,7,9],'line_cat_cream.svg')}</div>"""
o['11-Flex-Gate-12x10ft-assembled']=doc(144,120,comp,title='Flex Gate')
m=json.load(open('meta.json'));sub={}
for k,(h,W,H) in o.items():
    open(k+'.html','w').write(h);m[k]=[W,H];sub[k]=[W,H]
json.dump(m,open('meta.json','w'));json.dump(sub,open('/tmp/m8.json','w'))
