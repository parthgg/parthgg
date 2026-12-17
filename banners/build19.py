import os,json
exec("\n".join(open("build.py").read().split("\n")[:48]))
order=[(0,'OFFICIAL SPONSOR'),(1,'PROTEIN SNACKING'),(2,'HYDRATION'),(3,'CRUNCH'),(4,'COFFEE'),(5,'SUPPLEMENT'),(8,'MEDIA COVERAGE'),(9,'ACCESSIBLE PARTNER'),(6,'REFRESHMENTS'),(7,'PRINTING')]
cells=''
for n,(i,lab) in enumerate(order):
    f=PARTNERS[i][0]
    if f.startswith('Aminobae'):
        img=f'<div style="background:#000;border-radius:10px;padding:7px 12px;display:flex"><img src="assets/{f}.png" style="height:36px"></div>'
    else:
        img=f'<img src="assets/{f}.png" style="max-width:108px;max-height:66px;object-fit:contain">'
    cells+=f'''<div style="border:1.5px solid #0b3a26;margin:0 -1.5px -1.5px 0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:16px">
 <div style="height:70px;display:flex;align-items:center;justify-content:center">{img}</div>
 <div style="font-weight:800;font-size:9px;letter-spacing:.2em;padding-left:.2em;color:#0b3a26;white-space:nowrap">{lab}</div></div>'''
lanyard='''<div style="position:absolute;left:650px;top:74px;width:420px;height:52px;background:#C8F31D;transform:rotate(44deg);display:flex;align-items:center;justify-content:center;box-shadow:0 5px 12px rgba(0,0,0,.18)">
 <div style="font-weight:900;font-size:21px;letter-spacing:.06em;color:#0b3a26;font-style:italic;white-space:nowrap">« RUN FUREVER »</div></div>
<svg style="position:absolute;left:880px;top:196px" width="60" height="70" viewBox="0 0 60 70"><g fill="none" stroke="#8d9396" stroke-width="5" stroke-linecap="round"><rect x="14" y="14" width="30" height="46" rx="15" transform="rotate(-44 29 37)"/></g></svg>'''
body=f"""
<div style="position:absolute;inset:0;background:#EFE6D0"></div>
<div style="position:absolute;left:48px;top:30px;font-weight:900;font-style:italic;font-size:26px;letter-spacing:.42em;color:#0b3a26">BEHIND THE RUN</div>
<div style="position:absolute;left:48px;top:68px;width:420px;height:8px;background:#C8F31D"></div>
<div style="position:absolute;left:44px;top:86px;font-weight:900;font-style:italic;font-size:112px;line-height:1;letter-spacing:-.04em;color:#0b3a26;white-space:nowrap">THE CREW.</div>
{lanyard}
<div style="position:absolute;left:48px;right:48px;top:236px;height:430px;display:grid;grid-template-columns:repeat(5,minmax(0,1fr));grid-template-rows:1fr 1fr">{cells}</div>
<div style="position:absolute;left:0;right:0;bottom:22px;text-align:center;font-weight:800;font-size:11.5px;letter-spacing:.26em;color:#0b3a26;padding-left:.26em">RUN FUREVER · 20.12.2026 · LEISURE VALLEY, CHANDIGARH · @run.furever</div>
"""
k='05C-Sponsor-Wall-8x6ft-CREW'
h,W,H=doc(96,72,body,title='Sponsor Wall')
open(k+'.html','w').write(h)
m=json.load(open('meta.json'));m[k]=[W,H];json.dump(m,open('meta.json','w'));json.dump({k:[W,H]},open('/tmp/m7.json','w'))
