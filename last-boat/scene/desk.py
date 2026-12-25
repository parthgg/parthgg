from lib import *
def paper_mat(name='paper',uvs=True):
    m=mat(name,rough=.85);n=m.node_tree.nodes;l=m.node_tree.links;b=bs(m)
    t=n.new('ShaderNodeTexImage');t.image=img(A+'plan.png');l.new(t.outputs[0],b.inputs['Base Color'])
    # thin paper lets light through
    tr=n.new('ShaderNodeBsdfTranslucent');l.new(t.outputs[0],tr.inputs[0]);mx=n.new('ShaderNodeMixShader');mx.inputs[0].default_value=.22
    o=next(x for x in n if x.type=='OUTPUT_MATERIAL');l.new(b.outputs[0],mx.inputs[1]);l.new(tr.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],o.inputs[0])
    ns=n.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=7;ns.inputs['Detail'].default_value=9;tc=n.new('ShaderNodeTexCoord');l.new(tc.outputs['Object'],ns.inputs['Vector'])
    bp=n.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.35;bp.inputs['Distance'].default_value=.03;l.new(ns.outputs[0],bp.inputs['Height']);l.new(bp.outputs[0],b.inputs['Normal']);return m
def boat(pm):
    """classic folded boat, length along X"""
    v=[];uv=[];f=[];N=28;M=10
    def sheet(fn,uf):
        b0=len(v)
        for i in range(N+1):
            for j in range(M+1):
                u=i/N*2-1;w=j/M;v.append(fn(u,w));uv.append(uf(u,w))
        for i in range(N):
            for j in range(M):a=b0+i*(M+1)+j;f.append((a,a+M+1,a+M+2,a+1))
    for s in(1,-1):
        def hull(u,w,s=s):
            k=abs(u);L=.62+.62*w;y=s*(.05+.33*w)*(1-k**1.7)**.8 if k<1 else 0
            z=(.02+.45*w)+.20*k**2.4*w
            return(u*L,y,z)
        sheet(hull,lambda u,w,s=s:(.5+u*.30*(.62+.62*w)*.8+(.1 if s>0 else -.12),(.50+.24*w) if s>0 else (.10+.3*w)))
        # inner turned-up layer
        def hull2(u,w,s=s):
            x,y,z=hull(u,.35+.65*w);return(x*.985,y*.93,z-.012)
        sheet(hull2,lambda u,w:(.3+u*.2,.3+w*.2))
        def sail(u,w,s=s):
            x=u*(.60*(1-w)+.004);return(x,s*(.13*(1-w)*(1-abs(u)**2*.6)+.006),.10+.98*w)
        sheet(sail,lambda u,w,s=s:((.735+u*.24*(1-w),.70+.26*w) if s<0 else (.36+u*.25*(1-w),.4+.4*w)))
    o=mesh('boat',v,f,pm,False,uv);sm=o.modifiers.new('s','SOLIDIFY');sm.thickness=.007
    for p in o.data.polygons:p.use_smooth=False
    return o
def desk(lamp=True,moon=1.0):
    w=pbr('dark_wooden_planks',.13,'desk',rmul=.55,bump=.8,tint=(1,.62,.40))
    bpy.ops.mesh.primitive_plane_add(size=1);t=C.object;t.scale=(40,24,1);t.location=(0,6,0);bpy.ops.object.transform_apply();t.data.materials.append(w)
    # pencils
    def pencil(loc,rot,col,L=1.75):
        p=mat('pc',col,.28,Coat_Weight=.5);wd=mat('pw',(.72,.5,.3),.7);gr=mat('pg',(.03,.03,.035),.35);r=.037
        body=lathe('p',[(r,0),(r,L)],p,6);tip=lathe('t',[(r,L),(.011,L+.16)],wd,24);g=lathe('g',[(.011,L+.16),(.001,L+.2)],gr,12);f=lathe('f',[(0,-.12),(r*1.06,-.12),(r*1.06,0)],mat('br',(.8,.6,.3),.25,1),24)
        e=link(D.objects.new('pe',None))
        for q in(body,tip,g,f):q.parent=e
        e.location=(loc[0],loc[1],r);e.rotation_euler=(math.pi/2,.2,rot)
    pencil((1.9,-1.35),.75,(.55,.03,.02));pencil((-1.35,.9),-1.9,(.02,.05,.12),1.4)
    # brass drafting compass / divider
    br=mat('brass',(.78,.55,.24),.22,1)
    # glass of water behind
    gl=mat('glass',(1,1,1),.0,Transmission_Weight=1,IOR=1.45);wa=mat('wat',(.9,.97,1),0,Transmission_Weight=1,IOR=1.33)
    lathe('glass',[(0,.03),(.33,.03),(.40,1.25),(.385,1.25),(.315,.09),(0,.09)],gl,64,(1.75,1.95,0));lathe('gw',[(0,.095),(.314,.095),(.365,.95),(0,.95)],wa,64,(1.75,1.95,0))
    gltf('round_spectacles',10,(-1.55,-.55,0),.6)
    gltf('book_encyclopedia_set_01',7,(-3.6,6.6,0),.35)
    if lamp:gltf('desk_lamp_arm_01',9,(3.4,4.4,0),2.6)
    # rolled drawings
    pl=mat('roll',(.82,.75,.6),.8)
    for i,(x,y,rz,r) in enumerate([(.4,4.4,.12,.2),(.6,4.95,.05,.24),(.45,4.6,.2,.17)]):
        pts=[(r*(1-.035*a/6.28)*math.cos(a),r*(1-.035*a/6.28)*math.sin(a)) for a in [k*.2 for k in range(90)]]
        vv=[(-2.2,p[0],p[1]) for p in pts]+[(2.2,p[0],p[1]) for p in pts];n=len(pts)
        o=mesh('roll',vv,[(k,k+1,n+k+1,n+k) for k in range(n-1)],pl,True);o.location=(x,y,r+(0 if i<2 else .4));o.rotation_euler=(0,0,rz)
def lights(moon=1.0,lamp=1.0):
    world('lythwood_lounge',.05)
    # window moonlight w/ muntins
    area((-7,3.5,6),(0,0,0),3.2,900*moon,(.42,.6,1))
    k=area((2.6,2.6,4.2),(0,0,.3),.7,330*lamp,(1,.62,.30),shape='DISK')
    area((3.0,-3,3.5),(0,0,.3),2.5,22,(1,.8,.6))
    random.seed(4)
    for i in range(34):
        c=random.choice([(1,.5,.15),(1,.68,.35),(1,.28,.1),(.3,.65,1),(1,.8,.5)])
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.05+.05*random.random(),segments=12,ring_count=8,location=(random.uniform(-9,9),random.uniform(17.9,18),random.uniform(1.2,10)));C.object.data.materials.append(emis('bk',c,random.uniform(8,34)))
