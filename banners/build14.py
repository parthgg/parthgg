import os,json
exec("\n".join(open("build.py").read().split("\n")[:48]))
amb=[("Harjit Singh","harjit-singh"),("Karandeep Singh","karandeep-singh"),("Smiledeep","smile-deep"),("Surender Verma","surender-verma"),("Pankaj Singh","pankaj-singh"),("Shailendra Pokhriyal","shailendra"),("Reshma Rani","reshma-rani"),("That Chandigarh Guy","the-chandigarh-guy"),("Jarnail Singh","jarnail-singh"),("Sujeet","sujeet"),("Akash Kumar Singh","akash-kumar-singh"),("Ashish Kumar","ashish"),("Rahul","rahul")]
sil='<svg viewBox="0 0 100 100" style="width:60%;height:60%;opacity:.35"><circle cx="50" cy="36" r="17" fill="#0b3a26"/><path d="M14 100 C14 66 30 58 50 58 C70 58 86 66 86 100Z" fill="#0b3a26"/></svg>'
cards=''
def two(n):
    w=n.split()
    if len(n)<=10 or len(w)==1: return n
    best=min(range(1,len(w)),key=lambda i:abs(len(' '.join(w[:i]))-len(' '.join(w[i:]))))
    return ' '.join(w[:best])+'<br>'+' '.join(w[best:])
for idx,(n,s) in enumerate(amb):
    has=os.path.exists(f'assets/amb/{s}.jpg')
    ph=f'<img src="assets/amb/{s}.jpg" style="width:100%;height:100%;object-fit:cover;object-position:50% 25%">' if has else sil
    col='span 2' if idx<7 else f'{2+2*(idx-7)} / span 2'
    cards+=f'''<div style="grid-column:{col};display:flex;flex-direction:column;align-items:stretch">
 <div style="height:140px;border-radius:18px;border:4px solid var(--lime);background:var(--cream);overflow:hidden;box-shadow:0 0 0 3px var(--deep);display:flex;align-items:center;justify-content:center">{ph}</div>
 <div style="margin:10px 0 0;background:var(--deep);border-radius:10px;padding:9px 6px 9px;text-align:center">
  <div class="an" style="color:var(--cream);line-height:1.08;display:flex;align-items:center;justify-content:center;height:34px"><span style="font-size:14px;letter-spacing:.035em;white-space:nowrap">{two(n)}</span></div>
  <div style="width:22px;height:2px;background:var(--lime);margin:6px auto 5px;border-radius:2px"></div>
  <div style="font-weight:800;font-size:7.5px;letter-spacing:.22em;padding-left:.22em;color:var(--lime);line-height:1">AMBASSADOR</div></div></div>'''
aw=f"""<div style="position:absolute;left:0;top:0;width:960px;height:768px;transform:scale(.625);transform-origin:0 0">
<img src="assets/amb_bg_4x.jpg" style="position:absolute;left:0;top:0;width:960px;height:768px;object-fit:cover;object-position:50% 100%">
<div style="position:absolute;left:0;right:0;top:14px;text-align:center">
 <div style="width:96px;height:78px;margin:0 auto;background:#fff;border-radius:10px;display:flex;align-items:center;justify-content:center"><img src="assets/FureverYouthFoundation-original-transparent.png" style="height:68px"></div>
 <div style="font-weight:800;letter-spacing:.42em;font-size:13px;color:var(--cream);padding-left:.42em;margin-top:8px">RUN FUREVER PRESENTS</div>
 <div class="an" style="font-size:84px;line-height:1.02;color:var(--lime)"><span class="it">Our Ambassadors</span></div>
 <div style="font-weight:800;letter-spacing:.3em;font-size:15px;color:var(--cream);padding-left:.3em">YOUR RUN. THEIR LIFE.</div></div>
<div style="position:absolute;left:40px;right:40px;top:246px;display:grid;grid-template-columns:repeat(14,minmax(0,1fr));column-gap:28px;row-gap:24px">{cards}</div>
</div>"""
o={}
o['03C-Ambassador-Wall-5x4ft']=doc(60,48,aw,title='Ambassador Wall')
m=json.load(open('meta.json'))
for k,(h,W,H) in o.items():
    open(k+'.html','w').write(h);m[k]=[W,H]
json.dump(m,open('meta.json','w'))
