import sys,base64
art,ext=sys.argv[1],sys.argv[2]
F='../fonts/'
css="""@font-face{font-family:Roz;src:url(%sRozhaOne-Regular.ttf)}@font-face{font-family:Ami;src:url(%sAmita-Bold.ttf)}@font-face{font-family:Tiro;src:url(%sTiroDevanagariSanskrit-Regular.ttf)}@font-face{font-family:Pin;src:url(%sPinyonScript-Regular.ttf)}@font-face{font-family:Cor;font-weight:300 700;src:url(%sCormorantGaramond.ttf)}@font-face{font-family:Cor;font-style:italic;font-weight:300 700;src:url(%sCormorantGaramond-Italic.ttf)}
@page{size:5.25in 7.25in;margin:0}*{margin:0;box-sizing:border-box}html,body{width:504px;height:696px;overflow:hidden;-webkit-print-color-adjust:exact}
.c{width:1575px;height:2175px;position:absolute;left:0;top:0;transform:scale(.32);transform-origin:0 0;background-size:100%% 100%%}
.t{position:absolute;left:0;width:1575px;text-align:center;white-space:nowrap;line-height:1}
.n{font-family:Pin}.d{font-family:Tiro}.s{font-feature-settings:'lnum';font-family:Cor;font-weight:600;letter-spacing:.2em;text-indent:.2em;text-transform:uppercase}.i{font-family:Cor;font-style:italic;font-weight:500}.b{font-family:Cor;font-weight:600}
.r{display:flex;justify-content:center;align-items:center;gap:30px}.r u{display:block;width:2px;height:92px;background:currentColor;opacity:.55}"""%((F,)*6)
def t(y,size,cls,txt,color,extra=''):return f'<div class="t {cls}" style="top:{y}px;font-size:{size}px;color:{color};{extra}">{txt}</div>'
def orn(y,c,w=210):return f'<svg class="t" style="top:{y}px;height:30px" viewBox="0 0 1575 30"><g fill="none" stroke="{c}" stroke-width="2.4"><path d="M{787-w} 15H{787-34}M{787+34} 15H{787+w}"/><path fill="{c}" stroke="none" d="M787 2q11 10 0 26q-11-16 0-26M783 27q-20-1-25-17q17 1 25 17M791 27q20-1 25-17q-17 1-25 17"/><circle cx="{787-w}" cy="15" r="3.5" fill="{c}"/><circle cx="{787+w}" cy="15" r="3.5" fill="{c}"/></g></svg>'
def date(y,a,b,m,z,c,sc=1):
    k=f'font-size:{34*sc}px;width:{250*sc}px;letter-spacing:.14em;text-indent:.14em'
    return f'<div class="t r" style="top:{y}px;color:{c}"><span class="s" style="{k};text-align:right">{a}</span><u></u><span style="font:500 {112*sc}px Cor;font-feature-settings:\'lnum\';line-height:.8;text-align:center;width:{130*sc}px">{b}</span><u></u><span class="s" style="{k};text-align:left">{m}</span></div>'+t(y+116*sc,max(31,33*sc),'s',z,c)
R,G='#8f3324','#a8692a'
haldi=t(372,38,'d','॥ श्री गणेशाय नमः ॥',G)+t(436,184,'','हल्दी',R,'font-family:Ami;line-height:1.35')+t(700,38,'s','The Haldi Ceremony',G)+orn(766,G)+t(826,43,'i','A morning of turmeric, marigolds and blessings for',R)+t(898,138,'n','Meera <span style="font-size:.72em">&amp;</span> Aarav',R)+date(1086,'Friday','12','February','2027 &nbsp;·&nbsp; 10 in the morning',R)+t(1290,46,'b','The Courtyard, Jal Bagh, Udaipur',R)+t(1356,39,'i','Dress in shades of yellow',G)
I,W='#33315f','#fff1d8'
sangeet=t(345,35,'s','An evening of',I)+t(388,172,'','संगीत',"#7c2f55",'font-family:Roz;line-height:1.3')+t(628,34,'s','Music &amp; Dance',I)+orn(686,'#a8743a',170)+t(740,41,'i','to celebrate',I)+t(800,100,'n','Meera <span style="font-size:.72em">&amp;</span> Aarav',"#7c2f55")
sangeet+=t(1092,48,'b','Friday, 12 February 2027',W,'font-feature-settings:"lnum"')+t(1150,41,'i','7 in the evening, by the lake at Jal Bagh, Udaipur',W)
M,O='#8a3040','#a06c2e'
vivah=t(336,40,'d','॥ श्री गणेशाय नमः ॥',O)+t(396,84,'d','शुभ विवाह',M,'line-height:1.3')+t(530,41,'i','Together with their families',M)+t(592,156,'n','Meera',M)+t(742,60,'i','weds',O)+t(794,156,'n','Aarav',M)+orn(972,O)+date(1026,'Saturday','13','February','2027 &nbsp;·&nbsp; 6 in the evening',M,.86)+t(1186,46,'b','Jal Bagh, Udaipur',M)
B,D='#6f2833','#8a6230'
def ln(y,c,w):return f'<div class="t r" style="top:{y}px"><i style="display:block;width:{w}px;height:2px;background:{c}"></i></div>'
def dt(y,day,mo,d,yr,tm,B,D):
    cap='font-size:37px;width:240px;letter-spacing:.16em;text-indent:.16em'
    return t(y,33,'s',day,D)+f'<div class="t r" style="top:{y+46}px;color:{B}"><span class="s" style="{cap};text-align:right">{mo}</span><u style="height:78px"></u><span style="font:500 104px Cor;font-feature-settings:\'lnum\';line-height:.8;width:120px;text-align:center">{d}</span><u style="height:78px"></u><span class="s" style="{cap};text-align:left;text-indent:0">{yr}</span></div>'+t(y+146,43,'i',tm,D)
def names(y,sz,B,D,w='weds'):return t(y,sz,'n','Meera',B)+t(y+sz*.98,54,'i',w,D)+t(y+sz*1.34,sz,'n','Aarav',B)
mandap=t(306,38,'d','॥ श्री गणेशाय नमः ॥',D)+t(394,34,'s','Together with their families',D)+t(444,42,'i','invite you to celebrate the wedding of',B)+names(528,144,B,D)+orn(886,D,150)+dt(936,'Saturday','February','13','2027','6 in the evening',B,D)+t(1144,44,'b','Jal Bagh, Udaipur',B)
couple=t(330,38,'d','॥ श्री गणेशाय नमः ॥',D)+t(424,34,'s','Together with their families',D)+t(476,42,'i','invite you to celebrate the wedding of',B)+names(566,150,B,D,'and')+orn(938,D,150)+dt(992,'Saturday','February','13','2027','6 in the evening',B,D)+t(1200,44,'b','Jal Bagh, Udaipur',B)
B2,D2='#7d3420','#94611c'
mhaldi=t(372,38,'d','॥ श्री गणेशाय नमः ॥',D2)+t(436,190,'','हल्दी',B2,'font-family:Ami;line-height:1.35')+t(712,34,'s','The Haldi Ceremony',D2)+orn(778,D2,150)+t(846,43,'i','for our dearest',B2)+t(916,124,'n','Meera <span style="font-size:.72em">&amp;</span> Aarav',B2)+dt(1110,'Friday','February','12','2027','10 in the morning',B2,D2)+t(1326,44,'b','The Courtyard, Jal Bagh, Udaipur',B2)
B3,D3='#4a3560','#805a35'
msangeet=t(338,38,'s','An evening of',D3)+t(384,178,'','संगीत',B3,'font-family:Roz;line-height:1.35')+t(626,34,'s','Music &amp; Dance',D3)+orn(704,D3,150)+t(768,43,'i','to celebrate',B3)+t(836,120,'n','Meera <span style="font-size:.72em">&amp;</span> Aarav',B3)+dt(1018,'Friday','February','12','2027','7 in the evening',B3,'#6e4a35')+t(1222,44,'b','By the lake, Jal Bagh, Udaipur',B3)
S={'haldi':haldi,'sangeet':sangeet,'vivah':vivah} if art and not ext.startswith('-m') else {}
M2={'m-mandap':mandap,'m-couple':couple,'m-haldi':mhaldi,'m-sangeet':msangeet}
if sys.argv[3:]:S=M2
for n,h in S.items():
    open(f'{n}.html','w').write(f'<!doctype html><meta charset=utf-8><style>{css}</style><div style="position:relative;width:504px;height:695.5px;overflow:hidden"><div class=c style="background-image:url({art}/{n}{ext})">{h}</div></div>')
