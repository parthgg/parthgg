import os
H = '''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:Anton;src:url(fonts/Anton.ttf)}
@font-face{font-family:Mont;font-weight:500;src:url(../fonts/mont2.ttf)}
@font-face{font-family:Mont;font-weight:800;src:url(../fonts/mont4.ttf)}
@font-face{font-family:Mont;font-weight:900;src:url(../fonts/mont5.ttf)}
:root{--ink:#0b3a26;--lime:#C8F31D;--cream:#F2E9D2;--deep:#06241a}
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1350px;background:var(--deep)}
.pg{position:relative;width:1080px;height:1350px;overflow:hidden;font-family:Mont;color:var(--cream);background:linear-gradient(180deg,#0b3a26 0%%,#06241a 100%%)}
.ph{position:absolute;left:0;top:0;width:1080px;height:%(PH)dpx;display:grid;gap:8px;background:var(--deep);overflow:hidden}
.ph img{width:100%%;height:100%%;min-width:0;min-height:0;object-fit:cover;display:block}
.an{font-family:Anton;text-transform:uppercase}
.tag{display:inline-block;background:var(--lime);color:var(--deep);font-weight:900;font-size:19px;letter-spacing:.22em;padding:9px 16px 9px 20px;border-radius:7px;transform:skewX(-9deg)}
.h1{font-size:%(FS)dpx;line-height:.98}
.h2{font-size:%(FS)dpx;line-height:.98;color:var(--lime);transform:skewX(-9deg);transform-origin:left}
.sub{font-weight:500;font-size:27px;line-height:1.4;color:rgba(242,233,210,.85);margin-top:18px}
.ft{position:absolute;left:62px;right:62px;bottom:44px;display:flex;justify-content:space-between;align-items:center;font-weight:800;font-size:17px;letter-spacing:.2em;color:rgba(242,233,210,.6)}
.dots{display:flex;gap:7px}.dots i{width:9px;height:9px;border-radius:5px;background:rgba(242,233,210,.25)}.dots i.on{width:30px;background:var(--lime)}
</style></head><body><div class="pg">
<div class="ph" style="grid-template-columns:%(COLS)s;grid-template-rows:%(ROWS)s">%(IMGS)s</div>
<img src="assets/RunFurever-3D-wordmark-transparent.png" style="position:absolute;right:58px;top:%(WMT)dpx;width:170px">
<div style="position:absolute;left:62px;top:%(TT)dpx;right:62px">
 <div class="tag">%(TAG)s</div>
 <div class="an h1" style="margin-top:20px">%(L1)s</div>
 <div class="an h2" style="margin-top:4px">%(L2)s</div>
 <div class="sub">%(SUB)s</div>
 %(EXTRA)s
</div>
<div class="ft"><div>%(LEFT)s</div><div class="dots">%(DOTS)s</div></div>
</div></body></html>'''

def img(n, pos='50% 50%', area=''):
    st = f'object-position:{pos};' + (f'grid-area:{area};' if area else '')
    return f'<img src="assets/carousel/c{n}.jpg" style="{st}">'

S = [
 dict(imgs=[img(23,'50% 22%')], tag='RUN FUREVER 2026 · THE RECAP', l1='We ran.', l2='They won.',
      sub='20.12.2026 · Leisure Valley, Chandigarh', left='SWIPE TO RELIVE IT &rarr;'),
 dict(imgs=[img(1676,'50% 62%')], tag='05:30 AM', l1='Still dark.', l2='Already here.',
      sub='Chandigarh woke up early, for the ones who sleep on its streets.'),
 dict(imgs=[img(9,'50% 50%')], tag='THE WARM-UP', l1='Cold morning.', l2='Warm hearts.',
      sub='Arms up, music loud, and not one sleepy face in the crowd.'),
 dict(imgs=[img(28,'50% 45%')], tag='THE START LINE', l1='Lined up', l2='for them.',
      sub='5K and 10K, every step for the strays of our city.'),
 dict(imgs=[img(44,'50% 58%')], tag='THE WHY', l1='This is', l2='why.',
      sub='Every stray deserves a safer tomorrow.'),
 dict(imgs=[img(105,'50% 30%'),img(923,'50% 30%'),img(1042,'50% 35%')], cols='1fr 1fr 1fr', tag='ON THE COURSE',
      l1='Every km,', l2='a reason.', sub='Young, old, first-timers, regulars. All in.'),
 dict(imgs=[img(47,'50% 60%')], tag='THE GRIND', l1='Through', l2='the fog.',
      sub='Tree-lined roads, misty air and pure grit.'),
 dict(imgs=[img(478,'50% 62%')], tag='THE FINISH', l1='Finish line', l2='feels.',
      sub='That moment you cross the arch and the cheers hit you.'),
 dict(imgs=[img(426,'50% 30%'),img(697,'50% 30%'),img(893,'50% 40%'),img(502,'50% 55%')],
      cols='1fr 1fr', rows='1fr 1fr', tag='AFTER THE RUN', l1='Medals, mascots', l2='& mad fun.',
      sub='Push-up battles, panda hugs and a lot of shiny bronze.'),
 dict(imgs=[img(650,'50% 55%')], tag='FROM ALL OF US', l1='Thank you,', l2='Chandigarh.',
      sub='Your run. Their life. See you next year.', left='PHOTOS LIVE · LINK IN BIO', extra=True),
]

LOGOS = ['ScottEdil-original-transparent.png','MaxProtein-logo-only-transparent.png','GluconD-original-transparent-LOWRES.png',
 'Flipn-original-transparent-LOWRES.png','MikoLife-GREEN-transparent.png','Aminobae-original-green-transparent.png',
 'Bonn-transparent.png','ColorKastle-transparent.png','ChandigarhMedia-transparent.png','SheFoundation-transparent.png']

os.makedirs('out/carousel', exist_ok=True)
for k, s in enumerate(S, 1):
    PH = 830
    extra = ''
    if s.get('extra'):
        PH = 700
        cells = ''.join(f'<div style="background:#fff;border-radius:8px;height:62px;display:flex;align-items:center;justify-content:center;padding:8px"><img src="assets/{l}" style="max-width:100%;max-height:46px;object-fit:contain"></div>' for l in LOGOS)
        extra = f'<div style="display:grid;grid-template-columns:repeat(5,1fr);gap:10px;margin-top:26px">{cells}</div>'
    FS = 96
    d = dict(PH=PH, FS=FS, COLS=s.get('cols', 'minmax(0,1fr)').replace('1fr','minmax(0,1fr)').replace('minmax(0,minmax(0,1fr))','minmax(0,1fr)'), ROWS=s.get('rows', '1fr').replace('1fr','minmax(0,1fr)'), IMGS=''.join(s['imgs']),
             WMT=PH + 46, TT=PH + 44, TAG=s['tag'], L1=s['l1'], L2=s['l2'], SUB=s['sub'], EXTRA=extra,
             LEFT=s.get('left', '@RUN.FUREVER'), DOTS=''.join(f'<i class="{"on" if i == k else ""}"></i>' for i in range(1, 11)))
    open(f'car{k:02d}.html', 'w').write(H % d)
print('ok')
