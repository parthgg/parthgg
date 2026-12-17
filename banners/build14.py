import os,json
exec("\n".join(open("build.py").read().split("\n")[:48]))
amb=[("Harjit Singh","harjit-singh"),("Karandeep Singh","karandeep-singh"),("Smile Deep","smile-deep"),("Surender Verma","surender-verma"),("Pankaj Singh","pankaj-singh"),("Shailendra","shailendra"),("Reshma Rani","reshma-rani"),("The Chandigarh Guy","the-chandigarh-guy"),("Jarnail Singh","jarnail-singh"),("Sujeet","sujeet"),("Akash Kumar Singh","akash-kumar-singh")]
sil='<svg viewBox="0 0 100 100" style="width:60%;height:60%;opacity:.35"><circle cx="50" cy="36" r="17" fill="#0b3a26"/><path d="M14 100 C14 66 30 58 50 58 C70 58 86 66 86 100Z" fill="#0b3a26"/></svg>'
cards=''
for idx,(n,s) in enumerate(amb):
    has=os.path.exists(f'assets/amb/{s}.jpg')
    ph=f'<img src="assets/amb/{s}.jpg" style="width:100%;height:100%;object-fit:cover;object-position:50% 25%">' if has else sil
    col='span 2' if idx<6 else f'{2+2*(idx-6)} / span 2'
    cards+=f'''<div style="grid-column:{col};display:flex;flex-direction:column;align-items:stretch">
 <div style="height:132px;border-radius:18px;border:4px solid var(--lime);background:var(--cream);overflow:hidden;display:flex;align-items:center;justify-content:center">{ph}</div>
 <div class="an" style="margin-top:7px;text-align:center;font-size:23px;line-height:1.05;letter-spacing:.01em;padding:0 2px;color:var(--cream);min-height:48px;display:flex;align-items:center;justify-content:center"><span style="font-size:{17 if len(n)>16 else 21}px;white-space:nowrap">{n}</span></div>
 <div style="text-align:center;font-weight:800;font-size:7.5px;letter-spacing:.1em;color:var(--lime);white-space:nowrap">AMBASSADOR &amp; PACER</div></div>'''
aw=f"""
<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 25%,#17603f 0%,#0b3a26 62%,#06241a 100%)"></div>
{pawsvg(30,560,160,-15,.06)}{pawsvg(800,600,150,18,.06)}
<div style="position:absolute;left:0;right:0;top:14px;text-align:center">
 <div style="width:96px;height:78px;margin:0 auto;background:#fff;border-radius:10px;display:flex;align-items:center;justify-content:center"><img src="assets/FureverYouthFoundation-original-transparent.png" style="height:68px"></div>
 <div style="font-weight:800;letter-spacing:.42em;font-size:13px;color:var(--cream);padding-left:.42em;margin-top:8px">RUN FUREVER PRESENTS</div>
 <div class="an" style="font-size:84px;line-height:1.02;color:var(--lime)"><span class="it">Our Ambassadors</span></div>
 <div style="font-weight:800;letter-spacing:.3em;font-size:15px;color:var(--cream);padding-left:.3em">YOUR RUN. THEIR LIFE.</div></div>
<div style="position:absolute;left:40px;right:40px;top:238px;display:grid;grid-template-columns:repeat(12,minmax(0,1fr));column-gap:24px;row-gap:14px">{cards}</div>
"""
o={}
o['03B-Ambassador-Wall-8x6ft']=doc(96,72,aw,title='Ambassador Wall')
m=json.load(open('meta.json'))
for k,(h,W,H) in o.items():
    open(k+'.html','w').write(h);m[k]=[W,H]
json.dump(m,open('meta.json','w'))
