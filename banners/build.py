import math, os, json
FONTS="""
@font-face{font-family:Anton;src:url(fonts/Anton.ttf)}
@font-face{font-family:Mont;font-weight:500;src:url(fonts/mont2.ttf)}
@font-face{font-family:Mont;font-weight:800;src:url(fonts/mont4.ttf)}
@font-face{font-family:Mont;font-weight:900;src:url(fonts/mont5.ttf)}
@font-face{font-family:Lilita;src:url(fonts/lilita.ttf)}
"""
BASE="""
:root{--ink:#0b3a26;--lime:#C8F31D;--cream:#F2E9D2;--deep:#06241a}
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:var(--ink)}
.art{position:relative;overflow:hidden;background:var(--ink);font-family:Mont;color:var(--cream)}
.an{font-family:Anton;text-transform:uppercase}
.it{display:inline-block;transform:skewX(-9deg)}
.lime{color:var(--lime)}
.tile{width:100%;height:100%;background:var(--cream);border-radius:10px;display:flex;align-items:center;justify-content:center;overflow:hidden}
.tile img{max-width:82%;max-height:78%;object-fit:contain}
.chip{background:#000;border-radius:7px;padding:6px 10px;display:flex}
.chip img{max-width:100%!important;max-height:100%!important}
"""
def doc(w_in,h_in,body,css='',title=''):
    # design px = 0.1in
    W,H=int(w_in*10),int(h_in*10)
    return f"""<!doctype html><html><head><meta charset=utf-8><title>{title}</title><style>{FONTS}{BASE}
html,body{{margin:0;width:{W}px;height:{H}px}}
.art{{width:{W}px;height:{H}px}}
{css}</style></head><body><div class=art>{body}</div></body></html>""",W,H

PARTNERS=[("ScottEdil-original-transparent","Scott Edil","Official Sponsor"),
("MaxProtein-logo-only-transparent","RiteBite Max Protein","Protein Snacking Partner"),
("GluconD-original-transparent-LOWRES","Glucon-D","Hydration Partner"),
("Flipn-original-transparent-LOWRES","Flip'n","Crunch Partner"),
("MikoLife-GREEN-transparent","Miko Life Coffee","Coffee Partner"),
("Aminobae-original-green-transparent","Aminobae","Supplement Partner"),
("Bonn-transparent","Bonn","Refreshment Partner"),
("ColorKastle-transparent","Color Kastle","Printing Partner"),
("ChandigarhMedia-transparent","Chandigarh Media","Media Coverage"),
("SheFoundation-transparent","She Foundation","Accessible Partner")]
def logo(i,mh='78%'):
    f,n,r=PARTNERS[i]
    if f.startswith('Aminobae'):
        return f'<div class="tile"><div class="chip" style="max-width:72%;max-height:70%"><img src="assets/{f}.png"></div></div>'
    return f'<div class="tile"><img src="assets/{f}.png"></div>'

def pawsvg(x,y,s,rot=0,op=.07,col='#C8F31D'):
    return f'<svg style="position:absolute;left:{x}px;top:{y}px;width:{s}px;height:{s}px;transform:rotate({rot}deg);opacity:{op}" viewBox="0 0 100 100"><g fill="{col}"><ellipse cx="50" cy="66" rx="22" ry="18"/><ellipse cx="22" cy="40" rx="9" ry="12" transform="rotate(-20 22 40)"/><ellipse cx="40" cy="26" rx="9" ry="13"/><ellipse cx="60" cy="26" rx="9" ry="13"/><ellipse cx="78" cy="40" rx="9" ry="12" transform="rotate(20 78 40)"/></g></svg>'

def feather(L,Wd,ang,fill,stroke='#0b3a26',sw=2.4):
    # slightly curved, tapered feather pointing +x
    p=f"M0,0 C{L*.2:.1f},{-Wd*1.05:.1f} {L*.7:.1f},{-Wd*1.0-8:.1f} {L:.1f},{-Wd*.15:.1f} C{L*.72:.1f},{Wd*.55:.1f} {L*.25:.1f},{Wd*.95:.1f} 0,0 Z"
    return f'<path d="{p}" transform="rotate({ang})" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>'
def wing(scale=1):
    out=[]
    # primaries (long, outward), secondaries, coverts
    tiers=[(330,30,[-66+i*9.5 for i in range(0,10)],'#F2E9D2',0.30),
           (250,28,[-60+i*10.5 for i in range(0,9)],'#E6F7A8',0.25),
           (175,26,[-52+i*12 for i in range(0,8)],'#C8F31D',0.2),
           (110,22,[-40+i*14 for i in range(0,6)],'#9fd414',0.15)]
    for L,Wd,angs,fill,dec in tiers:
        for k,a in enumerate(angs):
            LL=L*(1-dec*(k/max(1,len(angs)-1)))
            out.append(feather(LL*scale,Wd*scale,a,fill))
    return ''.join(out)

def partner_band(h,gap,pad,ids=range(10),fyf=True,x=0,w=None,label=True):
    items=''.join(f'<div style="flex:1;height:100%">{logo(i)}</div>' for i in ids)
    return f'<div style="display:flex;gap:{gap}px;height:{h}px;padding:0 {pad}px">{items}</div>'

out={}
# ================= 1 STAGE BACKDROP 12ft x 9ft =================
bd=f"""
<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 66% 38%,#14573a 0%,#0b3a26 55%,#06241a 100%)"></div>
{pawsvg(30,640,230,-18,.06)}{pawsvg(600,26,140,10,.05)}
<div style="position:absolute;left:96px;top:64px;display:flex;align-items:center;gap:34px">
 <div class="tile" style="width:250px;height:128px;border-radius:16px"><img src="assets/FureverYouthFoundation-original-transparent.png" style="max-width:90%;max-height:90%"></div>
 <div style="font-weight:800;letter-spacing:.42em;font-size:28px;color:var(--cream)">PRESENTS</div>
</div>
<img src="assets/RunFurever-3D-wordmark-transparent.png" style="position:absolute;left:94px;top:214px;width:340px">
<div style="position:absolute;left:100px;top:468px;font-weight:800;letter-spacing:.42em;font-size:25px;color:var(--lime)">A COMMUNITY MARATHON</div>
<div class="an" style="position:absolute;left:96px;top:506px;font-size:150px;line-height:1.0;letter-spacing:.005em;color:var(--cream)"><span class="it">Your run.</span><br><span class="it lime">Their life.</span></div>
<div style="position:absolute;left:760px;top:50px;width:620px;height:620px;border-radius:50%;background:var(--cream)"></div>
<img src="assets/line_dog.svg" style="position:absolute;left:790px;top:118px;width:560px">
<div style="position:absolute;left:1180px;top:520px;width:250px;height:250px;border-radius:50%;background:var(--lime)"></div>
<img src="assets/line_cat.svg" style="position:absolute;left:1218px;top:540px;width:176px">
<div style="position:absolute;left:96px;top:832px;right:96px;display:flex;align-items:center;gap:36px">
 <div class="an" style="font-size:52px;letter-spacing:.04em;color:var(--lime)">Sun 20 Dec 2026</div>
 <div style="width:4px;height:52px;background:var(--lime)"></div>
 <div style="font-weight:800;font-size:25px;letter-spacing:.14em;line-height:1.4">EIFFEL TOWER · LEISURE VALLEY<br>SECTOR 10 · CHANDIGARH</div>
 <div style="flex:1"></div>
</div>
<div style="position:absolute;left:0;right:0;bottom:0;height:170px;background:var(--cream)"></div>
<div style="position:absolute;left:60px;right:60px;bottom:26px">{partner_band(118,18,0)}</div>
<div class="an" style="position:absolute;right:96px;top:800px;font-size:90px;color:var(--cream);letter-spacing:.03em;display:none"></div>
"""
out['01-Stage-Backdrop-12x9ft']=doc(144,108,bd,title='Stage Backdrop')

# ================= 2 FINISHER WALL 8x6 =================
W,H=960,720
wl=wing(1.0)
fw=f"""
<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 55%,#17603f 0%,#0b3a26 60%,#06241a 100%)"></div>
{pawsvg(60,520,150,-15,.07)}{pawsvg(760,40,130,20,.07)}
<div class="an" style="position:absolute;left:0;right:0;top:26px;text-align:center;font-size:218px;line-height:1;color:var(--lime);letter-spacing:.01em"><span class="it">Finisher</span></div>

<svg style="position:absolute;left:0;top:0" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
 <g transform="translate(400,548)"><g transform="scale(-1,1)">{wl}</g></g>
 <g transform="translate(560,548)">{wl}</g>
</svg>
<div style="position:absolute;left:0;right:0;bottom:0;height:132px;background:var(--cream)"></div>
<div style="position:absolute;left:34px;right:34px;bottom:0;height:132px;display:flex;align-items:center;justify-content:space-between">
 <img src="assets/RunFurever-3D-wordmark-transparent.png" style="width:120px">
 <div style="text-align:center"><div class="an" style="color:var(--ink);font-size:44px;letter-spacing:.05em">I Finished Run Furever</div><div style="font-weight:800;font-size:14px;letter-spacing:.24em;color:var(--ink);margin-top:4px">20 DEC 2026 · LEISURE VALLEY, CHANDIGARH</div></div>
 <div style="width:150px;height:78px" class="tile"><img src="assets/FureverYouthFoundation-original-transparent.png" style="max-width:95%;max-height:95%"></div>
</div>
"""
out['02-Finisher-Wall-8x6ft']=doc(96,72,fw,title='Finisher Wall')

# ================= 3 AMBASSADOR WALL 8x6 =================
amb=[("Harjit Singh","harjit-singh"),("Karandeep Singh","karandeep-singh"),("Smile Deep","smile-deep"),("Surender Verma","surender-verma"),("Pankaj Singh","pankaj-singh"),("Shailendra","shailendra"),("Reshma Rani","reshma-rani"),("The Chandigarh Guy","the-chandigarh-guy"),("Jarnail Singh","jarnail-singh"),("Sujeet","sujeet")]
sil='<svg viewBox="0 0 100 100" style="width:62%;height:62%;opacity:.5"><circle cx="50" cy="36" r="17" fill="#0b3a26"/><path d="M14 100 C14 66 30 58 50 58 C70 58 86 66 86 100Z" fill="#0b3a26"/></svg>'
cards=''
for n,s in amb:
    has=os.path.exists(f'assets/amb/{s}.jpg')
    ph=f'<img src="assets/amb/{s}.jpg" style="width:100%;height:100%;object-fit:cover">' if has else sil
    cards+=f'''<div style="display:flex;flex-direction:column;align-items:stretch">
 <div style="height:140px;border-radius:16px;border:4px solid var(--lime);background:var(--cream);overflow:hidden;display:flex;align-items:center;justify-content:center;box-shadow:6px 6px 0 var(--deep)">{ph}</div>
 <div class="an" style="margin-top:9px;text-align:center;font-size:23px;line-height:1.05;letter-spacing:.03em;color:var(--cream);min-height:46px;display:flex;align-items:center;justify-content:center">{n}</div>
 <div style="text-align:center;font-weight:800;font-size:9.5px;letter-spacing:.1em;color:var(--lime);white-space:nowrap">AMBASSADOR &amp; PACER</div></div>'''
aw=f"""
<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 30%,#17603f 0%,#0b3a26 60%,#06241a 100%)"></div>
{pawsvg(30,560,160,-15,.06)}{pawsvg(800,600,150,18,.06)}
<div style="position:absolute;left:0;right:0;top:22px;text-align:center"><div style="font-weight:800;letter-spacing:.5em;font-size:18px;color:var(--cream)">RUN FUREVER</div>
<div class="an" style="font-size:96px;line-height:1.02;color:var(--lime)"><span class="it">Our Ambassadors</span></div>
<div style="font-weight:800;letter-spacing:.32em;font-size:16px;color:var(--cream);margin-top:4px">THE FACES BEHIND EVERY KILOMETRE</div></div>
<div style="position:absolute;left:48px;right:48px;top:208px;display:grid;grid-template-columns:repeat(5,1fr);column-gap:26px;row-gap:16px">{cards}</div>
<div style="position:absolute;left:0;right:0;bottom:0;height:70px;background:var(--cream);display:flex;align-items:center;justify-content:center;gap:30px">
 <div class="an" style="color:var(--ink);font-size:30px;letter-spacing:.06em">Your run. Their life.</div><div style="width:3px;height:34px;background:var(--ink)"></div>
 <div style="font-weight:800;font-size:16px;letter-spacing:.24em;color:var(--ink)">20 DEC 2026 · LEISURE VALLEY, CHANDIGARH</div></div>
"""
out['03-Ambassador-Wall-8x6ft']=doc(96,72,aw,title='Ambassador Wall')

# ================= 4 MAKE YOUR FACE WALL 8x6 =================
def face(cx,cy,d,kind,rim):
    r=d/2
    ears=''
    if kind=='cat':
        ears=f'<path d="M{cx-r*.86},{cy-r*.35} L{cx-r*.78},{cy-r*1.22} L{cx-r*.18},{cy-r*.88}Z M{cx+r*.86},{cy-r*.35} L{cx+r*.78},{cy-r*1.22} L{cx+r*.18},{cy-r*.88}Z" fill="{rim}" />'
    elif kind=='dog':
        ears=f'<ellipse cx="{cx-r*.95}" cy="{cy-r*.3}" rx="{r*.3}" ry="{r*.55}" transform="rotate(18 {cx-r*.95} {cy-r*.3})" fill="{rim}"/><ellipse cx="{cx+r*.95}" cy="{cy-r*.3}" rx="{r*.3}" ry="{r*.55}" transform="rotate(-18 {cx+r*.95} {cy-r*.3})" fill="{rim}"/>'
    return f'{ears}<circle cx="{cx}" cy="{cy}" r="{r}" fill="#FBF6E6" stroke="{rim}" stroke-width="5"/>'
d=84;gx=26;gy=20;cols=8;rows=4
x0=(960-(cols*d+(cols-1)*gx))/2;y0=220
fs=''
kinds=['plain','cat','plain','dog']
for rr in range(rows):
    for cc in range(cols):
        k=['plain','cat','dog','plain'][ (rr*3+cc)%4]
        rim='#C8F31D' if (rr+cc)%2==0 else '#F2E9D2'
        fs+=face(x0+cc*(d+gx)+d/2,y0+rr*(d+gy)+d/2+8,d,k,rim)
fw2=f"""
<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 30%,#17603f 0%,#0b3a26 60%,#06241a 100%)"></div>
<div style="position:absolute;left:0;right:0;top:20px;text-align:center"><div style="font-weight:800;letter-spacing:.5em;font-size:18px;color:var(--cream)">RUN FUREVER</div>
<div class="an" style="font-size:104px;line-height:1.02;color:var(--lime)"><span class="it">Draw your face</span></div>
<div style="font-weight:800;letter-spacing:.3em;font-size:19px;color:var(--cream);margin-top:6px">PICK A MARKER · PICK A FACE · MAKE IT YOURS</div></div>
<svg style="position:absolute;left:0;top:0" width="960" height="720" viewBox="0 0 960 720">{fs}</svg>
<div style="position:absolute;left:0;right:0;bottom:0;height:66px;background:var(--cream);display:flex;align-items:center;justify-content:center;gap:28px">
 <div class="an" style="color:var(--ink);font-size:30px;letter-spacing:.06em">Your run. Their life.</div><div style="width:3px;height:32px;background:var(--ink)"></div>
 <div style="font-weight:800;font-size:16px;letter-spacing:.24em;color:var(--ink)">@RUN.FUREVER</div></div>
"""
out['04-Make-Your-Face-Wall-8x6ft']=doc(96,72,fw2,title='Make Your Face Wall')

# ================= 5 SPONSOR WALL 5x3 =================
def stile(i,h):
    f,n,r=PARTNERS[i]
    return f'<div style="display:flex;flex-direction:column;gap:4px;height:{h}px"><div style="flex:1;min-height:0">{logo(i)}</div><div style="height:20px;text-align:center;font-weight:800;font-size:7.5px;line-height:1.25;letter-spacing:.1em;color:var(--lime);text-transform:uppercase">{r}</div></div>'
sp=f"""
<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 20%,#17603f 0%,#0b3a26 65%,#06241a 100%)"></div>
<div style="position:absolute;left:24px;right:24px;top:12px;height:58px;display:flex;align-items:center;justify-content:space-between">
 <img src="assets/RunFurever-3D-wordmark-transparent.png" style="width:84px">
 <div style="text-align:center"><div style="font-weight:800;letter-spacing:.42em;font-size:8.5px;color:var(--cream)">THANK YOU TO OUR</div><div class="an" style="font-size:44px;line-height:1.05;color:var(--lime)"><span class="it">Partners</span></div></div>
 <div style="width:96px;height:48px"><div class="tile"><img src="assets/FureverYouthFoundation-original-transparent.png" style="max-width:94%;max-height:94%"></div></div></div>
<div style="position:absolute;left:24px;right:24px;top:82px;height:66px;display:flex;gap:12px;align-items:stretch">
 <div style="flex:0 0 140px">{logo(0)}</div>
 <div style="flex:1;border:2px solid var(--lime);border-radius:10px;display:flex;flex-direction:column;justify-content:center;padding:0 18px"><div class="an" style="font-size:28px;line-height:1.1;color:var(--lime);letter-spacing:.04em">Official Sponsor</div><div style="font-weight:800;font-size:10px;letter-spacing:.2em;color:var(--cream)">SCOTT EDIL · COMPLEMENTING LIFE</div></div></div>
<div style="position:absolute;left:24px;right:24px;top:160px;display:grid;grid-template-columns:repeat(5,1fr);gap:10px">{''.join(stile(i,86) for i in range(1,6))}</div>
<div style="position:absolute;left:24px;right:24px;top:254px;display:grid;grid-template-columns:repeat(4,1fr);gap:10px;padding:0 58px">{''.join(stile(i,80) for i in range(6,10))}</div>
<div style="position:absolute;left:0;right:0;bottom:0;height:20px;background:var(--cream);display:flex;align-items:center;justify-content:center;font-weight:800;font-size:8px;letter-spacing:.3em;color:var(--ink)">YOUR RUN. THEIR LIFE. · 20 DEC 2026 · CHANDIGARH</div>
"""
out['05-Sponsor-Wall-5x3ft']=doc(60,36,sp,title='Sponsor Wall')

# ================= medals =================
def medal(col_ring,col_in,col_rib1,col_rib2,tx,ty,s):
    return f'''<svg style="position:absolute;left:{tx}px;top:{ty}px;width:{s}px;height:{s*1.35}px" viewBox="0 0 200 270">
<path d="M52 0 L100 120 L74 128 L22 6Z" fill="{col_rib1}"/><path d="M148 0 L100 120 L126 128 L178 6Z" fill="{col_rib2}"/>
<circle cx="100" cy="178" r="82" fill="{col_ring}"/><circle cx="100" cy="178" r="66" fill="{col_in}"/>
<circle cx="100" cy="178" r="58" fill="none" stroke="{col_ring}" stroke-width="3" stroke-dasharray="2 7"/>
<g fill="{col_ring}"><ellipse cx="100" cy="190" rx="19" ry="15"/><ellipse cx="73" cy="168" rx="7" ry="10" transform="rotate(-20 73 168)"/><ellipse cx="90" cy="152" rx="7" ry="11"/><ellipse cx="110" cy="152" rx="7" ry="11"/><ellipse cx="127" cy="168" rx="7" ry="10" transform="rotate(20 127 168)"/></g></svg>'''
def medal_flex(k):
    lime=(k=='5K')
    bg='#C8F31D' if lime else '#0b3a26'; fg='#0b3a26' if lime else '#C8F31D'; sub='#0b3a26' if lime else '#F2E9D2'
    ring='#0b3a26' if lime else '#C8F31D'; inn='#F2E9D2' if lime else '#0b3a26'
    fs=300 if lime else 236; mx=380 if lime else 372
    return f"""
<div style="position:absolute;inset:0;background:{bg}"></div>
{pawsvg(20,210,130,-15,.10,fg)}{pawsvg(560,230,120,18,.10,fg)}
<div class="an" style="position:absolute;left:36px;top:{4 if lime else 36}px;font-size:{fs}px;line-height:1.02;color:{fg}"><span class="it">{k}</span></div>
<div class="an" style="position:absolute;left:{mx}px;top:34px;font-size:{128 if lime else 122}px;line-height:1.05;color:{sub}"><span class="it">Medal</span></div>
<div style="position:absolute;left:{mx+4}px;top:186px;font-weight:800;font-size:19px;line-height:1.7;letter-spacing:.26em;color:{sub}">COLLECT YOUR<br>FINISHER MEDAL<br>HERE</div>
{medal(ring,inn,'#F2E9D2' if not lime else '#0b3a26','#C8F31D' if not lime else '#F2E9D2',636,232,62)}
<div style="position:absolute;left:38px;bottom:16px;font-weight:800;font-size:15px;letter-spacing:.3em;color:{sub}">RUN FUREVER · 20 DEC 2026</div>
"""
out['06-5K-Medal-Flex-6x3ft']=doc(72,36,medal_flex('5K'),title='5K Medal')
out['07-10K-Medal-Flex-6x3ft']=doc(72,36,medal_flex('10K'),title='10K Medal')

# ================= refreshment flex 6x3 =================
rf_ids=[2,1,3,4,6]
def rtile(i):
    f,n,r=PARTNERS[i]
    return f'<div style="flex:1;display:flex;flex-direction:column;gap:8px"><div style="height:104px">{logo(i)}</div><div style="text-align:center;font-weight:800;font-size:10px;line-height:1.3;letter-spacing:.1em;color:var(--lime);text-transform:uppercase">{r}</div></div>'
rf=f"""
<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 30%,#17603f 0%,#0b3a26 60%,#06241a 100%)"></div>
{pawsvg(14,200,120,-12,.06)}{pawsvg(590,210,120,16,.06)}
<div class="an" style="position:absolute;left:0;right:0;top:16px;text-align:center;font-size:116px;line-height:1.05;color:var(--lime)"><span class="it">Refreshments</span></div>
<div style="position:absolute;left:0;right:0;top:146px;text-align:center;font-weight:800;font-size:20px;letter-spacing:.5em;color:var(--cream)">HYDRATE · REFUEL · RECOVER</div>
<div style="position:absolute;left:40px;right:40px;top:196px;display:flex;gap:16px">{''.join(rtile(i) for i in rf_ids)}</div>
"""
out['08-Refreshment-Flex-6x3ft']=doc(72,36,rf,title='Refreshments')

# ================= 4x2 distance banners =================
def dist(k):
    lime=(k=='5K');bg='#C8F31D' if lime else '#0b3a26';fg='#0b3a26' if lime else '#C8F31D';sub='#0b3a26' if lime else '#F2E9D2'
    art='line_dog' if lime else 'line_cat'
    n=k[:-1]
    return f"""
<div style="position:absolute;inset:0;background:{bg}"></div>
{pawsvg(250,6,70,-14,.10,fg)}
<div style="position:absolute;right:14px;top:18px;width:204px;height:204px;border-radius:50%;background:#F2E9D2"></div>
<img src="assets/{art}.svg" style="position:absolute;right:{20 if lime else 36}px;top:{40 if lime else 30}px;width:{190 if lime else 160}px">
<div class="an" style="position:absolute;left:18px;top:6px;font-size:146px;line-height:1.0;color:{fg}"><span class="it">{n}</span></div>
<div class="an" style="position:absolute;left:22px;top:154px;font-size:42px;line-height:1;letter-spacing:.07em;color:{sub}">Kilometres</div>
<div style="position:absolute;left:24px;bottom:16px;font-weight:800;font-size:10.5px;letter-spacing:.26em;color:{sub}">RUN FUREVER · 20 DEC 2026</div>
"""
out['09-5K-Banner-4x2ft']=doc(48,24,dist('5K'),title='5K Banner')
out['10-10K-Banner-4x2ft']=doc(48,24,dist('10K'),title='10K Banner')

meta={}
for k,(h,W,H) in out.items():
    open(f'{k}.html','w').write(h);meta[k]=(W,H)
json.dump(meta,open('meta.json','w'))
