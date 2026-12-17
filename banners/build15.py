import os,json
exec("\n".join(open("build.py").read().split("\n")[:48]))
def face2(cx,cy,d,kind,rim):
    r=d/2;ears=''
    if kind=='cat':
        ears=f'<path d="M{cx-r*.86},{cy-r*.35} L{cx-r*.78},{cy-r*1.22} L{cx-r*.18},{cy-r*.88}Z M{cx+r*.86},{cy-r*.35} L{cx+r*.78},{cy-r*1.22} L{cx+r*.18},{cy-r*.88}Z" fill="{rim}"/>'
    elif kind=='dog':
        ears=f'<ellipse cx="{cx-r*.95}" cy="{cy-r*.3}" rx="{r*.3}" ry="{r*.55}" transform="rotate(18 {cx-r*.95} {cy-r*.3})" fill="{rim}"/><ellipse cx="{cx+r*.95}" cy="{cy-r*.3}" rx="{r*.3}" ry="{r*.55}" transform="rotate(-18 {cx+r*.95} {cy-r*.3})" fill="{rim}"/>'
    return f'{ears}<circle cx="{cx}" cy="{cy}" r="{r}" fill="#FBF6E6" stroke="{rim}" stroke-width="3"/>'
Wd,Hd=960,720;cols,rows=20,11;d=38;gx=8;gy=8;y0=150
x0=(Wd-(cols*d+(cols-1)*gx))/2;fs='';n=0
for rr in range(rows):
    for cc in range(cols):
        k=['plain','plain','cat','plain','dog','plain','plain'][(rr*2+cc*3)%7]
        rim='#C8F31D' if (rr+cc)%2==0 else '#F2E9D2'
        fs+=face2(x0+cc*(d+gx)+d/2,y0+rr*(d+gy)+d/2,d,k,rim);n+=1
print('faces',n)
fw=f"""
<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 25%,#17603f 0%,#0b3a26 60%,#06241a 100%)"></div>
<div style="position:absolute;left:0;right:0;top:10px;text-align:center"><div style="font-weight:800;letter-spacing:.5em;font-size:14px;color:var(--cream);padding-left:.5em">RUN FUREVER</div>
<div class="an" style="font-size:78px;line-height:1.0;color:var(--lime)"><span class="it">Draw your face</span></div>
<div style="font-weight:800;letter-spacing:.26em;font-size:13px;color:var(--cream);margin-top:3px;padding-left:.26em">PICK A MARKER · PICK A FACE · MAKE IT YOURS</div></div>
<svg style="position:absolute;left:0;top:0" width="{Wd}" height="{Hd}" viewBox="0 0 {Wd} {Hd}">{fs}</svg>
<div style="position:absolute;left:0;right:0;bottom:0;height:52px;background:var(--cream);display:flex;align-items:center;justify-content:center;gap:28px">
 <div class="an" style="color:var(--ink);font-size:25px;letter-spacing:.06em">Your run. Their life.</div><div style="width:3px;height:26px;background:var(--ink)"></div>
 <div style="font-weight:800;font-size:14px;letter-spacing:.24em;color:var(--ink)">@RUN.FUREVER</div></div>"""
k='04D-Draw-Your-Face-Wall-8x6ft'
h,W,H=doc(96,72,fw,title='Draw Your Face')
open(k+'.html','w').write(h)
m=json.load(open('meta.json'));m[k]=[W,H];json.dump(m,open('meta.json','w'))
json.dump({k:[W,H]},open('/tmp/m3.json','w'))
