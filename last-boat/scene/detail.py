from lib import *
def ruler(loc,rot,L=3.0):
    cv=D.materials.get('ivory') or mat('ivory',(.80,.68,.42),.38,Coat_Weight=.4);ink=mat('rink',(.05,.03,.02),.6);e=link(D.objects.new('rul',None));o=box('r',(L,.30,.035),(0,0,.018),cv,.008);o.parent=e;v=[];f=[]
    for i in range(int(L*20)-2):
        x=-L/2+.06+i*.05;h=.13 if i%10==0 else .09 if i%5==0 else .055;b=len(v);v+=[(x-.0025,-.145,.0362),(x+.0025,-.145,.0362),(x+.0025,-.145+h,.0362),(x-.0025,-.145+h,.0362)];f.append((b,b+1,b+2,b+3))
        if i%10==0:
            c=D.curves.new('n','FONT');c.body=str(i//10);c.size=.075;c.font=D.fonts.load(A+'Poppins-Medium.ttf',check_existing=True);c.materials.append(ink);t=link(D.objects.new('n',c));t.location=(x+.012,-.01,.0363);t.parent=e
    m=mesh('tk',v,f,ink);m.parent=e;e.location=loc;e.rotation_euler=(0,0,rot);return e
def pin(loc,tilt=(0,0,0),col=None):
    b=D.materials.get('pinb') or mat('pinb',(.85,.60,.25),.2,1);o=lathe('pin',[(0,.10),(.07,.095),(.075,.08),(.03,.072),(.026,.045),(.05,.035),(.05,.025),(.006,.02),(.004,-.06),(0,-.07)],b,28,loc);o.rotation_euler=tilt;return o
def shavings(c,n=9,seed=2):
    random.seed(seed);w=mat('shw',(.75,.50,.28),.75);r_=mat('shr',(.55,.03,.02),.4);gp=mat('shg',(.03,.03,.035),.5)
    for k in range(n):
        v=[];f=[];T=random.uniform(1.2,2.6)*math.pi;r0=random.uniform(.05,.11);N=36
        for i in range(N+1):
            a=T*i/N;r=r0*(1+.35*i/N);j=.012*math.sin(a*9);v+=[(r*math.cos(a),r*math.sin(a),.015*i/N),((r+.0)*math.cos(a)*1.2,(r)*math.sin(a)*1.2,.07+j+.02*i/N),((r)*math.cos(a)*1.22,(r)*math.sin(a)*1.22,.078+j+.02*i/N)]
        for i in range(N):f+=[(3*i,3*i+3,3*i+4,3*i+1),(3*i+1,3*i+4,3*i+5,3*i+2)]
        o=mesh('shv',v,f,w,True);o.data.materials.append(r_)
        for i,p in enumerate(o.data.polygons):p.material_index=i%2
        o.location=(c[0]+random.gauss(0,.28),c[1]+random.gauss(0,.2),.02);o.rotation_euler=(random.uniform(-.6,.6),random.uniform(-.6,.6),random.random()*6)
    v=[];f=[]
    for i in range(260):
        x,y=c[0]+random.gauss(0,.4),c[1]+random.gauss(0,.3);s=random.uniform(.003,.011);b=len(v);v+=[(x-s,y,.004),(x,y-s,.004),(x+s,y,.004),(x,y+s*.6,.012)];f+=[(b,b+1,b+3),(b+1,b+2,b+3),(b+2,b,b+3)]
    mesh('dust',v,f,gp)
def inkpot(loc):
    g=mat('ig',(.55,.75,.8),.02,Transmission_Weight=1,IOR=1.45);i=mat('ii',(.004,.012,.05),.08);b=D.materials.get('pinb') or mat('pinb',(.85,.60,.25),.2,1)
    lathe('ip',[(0,0),(.34,0),(.37,.04),(.37,.36),(.30,.44),(.17,.47),(.16,.58),(.13,.58),(.13,.45),(.28,.40),(.33,.34),(.33,.06),(0,.05)],g,48,loc);lathe('ik',[(0,.052),(.328,.062),(.328,.28),(0,.28)],i,48,loc)
    lathe('cap',[(0,.17),(.18,.17),(.185,.15),(.185,.01),(.17,0),(0,0)],b,48,(loc[0]-.62,loc[1]-.12,0))
def ribbon(at,scale=1,ph=0):
    """red mast ribbon: the thread that links desk and lake"""
    m=D.materials.get('rib') or mat('rib',(.62,.012,.015),.6,Sheen_Weight=.6);v=[];f=[];n=70;w=6
    for i in range(n+1):
        t=i/n
        for k in range(w+1):
            q=(k/w-.5)*.085*(1-.25*t);v.append((.50*t,.055*math.sin(t*7+ph)*t**.6+q*.4*math.sin(t*6),-.10*t*t+.045*math.sin(t*9+ph)*t+q))
    for i in range(n):
        for k in range(w):f.append((i*(w+1)+k,i*(w+1)+k+1,(i+1)*(w+1)+k+1,(i+1)*(w+1)+k))
    # frayed end threads
    for z in range(9):
        b=len(v);y0=v[n*(w+1)];q=(z/8-.5)*.062
        base=Vector((.50,.055*math.sin(7+ph),-.10+.045*math.sin(9+ph)+q))
        for s in range(6):p=base+Vector((.014*s,.004*math.sin(s+z),-.0022*s*s*.5+.002*math.sin(z*3+s)));v+=[tuple(p+Vector((0,0,.0016))),tuple(p-Vector((0,0,.0016)))]
        f+=[(b+2*s,b+2*s+1,b+2*s+3,b+2*s+2) for s in range(5)]
    o=mesh('ribbon',v,f,m,True);x=o.modifiers.new('s','SOLIDIFY');x.thickness=.004;o.location=at;o.scale=(scale,)*3;return o
def dressdesk():
    ruler((-.95,-1.75,0),.42);shavings((1.25,-1.55));shavings((.75,-2.1),4,8);inkpot((-1.75,1.1,0));random.seed(5)
    pin((-.55,-2.35,.05),(1.45,0,.7));pin((-.28,-2.15,.05),(1.5,0,2.4));pin((1.9,.2,.05),(1.5,0,4))
    gltf('pocket_watch',11,(1.55,-.75,0),.5)
def leaves(n,xr,yr,z,seed=1,s=.05):
    random.seed(seed);ms=[mat('lf%d'%i,c,.65) for i,c in enumerate([(.32,.13,.025),(.42,.22,.04),(.18,.07,.02),(.28,.24,.06)])]
    for mi,m in enumerate(ms):
        v=[];f=[]
        for i in range(n//4):
            x,y=random.uniform(*xr),yr[0]+(yr[1]-yr[0])*random.random()**1.6;a=random.random()*6.28;k=s*random.uniform(.6,1.4);b=len(v);cu=random.uniform(.05,.45);P=[(-1,0,cu),(-.45,.42,.12),(.35,.38,.10),(1.05,0,cu*.8),(.35,-.38,.14),(-.45,-.42,.1),(0,0,0),(-1.6,.05,cu*.6)]
            v+=[(x+k*(p*math.cos(a)-q*math.sin(a)),y+k*(p*math.sin(a)+q*math.cos(a)),z+.004+k*h) for p,q,h in P];f+=[(b+6,b,b+1),(b+6,b+1,b+2),(b+6,b+2,b+3),(b+6,b+3,b+4),(b+6,b+4,b+5),(b+6,b+5,b),(b,b+7,b+6)]
        mesh('leaves',v,f,m)
def duck(loc,rot,s=1):
    """bar-headed goose, a real winter visitor"""
    g=D.materials.get('gb') or mat('gb',(.33,.32,.31),.8);w=D.materials.get('gw') or mat('gw',(.85,.83,.80),.8);k=D.materials.get('gk') or mat('gk',(.02,.02,.02),.7);o_=D.materials.get('go') or mat('go',(.8,.32,.03),.5);e=link(D.objects.new('goose',None));P=[]
    def b(m,c,r,ro=(0,0,0)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=14);q=C.object;q.location=c;q.scale=r;q.rotation_euler=ro;q.data.materials.append(m);bpy.ops.object.shade_smooth();P.append(q)
    b(g,(0,0,.07),(.13,.30,.125));b(w,(0,.27,.10),(.075,.12,.05),(.35,0,0));b(k,(0,.33,.13),(.04,.10,.018),(.3,0,0))
    for x in(-1,1):b(g,(x*.075,.06,.11),(.065,.25,.09),(.12,0,0))
    from people import tube
    q=tube('nk',[(0,-.24,.12),(0,-.29,.22),(0,-.285,.32),(0,-.29,.40)],lambda t:.052-.018*t,k,1,14);P.append(q);b(w,(0,-.31,.425),(.04,.062,.042));b(o_,(0,-.385,.412),(.017,.042,.015));b(k,(0,-.285,.458),(.041,.014,.012));b(k,(0,-.262,.435),(.039,.012,.012))
    for q in P:q.parent=e
    e.location=loc;e.rotation_euler=(0,0,rot);e.scale=(s,)*3;return e
