// Choreography: A = hang and slip, B = impact, D = return and reveal. 60 fps.
#pragma once
const int NA=210,NB=270,ND=320;
static vector<float> trajT;static vector<V3> shC;static vector<vector<V3>> shP;static int nSh=0,nBody=0,nFr=0,nPt=0,nPf=0;static float tj0,tjd,pt0,ptd;struct Bd{V3 x;Q q;};static vector<Bd> traj;struct PI_{float kind,size;V3 ax;float w;};static vector<PI_> pin;static vector<V3> pts,cordP;
static Mesh boughA,backA,setB,ballM,shardM;static vector<double> clockB;
static Bd bodyAt(int b,float t){float f=clampf((t-tj0)/tjd,0,nFr-1.001f);int i=f;f-=i;Bd&a=traj[(size_t)i*nBody+b],&c=traj[(size_t)(i+1)*nBody+b];return{lerp(a.x,c.x,f),nl(a.q,c.q,f)};}
static V3 ptAt(int b,float t){float f=clampf((t-pt0)/ptd,0,nPf-1.001f);int i=f;f-=i;return lerp(pts[(size_t)i*nPt+b],pts[(size_t)(i+1)*nPt+b],f);}
// physical time (s) of a shot-B frame: slow motion that eases almost to a standstill
static float rateB(float f){float r=mixf(1.15e-3f,.46e-3f,sstep(44,60,f));r=mixf(r,.012e-3f,sstep(96,205,f));return r;}
static float timeB(float f){static bool init=false;if(!init){init=true;double t=0;for(int i=0;i<=(NB+2)*16;i++){clockB.push_back(t);t+=rateB(i/16.f)/16;}double imp=0;/* frame 52 = contact */imp=clockB[52*16];for(auto&x:clockB)x-=imp;}float q=clampf(f*16,0,clockB.size()-1.001f);int i=q;return mixf(clockB[i],clockB[i+1],q-i);}
struct Hang{V3 x;float yaw,tilt,tdir;float slip;float bend;};
static float slowFall(float f){return .30f*f/60;}
static Hang hangA(float f){Hang h;float t=f/60;h.yaw=.35f+.16f*t+.10f*sinf(t*1.1f);h.tilt=.020f*sinf(t*2.3f+.4f);h.tdir=.6f;h.slip=0;h.bend=0;h.x=V3(.10f*sinf(t*2.3f+.4f),0,0);const float fs=134,ff=162;
  if(f>fs){float u=(f-fs)/(ff-fs);float s=min(u,1.f);h.slip=s*s*(1.2f+.5f*s)/1.7f;h.x+=V3(3.3f*h.slip,0,-.75f*h.slip);h.tilt+=.10f*s*s;if(f>ff){float g=slowFall(f-ff);h.x+=V3(9.f*g,0,-24.f*g-.5f*981*g*g);h.tilt+=1.3f*g;}h.bend=-.35f*s;if(f>ff){float q=(f-ff)/60;h.bend=-.35f+1.75f*(1-expf(-q*3.2f)*cosf(q*15));}}return h;}
static Hang hangD(float f){const float fr=22;// frames for the rewound catch
  if(f<fr+28){float g=210-0-f*(48.f/ (fr+28));/* 210 -> 162..134 mapped */float u=f/(fr+28);float fa=mixf(181,134,u*u*(3-2*u)*.35f+u*.65f);Hang h=hangA(fa);Hang e=hangD(1e9f);h.yaw=PI+.62f+(f/60)*1.2f;return h;}
  Hang h;float t=(f-fr-28)/60;Hang b=hangA(134);float y0=PI+.62f+((fr+28)/60)*1.2f,y1=2*PI;if(t>1e6f){h.yaw=y1;h.x=0;return h;}
  h.x=V3(0,0,0);float env=expf(-t*1.15f);h.x=V3(.32f*env*sinf(-t*4.6f)+b.x.x*env,.0f,-.10f*env*(1-cosf(t*9)));h.tilt=b.tilt*env*cosf(t*4.6f)+.045f*env*sinf(t*4.6f);h.tdir=.6f;h.slip=0;h.bend=-.22f*env*sinf(t*9);
  // critically damped turn that drifts to a stop facing the lens
  float w=2.15f;float d0=y0-y1,v0=1.2f;h.yaw=y1+(d0+(v0+w*d0)*t)*expf(-w*t)+.018f*sinf(t*1.3f)*(1-env);return h;}
static Q hangQ(const Hang&h){return aa(V3(sinf(h.tdir)*.35f,1,0),h.tilt)*aa(V3(0,0,1),h.yaw);}
static V3 hangC(const Hang&h){V3 piv(0,0,7.6f);return h.x+piv+rot(aa(V3(sinf(h.tdir)*.35f,1,0),h.tilt),-piv);}
static void bulbOn(Mesh&M,V3 p,V3 d){vector<V3> P;vector<float> R;d=norm(d);float r[8]={.13f,.17f,.19f,.18f,.155f,.115f,.06f,.005f};for(int i=0;i<8;i++){P.push_back(p+d*(i*.085f));R.push_back(r[i]);}M.tube(P,R,14,BULB);M.tube({p-d*.42f,p},{.12f,.14f},12,WIRE);}
static void initShot(char s,string wd){Rng r(s=='B'?5:9);
  if(s!='B'){LETTER=s=='D';bough(boughA,{-17,1.5f,9.6f},{1,-.07f,-.085f},25.5f,r);bough(boughA,{-15,6.5f,12.5f},{1,.03f,-.12f},26,r);bough(backA,{17,12,13.5f},{-1,.15f,-.20f},24,r,1.9f,20);bough(backA,{-20,17,6.f},{1,.05f,.02f},17,r,1.9f,20);bough(backA,{-19,15,-7.5f},{1,.10f,-.05f},15,r,1.9f,20);bough(backA,{19,20,-1.f},{-1,.02f,-.12f},14,r,1.9f,18);bough(boughA,{-14,-9,11.2f},{1,-.05f,-.10f},15,r);
    V3 b[9]={{-6.2f,4.6f,8.0f},{4.9f,5.4f,9.3f},{-10.5f,3.2f,7.6f},{9.6f,13,9.9f},{-9.3f,17,5.0f},{-8.4f,16,-8.4f},{10.5f,19.5f,-2.3f},{-1.2f,6.8f,10.4f},{12,12.5f,11.6f}};for(int i=0;i<9;i++)bulbOn(i<3||i==7?boughA:backA,b[i],V3(r.r(-.6f,.6f),r.r(-.4f,.2f),-1));
    V3 fb[6]={{-4.4f,-1.5f,8.5f},{3.5f,-1.1f,8.35f},{-7.6f,-.6f,9.3f},{6.6f,1.2f,8.2f},{-1.6f,2.6f,9.0f},{1.2f,-2.0f,9.6f}};for(auto&q:fb)bulbOn(boughA,q,V3(r.r(-.7f,.7f),r.r(-.7f,-.1f),r.r(-1,-.2f)));
    Mesh g;g.sphere(V3(-9.5f,25,-1.5f),4.2f,96,64,GOLDBALL);backA.add(g);
    ballM.sphere(0,4,360,180,BALL,1);for(auto&t:ballM.t)std::swap(t.b,t.c);addCap(ballM,1);}
  else{ballM.sphere(0,4,360,180,BALL,1);for(auto&t:ballM.t)std::swap(t.b,t.c);addCap(ballM,1);FILE*f=fopen((wd+"/shards.bin").c_str(),"rb");fread(&nSh,4,1,f);for(int i=0;i<nSh;i++){int k;fread(&k,4,1,f);V3 c;fread(&c,12,1,f);vector<V3> p(k);fread(p.data(),12,k,f);shC.push_back(c);shP.push_back(p);}fclose(f);
    f=fopen((wd+"/traj.bin").c_str(),"rb");fread(&nFr,4,1,f);fread(&nBody,4,1,f);fread(&tj0,4,1,f);fread(&tjd,4,1,f);traj.resize((size_t)nFr*nBody);fread(traj.data(),28,traj.size(),f);fclose(f);
    f=fopen((wd+"/parts.bin").c_str(),"rb");fread(&nPf,4,1,f);fread(&nPt,4,1,f);fread(&pt0,4,1,f);fread(&ptd,4,1,f);pin.resize(nPt);fread(pin.data(),24,nPt,f);pts.resize((size_t)nPf*nPt);fread(pts.data(),12,pts.size(),f);fclose(f);
    f=fopen((wd+"/cord.bin").c_str(),"rb");cordP.resize((size_t)nFr*33);fread(cordP.data(),12,cordP.size(),f);fclose(f);
    // shard meshes: outer lacquer, silvered inside, raw glass edge. Vertices keep bauble-space positions (minus the shard centre goes in the transform)
    const float Ro=4,Ri=3.968f;for(int i=0;i<nSh;i++){auto&P=shP[i];V3 c=0;for(auto&p:P)c+=p;c=norm(c);vector<V3> B;for(size_t k=0;k<P.size();k++){V3 a=P[k],b=P[(k+1)%P.size()];int n=max(1,(int)(len(a-b)*4/.16f));for(int j=0;j<n;j++){V3 q=lerp(a,b,j/(float)n);if(j){float s=noise(q*9.f)*.012f+noise(q*31.f)*.004f;float sg=(b.x-a.x)*.61f+(b.y-a.y)*.37f+(b.z-a.z)*.7f>0?1.f:-1.f;q+=norm(cross(b-a,a))*(sg*s*min(1.f,len(a-b)*3));}B.push_back(norm(q));}}int n=B.size(),K=max(2,(int)(len(B[0]-c)*4/.22f));
      for(int s=0;s<2;s++){float R=s?Ri:Ro;uint32_t b0=shardM.p.size();shardM.v(c*R,c*(s?-1.f:1.f),i+1);for(int k=1;k<=K;k++)for(int j=0;j<n;j++){V3 q=norm(lerp(c,B[j],k/(float)K));shardM.v(q*R,q*(s?-1.f:1.f),i+1);}for(int j=0;j<n;j++){int j2=(j+1)%n;shardM.f(b0,b0+1+j,b0+1+j2,s?SILVER:BALL);for(int k=1;k<K;k++){uint32_t a=b0+1+(k-1)*n;shardM.f(a+j,a+n+j,a+j2,s?SILVER:BALL);shardM.f(a+j2,a+n+j,a+n+j2,s?SILVER:BALL);}}}
      for(int j=0;j<n;j++){V3 a=B[j],b=B[(j+1)%n];V3 N=norm(cross(b-a,a));if(dot(N,a-c)<0)N=-N;uint32_t x=shardM.v(a*Ro,N,i+1),y=shardM.v(b*Ro,N,i+1),z=shardM.v(b*Ri,N,i+1),w=shardM.v(a*Ri,N,i+1);shardM.f(x,y,z,EDGE);shardM.f(x,z,w,EDGE);}}
    addCap(shardM,nSh+1,V3(0,0,4.35f));
    setB.quad({-90,-60,0},{180,0,0},{0,150,0},TABLE);setB.quad({-90,90,-4},{0,0,4},{180,0,0},TABLE);
    bough(setB,{-24,15,1.6f},{1,.28f,-.02f},17,r,1.9f,22);bough(setB,{-20,24,2.2f},{1,-.1f,.01f},15,r,1.9f,20);bough(setB,{25,22,1.8f},{-1,.12f,0},16,r,1.9f,20);bough(setB,{-19,-15,1.2f},{1,.18f,-.03f},8.5f,r,1.8f,24);
    setB.sphere({9.6f,21,3.4f},3.4f,96,64,GOLDBALL);setB.sphere({-7.5f,31,4.2f},4.2f,96,64,GOLDBALL);setB.sphere({17.5f,34,4.f},4.f,96,64,STOCKING);
    V3 b[7]={{-15,17,2.6f},{-9.6f,19,1.7f},{16,21,2.8f},{12.2f,28,1.5f},{-13.5f,27,2.9f},{2.4f,33,.7f},{21,18,1.9f}};for(int i=0;i<7;i++)bulbOn(setB,b[i],V3(r.r(-1,1),r.r(-.6f,.2f),r.r(-.1f,.5f)));}}
static Cam camOf(char s,float f){Cam c;if(s=='A'){float u=sstep(-40,250,f);c.o=lerp(V3(-5.5f,-46,2.6f),V3(-2.0f,-40.5f,1.1f),u);c.t=lerp(V3(.4f,0,1.5f),V3(.25f,0,1.0f),u);c.fov=24;c.ap=.62f;}
  else if(s=='B'){float u=sstep(-30,300,f);c.o=lerp(V3(4.5f,-54,8.8f),V3(1.2f,-45,6.6f),u);c.t=lerp(V3(0,0,6.4f),V3(0,0,5.5f),u);c.fov=25.5f;c.ap=.72f;}
  else{float u=sstep(-20,345,f);c.o=lerp(V3(4.0f,-41,.4f),V3(0,-37.5f,.6f),u);c.t=lerp(V3(.1f,0,.6f),V3(0,0,-.25f),u);c.fov=26;c.ap=.60f;}
  c.foc=len(c.t-c.o)-(s=='B'?1.5f:3.0f);return c;}
static Cam shotMid(char s){return camOf(s,s=='A'?NA*.5f:s=='B'?NB*.5f:ND*.6f);}
static void buildFrame(char s,int fi,Cam&c0,Cam&c1){float fa=fi,fb=fi+.5f;c0=camOf(s,fa);c1=camOf(s,fb);
  if(s!='B'){static float b0,b1;Hang h0=s=='A'?hangA(fa):hangD(fa),h1_=s=='A'?hangA(fb):hangD(fb);S->X.push_back({hangC(h0),hangC(h1_),hangQ(h0),hangQ(h1_)});b0=h0.bend;b1=h1_.bend;S->M=boughA;S->M.add(ballM);static size_t nb;nb=boughA.p.size();
    // cord loop: cap ring to branch; the sliding end rides the stem and lets go at the tip
    auto loop=[&](const Hang&h,float fr){vector<V3> P;Q q=hangQ(h);V3 c=hangC(h);V3 ring=c+rot(q,V3(0,0,5.36f));V3 ex=norm(rot(aa(V3(0,0,1),h.yaw*.0f+.5f),V3(1,0,0)));V3 top;float zt=7.72f;bool fr_=h.x.z<-1.0f;top=V3(.0f+h.x.x*1.f,1.5f-1.15f*0-1.3f,zt-.75f*h.slip);float L=2.42f;V3 dir=norm(top-ring);if(len(top-ring)>L||fr_)top=ring+norm(lerp(dir,V3(-.15f,0,1),fr_?.6f:.2f))*L;V3 up=top-ring;for(int i=0;i<=24;i++){float a=2*PI*i/24;float w=.21f*sinf(a)*(1.15f-.3f*cosf(a));P.push_back(ring+up*((1-cosf(a))*.5f)+ex*w+V3(0,.05f*sinf(2*a),0));}return P;};
    {vector<V3> A=loop(h0,fa),B=loop(h1_,fb);Mesh a,b;cord(a,A,.058f,0);cord(b,B,.058f,0);static vector<V3> off;off.assign(a.p.size(),V3(0));for(size_t i=0;i<a.p.size();i++)off[i]=b.p[i]-a.p[i];static uint32_t st;st=S->M.p.size();S->M.add(a);
      S->M.add(backA);
      if(s=='D'){Rng r(31);for(int i=0;i<0;i++){V3 p(r.r(-11,11),r.r(-14,16),r.r(-12,12));float t=fi/60.f;p+=V3(.5f*sinf(t*.7f+i),.4f*cosf(t*.6f+i*2),-.55f*t*r.r(.5f,1.4f)+1.2f);float sz=r.r(.018f,.042f);V3 ax=r.dir();float w=r.r(.6f,2.6f),ph=r.r(0,6);S->X.push_back({p,p,aa(ax,ph+t*w),aa(ax,ph+(t+1/120.f)*w)});uint32_t x=S->X.size()-1,b0_=S->M.p.size();for(int k=0;k<6;k++)S->M.v(V3(cosf(k*PI/3),sinf(k*PI/3),0)*sz,V3(0,0,1),x);for(int k=1;k<5;k++)S->M.f(b0_,b0_+k,b0_+k+1,GLITTER);}}
      static vector<V3> base;S->bend=nullptr;static size_t en;en=st+a.p.size();
      // bend is keyed by position: only front bough vertices respond to the load
      static Scene*sp;sp=S;S->bend=[](V3 p,int k)->V3{const V3*b=sp->M.p.data();return p;};
      finalizeHook=[=](Scene*Z){for(size_t i=0;i<nb;i++){V3 p=Z->M.p[i];float u=max(0.f,(p.x+17)/22.f);Z->w0[i]=p+V3(0,0,b0*u*u*.9f);Z->w1[i]=p+V3(0,0,b1*u*u*.9f);}for(size_t i=0;i<off.size();i++)Z->w1[st+i]=Z->w0[st+i]+off[i];};}}
  else{float t0=timeB(fa),t1=timeB(fb);S->M=setB;bool whole=t1<=0;S->M.add(whole?ballM:shardM);S->X.resize(nSh+2);for(int i=0;i<nSh+1;i++){Bd a=bodyAt(i,t0),b=bodyAt(i,t1);V3 c=i<nSh?shC[i]:V3(0);/* centre offset folded into translation */S->X[i+1]={a.x-rot(a.q,c),b.x-rot(b.q,c),a.q,b.q};}
    if(whole)S->X[1]={V3(0,0,4-262.f*t0),V3(0,0,4-262.f*t1),Q(),Q()};
    float cf=clampf((t0-tj0)/tjd,0,nFr-1.01f);vector<V3> C;for(int i=0;i<33;i++)C.push_back(lerp(cordP[(size_t)cf*33+i],cordP[((size_t)cf+1)*33+i],cf-floorf(cf)));cord(S->M,C,.058f,0);
    if(t0>-.0005f)for(int i=0;i<nPt;i++){V3 a=ptAt(i,t0),b=ptAt(i,t1);auto&p=pin[i];bool g=p.kind<.5f;S->X.push_back({a,b,aa(p.ax,i*1.7f+p.w*max(0.f,t0)),aa(p.ax,i*1.7f+p.w*max(0.f,t1))});uint32_t x=S->X.size()-1,b0=S->M.p.size();if(g){for(int k=0;k<6;k++)S->M.v(V3(cosf(k*PI/3),sinf(k*PI/3),0)*p.size,V3(0,0,1),x);for(int k=1;k<5;k++)S->M.f(b0,b0+k,b0+k+1,GLITTER);}else{Rng r(i);V3 q[4]={V3(r.r(.5f,1.2f),0,0),V3(r.r(-.7f,-.2f),r.r(.5f,1),0),V3(r.r(-.7f,-.2f),-r.r(.5f,1),0),V3(0,0,.35f)};for(auto&k:q)S->M.v(k*p.size,norm(k+V3(0,0,.4f)),x);S->M.f(b0,b0+1,b0+2,DUST);S->M.f(b0,b0+1,b0+3,EDGE);S->M.f(b0+1,b0+2,b0+3,DUST);S->M.f(b0+2,b0,b0+3,DUST);}}}
}
