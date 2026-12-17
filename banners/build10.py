exec(open('build9.py').read())
import random
random.seed(7)
conf=''
cols=['#C8F31D','#F2E9D2','#9fd414']
for i in range(46):
    x=random.randint(30,930);y=random.randint(20,420);r=random.choice([3,4,5,6]);c=random.choice(cols)
    if random.random()<.5: conf+=f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" opacity=".85"/>'
    else: conf+=f'<rect x="{x}" y="{y}" width="{r*2.4}" height="{r*.9}" rx="1.5" fill="{c}" opacity=".85" transform="rotate({random.randint(0,180)} {x} {y})"/>'
paws=''.join(pawsvg(x,y,s,r,.22,'#C8F31D') for x,y,s,r in [(60,520,54,-20),(130,560,44,10),(780,515,54,18),(850,560,44,-8),(910,520,40,14)])
fw2=f"""
<div style="position:absolute;inset:0;background:#013b1d"></div>
<div style="position:absolute;left:0;right:0;top:0;height:560px;background:radial-gradient(ellipse at 50% 55%,rgba(40,130,85,.6) 0%,rgba(1,59,29,0) 70%)"></div>
<svg style="position:absolute;left:0;top:0" width="960" height="720" viewBox="0 0 960 720">
 <defs><radialGradient id="sg" cx="50%" cy="50%" r="50%"><stop offset="0.62" stop-color="#C8F31D" stop-opacity=".55"/><stop offset="1" stop-color="#C8F31D" stop-opacity="0"/></radialGradient></defs>
 <circle cx="480" cy="372" r="330" fill="url(#sg)"/>
 <g stroke="#C8F31D" stroke-width="3" opacity=".35">{''.join(f'<line x1="{480+262*__import__("math").cos(a*3.14159/18)}" y1="{372+262*__import__("math").sin(a*3.14159/18)}" x2="{480+330*__import__("math").cos(a*3.14159/18)}" y2="{372+330*__import__("math").sin(a*3.14159/18)}"/>' for a in range(36))}</g>
 <circle cx="480" cy="372" r="250" fill="#C8F31D"/>
 <circle cx="480" cy="372" r="250" fill="none" stroke="#F2E9D2" stroke-width="6" opacity=".7"/>
 {conf}
</svg>
<div class="an" style="position:absolute;left:0;right:0;top:12px;text-align:center;font-size:178px;line-height:1;color:var(--cream);letter-spacing:.01em;text-shadow:6px 7px 0 #06241a"><span class="it">Finisher</span></div>
<img src="assets/skyline_strip.png" style="position:absolute;left:0;top:470px;width:960px;-webkit-mask-image:linear-gradient(to bottom,transparent 0,#000 30%);mask-image:linear-gradient(to bottom,transparent 0,#000 30%)">
<div style="position:absolute;left:0;right:0;top:565px;height:23px;background:#013b1d"></div>
{paws}
<div style="position:absolute;left:0;right:0;bottom:0;height:132px;background:var(--cream)"></div>
<div style="position:absolute;left:34px;right:34px;bottom:0;height:132px;display:flex;align-items:center;justify-content:space-between">
 <img src="assets/RunFurever-3D-wordmark-transparent.png" style="width:120px">
 <div style="text-align:center"><div class="an" style="color:var(--ink);font-size:44px;letter-spacing:.05em">I Finished Run Furever</div><div style="font-weight:800;font-size:14px;letter-spacing:.24em;color:var(--ink);margin-top:4px">YOUR RUN. THEIR LIFE.</div></div>
 <div style="width:130px;height:104px;background:#fff;border-radius:10px;display:flex;align-items:center;justify-content:center"><img src="assets/FureverYouthFoundation-original-transparent.png" style="height:96px"></div>
</div>
"""
out['02B-Finisher-Wall-8x6ft-sunrise']=doc(96,72,fw2,title='Finisher Wall')
meta={}
for k,(h,Wx,Hx) in out.items():
    open(f'{k}.html','w').write(h);meta[k]=(Wx,Hx)
json.dump(meta,open('meta.json','w'))
