import json
exec("\n".join(open("build.py").read().split("\n")[:48]))
amb=[("Harjit Singh","harjit-singh"),("Karandeep Singh","karandeep-singh"),("Smiledeep","smile-deep"),("Surender Verma","surender-verma"),
     ("Pankaj Singh","pankaj-singh"),("Shailendra Pokhriyal","shailendra"),("Reshma Rani","reshma-rani"),("That Chandigarh Guy","the-chandigarh-guy"),
     ("Jarnail Singh","jarnail-singh"),("Sujeet","sujeet"),("Akash Kumar Singh","akash-kumar-singh"),("Ashish Kumar","ashish"),("Rahul","rahul"),("Anil Prasad","anil-prasad")]

CSS = """
html,body{margin:0;background:#013823}
.pg{position:relative;width:800px;height:1200px;overflow:hidden;font-family:Mont;color:var(--cream);
 background:linear-gradient(180deg,#0b4b31 0%,#04402a 38%,#013823 62%,#013823 100%);page-break-after:always;break-after:page}
.pg:last-child{page-break-after:auto;break-after:auto}
.an{font-family:Anton;text-transform:uppercase}
.lime{color:var(--lime)}
.stripe{position:absolute;height:5px;border-radius:3px;background:var(--lime)}
.hl{color:var(--lime)}
"""
def page(name, slug):
    paws = pawsvg(40,470,80,-18,.06)+pawsvg(690,610,70,22,.06)+pawsvg(320,120,60,10,.05)
    return f"""<div class="pg">
{paws}
<!-- art -->
<img src="assets/city_flat_4x.jpg" style="position:absolute;left:0;bottom:0;width:800px;height:450px;object-fit:cover;object-position:50% 100%">
<!-- logos -->
<img src="assets/RunFurever-3D-wordmark-transparent.png" style="position:absolute;left:52px;top:52px;width:250px">
<div style="position:absolute;left:56px;top:212px;display:flex;align-items:center;gap:12px">
  <div style="width:74px;height:60px;background:#fff;border-radius:10px;display:flex;align-items:center;justify-content:center"><img src="assets/FureverYouthFoundation-original-transparent.png" style="height:52px"></div>
  <div style="font-weight:800;font-size:11px;letter-spacing:.22em;line-height:1.55">AN INITIATIVE OF<br><span class="hl">FUREVER YOUTH FOUNDATION</span></div>
</div>
<!-- photo -->
<div class="stripe" style="left:470px;top:150px;width:150px;transform:rotate(-8deg)"></div>
<div class="stripe" style="left:500px;top:168px;width:100px;transform:rotate(-8deg);opacity:.6"></div>
<div style="position:absolute;left:418px;top:196px;width:336px;height:374px;border-radius:38px;border:3px solid rgba(200,243,29,.55);transform:rotate(-5deg)"></div>
<div style="position:absolute;left:418px;top:196px;width:336px;height:374px;border-radius:38px;border:9px solid var(--lime);overflow:hidden;transform:rotate(3deg);background:var(--cream)">
  <img src="assets/amb/{slug}.jpg" style="width:100%;height:100%;object-fit:cover;object-position:50% 30%"></div>
<div class="stripe" style="left:560px;top:598px;width:160px;transform:rotate(-8deg)"></div>
<div class="stripe" style="left:600px;top:616px;width:100px;transform:rotate(-8deg);opacity:.6"></div>
<!-- congratulations -->
<div style="position:absolute;left:56px;top:318px">
  <div style="display:inline-block;background:var(--lime);padding:6px 22px 4px 18px;transform:skewX(-12deg);margin-left:-4px">
    <div class="an" style="transform:skewX(12deg);font-size:40px;line-height:1;color:var(--ink);letter-spacing:.04em">Congratulations</div></div>
  <div style="font-weight:800;font-size:19px;letter-spacing:.06em;line-height:1.45;margin-top:14px">ON BEING AN<br>AMBASSADOR OF<br><span class="hl">RUN FUREVER 2026</span></div>
</div>
<!-- name block -->
<div style="position:absolute;left:56px;top:632px;width:690px">
  <div class="an" style="font-size:58px;line-height:1;letter-spacing:.03em">Ambassador</div>
  <div class="an nm" style="font-size:88px;line-height:1.05;color:var(--lime);white-space:nowrap;margin-top:4px"><span style="display:inline-block;transform:skewX(-9deg)">{name}</span></div>
  <div style="width:90px;height:4px;background:var(--lime);border-radius:2px;margin:16px 0 14px"></div>
  <div style="font-weight:800;font-size:17px;letter-spacing:.08em;display:flex;align-items:center;gap:10px">
   <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#C8F31D" stroke-width="2.4"><rect x="3" y="5" width="18" height="16" rx="3"/><path d="M3 10h18M8 3v4M16 3v4"/></svg>
   SUN 20 DEC 2026 <span class="hl">·</span> LEISURE VALLEY, CHANDIGARH</div>
  <div style="font-weight:800;font-size:15.5px;letter-spacing:.04em;line-height:1.6;margin-top:16px;max-width:640px">
   YOUR <span class="hl">ENERGY</span>, YOUR <span class="hl">VOICE</span> AND YOUR <span class="hl">LOVE FOR STRAYS</span> INSPIRED A WHOLE CITY TO RUN FOR THEM.
   THANK YOU FOR STANDING WITH <span class="hl">EVERY PAW</span>. YOUR RUN. <span class="hl">THEIR LIFE.</span></div>
</div>
</div>"""

FIT = """<script>
document.querySelectorAll('.nm').forEach(el=>{let s=88;while(el.scrollWidth>690&&s>30){s-=2;el.style.fontSize=s+'px'}});
</script>"""
def html(pages, title):
    return f"""<!doctype html><html><head><meta charset=utf-8><title>{title}</title><style>{FONTS}{BASE}{CSS}</style></head>
<body>{''.join(pages)}{FIT}</body></html>"""

open("16-Ambassador-Memento-8x12in-ALL.html","w").write(html([page(n,s) for n,s in amb],"Ambassador Mementos"))
for n,s in amb:
    open(f"16-memento-{s}.html","w").write(html([page(n,s)],f"Memento {n}"))
print("ok")
