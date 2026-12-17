exec(open('build11.py').read())
fw4=f"""
<div style="position:absolute;inset:0;background:#013b1d"></div>
<img src="assets/finisher_art_3x.jpg" style="position:absolute;left:0;top:0;width:960px;height:960px;object-fit:cover;object-position:50% 50%">
<div class="an" style="position:absolute;left:210px;width:540px;top:70px;text-align:center;font-size:150px;line-height:1;color:var(--cream);letter-spacing:.01em;text-shadow:6px 7px 0 #06241a"><span class="it">Finisher</span></div>
<div style="position:absolute;left:210px;width:540px;top:238px;text-align:center;font-weight:800;font-size:19px;letter-spacing:.32em;color:var(--lime);padding-left:.32em">YOUR RUN. THEIR LIFE.</div>
"""
out['02D-Finisher-Wall-8x8ft-clean']=doc(96,96,fw4,title='Finisher Wall')
meta={}
for k,(h,Wx,Hx) in out.items():
    open(f'{k}.html','w').write(h);meta[k]=(Wx,Hx)
json.dump(meta,open('meta.json','w'))
fw5=f"""
<div style="position:absolute;inset:0;background:#013b1d"></div>
<img src="assets/finisher_art_esrgan.jpg" style="position:absolute;left:0;top:0;width:960px;height:720px">
<div class="an" style="position:absolute;left:230px;width:500px;top:44px;text-align:center;font-size:136px;line-height:1;color:var(--cream);letter-spacing:.01em;text-shadow:5px 6px 0 #06241a"><span class="it">Finisher</span></div>
<div style="position:absolute;left:230px;width:500px;top:186px;text-align:center;font-weight:800;font-size:17px;letter-spacing:.32em;color:var(--lime);padding-left:.32em">YOUR RUN. THEIR LIFE.</div>
"""
out['02E-Finisher-Wall-8x6ft-clean']=doc(96,72,fw5,title='Finisher Wall')
meta={}
for k,(h,Wx,Hx) in out.items():
    open(f'{k}.html','w').write(h);meta[k]=(Wx,Hx)
json.dump(meta,open('meta.json','w'))
