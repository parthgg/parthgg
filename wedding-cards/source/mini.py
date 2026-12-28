from motif import *
import sys
which,S,out=sys.argv[1],float(sys.argv[2]),sys.argv[3];c=787
MU=('#c07a35','#d99a4a','#efc27c');MY=('#cf9a3c','#e5b95f','#f6dc9c')
CR=('#d9bd94','#f3e4c8','#fffaf0');BL=('#c98a80','#e6b8a8','#fbe8dc');RO=('#a8545c','#cc868a','#f0c6bf')
def rose(A,x,y,r,p,sq=.95):
    R=A.R;p=[H(q) for q in p];o=R.random()*6
    for k,(rr,n,z) in enumerate(((.62,7,.50),(.45,6,.44),(.29,5,.35),(.14,3,.25))):
        for i in range(n):
            t=o+k*.6+i*2*math.pi/n+R.normal(0,.08);X,Y=x+math.cos(t)*r*rr,y+math.sin(t)*r*rr*sq;a=math.degrees(t)+90
            P=tf(cr([(0,-z*.92),(z*.45,-z*.88),(z*.95,-z*.25),(z*.72,z*.5),(0,z*.72),(-z*.72,z*.5),(-z*.95,-z*.25),(-z*.45,-z*.88)],True,5),X,Y,r,a)
            q=(x+math.cos(t)*r*(rr-z*.55),y+math.sin(t)*r*(rr-z*.55)*sq);e=(x+math.cos(t)*r*(rr+z*.8),y+math.sin(t)*r*(rr+z*.8)*sq)
            A.wash([P],p[0] if k>1 else mix(p[0],p[1],.35),p[2] if k<2 else mix(p[1],p[2],.6),g=(q,e),edge=.55,ew=max(2,r*.07),wob=1,mott=.25)
    for i in range(3):A.line(cr([(x-r*.10+i*r*.05,y-r*.03),(x+i*r*.03,y+r*(.09-.05*i)),(x+r*.11-i*r*.02,y-r*.03)],n=5),max(1,r*.025),p[0]*.8,.6)
OL=('#75835f','#a3ab83');OD=('#5f7058','#8d9b76')
def sprig(A,x,y,L,r,n=9,w=.16,col=OL,bend=20,budc=None):
    M=[];a=math.radians(r-90);X,Y=x,y
    for i in range(n+1):M.append((X,Y));a+=math.radians(bend/n);X+=math.cos(a)*L/n;Y+=math.sin(a)*L/n
    A.line(M,max(1.4,L*.008),'#7b7752',.9,.3)
    for i in range(1,n+1):
        p,q=M[i-1],M[i];d=math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))+90;l=L*.27*(1-.45*i/n)
        for s in(-1,1):leaf(A,*q,l,l*w*1.2,d+s*(44+A.R.normal(0,6)),*(col if A.R.random()<.6 else OD),'#dcdcb4')
        if budc and i%2==0:A.dot(q[0]+A.R.normal(0,L*.05),q[1]+A.R.normal(0,L*.05),L*.022,budc[0],c2=budc[2],edge=.4)
    leaf(A,*M[-1],L*.16,L*.026,d,*col,'#dcdcb4')
def cluster(A,x,y,r,fl,d=1):
    for a in np.linspace(0,330,9):leaf(A,x+math.cos(math.radians(a))*r*.8,y+math.sin(math.radians(a))*r*.7,r*1.15,r*.3,a+90+A.R.normal(0,12),*(OL if A.R.random()<.5 else OD),'#dcdcb4')
    for u,v,s,p in fl:rose(A,x+u*r*d,y+v*r,r*s,p)
def bract(A,x,y,r,rot,dark):
    k=mix(H('#b04f73'),H('#cf7f94'),A.R.random()*.9)*(.93 if dark else 1)
    for i in range(3):
        a=rot+i*120+A.R.normal(0,8);leaf(A,x,y,r,r*.62,a,np.clip(k*1.12,0,1),k*.93,'#8f3e5c',edge=.6)
    A.dot(x,y,r*.1,'#fff3d8',edge=.3,wob=.2)
def boug(A,P,w,n,r=26):
    M=cr(P,n=16);A.line(M,4,'#7d6a50',.9,.3);R=A.R;it=[]
    for i in range(n):
        f=R.random()**1.0;q=M[int(f*(len(M)-1))];s=w*(1-.72*f);it.append((q[0]+R.normal(0,s*.5),q[1]+R.normal(0,s*.5)))
    for x,y in it[:n//2]:leaf(A,x,y,r*1.9,r*.58,R.random()*360,*(OL if R.random()<.5 else OD),'#dcdcb4')
    for i,(x,y) in enumerate(it):bract(A,x,y,r*(.75+R.random()*.4),R.random()*360,i<n*.4)
def samai(A,x,y,s):
    """standing brass lamp, base y, height s"""
    h=[(.17,0),(.17,.025),(.12,.05),(.07,.08),(.035,.13),(.03,.2),(.055,.225),(.028,.25),(.025,.36),(.05,.385),(.025,.41),(.022,.52)];up=[(.02,.55),(.018,.70)]
    A.bloom(x,y,s*.3,s*.04,'#7a5636',.4)
    def body(pr):
        P=np.array([(x+w*s,y-v*s) for w,v in pr]+[(x-w*s,y-v*s) for w,v in pr[::-1]]);A.wash([P],'#e7c680','#96683a',g=((x-s*.05,y),(x+s*.07,y)),edge=.6,ew=3,wob=.4)
    body(h);body(up);body([(.03,.80),(.045,.83),(.02,.87),(.028,.89),(.008,.94),(.002,.99)]);body([(.018,.70),(.02,.80)])
    for v,w in((.52,.19),(.72,.135)):
        Y=y-v*s;A.bloom(x,Y-s*.05,w*s*1.5,s*.14,'#ffdf9e',.55)
        A.wash([cr([(x-w*s,Y-s*.012),(x,Y-s*.004),(x+w*s,Y-s*.012),(x+w*s*.62,Y+s*.032),(x,Y+s*.045),(x-w*s*.62,Y+s*.032)],True,7)],'#e2bd74','#8f6236',g=((x-w*s*.6,Y),(x+w*s,Y)),edge=.6,ew=3,wob=.4)
        for u in(-.93,-.47,0,.47,.93):
            X=x+u*w*s;A.wash([cr([(X,Y-s*.012),(X+s*.009,Y-s*.028),(X,Y-s*.062),(X-s*.009,Y-s*.028)],True,6)],'#fff2c0','#ec9c46',g=((X,Y-s*.02),(X,Y-s*.06)),edge=.15,wob=.2)
def goldarch(A,top,a,h,n,fade=None,w=4.5):
    f=np.ones((A.H,A.W),np.float32)
    if fade:yy=np.linspace(0,A.h,A.H)[:,None];f=f*np.clip((fade[1]-yy)/(fade[1]-fade[0]),0,1).astype(np.float32)
    k=a/600;N=[(-600,500),(-520,318),(-372,186),(-196,104)];o=[]
    for p,q in zip(N[:-1],N[1:]):
        p,q=np.array(p,float),np.array(q,float);v=q-p;L=np.linalg.norm(v);m=np.array([v[1],-v[0]])/L;u=np.linspace(0,1,16,endpoint=False)[:,None];o.append(p+v*u+m*np.sin(u*math.pi)**.85*L*.27)
    o.append(bz((-196,104),(-120,34),(-44,62),(0,-26),24));H2=np.vstack(o)*[k,1];H2=np.vstack([H2,(H2*[-1,1])[::-1][1:]])+[c,top+26]
    P=np.vstack([np.linspace((c-a,2150),(c-a,top+532),40),H2,np.linspace((c+a,top+532),(c+a,2150),40)])
    A.gold(P,w,clip=f)
def petals(A,n,box,avoid,cols=('#e3a9a0','#d98d8d')):
    k=0
    while k<n:
        x,y=box[0]+A.R.random()*(box[2]-box[0]),box[1]+A.R.random()*(box[3]-box[1])
        if avoid[0]<x<avoid[2] and avoid[1]<y<avoid[3]:continue
        leaf(A,x,y,17+A.R.random()*9,7,A.R.random()*360,*cols);k+=1
def curtain(A,x,d,y0,yt,y1,w):
    """tied drape hanging from beam; x=pillar side, d=direction to open centre"""
    P=np.vstack([bz((x,y0),(x,yt-90),(x-d*4,yt-20),(x,yt)),bz((x,yt),(x-d*2,yt+60),(x-d*6,y1-40),(x-d*8,y1)),[(x+d*w*.34,y1)],bz((x+d*w*.34,y1),(x+d*w*.30,y1-90),(x+d*w*.16,yt+40),(x+d*w*.13,yt)),bz((x+d*w*.13,yt),(x+d*w*.5,yt-70),(x+d*w*.95,y0+110),(x+d*w,y0))])
    A.wash([P],'#f7e0cf','#dba996',g=((x+d*w*.7,y0),(x,y1)),edge=.45,ew=6,mott=.3)
    for u in np.linspace(.12,.88,7):A.line(np.vstack([bz((x+d*w*u,y0),(x+d*w*u*.95,y0+110),(x+d*w*(.02+u*.35),yt-60),(x+d*w*u*.13,yt),9),bz((x+d*w*u*.13,yt),(x+d*w*u*.16,yt+50),(x+d*w*u*.3,y1-80),(x+d*w*u*.34,y1),7)[1:]]),1.7,'#b97f6f',.45,.4)
    A.gold([(x-d*3,yt),(x+d*w*.07,yt+5),(x+d*w*.14,yt)],8)
IV='#f8f1e3'
if which=='mandap':
    A=Art(1575,2175,S,51,IV);A.field([(0,'#f8f1e3'),(.55,'#f8f0e1'),(.70,'#f4e2cb'),(.77,'#ecd3b8'),(.82,'#efdfc8'),(1,'#ead3b8')],.07)
    st=dict(hi='#f3e0c8',sh='#dcbfa2',ln='#b8967a',ac='#d8b89c',gl='#e9cba6')
    hills(A,1610,90,'#e6d2ba','#efdcc5',1.7,bot=1660)
    for d in(-1,1):
        pavilion(A,c+d*560,1650,190,105,st,4,3,inner='#c9a98f');pavilion(A,c+d*405,1650,130,74,st,3,1,inner='#c9a98f')
        for x,h in((475,120),(690,150),(335,80)):tree(A,c+d*x,1652,h,h*.8,('#b9b594','#c9c4a2','#dcd5b4'),n=70,trunk='#b79c84')
    A.bloom(c,1600,1500,190,'#f8ecd9',.42)
    y0=int(1652*S);n=int(110*S);ref=cv2.GaussianBlur(A.img[y0-n:y0][::-1].copy(),(0,0),sigmaX=5*S,sigmaY=3*S);f=np.linspace(.6,0,n,dtype=np.float32)[:,None,None];A.img[y0:y0+n]=A.img[y0:y0+n]*(1-f)+ref*f
    ripples(A,1660,1800,'#fff7e6',40,.55)
    # terrace
    A.wash([np.array([(-20,1822),(1595,1822),(1595,2200),(-20,2200)])],'#f1dfc6','#dcbd9c',g=((0,1822),(0,2175)),edge=.3,wob=.8);A.line([(-20,1822),(c,1822),(1595,1822)],2.4,'#b98f6c',.6,0)
    for i in range(-9,10):A.line([(c+i*95,1824),(c+i*150,1990),(c+i*215,2185)],1.4,'#c39c7a',.35,0)
    for y in(1868,1940,2050):A.line([(-20,y),(c,y),(1595,y)],1.4,'#c39c7a',.35,0)
    A.bloom(c,1985,520,60,'#a57c58',.45)
    w=350;gd=dict(a='#eed3a0',b='#b98a55')
    # back pillars + inner glow
    A.bloom(c,1700,300,230,'#fdf0d6',.55)
    for d in(-1,1):
        A.wash([rect(c+d*235-10,1430,c+d*235+10,1900)],gd['a'],gd['b'],g=((c+d*235-10,0),(c+d*235+14,0)),edge=.4,wob=.4)
        curtain(A,c+d*240,-d,1420,1690,1895,92)
    # platform
    for y,k,h in((1960,440,30),(1928,415,32),(1896,390,32)):
        A.wash([rect(c-k,y,c+k,y+h)],'#f3dfc2','#cfa67e',g=((c-k,y),(c+k,y+h)),edge=.45,wob=.6);A.gold([(c-k,y+3),(c,y+3),(c+k,y+3)],2.2)
    # rug, seats, fire
    A.wash([np.array([(c-150,1896),(c+150,1896),(c+120,1872),(c-120,1872)])],'#c98a82','#b46a68',edge=.4)
    for d in(-1,1):
        A.wash([rect(c+d*112-52,1846,c+d*112+52,1882)],'#fbeee0','#e2bda7',g=((0,1846),(0,1882)),edge=.5);A.gold([(c+d*112-52,1868),(c+d*112,1868),(c+d*112+52,1868)],3)
    A.wash([np.array([(c-34,1862),(c+34,1862),(c+25,1892),(c-25,1892)])],'#d9ac62','#9b6b3d',edge=.5);A.bloom(c,1835,80,75,'#ffdf9e',.7)
    for x,h in((-12,36),(0,56),(12,34)):A.wash([cr([(c+x,1862),(c+x+9,1862-h*.35),(c+x,1862-h),(c+x-9,1862-h*.35)],True,6)],'#fff0bd','#e99848',g=((0,1862),(0,1862-h)),edge=.15)
    # front pillars
    for d in(-1,1):
        X=c+d*w;pr=[(26,0),(26,18),(19,26),(17,60),(23,70),(17,80),(15,200),(21,212),(15,224),(15,340),(22,352),(17,366),(20,420),(29,440),(29,462)]
        P=np.array([(X+p,1898-q) for p,q in pr]+[(X-p,1898-q) for p,q in pr[::-1]]);A.wash([P],gd['a'],gd['b'],g=((X-20,0),(X+26,0)),edge=.5,wob=.5);A.loop(P,1.5,'#8f673d',.55,.5)
        for q in range(92,335,12):
            if not 205<q<230:A.line([(X-14,1898-q),(X,1893-q),(X+14,1898-q)],1.3,'#94693d',.5,0)
        curtain(A,X-d*20,-d,1436,1700,1895,118)
    # beam & crown
    A.wash([rect(c-w-50,1392,c+w+50,1440)],'#f0d6a6','#c0925b',g=((c-w,1392),(c+w,1440)),edge=.5,wob=.5)
    for i in range(27):
        X=c-w-34+i*(2*w+68)/26;draw_petal(A,X,1432,30,9,0,'#f9e8c4','#cf9f62','#94693d',veins=1,lw=1)
    for y in(1392,1440):A.gold([(c-w-54,y),(c,y),(c+w+54,y)],4)
    t=np.linspace(-1,1,60);k=np.abs(np.sin((t+1)*math.pi*5.5))*7;cw=np.vstack([np.c_[c+t*250,1390-(np.cos(t*math.pi/2)**.8*92+k)],[(c+250,1390),(c-250,1390)]]);A.wash([cw],'#f3dcb0','#c4965e',g=((c,1290),(c,1395)),edge=.5,wob=.5);A.loop(cw,1.6,'#94693d',.6,.4)
    A.gold(np.c_[c+t*215,1390-(np.cos(t*math.pi/2)**.8*68)],2.4);lotus(A,c,1376,42,dict(b='#fbeccb',t='#c99a5c',bt='#b98850',ln='#8f673d',s='#b98850'))
    for X,z in((c-w,30),(c+w,30),(c,34)):
        Y=1390 if X!=c else 1296;A.wash([cr(np.array([(-.5,0),(.5,0),(.62,-.5),(.3,-.9),(.1,-1.15),(0,-1.6),(-.1,-1.15),(-.3,-.9),(-.62,-.5)])*z+[X,Y],True,6)],'#f0d49a','#a97842',g=((X-z*.4,0),(X+z*.6,0)),edge=.6,wob=.3)
    # restrained garlands
    swag(A,(c-w+30,1448),(c,1446),66,11,MY,MU,False);swag(A,(c,1446),(c+w-30,1448),66,11,MU,MY,False)
    for d in(-1,1):
        for x,l in((w-34,215),(w-62,150)):strand(A,c+d*x,1446,1446+l,9.5,1,end='bell',p=BLUSH)
    for x,l in((-120,62),(0,96),(120,62)):strand(A,c+x,1446,1446+l,7,9,end='bell')
    for d in(-1,1):
        cluster(A,c+d*w,1412,34,[(-.7,.3,.62,BL),(.7,.25,.6,CR),(0,-.1,.8,CR)],d);cluster(A,c+d*(w+6),1908,52,[(-.9,.35,.62,BL),(.9,.4,.66,CR),(-.35,-.35,.62,CR),(.45,-.4,.6,BL),(0,.4,.8,CR)],d)
        samai(A,c+d*530,2010,330)
        diya(A,c+d*445,2060,28)
    goldarch(A,112,640,520,5,(1450,1800))
    # corner florals
    for d in(-1,1):
        X=lambda x:c+d*(787-x)
        for a,L,x,y in((112,310,60,70),(140,300,40,120),(168,280,20,150),(95,240,120,30)):sprig(A,X(x),y,L,-d*a if d>0 else a,9,col=OL,bend=-18*-d if d<0 else 18,budc=BL)
        rose(A,X(150),95,74,CR);rose(A,X(48),190,70,BL);rose(A,X(62),70,92,BL)
    petals(A,14,(120,2020,1455,2130),(0,0,0,0))
if which=='couple':
    A=Art(1575,2175,S,64,IV);A.field([(0,'#f8f1e3'),(.50,'#f8efde'),(.60,'#f8dfbd'),(.685,'#f3c39c'),(.70,'#e9c4ab'),(.80,'#d9bdb0'),(1,'#c9a99c')],.045)
    A.bloom(1120,1360,430,260,'#ffe3ae',.6);A.wash([ell(1120,1372,37,37)],'#fff4d2','#ffdca0',edge=.1)
    hills(A,1488,190,'#c6a3a4','#e6bda6',.6,bot=1500);hills(A,1493,120,'#ad8d98','#d6ab9e',3.1,bot=1500)
    st=dict(hi='#fbe5c8',sh='#d3a283',ln='#94695a',ac='#c99478',gl='#f3c27c')
    for d in(-1,1):pavilion(A,1090+d*150,1500,100,62,st,3,1,inner='#8a645c')
    T=pavilion(A,1090,1500,250,72,st,7,0,inner='#8a645c');pavilion(A,1090,T+4,110,42,st,3,1,inner='#8a645c')
    for x in(1006,1174):tree(A,x,T+4,52,60,('#7f8768','#98a07a','#b8b88c'),n=40)
    for x,h in((330,46),(395,38),(470,50),(1330,50),(1400,42)):tree(A,x,1500,h,h*1.6,('#a08d80','#b19c88','#c9b295'),n=30,trunk='#9c8070')
    y0=int(1500*S);n=int(200*S);ref=cv2.GaussianBlur(A.img[y0-n:y0][::-1].copy(),(0,0),sigmaX=6*S,sigmaY=3*S);f=np.linspace(.7,.1,n,dtype=np.float32)[:,None,None];A.img[y0:y0+n]=A.img[y0:y0+n]*(1-f)+ref*f
    A.bloom(1120,1620,60,170,'#ffe2a6',.6);ripples(A,1508,1790,'#fff0d2',60,.5);ripples(A,1520,1790,'#a98290',26,.28)
    # balustrade
    y=1800;A.wash([rect(-20,y,1595,2200)],'#f3e1cb','#d3ad92',g=((0,y),(0,2175)),edge=.2,wob=.6)
    for i in range(17):
        X=-10+i*99;D=archdoor(X,y+52,y+225,40,46,3);A.wash([D],'#cfa593','#dcb79d',g=((X,y+50),(X,y+225)),edge=.45,wob=.5);A.loop(D,1.8,'#a47860',.6,.4)
        for u in(-26,-9,9,26):
            for v in range(4):A.line(cr([(X+u-9,y+110+v*30),(X+u,y+95+v*30),(X+u+9,y+110+v*30),(X+u,y+125+v*30),(X+u-9,y+110+v*30)],n=4),3.4,'#f3e1cb',.95,0)
    A.wash([rect(-20,y-22,1595,y+20)],'#fcefdd','#dcbb9e',g=((0,y-22),(0,y+20)),edge=.5,wob=.6);A.line([(-20,y+22),(c,y+22),(1595,y+22)],2.6,'#a47860',.6,0)
    A.wash([rect(-20,y+226,1595,2200)],'#f5e4ce','#dcbb9f',g=((0,y+226),(0,2175)),edge=.4,wob=.6)
    # couple, from behind
    ox,oy=c-20,2200;F=lambda P:np.array(P,float)*1.12+[ox,oy];C=lambda P,n=9:F(cr(P,True,n));L=lambda P,n=8:F(cr(P,n=n))
    A.bloom(ox+20,2110,460,130,'#9c7566',.35)
    ink='#6b4438'
    A.wash([C([(-128,-520),(-60,-520),(-54,-478),(-44,-440),(-94,-425),(-144,-440),(-134,-478)])],'#c08a69','#9c6749',g=(F([(-130,0)])[0],F([(-50,0)])[0]),edge=.4)
    for d in(-1,1):A.wash([C([(-94+d*54,-546),(-94+d*65,-548),(-94+d*63,-522),(-94+d*54,-514)],6)],'#c08a69',edge=.5)
    G=[(-128,-462),(-94,-456),(-58,-462),(-20,-446),(34,-424),(62,-390),(76,-320),(84,-220),(92,-100),(98,10),(-276,10),(-272,-100),(-268,-220),(-258,-320),(-246,-390),(-214,-426),(-166,-446)]
    P=C(G);A.wash([P],'#f8ecd6','#cfb08e',g=(F([(-180,-440)])[0],F([(90,-40)])[0]),edge=.4,ew=12,mott=.3);A.loop(P,2.2,ink,.65)
    cl=A.fullmask([P])
    for j in range(13):
        for i in range(11):
            x,yv=F([(-262+i*36+(j%2)*18,-420+j*34)])[0]
            for a in(-32,0,32):leaf(A,x,yv,15,3.4,a,'#c39a62','#dcb987',clip=cl)
            A.dot(x,yv+3,2,'#b98a52',wob=.1,clip=cl)
    A.line(L([(-94,-452),(-93,-300),(-95,-140),(-94,8)]),2,ink,.4,.2)
    A.line(L([(-208,-404),(-224,-300),(-220,-160),(-226,5)]),2.4,ink,.5,.3);A.line(L([(28,-404),(42,-300),(40,-160),(46,5)]),2.4,ink,.5,.3)
    q=C([(-134,-478),(-94,-468),(-54,-478),(-50,-452),(-94,-444),(-138,-452)]);A.wash([q],'#f3dfbd','#c79e6c',edge=.5);A.gold(L([(-136,-463),(-94,-455),(-52,-463)]),3)
    # hair + turban
    A.wash([C([(-148,-560),(-40,-560),(-44,-512),(-64,-496),(-94,-492),(-124,-496),(-144,-512)])],'#4a332c','#33231f',edge=.3)
    tail=C([(-112,-560),(-76,-560),(-66,-500),(-58,-420),(-52,-330),(-50,-262),(-84,-256),(-118,-264),(-116,-340),(-114,-420),(-114,-500)]);A.wash([tail],'#c4727a','#a04f5b',g=(F([(-94,-560)])[0],F([(-84,-256)])[0]),edge=.5,ew=6);A.loop(tail,1.8,'#73303f',.6)
    for u in(-.6,-.2,.2,.6):A.line(L([(-94+u*17,-548),(-91+u*24,-450),(-86+u*28,-350),(-84+u*30,-270)]),1.6,'#7d3645',.45,.3)
    for v in(0,8):A.gold(L([(-117,-276-v),(-84,-268-v),(-51,-274-v)]),3)
    T=C([(-158,-556),(-164,-592),(-148,-632),(-114,-656),(-76,-656),(-40,-634),(-24,-594),(-30,-556),(-60,-540),(-94,-536),(-128,-540)]);A.wash([T],'#d58c8f','#a5525f',g=(F([(-130,-650)])[0],F([(-40,-545)])[0]),edge=.5,ew=9);A.loop(T,2.2,'#73303f',.65)
    for i in range(6):
        A.line(L([(-160+i*1.5,-566-i*13),(-120+i*3,-566-i*8),(-92,-548-i*3)]),2,'#7d3645',.5,.4);A.line(L([(-28-i*1.5,-566-i*13),(-68-i*3,-572-i*8),(-96,-552-i*3)]),2,'#7d3645',.5,.4)
    for i in range(3):A.gold(L([(-150+i*8,-606-i*16),(-94,-588-i*20),(-38-i*8,-606-i*16)]),2)
    # bride: veiled head leaning on his shoulder
    A.wash([C([(30,-478),(84,-478),(88,-440),(98,-412),(60,-396),(18,-416),(28,-440)])],'#c8926f','#a8724f',g=(F([(28,0)])[0],F([(96,0)])[0]),edge=.4)
    B=[(16,-424),(54,-404),(100,-422),(134,-408),(172,-384),(200,-342),(214,-280),(232,-190),(262,-90),(312,14),(4,14),(6,-90),(4,-190),(-2,-280),(-4,-350),(0,-400)]
    P=C(B);A.wash([P],'#e6aaa4','#b4606a',g=(F([(20,-540)])[0],F([(220,-30)])[0]),edge=.45,ew=12,mott=.4);A.loop(P,2.4,'#7d3645',.65);cl=A.fullmask([P])
    for a in([(52,-440),(40,-330),(34,-180),(28,5)],[(74,-436),(82,-320),(84,-170),(92,5)],[(94,-430),(126,-330),(142,-180),(160,5)],[(108,-424),(160,-330),(186,-190),(224,5)],[(24,-430),(14,-330),(16,-180),(10,-60)]):
        A.line(L(a),7,'#96454f',.25,.7,clip=cl);A.line(L(a),1.8,'#7d3645',.5,.5,clip=cl)
    A.gold(L([(2,-408),(18,-413),(54,-393),(98,-411),(128,-401)]),8,clip=cl);A.gold(L([(4,-396),(20,-402),(54,-382),(98,-400),(124,-392)]),2.2,clip=cl)
    E=L([(118,-416),(140,-406),(172,-384),(196,-346),(210,-280),(228,-190),(256,-90),(300,14)],12)
    for off,wd in((-12,9),(-25,2.4),(-33,2)):A.gold(E+[off,abs(off)*.18],wd,clip=cl)
    for z in resamp(E+[-19,3],13):A.dot(*z,2.5,'#fbe2ae',wob=.1,clip=cl)
    for j in range(13):
        for i in range(9):
            x,yv=F([(-6+i*40+(j%2)*20,-520+j*40)])[0]
            for a in range(4):A.dot(x+4.6*math.cos(a*1.571),yv+4.6*math.sin(a*1.571),2.5,'#efc98a',.9,wob=.1,clip=cl)
    hd=C([(2,-524),(12,-558),(44,-574),(78,-566),(102,-538),(105,-502),(92,-468),(58,-454),(24,-464),(4,-492)]);A.wash([hd],'#5b3d33','#35231f',g=(F([(20,-570)])[0],F([(90,-460)])[0]),edge=.35,ew=8)
    A.wash([C([(103,-516),(111,-514),(109,-494),(101,-490)],5)],'#c08a69',edge=.4)
    for u in np.linspace(-46,46,11):A.line(L([(52+u*.25,-572),(53+u*.95,-530),(56+u*.35,-478)]),1.5,'#a07a62',.4,.6)
    X,Y=F([(57,-474)])[0];A.wash([ell(X,Y,37,34)],'#573a31','#33211d',edge=.5)
    for k in range(3):A.line(cr([(X-28+k*7,Y+4),(X-4+k*4,Y-22+k*9),(X+27-k*5,Y+2),(X+k*2,Y+22-k*6)],n=6),1.5,'#a07a62',.5,.5)
    for i in range(15):
        t=i*2*math.pi/15;mogra(A,X+45*math.cos(t),Y+42*math.sin(t),12.5)
    rose(A,X+42,Y-22,19,RO)
    e=F([(107,-488)])[0];A.gold([e,e+[0,9]],2.4);A.wash([cr([e+[0,8],e+[10,20],e+[11,27],e+[-11,27],e+[-10,20]],True,5)],'#e9c679','#a87a3a',edge=.5)
    for z in(-8,0,8):A.dot(e[0]+z,e[1]+31,2.6,'#e9c679')
    goldarch(A,120,600,430,3,(1330,1520))
    # one lantern, one bougainvillea branch, few petals
    lantern(A,120,0,330,150,('#fbe3ae','#d99a5c'))
    boug(A,[(1600,40),(1480,90),(1400,170),(1330,190)],95,46);boug(A,[(1600,120),(1530,260),(1500,400),(1455,540)],90,58)
    boug(A,[(-30,2200),(50,2080),(100,1960),(95,1830)],90,44)
    petals(A,8,(1250,620,1500,1300),(0,0,1,1),('#cf7f94','#b9587a'))
if which=='haldi':
    A=Art(1575,2175,S,71,IV);A.field([(0,'#faf2df'),(.6,'#faf0da'),(.82,'#f6dfb2'),(1,'#efc98f')],.1)
    cx,cy=c,1975;q=.25
    for R,n,l,w,c1,c2 in((520,34,110,40,'#fdf0d0','#dfa65a'),(395,26,110,40,'#fff6e4','#d58d78')):
        for i in range(n):
            t=2*math.pi*i/n;P=tf(petal(l,w)+[0,-(R-l)],0,0,1,math.degrees(t))*[1,q]+[cx,cy];A.wash([P],c1,c2,a=.85,edge=.6,ew=4)
        A.gold(ell(cx,cy,R+6,(R+6)*q,0,140),1.8,closed=True)
    A.bloom(cx,2010,330,55,'#8a5a30',.4);urli(A,cx,1820,470);R=A.R
    for x,y in sorted([(cx+(R.random()-.5)*350,1818+(R.random()-.5)*42) for _ in range(30)],key=lambda z:z[1]):marigold(A,x,y,19+R.random()*8,(MU,MY,CR)[R.integers(3)],.65)
    lotus(A,cx,1828,88,BLUSH)
    for i in range(20):
        t=math.pi*(i+.5)/20;marigold(A,cx-math.cos(t)*196,1826+math.sin(t)*32,18+R.random()*5,(MU,MY,MY,CR)[i%4],.72)
    goldarch(A,120,610,430,3,(1500,1800))
    for d in(-1,1):
        for x,y1,r,k in((84,740,20,0),(140,540,13,9),(192,380,17,1)):strand(A,c+d*(787-x),0,y1,r,k,end='bell' if k==9 else 'lotus',p=BLUSH)
        X=c+d*787
        for a,L in((118,300),(142,330),(165,260)):sprig(A,X-d*20,10,L,-d*a if d>0 else a,8,.2,OL,18*d)
    petals(A,16,(150,1500,1425,1730),(480,1500,1100,1760),('#e9b45f','#d98f4a'))
if which=='sangeet':
    A=Art(1575,2175,S,83,IV);A.field([(0,'#f3ecea'),(.5,'#f3e9e6'),(.68,'#dfcbd3'),(.80,'#b7a3bd'),(1,'#7f7ba2')],.09)
    A.wash([ell(c,1470,150,150,0,120)],'#fffaf0','#f6e3d2',g=((c,1320),(c,1620)),edge=.15,ew=18,wob=.5);A.gold(ell(c,1470,164,164,0,120),1.8,closed=True)
    st=dict(hi='#f0dcdc',sh='#c3a3b6',ln='#8c6f8c',ac='#bd99ac',gl='#fbdca0')
    hills(A,1716,90,'#ad9ab8','#cdb4c4',2.1,bot=1730)
    for d in(-1,1):
        pavilion(A,c+d*215,1725,170,84,st,4,1,inner='#7a6488');cypress(A,c+d*335,1727,120,34,('#7c7f98','#a3a3b0'));cypress(A,c+d*385,1727,86,28,('#7c7f98','#a3a3b0'))
    T=pavilion(A,c,1725,250,100,st,5,0,inner='#7a6488');pavilion(A,c,T+5,160,62,st,3,3,inner='#7a6488')
    y0=int(1726*S);n=int(180*S);ref=cv2.GaussianBlur(A.img[y0-n:y0][::-1].copy(),(0,0),sigmaX=6*S,sigmaY=3*S);f=np.linspace(.6,.05,n,dtype=np.float32)[:,None,None];A.img[y0:y0+n]=A.img[y0:y0+n]*(1-f)+ref*f
    ripples(A,1735,1960,'#fbeee6',50,.5)
    A.wash([rect(-20,1985,1595,2200)],'#f3e2da','#c9a9b4',g=((0,1985),(0,2175)),edge=.4,wob=.6);A.gold([(-20,2003),(c,2003),(1595,2003)],2.6)
    A.bloom(1215,2050,300,34,'#6a4a68',.45);tabla(A,1320,2060,235,('#b06a66','#7c3d50'),.5,.42,.8);tabla(A,1118,2060,205,('#6b8a9a','#46597e'),.42,.36,.98)
    diya(A,985,2064,40);rose(A,1218,2052,27,CR);rose(A,1252,2060,22,BL)
    peacock(A,360,2050,390,-1,(50,56),9,('#a9b58c','#cfa764','#5a919a','#3c4a76'),('#5b8da2','#3d5288'))
    goldarch(A,120,600,430,3,(1500,1760))
    for x,y,s in((92,410,120),(210,250,82)):lantern(A,x,0,y,s,('#fbe6b8','#cf9a8c'))
    for x,y1,r in((1500,620,13),(1440,460,12),(1385,330,11)):strand(A,x,0,y1,r,9,end='lotus',p=DUSK)
A.save(out)
