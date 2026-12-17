import os,json
exec("\n".join(open("build.py").read().split("\n")[:48]))
def banner(n,art,fg,sub,frame):
    return f"""
<img src="assets/{art}" style="position:absolute;left:0;top:0;width:250px;height:400px">
<div style="position:absolute;inset:8px;border:5px solid {frame};border-radius:18px"></div>
<div style="position:absolute;inset:20px;border:1.5px solid {frame};border-radius:12px;opacity:.7"></div>
<div style="position:absolute;left:0;right:0;top:34px;text-align:center;font-weight:800;font-size:11px;letter-spacing:.42em;color:{sub};padding-left:.42em">RUN FUREVER</div>
<div class="an" style="position:absolute;left:0;right:0;top:46px;text-align:center;font-size:150px;line-height:1.0;color:{fg}"><span class="it">{n}</span></div>
<div class="an" style="position:absolute;left:0;right:0;top:201px;text-align:center;font-size:32px;line-height:1;letter-spacing:.07em;color:{sub}">Kilometres</div>
<div style="position:absolute;left:0;right:0;top:237px;text-align:center;font-weight:800;font-size:8.5px;letter-spacing:.22em;color:{sub};padding-left:.22em">YOUR RUN. THEIR LIFE.</div>
"""
m=json.load(open('meta.json'));o={}
o['09C-5K-Banner-2.5x4ft-art']=doc(25,40,banner('5','dist_5k_4x.jpg','#0b3a26','#0b3a26','#0b3a26'),title='5K Banner')
o['10C-10K-Banner-2.5x4ft-art']=doc(25,40,banner('10','dist_10k_4x.jpg','#C8F31D','#F2E9D2','#C8F31D'),title='10K Banner')
sub={}
for k,(h,W,H) in o.items():
    open(k+'.html','w').write(h);m[k]=[W,H];sub[k]=[W,H]
json.dump(m,open('meta.json','w'));json.dump(sub,open('/tmp/m5.json','w'))
