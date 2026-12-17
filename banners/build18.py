import os,json
exec("\n".join(open("build.py").read().split("\n")[:48]))
def flex(label,art,fg,sub,frame,plate,ptxt,pline):
    return f"""
<img src="assets/{art}" style="position:absolute;left:0;top:-333px;width:400px;height:640px">
<div style="position:absolute;inset:8px;border:5px solid {frame};border-radius:18px"></div>
<div style="position:absolute;inset:20px;border:1.5px solid {frame};border-radius:12px;opacity:.7"></div>
<div style="position:absolute;left:0;right:0;top:30px;text-align:center;font-weight:800;font-size:9.5px;letter-spacing:.32em;color:{sub};padding-left:.32em">RUN FUREVER · YOUR RUN. THEIR LIFE.</div>
<div style="position:absolute;left:70px;right:70px;top:45px;height:54px;background:{plate};border-radius:14px;border:3px solid {pline};display:flex;align-items:center;justify-content:center">
 <div class="an" style="font-size:48px;line-height:1;color:{ptxt};letter-spacing:.03em;white-space:nowrap;padding:0 8px 0 18px"><span class="it">{label}</span></div></div>
"""
m=json.load(open('meta.json'));o={}
o['06B-5K-Medal-Flex-4x3ft']=doc(40,30,flex('5K Medal','dist_5k_4x.jpg','#0b3a26','#0b3a26','#0b3a26','#0b3a26','#C8F31D','#0b3a26'),title='5K Medal Flex')
o['07B-10K-Medal-Flex-4x3ft']=doc(40,30,flex('10K Medal','dist_10k_4x.jpg','#C8F31D','#F2E9D2','#C8F31D','#06241a','#C8F31D','#C8F31D'),title='10K Medal Flex')
sub={}
for k,(h,W,H) in o.items():
    open(k+'.html','w').write(h);m[k]=[W,H];sub[k]=[W,H]
json.dump(m,open('meta.json','w'));json.dump(sub,open('/tmp/m6.json','w'))
