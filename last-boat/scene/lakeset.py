from people import *
from detail import *
def fog(d=.012,h=28,an=.45,col=(1,1,1)):
    m=D.materials.new('fog');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear();o=n.new('ShaderNodeOutputMaterial');v=n.new('ShaderNodeVolumeScatter');v.inputs['Density'].default_value=d;v.inputs['Anisotropy'].default_value=an;v.inputs['Color'].default_value=(*col,1);l.new(v.outputs[0],o.inputs['Volume'])
    b=box('fog',(420,420,h),(0,120,h/2-1.5),m,0);return b
def water(z=-.62):
    m=mat('lakew',(.008,.018,.022),.045,IOR=1.33);n=m.node_tree.nodes;l=m.node_tree.links;tc=n.new('ShaderNodeTexCoord');prev=None
    for sc,st,dist in((.9,.25,.12),(4.5,.22,.03),(17,.12,.01)):
        mp=n.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(sc,sc*.45,sc);l.new(tc.outputs['Object'],mp.inputs[0]);t=n.new('ShaderNodeTexNoise');t.inputs['Detail'].default_value=2;l.new(mp.outputs[0],t.inputs['Vector']);b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=st;b.inputs['Distance'].default_value=dist;l.new(t.outputs[0],b.inputs['Height'])
        if prev:l.new(prev,b.inputs['Normal'])
        prev=b.outputs[0]
    l.new(prev,bs(m).inputs['Normal']);return mesh('water',[(-300,-60,z),(300,-60,z),(300,400,z),(-300,400,z)],[(0,1,2,3)],m)
def hills():
    for k,(y,h,c) in enumerate([(150,20,.05),(200,34,.07),(260,52,.10)]):
        v=[];n=240
        for i in range(n+1):
            x=(i/n-.5)*560;e=h*(.45+.55*noise.fractal(Vector((x*.011+k*7,k*3.1,0)),1,2,5)+.25);v+=[(x,y,-2),(x,y+30,max(1,e))]
        mesh('hill',v,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n)],mat('h%d'%k,(c*.6,c*.8,c),1),True)
def lamp(x,y,p=120):
    k=D.materials.get('iron') or mat('iron',(.02,.025,.025),.4,.7);g=D.materials.get('globe') or emis('globe',(1,.60,.27),26)
    lathe('pole',[(.11,0),(.11,.1),(.06,.16),(.055,.5),(.042,.55),(.034,3.1),(.07,3.14),(.07,3.2),(.03,3.24)],k,20,(x,y,0));o=ball(g,(x,y,3.38),(.15,.15,.15));o.visible_shadow=False;point((x,y,3.38),p,(1,.60,.28),.15)
def trees(spots,name='tree_small_02'):
    e,ms=gltf(name,1);bpy.context.view_layer.update();e.location=(*spots[0][:2],0);e.scale=(spots[0][2],)*3
    for x,y,s,r in spots[1:]:
        q=link(D.objects.new('ti',None));q.location=(x,y,0);q.scale=(s,)*3;q.rotation_euler=(0,0,r)
        for o in ms:
            c=link(o.copy());c.parent=q;c.matrix_parent_inverse=Matrix();c.matrix_local=o.matrix_local.copy()
def promenade():
    pv=pbr('concrete_pavers_02',.45,'pav',rmul=.42,tint=(.85,.72,.62),bump=1.4);con=pbr('concrete_floor_worn_001',.4,'pcon',tint=(.9,.85,.8),rmul=.7)
    mesh('path',[(-4.2,-10,0),(0,-10,0),(0,160,0),(-4.2,160,0)],[(0,1,2,3)],pv)
    box('edge',(.42,170,.34),(.21,75,.10),con,.03)
    for i in range(4):box('step',(.5,170,.2),(.55+.42*i,75,-.12-.17*i),con,.02)
    gr=pbr('sparse_grass',.35,'grass',tint=(.6,.75,.45));mesh('gr',[(-30,-10,.02),(-4.2,-10,.02),(-4.2,160,.02),(-30,160,.02)],[(0,1,2,3)],gr);box('kerb',(.16,170,.2),(-4.25,75,.03),con,.02)
    for i in range(14):lamp(-3.75,2.5+i*8.5)
def pedalboat(col=(.75,.06,.04)):
    root=link(D.objects.new('pboat',None));out=[]
    wh=mat('fgw',(.80,.78,.72),.28,Coat_Weight=.5);cc=mat('fgc%f'%col[0],col,.28,Coat_Weight=.5);bl=mat('fgb',(.03,.10,.22),.3,Coat_Weight=.5);st=mat('steel',(.6,.6,.6),.3,1);sea=mat('seat',(.05,.12,.16),.5)
    def ring(z,a,b,n=64,p=3.2):
        r=[]
        for i in range(n):
            t=2*math.pi*i/n;c,s=math.cos(t),math.sin(t);x=b*math.copysign(abs(c)**(2/p),c);y=a*math.copysign(abs(s)**(2/p),s)
            if y<0:x*=1-.35*(abs(y)/a)**3;zz=z+.10*(abs(y)/a)**3*(1 if z>0 else .3)
            else:zz=z
            r.append((x,y,zz))
        return r
    def loft(rs,m,cap=True):
        v=sum(rs,[]);n=len(rs[0]);f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rs)-1) for i in range(n)]
        if cap:f.append(tuple((len(rs)-1)*n+i for i in range(n)))
        o=mesh('hull',v,f,m,True);out.append(o);return o
    loft([ring(-.18,1.05,.52),ring(-.08,1.24,.66),ring(.06,1.32,.74)],cc,False);loft([ring(.06,1.32,.74),ring(.075,1.35,.77),ring(.10,1.35,.77),ring(.115,1.33,.75)],bl,False)
    loft([ring(.115,1.33,.75),ring(.32,1.36,.78),ring(.37,1.34,.76),ring(.385,1.28,.70),ring(.36,1.20,.62),ring(.12,1.10,.55)],wh)
    for x in(-.29,.29):
        out.append(box('s',(.48,.42,.09),(x,.34,.40),sea,.035));b=box('s',(.48,.08,.30),(x,.58,.56),sea,.035);b.rotation_euler=(-.18,0,0);out.append(b)
        out.append(box('sb',(.46,.4,.25),(x,.36,.24),wh,.02))
    out.append(box('dash',(.22,.5,.36),(0,-.62,.33),wh,.06))
    for x in(-.62,.62):
        for y in(-.62,.95):out.append(tube('post',[(x,y,.34),(x,y,1.0),(x*.97,y,1.72)],.017,st,1,10))
    v=[];f=[];n=20
    for i in range(n+1):
        for k in range(13):u=i/n*2-1;w=k/12*2-1;v.append((u*.80,.16+w*1.02,1.74+.16*(1-u*u)+.04*(1-w*w)))
    for i in range(n):
        for k in range(12):f.append((i*13+k,i*13+k+1,(i+1)*13+k+1,(i+1)*13+k))
    o=mesh('can',v,f,wh,True);o.data.materials.append(cc)
    for i,p in enumerate(o.data.polygons):p.material_index=(i//12//4)%2
    q=o.modifiers.new('s','SOLIDIFY');q.thickness=.02;out.append(o)
    # scalloped valance
    v=[];f=[];
    for y in(-.86,1.18):
        b0=len(v)
        for i in range(81):u=i/80*2-1;z=1.74+.16*(1-u*u);v+=[(u*.80,y,z+.01),(u*.80,y,z-.05-.035*abs(math.sin(i/80*math.pi*8)))]
        f+=[(b0+2*i,b0+2*i+2,b0+2*i+3,b0+2*i+1) for i in range(80)]
    out.append(mesh('val',v,f,cc))
    lg=ball(emis('lan',(1,.55,.2),30),(0,-.80,1.66),(.045,.045,.06));out.append(lg);p=point((0,-.72,1.58),9,(1,.58,.25),.05);out.append(p)
    for t,rot,loc in(('47',(math.pi/2,0,math.pi/2),(.785,.15,.19)),('47',(math.pi/2,0,-math.pi/2),(-.785,.35,.19)),('47',(math.pi/2,0,math.pi),(.09,1.365,.19))):
        c=D.curves.new('t','FONT');c.body=t;c.size=.17;c.extrude=.002;c.font=D.fonts.load(A+'Poppins-Medium.ttf',check_existing=True);c.materials.append(bl);o=link(D.objects.new('t',c));o.rotation_euler=rot;o.location=loc;out.append(o)
    # working details: rub rail, bolts, deck slats, steering lever, rope, lifebuoy
    rb_=mat('rub',(.02,.02,.02),.7);out.append(tube('rail',[(x*1.012,y*1.012,z) for x,y,z in ring(.30,1.36,.78)],.022,rb_,1,8,True))
    for i in range(0,64,4):x,y,z=ring(.22,1.352,.772)[i];out.append(ball(st,(x,y,z),(.012,.012,.012)))
    out.append(tube('lev',[(0,-.30,.40),(0,-.10,.66),(0,-.04,.72)],.014,st,1,8));out.append(ball(rb_,(0,-.03,.73),(.026,)*3))
    out.append(tube('arm',[(0,.16,.45),(0,.17,.62),(0,.45,.64)],.016,st,1,8));rope=mat('rope',(.55,.42,.26),.9);pt=[]
    for i in range(130):t=i/129;a=t*2*math.pi*4;r=.10+.02*math.sin(t*20);pt.append((.50+r*math.cos(a),-.92+r*math.sin(a),.40+.035*t*4))
    out.append(tube('rope',pt,.013,rope,1,7))
    for x in(-.29,.29):
        for k in range(1,4):out.append(tube('seam',[(x-.235+.47*k/4,.555-.0,.46),(x-.235+.47*k/4,.665,.70)],.004,rb_,1,6))
        out.append(tube('trim',[(x-.23,.665,.43),(x-.23,.655,.70),(x-.2,.66,.72),(x+.2,.66,.72),(x+.23,.655,.70),(x+.23,.665,.43)],.010,wh,1,8))
    lb,_=gltf('lifebuoy',.50,(.70,.16,.98));lb.rotation_euler=(0,0,math.pi/2);out.append(lb);out.append(tube('bar',[(-.61,.96,1.42),(.61,.96,1.42)],.012,st,1,8))
    for o in out:o.parent=root
    return root
def birds(c,n=9,s=.5):
    m=mat('bird',(.03,.03,.035),.9);random.seed(3)
    for i in range(n):
        k=(i+1)//2*(1 if i%2 else -1);fl=random.uniform(.05,.4);o=mesh('bird',[(0,-.28,0),(0,.3,0),(-.35,-.02,fl*.6),(-.85,.12,fl),(.35,-.02,fl*.6),(.85,.12,fl)],[(0,2,1),(2,3,1),(0,1,4),(4,1,5)],m);o.location=(c[0]+k*1.2,c[1]+abs(k)*1.1,c[2]+random.uniform(-.2,.2)-abs(k)*.1);o.scale=(s,)*3;o.rotation_euler=(0,0,.25)

def bench(x,y,r):gltf('painted_wooden_bench',1,(x,y,0),r)
def wake(b,yaw,z=-.615):
    """soft V of foam streaks behind the boat"""
    m=mat('foam',(.75,.75,.74),.6,Alpha=.35);random.seed(6);v=[];f=[]
    for i in range(420):
        t=random.random();s=random.choice([-1,1]);d=1.35+t*4.2;x=s*(.45+.38*t*2.2)*random.gauss(1,.10)+random.gauss(0,.03);k=.018*(1-t*.7)*random.uniform(.4,1.6);q=len(v);v+=[(x-k*2,d,0),(x,d-k*.5,0),(x+k*2,d+s*k,0),(x,d+k*.6,0)];f.append((q,q+1,q+2,q+3))
    o=mesh('wake',v,f,m);o.location=(b[0],b[1],z+.012);o.rotation_euler=(0,0,yaw);return o
def lifeC():
    leaves(700,(-4.1,-.05),(0,30),0,1,.045);leaves(500,(-7,-4.3),(0,26),.03,2,.05);leaves(60,(.05,.4),(0,16),.27,3,.04);leaves(90,(2.2,7),(2,18),-.615,4,.05)
    for y in(6.7,15.2,23.7):bench(-3.85,y,math.pi/2)
    for i,(x,y,c) in enumerate([(3.2,17.5,(.03,.16,.42)),(3.2,20.6,(.80,.48,.04)),(3.2,23.7,(.04,.30,.18))]):q=pedalboat(c);q.location=(x,y,-.56);q.rotation_euler=(0,0,math.pi/2+.08*i)
    for x,y,r in((5.2,14,1.2),(5.9,15.1,.8),(4.6,8.3,2.2)):duck((x,y,-.62),r,1.1)
