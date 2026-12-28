from wc import *
def petal(L,w,bend=0,n=14):
    a=bz((0,0),(w*1.25,-L*.22),(w*.62,-L*.80),(0,-L),n);b=a[::-1]*[-1,1]
    P=np.vstack([a,b[1:-1]]);P[:,0]+=bend*(P[:,1]/L)**2*L;return P
def draw_petal(A,x,y,L,w,r,cb,ct,ln,bend=0,veins=5,a=1,lw=1.3,clip=None):
    P=tf(petal(L,w,bend),x,y,1,r);ax=tf([(0,0),(0,-L)],x,y,1,r)
    A.wash([P],cb,ct,g=(ax[0]*.7+ax[1]*.3,ax[1]),a=a,edge=.45,ew=max(3,w*.22),wob=1,clip=clip)
    for i in range(veins):
        u=(i-(veins-1)/2)/((veins+1)/2);q=bz((u*w*.15,-L*.1),(u*w*.85,-L*.32),(u*w*.6,-L*.66),(u*w*.18,-L*.88),9);q[:,0]+=bend*(q[:,1]/L)**2*L
        A.line(tf(q,x,y,1,r),lw*.62,ln,.38,.8,.6,clip)
    A.loop(P,lw,ln,.75,1,clip)
PINK=dict(b='#fbeae2',t='#d9798a',bt='#c9607a',ln='#9c3f57',s='#8ea07a')
BLUSH=dict(b='#fff6ec',t='#eeb3aa',bt='#e39a98',ln='#b7626a',s='#93a583')
WHITE=dict(b='#fffaf0',t='#f1dcc8',bt='#ead0bb',ln='#b08a6c',s='#93a583')
RED=dict(b='#f3bfb0',t='#b8404f',bt='#a23248',ln='#6f1f33',s='#74865f')
DUSK=dict(b='#f6d9d6',t='#b8688e',bt='#94507f',ln='#5d2d58',s='#4f7a76')
def lotus(A,x,y,s,p=PINK,r=0,op=1.,clip=None):
    """side view, s = petal length, op = openness"""
    def pt(ang,L,w,b,t,bend=0): draw_petal(A,x+math.sin(math.radians(r))*0,y,s*L,s*w,r+ang*op,p[b],p[t],p['ln'],bend,clip=clip,lw=max(.8,s*.013))
    for a in(-104,104):pt(a,.62,.15,'s','s',-.12*np.sign(a))
    for a in(-42,42,-22,22,0):pt(a,1.02,.23,'t','bt')
    for a in(-86,86):pt(a,.95,.2,'b','t',-.16*np.sign(a))
    for a in(-64,64):pt(a,.98,.235,'b','t',-.08*np.sign(a))
    for a in(-40,40):pt(a,.95,.25,'b','t',-.04*np.sign(a))
    for a in(-18,18):pt(a,.9,.25,'b','t')
    pt(0,.8,.255,'b','t')
def bud(A,x,y,s,p=PINK,r=0,clip=None):
    for a in(-16,16):draw_petal(A,x,y,s*.95,s*.24,r+a,p['b'],p['bt'],p['ln'],veins=3,lw=max(.8,s*.014),clip=clip)
    draw_petal(A,x,y,s,s*.25,r,p['b'],p['t'],p['ln'],veins=5,lw=max(.8,s*.014),clip=clip)
    for a in(-24,24):draw_petal(A,x,y,s*.46,s*.13,r+a,p['s'],p['s'],'#4c5f45',veins=1,clip=clip)
def pad(A,x,y,rx,ry,c1='#a9bd96',c2='#5f8374',ln='#dfe6c6',r=0,clip=None):
    t=np.linspace(0,2*math.pi,72,endpoint=False);k=1+.035*np.sin(t*9+x)+.02*np.sin(t*5+y)
    P=tf(np.c_[rx*np.cos(t)*k,ry*np.sin(t)*k],x,y,1,r)
    A.wash([P],c1,c2,g=((x-rx*.4,y-ry),(x+rx*.4,y+ry)),edge=.5,ew=6,clip=clip,blend=.7)
    c=np.array([x,y-ry*.12])
    for i in range(15):
        q=P[int(i*72/15)];m=(c+q)/2+[0,-ry*.1];A.line(cr([c,m,c*.08+q*.92],n=6),1.5,ln,.55,.7,clip=clip)
    A.loop(P*.97+np.array([x,y])*.03,1.1,ln,.5,clip=clip)
def leaf(A,x,y,L,w,r,c1,c2,ln=None,clip=None,edge=.35):
    a=bz((0,0),(w,-L*.3),(w*.6,-L*.8),(0,-L),7);P=tf(np.vstack([a,a[::-1][1:-1]*[-1,1]]),x,y,1,r)
    A.wash([P],c1,c2,g=((x,y),tuple(tf([(0,-L)],x,y,1,r)[0])),edge=edge,ew=max(2,w*.3),wob=.8,clip=clip)
    if ln:A.line(tf([(0,-L*.05),(0,-L*.5),(0,-L*.9)],x,y,1,r),max(.7,w*.09),ln,.6,clip=clip)
def marigold(A,x,y,r,pal=('#c9641f','#e98f2c','#f6b84a'),sq=1):
    R=A.R;c=[H(q) for q in pal];A.wash([ell(x,y,r*.93,r*.93*sq)],c[0],edge=.4,wob=2)
    for k,(rr,n) in enumerate(((.80,15),(.60,12),(.40,9),(.20,5))):
        o=R.random()*6
        for i in range(n):
            t=o+i*2*math.pi/n+R.normal(0,.06);l=r*(.27+R.random()*.05);q=np.array([(0,-l*.55),(l*.42,-l*.5),(l*.62,l*.1),(l*.3,l*.55),(0,l*.38),(-l*.3,l*.55),(-l*.62,l*.1),(-l*.42,-l*.5)])
            P=cr(q,True,3)*1.15;P=tf(P,0,0,1,math.degrees(t)-90)*[1,sq]+[x+math.cos(t)*r*rr,y+math.sin(t)*r*rr*sq]
            cc=mix(mix(c[0],c[1],min(1,.35+k*.3)),c[2],max(0,k*.3-.05)+R.random()*.28);A.wash([P],np.clip(cc,0,1),edge=.75,ew=2.4,wob=.5,mott=.2)
    A.dot(x,y,r*.09,'#a8581d',.7)
ORANGE=('#c8622a','#e58a35','#f4b355');YELLOW=('#d99427','#f2b83f','#fbdc82');CREAM=('#dcc69a','#f3e5c2','#fffaf0')
def mogra(A,x,y,r):
    for i in range(6):
        t=i*math.pi/3+A.R.random()*.3;leaf(A,x,y,r*1.15,r*.62,math.degrees(t),'#ecdcb4','#fffdf6','#cbb68c',edge=.7)
    A.dot(x,y,r*.2,'#e9cf86')
def strand(A,x,y0,y1,r=20,kind=0,sway=0,end='lotus',p=BLUSH):
    R=A.R;A.line([(x,y0),(x+sway*.5,(y0+y1)/2),(x+sway,y1)],1.4,'#8b8455',.8,0)
    y=y0;i=0
    while y<y1-r:
        f=(y-y0)/(y1-y0);X=x+sway*f;k=(i+kind)%7
        if kind==9: mogra(A,X,y,r*.72);st=r*1.0
        elif k==3:
            for d in(-1,1):leaf(A,X,y-r*.3,r*1.5,r*.4,d*118,'#7d9468','#a9b984','#e6e6bd')
            mogra(A,X,y,r*.7);st=r*1.35
        else: marigold(A,X,y,r*(.92+R.random()*.14),ORANGE if (i//7+kind)%2==0 else YELLOW,.93);st=r*1.62
        y+=st;i+=1
    if end=='lotus':bud(A,x+sway,y1-r*.4,r*2.5,p,180)
    elif end=='bell':
        X=x+sway;Y=y1-r*.3;P=cr([(X-3,Y),(X+3,Y),(X+r*.5,Y+r*.5),(X+r*.6,Y+r*1.2),(X+r*.95,Y+r*1.6),(X-r*.95,Y+r*1.6),(X-r*.6,Y+r*1.2),(X-r*.5,Y+r*.5)],True,5)
        A.wash([P],'#c4933f','#eccb84',g=((X-r,Y),(X+r*.6,Y)),edge=.7);A.dot(X,Y+r*1.8,r*.24,'#b27f35')
def banana(A,P,w,c=('#7f9a72','#a9b98a','#5f8476'),rib='#e9e3b4',split=.5,clip=None):
    """P = midrib control points base->tip"""
    M=cr(P,n=12);T=np.gradient(M,axis=0);N=np.c_[-T[:,1],T[:,0]]/(np.linalg.norm(T,axis=1)[:,None]+1e-6);T/=np.linalg.norm(T,axis=1)[:,None]+1e-6
    n=len(M);t=np.linspace(0,1,n);pw=w*np.sin(math.pi*np.clip(t*.95+.05,0,1))**.62*(1-.55*t**4);R=A.R
    for sd in(-1,1):
        i=2
        while i<n-1:
            j=min(i+R.integers(2,5),n-1);sw=.42*w;gap=R.random()<split
            e=[M[k]+N[k]*sd*pw[k]+T[k]*sw*(1-t[k]*.6) for k in range(i,j+1)]
            if gap:e[-1]=e[-1]*.86+M[j]*.14-T[j]*w*.05
            Q=np.vstack([M[i:j+1],np.array(e)[::-1]]);c1,c2=H(c[0]),H(c[1 if sd>0 else 2]);v=R.random()*.35
            A.wash([Q],mix(c1,c2,v),mix(c2,c1,v*.5),g=(M[i],e[0]),edge=.3,ew=4,wob=1.4,clip=clip)
            for k in range(i,j+1):
                for f in(0,.5):
                    if k+f>j:continue
                    a=M[k]*(1-f)+M[min(k+1,n-1)]*f;b=e[k-i]*(1-f)+e[min(k-i+1,j-i)]*f
                    A.line(cr([a,(a*.5+b*.5)+T[k]*-w*.04,b*.97+a*.03],n=5),1.05,rib,.42,.5,clip=clip)
            i=j
    A.line(M,max(3,w*.075),rib,.95,.5,clip=clip)
def cusp(cx,by,a,h,n=4,nf=9):
    """multifoil arch from (cx-a,by) up to apex (cx,by-h) back down to right"""
    t=np.linspace(0,1,80);E=np.c_[-a*np.cos(t*math.pi/2)**.85,-h*np.sin(t*math.pi/2)**.95*.93]
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(E,axis=0),axis=1))];nd=[np.array([np.interp(q*d[-1],d,E[:,0]),np.interp(q*d[-1],d,E[:,1])]) for q in np.linspace(0,1,n+1)*(1-.5/(n+.9))/1]
    out=[]
    for p,q in zip(nd[:-1],nd[1:]):
        c=q-p;L=np.linalg.norm(c);m=np.array([c[1],-c[0]])/L
        u=np.linspace(0,1,nf,endpoint=False)[:,None];out.append(p+c*u+m*np.sin(u*math.pi)**.8*L*.36)
    q=nd[-1];out.append(bz(q,(q[0]*.95,-h*.97),(q[0]*.28,-h*.95),(0,-h*1.04),nf))
    L=np.vstack(out);return np.vstack([L,(L*[-1,1])[::-1][1:]])+[cx,by]
def archdoor(cx,top,bot,a,h,n=4): # closed polygon
    C=cusp(cx,top+h,a,h,n);return np.vstack([[(cx-a,bot)],np.linspace((cx-a,bot),(cx-a,top+h),10),C,np.linspace((cx+a,top+h),(cx+a,bot),10)])
def dome(A,cx,by,w,c,hh=None,ribs=5):
    h=hh or w*.86;k=w/2
    a=np.vstack([bz((k*.82,0),(k*1.22,-h*.22),(k*1.0,-h*.62),(k*.38,-h*.80),12),bz((k*.38,-h*.80),(k*.14,-h*.88),(k*.05,-h*.94),(0,-h),6)[1:]])
    P=np.vstack([a,a[::-1][1:]*[-1,1]])+[cx,by];A.wash([P],c['hi'],c['sh'],g=((cx-k*.5,by-h*.6),(cx+k*.9,by-h*.1)),edge=.4,ew=5,wob=.8)
    for i in range(ribs):
        u=(i-(ribs-1)/2)/(ribs/2);q=a*[u*.92,1]+[cx,by];A.line(q,max(.8,w*.009),c['ln'],.45,.3,.4)
    A.loop(P,max(.9,w*.01),c['ln'],.65,.8)
    for i in range(int(7)):
        u=(i-3)/3.3;leaf(A,cx+u*k*.82,by+1,h*.17,k*.13,u*8,c['ac'],c['hi'])
    y=by-h
    A.gold([(cx,y+2),(cx,y-h*.34)],max(1.5,w*.018))
    for f,r in((.05,.045),(.14,.032),(.21,.02)):A.dot(cx,y-h*f,max(1.6,w*r),'#c99b4c')
def pavilion(A,cx,by,w,h,c,n=3,domes=1,inner='#6d4a55',plinth=.12):
    """columned arcade w/ eave and dome(s); by = ground"""
    p=h*plinth;x0,x1=cx-w/2,cx+w/2;lw=max(.8,w*.004)
    A.wash([rect(x0-w*.03,by-p,x1+w*.03,by)],c['hi'],c['sh'],g=((x0,by),(x1,by)),edge=.4,wob=.8)
    A.line([(x0-w*.03,by-p),(cx,by-p),(x1+w*.03,by-p)],lw*1.4,c['ln'],.6,0)
    A.wash([rect(x0,by-h,x1,by-p)],c['hi'],c['sh'],g=((x0,by-h),(x1,by)),edge=.4,wob=.8)
    bw=w/n
    for i in range(n):
        X=x0+bw*(i+.5);D=archdoor(X,by-h*.86,by-p,bw*.37,min(bw*.5,h*.34),3)
        A.wash([D],inner,c.get('gl',inner),g=((X,by-h*.86),(X,by-p)),edge=.3,wob=.5);A.loop(D,lw*1.3,'#d9b26a',.9,.5)
        A.loop(archdoor(X,by-h*.91,by-p,bw*.44,min(bw*.55,h*.37),3),lw,c['ln'],.4,.5)
    e=h*.09;A.wash([np.array([(x0-w*.05,by-h+e*.6),(x0,by-h-e*.4),(x1,by-h-e*.4),(x1+w*.05,by-h+e*.6)])],c['ac'],c['sh'],g=((x0,by),(x1,by)),edge=.5,wob=.6)
    k=max(9,int(w/9))
    for i in range(k):
        X=x0-w*.045+(w*1.09)*(i+.5)/k;A.dot(X,by-h+e*.85,w*.45/k,c['hi'],edge=.4,wob=.2)
    A.wash([rect(x0+w*.02,by-h-e*1.5,x1-w*.02,by-h-e*.35)],c['hi'],c['sh'],g=((x0,by),(x1,by)),edge=.4,wob=.6)
    for i in range(k):
        X=x0+w*.02+w*.96*(i+.5)/k;leaf(A,X,by-h-e*1.35,e*.7,w*.36/k,0,c['ac'],c['hi'])
    T=by-h-e*1.5
    if domes==1:
        dw=w*.62 if n<=3 else w*.4;A.wash([rect(cx-dw*.42,T-e*.7,cx+dw*.42,T+1)],c['hi'],c['sh'],g=((x0,by),(x1,by)),wob=.5);dome(A,cx,T-e*.6,dw,c)
    elif domes==3:
        for d in(-1,1):dome(A,cx+d*w*.36,T,w*.2,c,ribs=3)
        A.wash([rect(cx-w*.17,T-e*1.0,cx+w*.17,T+1)],c['hi'],c['sh'],g=((x0,by),(x1,by)),wob=.5);dome(A,cx,T-e*.9,w*.4,c)
    return T
def tree(A,x,by,h,w,c=('#5c7a62','#7f9b74','#b4c298'),fl=None,n=260,trunk='#8c6a58'):
    R=A.R;A.wash([cr([(x-w*.05,by),(x-w*.03,by-h*.3),(x-w*.10,by-h*.55),(x+w*.10,by-h*.55),(x+w*.035,by-h*.3),(x+w*.055,by)],True,6)],trunk,edge=.4)
    cy=by-h*.64;ry=h*.36;t=np.linspace(0,2*math.pi,160,endpoint=False);k=1+.045*np.abs(np.sin(t*6+x))+.03*np.sin(t*11)
    A.wash([np.c_[x+w/2*np.cos(t)*k,cy+ry*np.sin(t)*k]],c[0],c[1],edge=.3,ew=8,wob=3)
    for i in range(n):
        q=math.sqrt(R.random());u=R.random()*2*math.pi;X=x+w*.49*q*math.cos(u);Y=cy+ry*.97*q*math.sin(u);lit=np.clip(.5-(Y-cy)/ry*.4-(X-x)/w*.5+R.normal(0,.2),0,1)
        cc=mix(H(c[1]),H(c[2]),lit);l=w*.052*(.8+R.random()*.5);leaf(A,X,Y,l*1.5,l*.42,R.normal(0,60),cc*.93,cc,edge=.5)
        if fl and R.random()<.16:
            for z in range(5):A.dot(X+l*.42*math.cos(z*1.257),Y+l*.42*math.sin(z*1.257),l*.33,fl,edge=.4,wob=.2)
            A.dot(X,Y,l*.18,'#f3d58a',wob=.1)
def cypress(A,x,by,h,w,c=('#55756a','#86a187')):
    P=cr([(x,by-h),(x+w*.28,by-h*.7),(x+w*.5,by-h*.3),(x+w*.3,by-h*.06),(x,by-h*.04),(x-w*.3,by-h*.06),(x-w*.5,by-h*.3),(x-w*.28,by-h*.7)],True,8)
    A.wash([rect(x-w*.05,by-h*.07,x+w*.05,by)],'#8c6a58');A.wash([P],c[1],c[0],g=((x-w*.4,by-h),(x+w*.5,by)),edge=.4)
    for i in range(int(h/7)):
        f=A.R.random()**.8;y=by-h*.08-f*h*.82;X=x+(A.R.random()-.5)*w*.85*(1-f)**.7;leaf(A,X,y,w*.24,w*.05,A.R.normal(0,14),c[1],'#c2cda5')
def palm(A,x,by,h,lean=0,sc=1.,c=('#5f8272','#9db286'),trunk=('#a98a72','#7d5f53')):
    T=cr([(x,by),(x+lean*.25,by-h*.4),(x+lean,by-h)],n=14);n=len(T);w=h*.022*sc;g=np.linspace(1.35,.75,n)[:,None]*[[w,0]]
    A.wash([np.vstack([T+g,(T-g)[::-1]])],trunk[0],trunk[1],g=((x-w,by),(x+w,by)),edge=.4)
    for i in range(1,n,1):A.line([T[i]-g[i],T[i]+[0,w*.35],T[i]+g[i]],1.1,trunk[1],.5,.3)
    tx,ty=T[-1];L=h*.36*sc
    for a in(-158,150,-128,122,-100,96,-70,68,-38,40,-10,16):
        r=math.radians(a);tip=(tx+math.sin(r)*L,ty-math.cos(r)*L*.72+L*.22);M=cr([(tx,ty),(tx+math.sin(r)*L*.5,ty-math.cos(r)*L*.55-L*.16),tip],n=12)
        D=np.gradient(M,axis=0);m=len(M);v=A.R.random()
        for i in range(2,m):
            an=math.degrees(math.atan2(D[i][0],-D[i][1]));l=L*.27*math.sin(math.pi*(i/m*.86+.1))
            for d in(-1,1):leaf(A,M[i][0],M[i][1],l,l*.10,an+d*(48-14*i/m),mix(H(c[0]),H(c[1]),v),mix(H(c[0]),H(c[1]),min(1,v+.35)),edge=.2)
        A.line(M,1.8*sc,'#d3cf9d',.7)
def cow(A,x,y,s,fx=1,body=('#fffaf0','#e4cfc0'),ln='#8a5a4c',cloth=('#c65c58','#e8a04c')):
    """x,y = ground centre, s = height"""
    k=s/100;f=lambda P:tf(np.array(P,float)-[50,100],x,y,k,0,fx);C=lambda P,n=7:f(cr(P,True,n));lw=max(1,s*.0065)
    sh='#cdb3a6'
    far1=[(66,66),(70,76),(76,82),(75.5,90),(77.5,98.6),(71,98.6),(71.5,90),(69,83),(62,74)];far2=[(33,66),(38,76),(36,84),(38,92),(39,98.6),(33,98.6),(33,91),(31,84),(27,74)]
    for q in(far1,far2):A.wash([C(q)],sh,'#b99c92',edge=.4);A.loop(C(q),lw,ln,.6)
    A.line(f(cr([(15,42),(9,50),(8.5,62),(10,74)],n=8)),s*.016,'#e2cdbd',1,.3);A.line(f(cr([(15,42),(8.7,50),(7.6,62),(9.2,74)],n=8)),lw,ln,.6,.2)
    A.wash([C([(10,72),(12,80),(10.5,90),(8,84),(7.5,78)])],'#8d5a4a',edge=.5)
    B=[(76,17),(81,17.5),(85.5,23),(90,31),(95,39.5),(97.5,45),(96.2,49),(91.5,49.6),(86.5,47.4),(82.6,46.4),(82.4,52),(82.8,60),(80.6,67.5),(76.5,71),(73.6,76),(73.4,84),(72.4,92),(73.6,98.8),(66.4,98.8),(67,91),(66,84),(65.2,76),(61,73.6),(51,75.6),(40,74.6),(34.6,72.6),(33.4,78),(29,84),(29.4,92),(30.6,98.8),(23.4,98.8),(24,91),(21.4,84),(20,75),(14.6,64),(11.6,52),(13.4,42),(20,37),(32,38),(45,38.6),(52,36),(56,29.5),(61,27),(65,29.5),(68.5,28),(71.5,21.5)]
    P=C(B);a,b=f([(50,34),(50,92)]);A.wash([P],body[0],body[1],g=(a,b),edge=.32,ew=9)
    A.loop(P,lw*1.15,ln,.85)
    for i in range(4):A.line(f(cr([(79.6-i*2.1,46+i*1.5),(79.4-i*2.3,56+i),(76-i*2,66-i*.5)],n=6)),lw*.7,ln,.3)
    A.line(f(cr([(33.5,71.5),(35.5,64),(33,56)],n=6)),lw*.8,ln,.4);A.line(f(cr([(65.6,75),(63.5,68),(65,60)],n=6)),lw*.8,ln,.4)
    for q in([(66.4,95.4),(73,95.4),(73.8,99.2),(66,99.2)],[(23.4,95.4),(30.2,95.4),(31,99.2),(23,99.2)],[(71.2,95.4),(77,95.4),(77.8,99),(71,99)],[(33.2,95.4),(38.8,95.4),(39.4,99),(33,99)]):A.wash([f(q)],'#7b4f45',edge=.3,wob=.5)
    # saddle cloth
    Q=C([(33,38),(47,39.8),(58,37.8),(59,50),(57.5,61),(46,63.5),(34.5,61),(32.4,50)]);A.wash([Q],cloth[0],cloth[0],edge=.5)
    q2=C([(35.4,40),(47,42),(55.6,40.2),(56.4,50),(55.2,58.4),(46,60.6),(36.8,58.4),(35,50)]);A.gold(q2,lw*1.5,closed=True)
    X,Y=f([(46,50.5)])[0]
    for i in range(8):draw_petal(A,X,Y,s*.066,s*.02,i*45,'#fbe3b8',cloth[1],'#8f4437',veins=0,lw=lw*.6)
    A.dot(X,Y,s*.013,'#c99b4c')
    for u in np.linspace(35,57.4,11):
        z=f([(u,61+2.2*math.sin((u-35)/22.4*math.pi))])[0];A.line([z,z+[0,s*.018],z+[0,s*.034]],lw*1.3,'#d2a24e',1,.1);A.dot(z[0],z[1]+s*.038,s*.008,cloth[1])
    # henna dots
    for u,v in((19,46),(23,55),(27,45),(27,64),(64,42),(66,52),(69,62),(62,60)):
        X,Y=f([(u,v)])[0]
        for i in range(6):A.dot(X+s*.013*math.cos(i*1.047),Y+s*.013*math.sin(i*1.047),s*.0052,'#cf7d62',.8,wob=.1)
        A.dot(X,Y,s*.005,'#cf7d62',.9,wob=.1)
    # horns, ears
    for q in([(77,18),(71,15),(67.4,9.6),(67.6,2.6),(69.6,8.4),(73.4,12.4),(79,14.6)],[(77.6,18),(84,15.4),(88.4,10),(88.6,2.6),(86.2,8.2),(82.4,12),(76.4,14.4)]):A.wash([C(q)],'#b98c5a','#efd8a8',edge=.6);A.loop(C(q),lw*.8,ln,.7)
    e=C([(76,21.4),(70,20.4),(64,24),(60.6,30.4),(67,31),(74,27)]);A.wash([e],'#fbeee2','#e5a99b',edge=.5);A.loop(e,lw,ln,.8)
    e=C([(95.2,40.4),(97.6,45),(96,49),(91.6,49),(90.8,44)]);A.wash([e],'#e2a596',a=.75,edge=.4);A.dot(*f([(95.2,43.6)])[0],s*.006,'#8a4b43');A.line(f([(97,47),(94,47.4),(90.6,46)]),lw,ln,.7)
    e=C([(78.8,28.6),(82,26.2),(86,28.4),(87.6,31.4),(83.4,32),(80.2,31)]);A.wash([e],'#fffdf8',edge=.2,wob=.3);A.dot(*f([(83.2,29.2)])[0],s*.0125,'#3d2524',wob=.1);A.line(f(cr([(77.6,29.2),(82,25.8),(86.4,28),(88.8,32.4)],n=5)),lw*1.6,'#4a2a28',.95,.5);A.line(f(cr([(78.8,29),(83.4,32.6),(88,31.8)],n=5)),lw*.9,'#4a2a28',.8)
    # ornaments
    for d,cc,rr in((0,'#d2a24e',.0085),(2.6,cloth[0],.0075)):
        q=f(cr([(68.4-d,29+d),(71.6-d,42+d),(82.2,50+d*1.2)],n=8))
        for z in q[::1]:A.dot(z[0],z[1],s*rr,cc,wob=.1)
    z=f([(77,50.5)])[0];leaf(A,z[0],z[1],s*.05,s*.016,180,'#d2a24e','#f0cf8a');A.dot(*f([(82.6,21)])[0],s*.011,cloth[0]);
    for z in cr([(75.4,20),(81.5,20.6),(87,25.6)],n=5):A.dot(*f([z])[0],s*.006,'#d2a24e',wob=.1)
    for u in(66.6,24):A.gold(f([(u,90.6),(u+3,91.2),(u+6,90.6)]),s*.014)
def eye(A,x,y,s,r,pal):
    for (rx,ry,dy),c in zip(((1,1.32,0),(.74,.98,.12),(.52,.66,.22),(.27,.33,.32)),pal):
        q=tf([(0,dy*s)],x,y,1,r)[0];A.wash([ell(q[0],q[1],rx*s,ry*s,r,18)],c,edge=.45,ew=2.5,wob=.4)
EYES=('#8fae74','#d3a24c','#2f8f94','#23305f')
def peacock(A,x,y,s,fx=1,tail=None,nf=9,eyes=EYES,blue=('#2f7f9c','#26407c')):
    """x,y=feet. tail=end point offset (in units of s) of train"""
    f=lambda P:tf(P,x,y,s/100,0,fx);C=lambda P,n=7:f(cr(P,True,n));R=A.R;tx,ty=tail or (92,96);lw=max(1,s*.006)
    base=np.array([16,-38.]);F=[]
    for row,(L,m,sp) in enumerate(((1,nf,.36),(.82,nf-1,.32),(.63,nf-2,.27),(.45,nf-3,.2))):
        for i in range(m):
            u=(i/(m-1)-.5)*2;d=np.array([tx,ty])-base;n=np.array([-d[1],d[0]]);ln=L*(1-.1*u*u)
            tip=base+d*ln+n*u*sp*L*.62;mid=base+d*ln*.45+n*(u*sp*L*.36)+np.array([10,-16])*(ln);F.append((row,base,mid,tip))
    # soft train mass
    row0=[q for q in F if q[0]==0];lft=cr([base+[-3,-3],row0[0][2],row0[0][3]],n=10);rgt=cr([base+[3,3],row0[-1][2],row0[-1][3]],n=10)
    A.wash([f(np.vstack([lft,cr([q[3] for q in row0],n=4),rgt[::-1]]))],'#3f8a7d','#86a779',g=(f([base])[0],f([(tx,ty)])[0]),a=.86,edge=.2,ew=10,wob=3)
    for row,b,m,t in F:
        M=cr([b,m,t],n=14);D=np.gradient(M,axis=0)
        for i in range(4,len(M)-1):
            an=math.atan2(D[i][1],D[i][0]);l=(2.6+3.6*i/len(M))
            for d in(-1,1):
                q=M[i]+l*np.array([math.cos(an+d*.6),math.sin(an+d*.6)]);A.line(f([M[i],(M[i]+q)/2,q]),lw*.75,'#bccf97' if R.random()<.6 else '#2d6d6e',.55,.6)
        A.line(f(M),lw,'#e5d9a0',.7,.3)
    for row,b,m,t in F:
        d=t-m;eye(A,*f([t])[0],s*.034*(1-.13*row),math.degrees(math.atan2(d[1],d[0]*fx))+90 ,eyes)
    # legs
    for lx in(-2,5):
        A.line(f([(lx+2,-24),(lx+1,-12),(lx,0)]),s*.013,'#a9835a',1,.1)
        for d in(-5,-2,3):A.line(f([(lx,-1),(lx+d*.6,.4),(lx+d,1)]),s*.009,'#a9835a',1,.4)
    # wing/back
    B=[(-18,-88),(-14.5,-92.5),(-9.5,-92),(-7,-87.5),(-7.6,-80),(-8,-72),(-4,-62),(4,-54),(14,-48),(24,-40),(25,-33),(17,-26),(6,-21),(-5,-23),(-13,-31),(-17,-43),(-17.5,-56),(-15.5,-68),(-14,-78),(-15,-84)]
    P=C(B);A.wash([P],blue[0],blue[1],g=(f([(-18,-90)])[0],f([(6,-26)])[0]),edge=.45,ew=8);A.loop(P,lw,'#1c2c55',.6)
    for v in range(9):
        for u in range(5):
            X=-14.5+u*3.6+v*1.1*(v>3)*.7;Y=-66+v*4.4
            if cv2.pointPolygonTest(cr(B,True,4).astype(np.float32),(X,Y),True)>2.2:A.line(f(cr([(X-1.6,Y-1),(X,Y+1.4),(X+1.6,Y-1)],n=4)),lw*.8,'#9fd0cf',.6,.4)
    W=[(-1,-50),(8,-51),(20,-43),(31,-34),(26,-31),(15,-30),(4,-34),(-2,-42)];A.wash([C(W)],'#d8b98d','#a86f55',g=(f([(-1,-50)])[0],f([(30,-32)])[0]),edge=.5);A.loop(C(W),lw,'#6b3f38',.7)
    for i in range(4):A.line(f(cr([(2+i*2,-47+i*4),(12+i*2,-43+i*3.4),(25+i,-35+i*1.2)],n=6)),lw*.9,'#7a4a40',.6)
    # head
    A.wash([C([(-17.4,-89.6),(-24,-86.6),(-17,-85.6)],4)],'#d9b374',edge=.5,wob=.3)
    A.wash([C([(-17,-89.8),(-13.4,-91.4),(-10.6,-88.6),(-13,-86),(-16.4,-86)])],'#fbf3e2',edge=.2,wob=.3);A.dot(*f([(-13.8,-88.6)])[0],s*.0105,'#1b1d33',wob=.1)
    for a in(-34,-18,-2,14,30):
        q=np.array([-11,-92.])+12*np.array([math.sin(math.radians(a)),-math.cos(math.radians(a))]);A.line(f([(-11,-92),((-11+q[0])/2,(-92+q[1])/2),q]),lw*.8,'#2d5f74',.9,0);A.dot(*f([q])[0],s*.014,'#2f8f94',c2=None);A.dot(*f([q])[0],s*.006,'#d3a24c',wob=.1)
    for z in cr([(-15.2,-72),(-11,-69.5),(-6.6,-71)],n=5):A.dot(*f([z])[0],s*.009,'#dcb060',wob=.1)
def parrot(A,x,y,s,fx=1,c=('#8fae72','#5d8a68')):
    f=lambda P:tf(P,x,y,s/100,0,fx);C=lambda P,n=7:f(cr(P,True,n));lw=max(.9,s*.012)
    A.wash([C([(6,-22),(16,-6),(30,40),(26,42),(8,8),(0,-10)])],c[1],'#4f8390',edge=.5)
    P=C([(-14,-84),(-4,-92),(8,-88),(13,-76),(18,-58),(20,-36),(12,-14),(0,-6),(-12,-16),(-18,-36),(-17,-56),(-14,-68)]);A.wash([P],c[0],c[1],g=(f([(-16,-70)])[0],f([(18,-20)])[0]),edge=.5);A.loop(P,lw,'#3f5f47',.7)
    A.wash([C([(2,-60),(14,-54),(20,-34),(16,-6),(6,-22),(0,-42)])],c[1],'#3f7468',edge=.5)
    for i in range(3):A.line(f(cr([(4+i*2,-50+i*9),(10+i*2,-42+i*9),(16,-26+i*7)],n=5)),lw*.8,'#c9d8a5',.6)
    A.wash([C([(-13,-82),(-23,-79),(-22,-69),(-18,-66),(-13,-71)])],'#c8504a',edge=.5,wob=.3);A.dot(*f([(-7,-80)])[0],s*.03,'#fff6e2',wob=.1);A.dot(*f([(-7.4,-80)])[0],s*.017,'#2a2422',wob=.1)
    A.line(f(cr([(-13,-66),(-3,-64),(10,-70)],n=6)),s*.035,'#cf6a5c',.9,.3)
def urli(A,x,y,w):
    k=w/200;f=lambda P:np.array(P,float)*k+[x,y];C=lambda P,n=9:f(cr(P,True,n))
    P=C([(-96,0),(-90,22),(-70,48),(-40,60),(0,63),(40,60),(70,48),(90,22),(96,0),(50,8),(0,10),(-50,8)]);A.wash([P],'#e8bd68','#a86a2c',g=(tuple(f([(-60,0)])[0]),tuple(f([(70,60)])[0])),edge=.6,ew=8);A.loop(P,2*k+1,'#7c4a22',.7)
    A.wash([C([(-30,59),(30,59),(42,74),(-42,74)],5)],'#cf9a48','#96602a',edge=.5)
    A.wash([ell(x,y,100*k,24*k,0,70)],'#f2d08a','#b57a34',g=((x-90*k,y),(x+90*k,y)),edge=.6);A.wash([ell(x,y+1*k,91*k,19*k,0,70)],'#f6d98b','#e5a93f',edge=.6,ew=8)
    A.loop(ell(x,y,100*k,24*k,0,70),1.6*k+.6,'#7c4a22',.7)
    for i in range(19):
        a=math.pi*(i+.5)/19;X,Y=f([(-math.cos(a)*86,24+math.sin(a)*22)])[0];leaf(A,X,Y,13*k,4*k,0,'#f7dc9d','#fdf0cb','#a86a2c')
    for v in(14,49):A.gold(cr(f([(-91+ (v>20)*20,v),(-50,v+10),(0,v+13),(50,v+10),(91-(v>20)*20,v)]),n=9),2.4*k)
    for d in(-1,1):A.gold(cr(f([(d*95,4),(d*114,-2),(d*116,20),(d*96,20)]),n=8),6*k)
def swan(A,x,y,s,fx=1):
    f=lambda P:tf(P,x,y,s/100,0,fx);C=lambda P,n=7:f(cr(P,True,n))
    P=C([(-46,-70),(-40,-78),(-32,-74),(-31,-62),(-36,-48),(-34,-36),(-22,-30),(0,-36),(24,-40),(50,-52),(44,-26),(28,-6),(0,0),(-26,-4),(-44,-18),(-48,-36),(-43,-52),(-42,-62)]);A.wash([P],'#fffaf0','#e8cfc6',g=(f([(0,-60)])[0],f([(0,0)])[0]),edge=.4,ew=6);A.loop(P,s*.011+.5,'#97685e',.7)
    for i in range(4):A.line(f(cr([(-14+i*5,-24+i*3),(10+i*4,-22+i*4),(36,-32+i*6)],n=6)),s*.01,'#b98a7c',.6)
    A.wash([C([(-45,-71),(-57,-65),(-45,-65)],4)],'#dc9150',edge=.4);A.dot(*f([(-40,-71)])[0],s*.017,'#3d2524')

def catena(P,Q,sag,n=40):
    t=np.linspace(0,1,n);return np.c_[P[0]+(Q[0]-P[0])*t,P[1]+(Q[1]-P[1])*t+sag*4*t*(1-t)]
def resamp(L,st):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))];q=np.arange(0,d[-1],st);return np.c_[np.interp(q,d,L[:,0]),np.interp(q,d,L[:,1])]
def swag(A,P,Q,sag,r,pal=ORANGE,alt=None,leaves=True):
    for i,(x,y) in enumerate(resamp(catena(P,Q,sag),r*1.42)):
        if leaves and i%4==1:
            for d in(-1,1):leaf(A,x,y,r*1.75,r*.42,90+d*90+A.R.normal(0,14),'#7d9468','#a9b984','#e6e6bd')
        marigold(A,x,y,r*(.94+A.R.random()*.12),alt if alt and i%4==3 else pal,.95)
def lantern(A,x,y0,y,s,glass=('#f7d58c','#cf6f63')):
    A.gold([(x,y0),(x,y)],max(1.4,s*.02));C=lambda P,n=8:cr(np.array(P,float)*s+[x,y],True,n)
    A.bloom(x,y+s*.75,s*1.5,s*1.6,'#f9d08c',.42)
    A.wash([C([(-.05,0),(.05,0),(.3,.28),(-.3,.28)],4)],'#c3924a','#8d5f2c',edge=.6);P=C([(-.3,.28),(.3,.28),(.47,.62),(.38,.98),(.2,1.18),(-.2,1.18),(-.38,.98),(-.47,.62)])
    A.wash([P],glass[0],glass[1],g=((x,y+s*.72),(x+s*.45,y+s*1.25)),edge=.6)
    for u in(-.72,-.26,.26,.72):A.gold(cr([(x+u*.3*s,y+.28*s),(x+u*.47*s,y+.62*s),(x+u*.38*s,y+.98*s),(x+u*.2*s,y+1.18*s)],n=6),max(1.2,s*.02))
    for v,w in((.30,.31),(.62,.47),(1.17,.21)):A.gold([(x-w*s,y+v*s),(x,y+(v+.05)*s),(x+w*s,y+v*s)],max(1.6,s*.032))
    A.wash([C([(-.2,1.2),(.2,1.2),(.06,1.38),(-.06,1.38)],4)],'#c3924a','#8d5f2c',edge=.5)
    for d in(-.05,0,.05):A.line([(x+d*s*.4,y+1.38*s),(x+d*s,y+1.6*s),(x+d*1.4*s,y+1.8*s)],s*.035,'#c8636a',.95,.2)
def diya(A,x,y,s):
    A.bloom(x,y-s*.75,s*1.9,s*1.9,'#ffd58a',.6)
    C=lambda P,n=8:cr(np.array(P,float)*s+[x,y],True,n);A.wash([C([(-.62,-.32),(0,-.2),(.66,-.38),(.5,-.05),(.25,.1),(-.25,.1),(-.5,-.05)])],'#cf7f52','#8a4336',g=((x-s*.4,y-s*.3),(x+s*.5,y)),edge=.6)
    A.wash([ell(x,y-s*.3,s*.55,s*.12)],'#e9b04f',edge=.6);A.gold(cr([(x-s*.55,y-s*.17),(x,y-s*.03),(x+s*.55,y-s*.17)],n=6),s*.05)
    A.wash([C([(0,-.32),(.15,-.52),(.1,-.78),(0,-1.05),(-.1,-.78),(-.15,-.52)])],'#fff3c4','#f0913c',g=((x,y-s*.4),(x,y-s)),edge=.2)
def tabla(A,x,y,s,c=('#a5483f','#6d2740'),w=.5,top=.42,h=.86):
    C=lambda P,n=8:cr(np.array(P,float)*s+[x,y],True,n);P=C([(-top,-h),(top,-h),(w,-h*.55),(w*.86,-.08),(w*.5,0),(-w*.5,0),(-w*.86,-.08),(-w,-h*.55)],9)
    A.wash([P],c[0],c[1],g=((x-s*w*.5,y-s*h),(x+s*w,y)),edge=.55,ew=8);A.loop(P,s*.012+.5,'#4a1c2c',.7)
    n=9
    for i in range(n):
        u=(i-(n-1)/2)/((n-1)/2)*.94;v=min(.94,u+.13) if i%2 else max(-.94,u-.13);A.line(cr([(x+u*top*s,y-h*s),(x+(u+v)/2*w*1.02*s,y-h*.5*s),(x+v*w*.6*s,y-.03*s)],n=6),s*.022,'#ecd3a0',.95,.1)
    A.gold(cr([(x-w*.985*s,y-h*.5*s),(x,y-h*.36*s),(x+w*.985*s,y-h*.5*s)],n=10),s*.035)
    e=(x,y-h*s);A.wash([ell(*e,top*1.1*s,top*.34*s,0,60)],'#c9995a','#8d5c37',edge=.5);A.wash([ell(e[0],e[1]-s*.02,top*.98*s,top*.28*s,0,60)],'#fbeeda','#e6c9a6',edge=.5);A.wash([ell(e[0],e[1]-s*.02,top*.42*s,top*.12*s,0,40)],'#4a3550','#2a2440',edge=.3)
def jaal(A,clip,c1,c2,gold=None,st=130,lp=None,sc=.27,off=(0,0)):
    """diamond lattice with lotus in each cell, clipped"""
    for j in range(-1,int(A.h/(st*.62))+2):
        for i in range(-1,int(A.w/st)+2):
            x=i*st+(j%2)*st/2+off[0];y=j*st*.62+off[1];X,Y=int(np.clip(x*A.S,0,A.W-1)),int(np.clip(y*A.S,0,A.H-1))
            for d in(-1,1):
                a,b=(x,y-st*.31),(x+d*st/2,y+st*.31-st*.31+0);L=cr([(x,y-st*.62),(x+d*st*.19,y-st*.36),(x+d*st*.31,y-st*.26),(x+d*st*.5,y)],n=5)
                A.line(L,1.5,gold or c1,.6,.1,clip=clip)
            lotus(A,x,y+st*.12,st*sc,lp,clip=clip)
def hills(A,y,h,c1,c2,seed,clip=None,bot=None):
    x=np.linspace(-20,A.w+20,120);v=y-h*(.5+.32*np.sin(x/A.w*7+seed)+.18*np.sin(x/A.w*17+seed*2));P=np.vstack([np.c_[x,v],[(A.w+20,bot or y+h),(-20,bot or y+h)]])
    A.wash([P],c1,c2,g=((0,y-h),(0,bot or y+h)),edge=.25,ew=10,wob=3,clip=clip)
def ripples(A,y0,y1,c,n=60,a=.5,clip=None):
    for _ in range(n):
        f=A.R.random();y=y0+(y1-y0)*f;x=A.R.random()*A.w;L=30+150*f*A.R.random();A.line(cr([(x-L,y),(x-L*.3,y-3-3*f),(x+L*.3,y+2),(x+L,y)],n=6),1.2+1.6*f,c,a,1,clip=clip)
def tuft(A,x,y,h,n=9,c=('#6d8a68','#aebf8c')):
    for i in range(n):leaf(A,x+A.R.normal(0,h*.16),y,h*(.5+.6*A.R.random()),h*.05,(i-(n-1)/2)*9+A.R.normal(0,5),c[0],c[1])
