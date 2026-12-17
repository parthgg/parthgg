import os,json
src=open('build20.py').read()
exec(src[:src.index("o={}")])
def front(art,circ):
    return f"""{BG}{pawsvg(130,560,120,16,.06)}{pawsvg(20,350,110,-12,.05)}
<div style="position:absolute;left:25px;top:30px;width:190px;height:140px;background:#fff;border-radius:12px;display:flex;align-items:center;justify-content:center"><img src="assets/FureverYouthFoundation-original-transparent.png" style="height:122px"></div>
<div class="an" style="position:absolute;left:0;right:0;top:186px;text-align:center;font-size:122px;line-height:1.0;color:var(--lime)"><span class="it">5K</span></div>
<div class="an" style="position:absolute;left:0;right:0;top:310px;text-align:center;font-size:122px;line-height:1.0;color:var(--cream)"><span class="it">10K</span></div>
<div style="position:absolute;left:0;right:0;top:452px;text-align:center;font-weight:800;font-size:12px;letter-spacing:.16em;color:var(--lime);padding-left:.16em;white-space:nowrap">COMMUNITY MARATHON</div>
<div class="an" style="position:absolute;left:0;right:0;top:490px;text-align:center;font-size:40px;line-height:1.05;color:var(--cream)"><span class="it">Your run.</span><br><span class="it">Their life.</span></div>
<div style="position:absolute;left:30px;top:640px;width:180px;height:180px;border-radius:50%;background:var(--cream);display:flex;align-items:center;justify-content:center"><img src="assets/{art}" style="width:{circ}px"></div>
<div style="position:absolute;left:0;right:0;bottom:36px;text-align:center;font-weight:800;font-size:14px;letter-spacing:.2em;color:var(--cream);padding-left:.2em">@RUN.FUREVER</div>"""
fL=front('line_dog.svg',160);fR=front('line_cat.svg',150)
o={}
o['13A-Gate-Header-12x2ft']=doc(144,24,header,title='Gate Header')
o['13B-Gate-Pillar-Front-Left-2x8ft']=doc(24,96,fL,title='Pillar Front L')
o['13C-Gate-Pillar-Front-Right-2x8ft']=doc(24,96,fR,title='Pillar Front R')
o['13D-Gate-Pillar-Side-Left-2x8ft']=doc(24,96,pillar([0,1,2,3,4],'line_dog_lime.svg'),title='Pillar Side L')
o['13E-Gate-Pillar-Side-Right-2x8ft']=doc(24,96,pillar([8,5,6,7,9],'line_cat_cream.svg'),title='Pillar Side R')
comp=f"""<div style="position:absolute;inset:0;background:repeating-conic-gradient(#d4d4d4 0 25%,#efefef 0 50%) 0 0/40px 40px"></div>
<div style="position:absolute;left:260px;top:260px;width:920px;height:920px;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:30px;letter-spacing:.3em;color:#8a8a8a">OPENING 8 × 8 FT</div>
<div style="position:absolute;left:0;top:0;width:1440px;height:240px;overflow:hidden">{header}</div>
<div style="position:absolute;left:0;top:240px;width:240px;height:960px;overflow:hidden">{fL}</div>
<div style="position:absolute;right:0;top:240px;width:240px;height:960px;overflow:hidden">{fR}</div>"""
o['13-Flex-Gate-Arch-12x10ft-front']=doc(144,120,comp,title='Flex Gate Arch')
m=json.load(open('meta.json'));sub={}
for k,(h,W,H) in o.items():
    open(k+'.html','w').write(h);m[k]=[W,H];sub[k]=[W,H]
json.dump(m,open('meta.json','w'));json.dump(sub,open('/tmp/m10.json','w'))
