import os,json
exec("\n".join(open("build.py").read().split("\n")[:48]))
k='5K';fg='#0b3a26';bg='#C8F31D';sub='#0b3a26'
body=f"""
<div style="position:absolute;inset:0;background:{bg}"></div>
<div style="position:absolute;inset:8px;border:5px solid {fg};border-radius:18px"></div>
<div style="position:absolute;inset:20px;border:1.5px solid {fg};border-radius:12px;opacity:.7"></div>
{pawsvg(165,36,64,14,.10,fg)}
<div style="position:absolute;left:0;right:0;top:34px;text-align:center;font-weight:800;font-size:11px;letter-spacing:.42em;color:{sub};padding-left:.42em">RUN FUREVER</div>
<div class="an" style="position:absolute;left:0;right:0;top:46px;text-align:center;font-size:150px;line-height:1.0;color:{fg}"><span class="it">5</span></div>
<div class="an" style="position:absolute;left:0;right:0;top:200px;text-align:center;font-size:32px;line-height:1;letter-spacing:.07em;color:{sub}">Kilometres</div>
<div style="position:absolute;left:68px;top:240px;width:114px;height:114px;border-radius:50%;background:#F2E9D2;display:flex;align-items:center;justify-content:center"><img src="assets/line_dog.svg" style="width:106px"></div>
<div style="position:absolute;left:0;right:0;bottom:24px;text-align:center;font-weight:800;font-size:9px;letter-spacing:.22em;color:{sub};padding-left:.22em">20 DEC 2026 · CHANDIGARH</div>
"""

kk='09B-5K-Banner-2.5x4ft-portrait'
h,W,H=doc(25,40,body,title='5K Banner')
open(kk+'.html','w').write(h)
m=json.load(open('meta.json'));m[kk]=[W,H];json.dump(m,open('meta.json','w'))
json.dump({kk:[W,H]},open('/tmp/m4.json','w'))
