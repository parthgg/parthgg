from desk import *
S=6.6
def P(px,py):return((px/3000-.5)*S,(.5-py/3000)*S)
K=S/3000
def bmat(name,tint,lit=.35,wx=.035,wz=.032,glow=2.6):
    m=pbr('concrete_wall_008',1.1,name,tint=tint,bump=.4);n=m.node_tree.nodes;l=m.node_tree.links;b=bs(m)
    def M(op,a,b_=None):
        q=n.new('ShaderNodeMath');q.operation=op
        for i,x in enumerate((a,b_)):
            if x is None:continue
            if isinstance(x,(int,float)):q.inputs[i].default_value=x
            else:l.new(x,q.inputs[i])
        return q.outputs[0]
    g=n.new('ShaderNodeNewGeometry');sp=n.new('ShaderNodeSeparateXYZ');l.new(g.outputs['Position'],sp.inputs[0]);nn=n.new('ShaderNodeSeparateXYZ');l.new(g.outputs['True Normal'],nn.inputs[0])
    h=M('ADD',M('MULTIPLY',sp.outputs[0],M('ABSOLUTE',nn.outputs[1])),M('MULTIPLY',sp.outputs[1],M('ABSOLUTE',nn.outputs[0])))
    u=M('DIVIDE',h,wx);v=M('DIVIDE',sp.outputs[2],wz);fu=M('FRACT',u);fv=M('FRACT',v)
    side=M('LESS_THAN',M('ABSOLUTE',nn.outputs[2]),.5)
    win=M('MULTIPLY',M('MULTIPLY',M('GREATER_THAN',fu,.24),M('LESS_THAN',fu,.86)),M('MULTIPLY',M('GREATER_THAN',fv,.3),M('LESS_THAN',fv,.82)));win=M('MULTIPLY',win,side)
    cx=n.new('ShaderNodeCombineXYZ');l.new(M('FLOOR',u),cx.inputs[0]);l.new(M('FLOOR',v),cx.inputs[1]);l.new(M('FLOOR',M('MULTIPLY',M('ADD',sp.outputs[0],M('MULTIPLY',sp.outputs[1],3.1)),5)),cx.inputs[2])
    wn=n.new('ShaderNodeTexWhiteNoise');l.new(cx.outputs[0],wn.inputs['Vector']);on=M('MULTIPLY',win,M('LESS_THAN',wn.outputs['Value'],lit))
    src=b.inputs['Base Color'].links[0].from_socket;x=n.new('ShaderNodeMix');x.data_type='RGBA';l.new(win,x.inputs[0]);l.new(src,x.inputs[6]);x.inputs[7].default_value=(.03,.035,.045,1);l.new(x.outputs[2],b.inputs['Base Color'])
    b.inputs['Emission Color'].default_value=(1,.58,.22,1);l.new(M('MULTIPLY',on,glow),b.inputs['Emission Strength']);return m
def merged(name,boxes,m,bev=.004):
    v=[];f=[]
    for(x,y,z,sx,sy,sz,r) in boxes:
        c,s=math.cos(r),math.sin(r);b0=len(v)
        for a in(-.5,.5):
            for b in(-.5,.5):
                for d in(0,1):v.append((x+a*sx*c-b*sy*s,y+a*sx*s+b*sy*c,z+d*sz))
        f+=[tuple(b0+i for i in q) for q in[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]]
    o=mesh(name,v,f,m)
    if bev:q=o.modifiers.new('b','BEVEL');q.width=bev;q.segments=1
    return o
def capitol():
    con=pbr('concrete_wall_008',.8,'con',tint=(1,.95,.88),bump=.8);dk=mat('dk',(.02,.02,.025),.4);glow=emis('gl',(1,.55,.2),5)
    # --- Assembly: block, brise soleil, portico, hyperboloid, pyramid
    ax,ay=P(1173,250);B=[];W=.62;H=.27;y0=ay-.26
    core=box('as',(W,.5,H),(ax,ay,H/2),con,.004);box('asg',(W*.96,.004,H*.86),(ax,y0+.006,H/2),glow,0)
    for i in range(22):B.append((ax-W/2+W*i/21,y0-.012,0,.006,.045,H,0))
    for j in range(5):B.append((ax,y0-.012,H*j/4-.003,W,.045,.007,0))
    # portico piers
    for i in range(8):B.append((ax-W*.52+W*1.04*i/7,y0-.17,0,.011,.10,.225,0))
    merged('asb',B,con,.0015)
    # curved portico roof (upturned gutter)
    pr=[(-.10,.105),(-.085,.05),(-.05,.015),(0,.0),(.05,.015),(.085,.05),(.10,.105)];v=[];f=[]
    for sx in(-1,1):
        for(a,b) in pr:v.append((ax+sx*W*.56,y0-.17+a,.222+b))
    n=len(pr);o=mesh('po',v,[(i,i+1,n+i+1,n+i) for i in range(n-1)],con,True);q=o.modifiers.new('s','SOLIDIFY');q.thickness=.012
    prof=[]
    for i in range(25):
        t=i/24;prof.append((.082*math.sqrt(1+((t-.72)/.42)**2),H-.02+.44*t))
    o=lathe('hyp',prof,con,64,(ax-.09,ay+.03,0));q=o.modifiers.new('s','SOLIDIFY');q.thickness=.008
    # slanted cap
    box('cap',(.17,.17,.006),(ax-.09,ay+.03,H+.425),con,.001).rotation_euler=(.42,0,.3)
    py=mesh('py',[(-.08,-.08,0),(.08,-.08,0),(.08,.08,0),(-.08,.08,0),(.02,.02,.2)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],con);py.location=(ax+.17,ay+.05,H)
    # --- Secretariat
    sx,sy=P(860,235);L=1.05;H2=.36;box('se',(L,.12,H2),(sx,sy,H2/2),con,.003);box('seg',(L*.98,.003,H2*.93),(sx,sy-.062,H2/2),bmat('sg',(.8,.75,.7),.55,.02,.036,6),0);B=[]
    for i in range(54):B.append((sx-L/2+L*i/53,sy-.075,0,.0035,.03,H2,0))
    for j in range(11):B.append((sx,sy-.075,H2*j/10-.002,L,.03,.004,0))
    B.append((sx-.2,sy-.13,0,.06,.09,H2*1.08,0));merged('seb',B,con,0)
    # --- High court: arched roof
    hx,hy=P(1440,250);W=.56;H=.24;box('hc',(W*.96,.2,H*.8),(hx,hy,H*.4),con,.003);box('hcg',(W*.94,.003,H*.72),(hx,hy-.102,H*.4),glow,0);B=[]
    for i in range(20):B.append((hx-W*.48+W*.96*i/19,hy-.115,0,.005,.035,H*.8,0))
    for j in range(5):B.append((hx,hy-.115,H*.8*j/4-.002,W*.96,.035,.005,0))
    merged('hcb',B,con,0);cs=[(.45,.10,.02),(.02,.25,.12),(.75,.55,.03)]
    for i,c in enumerate(cs):box('hp',(.03,.16,H*.98),(hx+(-.05+.05*i),hy-.1,H*.49),mat('hp%d'%i,c,.7),.003)
    v=[];f=[];na=60
    for i in range(na+1):
        u=i/na;z=H+.03-.045*abs(math.sin(u*math.pi*5))**.8*-1
        for yy in(-.19,.15):v.append((hx-W*.53+W*1.06*u,hy+yy,z))
    o=mesh('hr',v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(na)],con);q=o.modifiers.new('s','SOLIDIFY');q.thickness=.01
    openhand(P(1640,330),.62)
def openhand(p,h,fac=1):
    st=mat('ohm',(.20,.21,.20),.38,.85)
    x,y=p;poly=[(-.02,0),(.05,0),(.10,.07),(.17,.13),(.27,.16),(.30,.20),(.27,.23),(.17,.225),(.12,.215),(.135,.33),(.115,.37),(.09,.36),(.075,.245),(.06,.25),(.062,.40),(.035,.43),(.01,.41),(.005,.255),(-.012,.25),(-.03,.375),(-.055,.395),(-.078,.37),(-.068,.24),(-.10,.235),(-.17,.285),(-.21,.28),(-.215,.245),(-.15,.16),(-.09,.06)]
    cu=D.curves.new('oh','CURVE');cu.dimensions='2D';cu.fill_mode='BOTH';
    for _ in range(2):poly=[q for i in range(len(poly)) for q in((poly[i-1][0]*.25+poly[i][0]*.75,poly[i-1][1]*.25+poly[i][1]*.75),(poly[i][0]*.75+poly[(i+1)%len(poly)][0]*.25,poly[i][1]*.75+poly[(i+1)%len(poly)][1]*.25))]
    sp=cu.splines.new('POLY');sp.points.add(len(poly)-1)
    for i,(a,b) in enumerate(poly):sp.points[i].co=(a,b,0,1)
    sp.use_cyclic_u=True;cu.extrude=.012;cu.bevel_depth=.004;cu.materials.append(st);o=link(D.objects.new('oh',cu));k=h*.95;o.scale=(k,k,k);o.location=(x,y,h*.55);o.rotation_euler=(math.pi/2,0,-.15)
    con=D.materials.get('con') or pbr('concrete_wall_008',.8,'con');box('ohp',(.035*h/.62,.035*h/.62,h*.57),(x,y,h*.285),con,.002)
def sheet(pm):
    N=60;v=[];uv=[];f=[]
    for i in range(N+1):
        for j in range(N+1):
            a,b=i/N,j/N;fo=min(abs(a-k) for k in(.25,.5,.75))
            e=max(0,abs(a-.5)*2-.8)*max(0,abs(b-.5)*2-.75)
            z=.012+.012*math.exp(-(fo*26)**2)+2.6*e+.006*noise.noise((a*7,b*7,0));v.append(((a-.5)*S,(b-.5)*S,z));uv.append((a,b))
    for i in range(N):
        for j in range(N):q=i*(N+1)+j;f.append((q,q+N+1,q+N+2,q+1))
    o=mesh('sheet',v,f,pm,True,uv);return o
def lakeshape(n=160):
    c=P(2180,560);pts=[]
    for i in range(n):
        a=2*math.pi*i/n;r=1+.07*noise.noise((math.cos(a)*2,math.sin(a)*2,3))+.035*noise.noise((math.cos(a)*7,math.sin(a)*7,5));pts.append((c[0]+510*K*r*math.cos(a),c[1]+318*K*r*math.sin(a)))
    return c,pts
def lake(z=.05):
    c,pts=lakeshape();v=[];f=[];n=len(pts);rings=[(1.012,.008),(1.018,z*.45),(1.0,z*.88),(.97,z),(.6,z),(.3,z),(.02,z)]
    for r,h in rings:
        for x,y in pts:v.append((c[0]+(x-c[0])*r,c[1]+(y-c[1])*r,h))
    for j in range(len(rings)-1):
        for i in range(n):f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    m=mat('water',(.012,.075,.095),.035,IOR=1.33,Coat_Weight=.6);nn=m.node_tree.nodes;l=m.node_tree.links
    t=nn.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=11;t.inputs['Detail'].default_value=3;tc=nn.new('ShaderNodeTexCoord');l.new(tc.outputs['Object'],t.inputs['Vector']);b=nn.new('ShaderNodeBump');b.inputs['Strength'].default_value=.16;b.inputs['Distance'].default_value=.05;l.new(t.outputs[0],b.inputs['Height']);l.new(b.outputs[0],bs(m).inputs['Normal'])
    return mesh('lake',v,f,m,True)
def trees(pts,hmin=.06,hmax=.13):
    ms=[mat('tr%d'%i,c,.9) for i,c in enumerate([(.045,.10,.02),(.07,.13,.025),(.10,.13,.03),(.20,.10,.02)])];bases=[]
    for k in range(6):
        random.seed(k);v=[];f=[]
        for q in range(420):  # leaf cards in a canopy
            a=random.random()*6.28;u=random.uniform(-1,1);r=random.random()**.33;rr=math.sqrt(1-u*u)*r;c=Vector((rr*math.cos(a)*.42,rr*math.sin(a)*.42,.66+u*r*.34));d=Vector((random.gauss(0,1),random.gauss(0,1),random.gauss(0,1))).normalized();e=d.orthogonal().normalized()*.055;g=d.cross(e);b=len(v);v+=[c-e,c-g*.6,c+e,c+g*.6];f.append((b,b+1,b+2,b+3))
        for q in range(6):a=q*1.047;v+=[(.03*math.cos(a),.03*math.sin(a),0),(.02*math.cos(a),.02*math.sin(a),.6)]
        b=len(v)-12;f+=[(b+2*q,b+(2*q+2)%12,b+(2*q+3)%12,b+2*q+1) for q in range(6)]
        me=D.meshes.new('tm');me.from_pydata([tuple(x) for x in v],[],f);me.materials.append(ms[k%4]);bases.append(me)
    random.seed(1)
    for x,y in pts:
        o=link(D.objects.new('tree',random.choice(bases)));h=random.uniform(hmin,hmax);o.scale=(h,h,h*random.uniform(.9,1.3));o.location=(x,y,.014);o.rotation_euler=(0,0,random.random()*6)
layout=[(530,420,[4,3,5,6]),(530,820,[11,10,9,8,7]),(260,1220,range(7)),(260,1620,range(7)),(260,2020,range(7)),(260,2420,range(7))]
def city(grow=lambda x,y:1):
    ms=[bmat('b0',(.95,.9,.82),.4),bmat('b1',(1,.97,.93),.3),bmat('b2',(.75,.42,.30),.38),bmat('b3',(.85,.8,.72),.5)];L=[[],[],[],[]];T=[];random.seed(11)
    for x0,y0,ns in layout:
        for i,_ in enumerate(ns):
            for a in range(5):
                for b in range(7):
                    px=x0+i*270+30+a*46+random.uniform(-5,5);py=y0+36+b*52+random.uniform(-6,6)
                    if a==2:
                        for _ in range(2):T.append(P(px+random.uniform(-6,30),py+random.uniform(-20,20)))
                        continue
                    if random.random()<.14:T.append(P(px+10,py));continue
                    x,y=P(px+16,py+16);cen=math.exp(-((x+.55)**2+(y-.05)**2)/.35);h=random.choice([.05,.07,.09,.12])+cen*random.uniform(.05,.28)
                    L[random.randrange(4)].append((x,y,.012,random.uniform(26,40)*K,random.uniform(26,42)*K,h*grow(x,y),0))
    for m,b in zip(ms,L):merged('bl',b,m,.0025)
    c,p=lakeshape()
    for i,(x,y) in enumerate(p):
        for q in range(2):r=random.uniform(1.05,1.16);T.append((c[0]+(x-c[0])*r,c[1]+(y-c[1])*r))
    capitol();trees(T);details()
    # streetlights as tiny warm glows
    v=[];g=emis('sl',(1,.55,.2),22)
    for j in range(6):
        for i in range(24):x,y=P(260+i*84,820+400*j);v.append((x,y,.055,.007,.007,.007,0))
    merged('sl',v,g,0)

def details():
    """roof tanks, cars, promenade ring, boats, brise-soleil on side faces"""
    random.seed(21);bl=mat('tank',(.02,.02,.022),.45);v=[];roofs=[]
    for o in list(D.objects):
        if o.name.startswith('bl') and o.type=='MESH':
            V=o.data.vertices
            for i in range(0,len(V),8):
                a,b=V[i].co,V[i+7].co;roofs.append(((a.x+b.x)/2,(a.y+b.y)/2,b.z,b.x-a.x,b.y-a.y))
    par=[];tk=[]
    for x,y,z,sx,sy in roofs:
        t=.0035
        for q in((x,y-sy/2+t/2,z,sx,t,.010,0),(x,y+sy/2-t/2,z,sx,t,.010,0),(x-sx/2+t/2,y,z,t,sy,.010,0),(x+sx/2-t/2,y,z,t,sy,.010,0)):par.append(q)
        par.append((x+sx*.2,y+sy*.18,z,sx*.3,sy*.3,.022,0));tk.append((x-sx*.22,y+random.uniform(-.2,.2)*sy,z+.004,.012,.012,.016,.4))
        if random.random()<.5:par.append((x,y-sy/2-.006,z*.5,sx*.8,.012,.003,0))
    merged('par',par,D.materials.get('con') or pbr('concrete_wall_008',.8,'con',tint=(1,.95,.88),bump=.8),0);merged('tk',tk,bl,.002)
    cols=[(.7,.7,.7),(.5,.02,.02),(.03,.05,.12),(.8,.55,.05)];hd=[];tl=[]
    for ci,cc in enumerate(cols):
        B=[]
        for i in range(34):
            if i%2:x,y=P(random.uniform(270,2100),820+400*random.randrange(5)+random.choice([-5,5]));B+=[(x,y,.014,.026,.011,.007,0),(x,y,.02,.014,.010,.006,0)];hd.append((x+.0135,y,.017,.001,.009,.002,0));tl.append((x-.0135,y,.017,.001,.009,.002,0))
            else:x,y=P(260+270*random.randrange(8)+random.choice([-5,5]),random.uniform(1230,2800));B+=[(x,y,.014,.011,.026,.007,0),(x,y,.02,.010,.014,.006,0)];hd.append((x,y+.0135,.017,.009,.001,.002,0));tl.append((x,y-.0135,.017,.009,.001,.002,0))
        merged('cars',B,mat('car%d'%ci,cc,.25,Coat_Weight=1),.001)
    merged('hd',hd,emis('hd',(1,.85,.6),14),0);merged('tl',tl,emis('tl',(1,.03,.01),10),0)
    c,p=lakeshape();n=len(p);v=[];f=[]
    for r,h in((1.022,.012),(1.022,.045),(1.05,.045),(1.05,.012)):
        for x,y in p:v.append((c[0]+(x-c[0])*r,c[1]+(y-c[1])*r,h))
    for j in range(3):
        for i in range(n):f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    mesh('prom',v,f,pbr('concrete_floor_worn_001',2,'promc',tint=(1,.78,.62)),True)
    L=[];G=[]
    for i in range(0,n,4):x,y=p[i];x=c[0]+(x-c[0])*1.036;y=c[1]+(y-c[1])*1.036;L.append((x,y,.045,.004,.004,.06,0));G.append((x,y,.105,.010,.010,.010,.7))
    merged('lp',L,bl,0);merged('lg',G,emis('lpg',(1,.6,.27),24),0)
    # boats on the lake, one with a red canopy (ours)
    wh=mat('bw',(.85,.83,.78),.3)
    for i,(dx,dy,ro,cc) in enumerate([(-.25,.05,.5,(.75,.03,.02)),(.35,.30,1.9,(.03,.15,.4)),(.1,-.28,-.6,(.8,.5,.04)),(-.62,.22,.1,(.03,.3,.2)),(-.55,.27,.15,(.8,.5,.04)),(-.48,.31,.2,(.03,.15,.4)),(.62,-.05,2.6,(.8,.5,.04))]):
        x,y=c[0]+dx,c[1]+dy;merged('bt',[(x,y,.05,.075,.042,.016,ro),(x,y,.105,.062,.042,.004,ro)]+[(x+a*math.cos(ro)-b*math.sin(ro),y+a*math.sin(ro)+b*math.cos(ro),.064,.002,.002,.042,0) for a in(-.028,.028) for b in(-.018,.018)],wh,.003)
        merged('bc',[(x,y,.109,.066,.046,.005,ro),(x,y,.052,.077,.044,.004,ro)],mat('bc%d'%i,cc,.4),.0015)
    con=D.materials.get('con');gl=D.materials.get('gl') or emis('gl2',(1,.55,.2),4);B=[]
    hx,hy=P(1440,250)
    for i in range(7):B.append((hx+.29,hy-.095+.19*i/6,0,.04,.005,.2,0))
    for j in range(5):B.append((hx+.29,hy,.048*j,.04,.2,.005,0))
    ax,ay=P(1173,250)
    for i in range(11):B.append((ax+.33,ay-.25+.5*i/10,0,.045,.006,.27,0))
    for j in range(5):B.append((ax+.33,ay,.066*j,.045,.5,.006,0))
    for q in B:pass
    merged('sidefins',B,con or pbr('concrete_wall_008',.8,'con'),0);box('sg1',(.004,.48,.24),(ax+.313,ay,.13),gl,0);box('sg2',(.004,.18,.18),(hx+.272,hy,.095),gl,0)
