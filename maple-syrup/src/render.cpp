// Path tracer: thin-lens camera, refractive/absorbing syrup, soft key/rim lights,
// physically sized bokeh, own denoiser and film finish. Usage:
//   render <particles dir> <drop.bin> <out dir> <first> <last> <step> <spp> [scale]
#include <atomic>
#include "bvh.h"
#include <cstdio>
#include <cstdlib>
#include <string>
using namespace std;
struct Rng{uint64_t s;float operator()(){s=s*6364136223846793005ULL+1442695040888963407ULL;uint32_t x=((s>>18)^s)>>27,r=s>>59;x=(x>>r)|(x<<((-r)&31));return (x>>8)*(1.f/16777216.f);}};
enum{PANCAKE,PLATE,TABLE,BUTTER,BERRY,WOOD,SYRUP};
const float IOR=1.48f;static V3 SIG(.22f,1.05f,4.3f);
// ---------- lights: soft windows at infinity
struct Light{V3 d,c;float cosA,soft;V3 t,b;};
static vector<Light> LI;static int SHOT;
static void basis(V3 n,V3&t,V3&b){t=norm(fabsf(n.z)<.9f?cross(V3(0,0,1),n):cross(V3(1,0,0),n));b=cross(n,t);}
static void addL(V3 d,float deg,V3 c){Light l;l.d=norm(d);l.cosA=cosf(deg*M_PI/180);l.c=c;basis(l.d,l.t,l.b);LI.push_back(l);}
static float lprof(const Light&l,float c){return sstep(l.cosA,l.cosA+(1-l.cosA)*.35f,c);}
struct Bulb{V3 p,c;};static vector<Bulb> BU;
static V3 ambient(V3 d){ // room: warm, dim, brighter towards the window side
  float up=d.z*.5f+.5f,bk=d.y*.5f+.5f;return V3(.36f,.27f,.20f)*(.10f+.75f*up*up)+V3(1.0f,.55f,.22f)*(.42f*bk*bk*bk);}
static V3 fullEnv(V3 d){V3 r=ambient(d);for(auto&l:LI){float c=dot(d,l.d);r+=l.c*(.62f*sstep(l.cosA,l.cosA+(1-l.cosA)*1.0f,c));}
  if(SHOT!=1){static const V3 card=norm(V3(-.55f,-.72f,.50f)),c2=norm(V3(.80f,-.45f,.35f));r+=V3(5.6f,4.0f,2.5f)*sstep(.925f,.999f,dot(d,card))+V3(3.8f,2.5f,1.4f)*sstep(.94f,.999f,dot(d,c2));}
  int nb=0;for(auto&b:BU){if(++nb>20)break;float c=dot(d,norm(SHOT==1?b.p:V3(b.p.x*1.5f,b.p.y,b.p.z+62)));if(c>.993f)r+=b.c*(4.5f*sstep(.9935f,.9985f,c));}return r;}
struct Cam{V3 o,f,r,u;float th,lensR,focus;};
static V3 backdrop(const Cam&c,V3 d){ // what the lens sees far behind the set
  float e=d.z,az=d.x;if(SHOT==1){e=e*3.2f+.12f;az=az*3.2f+.22f;}V3 L=mix(V3(.030f,.012f,.005f),V3(.115f,.046f,.015f),sstep(-.35f,.30f,e));
  float g=expf(-((az-.25f)*(az-.25f)*2.2f+(e-.22f)*(e-.22f)*5.f));L+=V3(1.0f,.47f,.15f)*(g*.32f);
  float g2=expf(-((az+.55f)*(az+.55f)*7.f+(e-.05f)*(e-.05f)*9.f));L+=V3(.55f,.20f,.06f)*(g2*.30f);
  for(auto&b:BU){V3 q=b.p-c.o;float D=len(q);q=q/D;float R=c.lensR*fabsf(1/c.focus-1/D);R=max(R,.006f);float a=len(cross(q,d));if(dot(q,d)<0)continue;
    float x=a/R;if(x<1.06f){float k=1-sstep(.93f,1.06f,x);float rim=.80f+.35f*sstep(.55f,.95f,x);L+=b.c*(k*rim*.00095f/(R*R));}}
  return L;}
// ---------- scene
static Mesh SM;static BVH SB;static Mesh FM;static BVH FB;static V3 SOFF;
static void quadGrid(Mesh&m,int nu,int nv,bool wrapU,uint8_t mat,uint8_t inst,uint32_t base){
  // vertices already pushed: (nv+1) rows of nu
  uint32_t total=(nv+1)*nu;vector<V3> n(total,V3(0));
  for(int j=0;j<nv;j++)for(int i=0;i<(wrapU?nu:nu-1);i++){uint32_t a=j*nu+i,b=j*nu+(i+1)%nu,c=a+nu,d=b+nu;
    uint32_t q[6]={a,b,d,a,d,c};for(int k=0;k<6;k++)m.idx.push_back(base+q[k]);m.mat.push_back(mat);m.mat.push_back(mat);m.inst.push_back(inst);m.inst.push_back(inst);
    for(int k=0;k<2;k++){V3 A=m.p[base+q[3*k]],B=m.p[base+q[3*k+1]],C=m.p[base+q[3*k+2]];V3 x=cross(B-A,C-A);for(int z=0;z<3;z++)n[q[3*k+z]]+=x;}}
  for(int r:{0,nv}){V3 a=m.p[base+r*nu],b=m.p[base+r*nu+nu/2];if(len(a-b)<1e-4f){V3 s(0);for(int i=0;i<nu;i++)s+=n[r*nu+i];for(int i=0;i<nu;i++)n[r*nu+i]=s;}}
  for(auto&x:n)m.n.push_back(norm(x));}
static float sideness(float nz){return 1-sstep(.35f,.93f,fabsf(nz));}
static void buildCake(Mesh&m,int ci,float h){const Cake&c=CAKES[ci];int nu=2*M_PI*c.R/h;float flat=c.R-c.rr,arc=M_PI*c.rr,wall=2*(c.H-c.rr);float r0=ci==4?0:3.5f;
  int nt=(flat-r0)/h,na=arc/2/h*1.2f,nw=wall/h+1,nbm=(flat-3.5f)/(h*1.5f);int nv=nt+2*na+nw+nbm;uint32_t base=m.p.size();m.p.resize(base+(size_t)(nv+1)*nu);
  #pragma omp parallel for
  for(int j=0;j<=nv;j++)for(int i=0;i<nu;i++){float th=2*M_PI*i/nu;float r,z;V3 n;float dR=cakeR(c,th)-c.R;
    if(j<=nt){r=mixf(r0,flat,(float)j/nt);z=c.H;n=V3(0,0,1);}
    else if(j<=nt+na){float a=M_PI/2*(j-nt)/na;r=flat+c.rr*sinf(a);z=c.H-c.rr+c.rr*cosf(a);n=V3(sinf(a),0,cosf(a));}
    else if(j<=nt+na+nw){r=c.R;z=c.H-c.rr-wall*(j-nt-na)/nw;n=V3(1,0,0);}
    else if(j<=nt+2*na+nw){float a=M_PI/2*(j-nt-na-nw)/na;r=flat+c.rr*cosf(a);z=-(c.H-c.rr)-c.rr*sinf(a);n=V3(cosf(a),0,-sinf(a));}
    else{r=mixf(flat,3.5f,(float)(j-nt-2*na-nw)/nbm);z=-c.H;n=V3(0,0,-1);}
    r+=dR*sstep(0,c.R,r);float cs=cosf(th),sn=sinf(th);V3 p(r*cs,r*sn,z);V3 N(n.x*cs,n.x*sn,n.z);p.z+=cakeWob(c,p.x,p.y);
    V3 q=p+V3(ci*11.3f,ci*3.1f,0);float s=sideness(n.z);
    float d=(1-s)*(.020f*fbm(q*3.2f,4)-.030f*sstep(.36f,.12f,worley(q*V3(2.6f,2.6f,.1f)))*sstep(-.1f,.5f,vnoise(q*.9f)));
    float w1=worley(q*V3(5.2f,5.2f,6.5f)),w2=worley(q*V3(11.f,11.f,13.f));
    d+=s*(.045f*fbm(q*V3(2.2f,2.2f,3.5f),4)-.085f*sstep(.42f,.12f,w1)-.035f*sstep(.40f,.12f,w2));
    m.p[base+(size_t)j*nu+i]=p+N*d+V3(c.cx,c.cy,c.cz);}
  quadGrid(m,nu,nv,true,PANCAKE,ci,base);}
static void revolve(Mesh&m,const vector<pair<float,float>>&rz,int nu,uint8_t mat,uint8_t inst,V3 off){uint32_t base=m.p.size();for(auto&q:rz)for(int i=0;i<nu;i++){float t=2*M_PI*i/nu;m.p.push_back(off+V3(q.first*cosf(t),q.first*sinf(t),q.second));}
  quadGrid(m,nu,rz.size()-1,true,mat,inst,base);}
static void buildScene(){
  if(SHOT==1)return;Mesh&m=SM;for(int i=0;i<5;i++)buildCake(m,i,i==4?.030f:.036f);
  {vector<pair<float,float>> q;for(int i=0;i<=260;i++){float r=12.0f*i/260;q.push_back({r,plateTop(r)});}
   float z1=plateTop(12);for(int i=1;i<16;i++){float a=M_PI*i/16;q.push_back({12+.13f*sinf(a),z1-.13f+.13f*cosf(a)});}
   for(int i=0;i<=100;i++){float r=12-5.f*i/100;q.push_back({r,plateTop(r)-.26f-.12f*i/100.f});}q.push_back({6.8f,.0f});q.push_back({6.4f,0.f});reverse(q.begin(),q.end());revolve(m,q,720,PLATE,0,V3(0));}
  {uint32_t b=m.p.size();float X=260;m.p.push_back(V3(-X,-60,0));m.p.push_back(V3(X,-60,0));m.p.push_back(V3(X,22,0));m.p.push_back(V3(-X,22,0));for(int i=0;i<4;i++)m.n.push_back(V3(0,0,1));for(uint32_t i:{0u,1u,2u,0u,2u,3u})m.idx.push_back(b+i);m.mat.push_back(TABLE);m.mat.push_back(TABLE);m.inst.push_back(0);m.inst.push_back(0);}
  {Butter B=butter();int nu=480,nv=360;uint32_t b=m.p.size(); // project a sphere onto the rounded-box SDF
   for(int j=0;j<=nv;j++)for(int i=0;i<nu;i++){float t=2*M_PI*i/nu,f=M_PI*(1-(float)j/nv);V3 d(sinf(f)*cosf(t),sinf(f)*sinf(t),cosf(f));d=norm(V3(d.x*B.hx,d.y*B.hy,d.z*B.hz)*V3(1,1,1));
     // superellipsoid direction for even coverage of flat faces
     auto pw=[](float x,float e){return copysignf(powf(fabsf(x),e),x);};float e=.35f;d=V3(pw(sinf(f),e)*pw(cosf(t),e)*B.hx,pw(sinf(f),e)*pw(sinf(t),e)*B.hy,pw(cosf(f),e)*B.hz);
     float c=cosf(B.rot),s=sinf(B.rot);V3 o=B.c,D(c*d.x-s*d.y,s*d.x+c*d.y,d.z);float k=1.5f;for(int it=0;it<60;it++)k-=sdButter(B,o+D*k)/len(D)*.8f;V3 p=o+D*k;
     float l=.012f*fbm(p*2.2f,3)+.006f*vnoise(V3(p.x*1.1f,p.y*9.f,p.z*2));m.p.push_back(p+norm(D)*l);}
   quadGrid(m,nu,nv,true,BUTTER,0,b);}
  for(auto&q:berries()){int nu=200,nv=140;uint32_t b=m.p.size();V3 T,U;basis(q.axis,T,U);
   for(int j=0;j<=nv;j++)for(int i=0;i<nu;i++){float t=2*M_PI*i/nu,f=M_PI*(1-(float)j/nv);float star=.5f+.5f*cosf(5*t+q.seed);float rim=.30f+.075f*star; // calyx crown
     float R=1-.05f*cosf(2*f)*.6f+.008f*vnoise(V3(cosf(t)*2+q.seed,sinf(t)*2,f*2));float cr=expf(-powf((f-rim)/.055f,2));float in=1-sstep(rim-.12f,rim,f);R+=.085f*cr*(.55f+.45f*star)-.16f*in;
     if(f>2.8f)R-=.05f*sstep(2.8f,3.1f,f);
     V3 d=T*(sinf(f)*cosf(t))+U*(sinf(f)*sinf(t))+q.axis*cosf(f);m.p.push_back(q.c+d*(R*q.r*.985f));}
   quadGrid(m,nu,nv,true,BERRY,q.seed,b);}
}
// ---------- syrup surface from particles: Zhu-Bridson level set, smoothed, extended
// into the solids so the liquid sits flush, then marching tetrahedra-free surface nets.
static void netMesh(vector<float>&ph,int NX,int NY,int NZ,float h,V3 org,Mesh&m){
  auto ID=[&](int i,int j,int k){return ((size_t)i*NY+j)*NZ+k;};vector<int> vid(ph.size(),-1);
  vector<vector<V3>> pp(NX);vector<vector<size_t>> pi(NX);
  #pragma omp parallel for schedule(dynamic,4)
  for(int i=0;i<NX-1;i++)for(int j=0;j<NY-1;j++)for(int k=0;k<NZ-1;k++){float c[8];int mk=0;for(int q=0;q<8;q++){c[q]=ph[ID(i+(q&1),j+((q>>1)&1),k+(q>>2))];if(c[q]<0)mk|=1<<q;}
    if(mk==0||mk==255)continue;V3 s(0);int n=0;static const int E[12][2]={{0,1},{2,3},{4,5},{6,7},{0,2},{1,3},{4,6},{5,7},{0,4},{1,5},{2,6},{3,7}};
    for(auto&e:E){float a=c[e[0]],b=c[e[1]];if((a<0)==(b<0))continue;float t=a/(a-b);V3 A(e[0]&1,(e[0]>>1)&1,e[0]>>2),B(e[1]&1,(e[1]>>1)&1,e[1]>>2);s+=A+(B-A)*t;n++;}
    pp[i].push_back(V3(i,j,k)+s/n);pi[i].push_back(ID(i,j,k));}
  m=Mesh();for(int i=0;i<NX;i++)for(size_t q=0;q<pp[i].size();q++){vid[pi[i][q]]=m.p.size();m.p.push_back(pp[i][q]);}
  size_t sx=(size_t)NY*NZ,sy=NZ;
  auto quad=[&](size_t a,size_t b,size_t c,size_t d,bool f){int A=vid[a],B=vid[b],C=vid[c],D=vid[d];if(A<0||B<0||C<0||D<0)return;if(f)swap(B,D);for(int q:{A,B,C,A,C,D})m.idx.push_back(q);};
  for(int i=1;i<NX-1;i++)for(int j=1;j<NY-1;j++)for(int k=1;k<NZ-1;k++){size_t q=ID(i,j,k);bool s=ph[q]<0;
    if(s!=(ph[q+sx]<0))quad(q,q-sy,q-sy-1,q-1,s?0:1);if(s!=(ph[q+sy]<0))quad(q,q-1,q-1-sx,q-sx,s?0:1);if(s!=(ph[q+1]<0))quad(q,q-sx,q-sx-sy,q-sy,s?0:1);}
  // relax vertices (volume-neutral Taubin) for smooth highlights
  size_t n=m.p.size();vector<V3> acc(n);vector<int> cnt(n);
  for(int it=0;it<6;it++){float lam=it&1?-.52f:.5f;fill(acc.begin(),acc.end(),V3(0));fill(cnt.begin(),cnt.end(),0);
    for(size_t t=0;t<m.idx.size();t+=3)for(int e=0;e<3;e++){int a=m.idx[t+e],b=m.idx[t+(e+1)%3];acc[a]+=m.p[b];acc[b]+=m.p[a];cnt[a]++;cnt[b]++;}
    for(size_t i=0;i<n;i++)if(cnt[i])m.p[i]=mix(m.p[i],acc[i]/cnt[i],lam);}
  // normals: gradient of the field, tricubic-ish via central differences of trilinear samples
  auto smp=[&](V3 p){int i=clampf(p.x,0,NX-2),j=clampf(p.y,0,NY-2),k=clampf(p.z,0,NZ-2);float x=p.x-i,y=p.y-j,z=p.z-k;size_t q=ID(i,j,k);
    auto L=[&](size_t q){return mixf(ph[q],ph[q+1],z);};return mixf(mixf(L(q),L(q+sy),y),mixf(L(q+sx),L(q+sx+sy),y),x);};
  m.n.resize(n);
  #pragma omp parallel for
  for(size_t i=0;i<n;i++){V3 p=m.p[i];float e=1.1f;m.n[i]=norm(V3(smp(p+V3(e,0,0))-smp(p-V3(e,0,0)),smp(p+V3(0,e,0))-smp(p-V3(0,e,0)),smp(p+V3(0,0,e))-smp(p-V3(0,0,e))));}
  // average normals once over the one-ring
  vector<V3> nn=m.n;for(int it=0;it<2;it++){for(size_t t=0;t<m.idx.size();t+=3){V3 s=m.n[m.idx[t]]+m.n[m.idx[t+1]]+m.n[m.idx[t+2]];for(int e=0;e<3;e++)nn[m.idx[t+e]]+=s*.35f;}for(size_t i=0;i<n;i++)m.n[i]=nn[i]=norm(nn[i]);}
  for(auto&p:m.p)p=org+p*h;m.mat.assign(m.idx.size()/3,SYRUP);m.inst.assign(m.idx.size()/3,0);}
static vector<float> SSD;static float VH=.055f,SPC=.055f;
// First frame at which each 1 mm cell was touched by syrup. A viscous liquid leaves
// a residual coat wherever it has run; the solver cannot resolve that thin a film.
static vector<uint16_t> WET;static const int WX=216,WZ=132;
static void buildWet(string dir){WET.assign((size_t)WX*WX*WZ,65535);char fn[512];
  for(int fr=0;fr<420;fr++){snprintf(fn,512,"%s/p%04d.bin",dir.c_str(),fr);FILE*f=fopen(fn,"rb");int n=0;if(!f)break;if(fread(&n,4,1,f)!=1){fclose(f);break;}vector<uint16_t> q(n*3);size_t got=fread(q.data(),2,q.size(),f);fclose(f);if(got!=q.size())break;
    #pragma omp parallel for
    for(int i=0;i<n;i++){int a=q[i*3]/65535.f*216,b=q[i*3+1]/65535.f*216,c=q[i*3+2]/65535.f*216;
      for(int x=max(0,a-1);x<=min(WX-1,a+1);x++)for(int y=max(0,b-1);y<=min(WX-1,b+1);y++)for(int z=max(0,c-1);z<=min(WZ-1,c+1);z++){auto&w=WET[((size_t)x*WX+y)*WZ+z];if(w>fr)w=fr;}}}}
static void loadPour(string dir,int fr){if(WET.empty())buildWet(dir);char fn[512];snprintf(fn,512,"%s/p%04d.bin",dir.c_str(),fr);FILE*f=fopen(fn,"rb");int n=0;if(!f||fread(&n,4,1,f)!=1){fprintf(stderr,"no %s\n",fn);exit(1);}vector<uint16_t> q(n*3);if(n&&fread(q.data(),2,q.size(),f)!=q.size())exit(1);fclose(f);
  FM=Mesh();if(!n){FB.build(FM);return;}
  const float L=21.6f; // must match LX in sim_pour.cpp
  V3 org(-L/2,-L/2,0);int NX=L/VH+2,NZ=13.2f/VH+2;auto ID=[&](int i,int j,int k){return ((size_t)i*NX+j)*NZ+k;};size_t N=(size_t)NX*NX*NZ;
  if(SSD.empty()){SSD.resize(N);
    #pragma omp parallel for
    for(int i=0;i<NX;i++)for(int j=0;j<NX;j++)for(int k=0;k<NZ;k++)SSD[ID(i,j,k)]=sdScene(org+V3(i,j,k)*VH);}
  static vector<float> W,ph;static vector<__m128> ac;W.assign(N,0);ac.assign(N,_mm_setzero_ps());
  float R=SPC*3.2f,r=SPC*1.02f;vector<vector<int>> sl(NX);for(int i=0;i<n;i++)sl[min(NX-1,(int)(q[i*3]/65535.f*L/VH))].push_back(i);int ri=ceilf(R/VH);
  for(int pass=0;pass<2*ri+1;pass++){
    #pragma omp parallel for schedule(dynamic,1)
    for(int s=pass;s<NX;s+=2*ri+2>0?2*ri+1:1)for(int id:sl[s]){V3 p(q[id*3]/65535.f*L,q[id*3+1]/65535.f*L,q[id*3+2]/65535.f*L);V3 g=p/VH;
      for(int i=max(0,(int)ceilf(g.x-R/VH));i<=min(NX-1,(int)(g.x+R/VH));i++)for(int j=max(0,(int)ceilf(g.y-R/VH));j<=min(NX-1,(int)(g.y+R/VH));j++)for(int k=max(0,(int)ceilf(g.z-R/VH));k<=min(NZ-1,(int)(g.z+R/VH));k++){
        V3 d=V3(i,j,k)*VH-p;float s2=dot(d,d)/(R*R);if(s2>=1)continue;float w=(1-s2);w=w*w*w;size_t c=ID(i,j,k);ac[c]=_mm_add_ps(ac[c],_mm_set_ps(w,w*p.z,w*p.y,w*p.x));}}}
  ph.assign(N,R);
  #pragma omp parallel for
  for(int i=0;i<NX;i++)for(int j=0;j<NX;j++)for(int k=0;k<NZ;k++){size_t c=ID(i,j,k);float*a=(float*)&ac[c];if(a[3]>1e-6f){V3 x(a[0],a[1],a[2]);ph[c]=min(R,len(V3(i,j,k)*VH-x/a[3])-r*(1+.55f*(1-sstep(.05f,.25f,SSD[c])))+ (a[3]<.25f?(.25f-a[3])*R*2:0));}}
  size_t sx=(size_t)NX*NZ,sy=NZ;
  // fill interior: deep inside the bulk x ~ centroid so phi=-r, fine. Extend into solids:
  static vector<float> p2;
  auto extend=[&]{p2=ph;const float del=.085f;
    #pragma omp parallel for
    for(int i=2;i<NX-2;i++)for(int j=2;j<NX-2;j++)for(int k=2;k<NZ-2;k++){size_t c=ID(i,j,k);float s=SSD[c];if(s>=del||s<-.32f)continue;V3 g(SSD[c+sx]-SSD[c-sx],SSD[c+sy]-SSD[c-sy],SSD[c+1]-SSD[c-1]);g=norm(g);
      V3 x=V3(i,j,k)+g*((del-s)/VH);int a=clampf(x.x,0,NX-2),b=clampf(x.y,0,NX-2),d=clampf(x.z,0,NZ-2);float u=x.x-a,v=x.y-b,w=x.z-d;size_t q=ID(a,b,d);auto Lz=[&](size_t q){return mixf(ph[q],ph[q+1],w);};
      float e=mixf(mixf(Lz(q),Lz(q+sy),v),mixf(Lz(q+sx),Lz(q+sx+sy),v),u);p2[c]=s<0?e+max(0.f,-s-.18f)*1.5f:min(e,ph[c]);
      int wa=x.x*VH*10,wb=x.y*VH*10,wc=x.z*VH*10;if(wa<WX&&wb<WX&&wc<WZ&&WET[((size_t)wa*WX+wb)*WZ+wc]<=fr)p2[c]=min(p2[c],max(s-.075f,-.05f)+(s<0?max(0.f,-s-.18f)*1.5f:0));}
    ph.swap(p2);};
  extend();
  // smoothing runs on a compact list of cells near the liquid; the film on the
  // food is relaxed much further than the free-falling stream
  static vector<uint32_t> li;static vector<float> kk,nv;li.clear();
  {vector<vector<uint32_t>> l(NX);
   #pragma omp parallel for schedule(dynamic,4)
   for(int i=2;i<NX-2;i++)for(int j=2;j<NX-2;j++)for(int k=2;k<NZ-2;k++){size_t c=ID(i,j,k);if(SSD[c]>-.35f&&(ph[c]<R*.999f||ph[c-1]<R*.999f||ph[c+1]<R*.999f||ph[c-sy]<R*.999f||ph[c+sy]<R*.999f||ph[c-sx]<R*.999f||ph[c+sx]<R*.999f))l[i].push_back(c);}
   for(auto&x:l)li.insert(li.end(),x.begin(),x.end());}
  nv.resize(li.size());kk.resize(li.size());int ns=30;
  #pragma omp parallel for
  for(size_t q=0;q<li.size();q++){size_t c=li[q];float nz=(SSD[c+1]-SSD[c-1])/(2*VH);kk[q]=(1-sstep(.30f,.55f,SSD[c]))*sstep(.75f,.97f,nz);}
  for(int it=0;it<ns;it++)for(size_t st:{(size_t)1,sy,sx}){
    #pragma omp parallel for schedule(static)
    for(size_t q=0;q<li.size();q++){size_t c=li[q];float k=it<5?1:kk[q];nv[q]=mixf(ph[c],.25f*(ph[c-st]+ph[c+st])+.5f*ph[c],k);}
    #pragma omp parallel for schedule(static)
    for(size_t q=0;q<li.size();q++)ph[li[q]]=nv[q];}
  netMesh(ph,NX,NX,NZ,VH,org,FM);FB.build(FM);}
// ---------- shot 1 geometry: wooden dipper + revolved liquid profiles
static vector<float> DT;static vector<vector<vector<float>>> DC;static vector<int> DTOP;
static void loadDrop(const char*fn){FILE*f=fopen(fn,"rb");float t;int m;while(fread(&t,4,1,f)==1&&fread(&m,4,1,f)==1){DT.push_back(t);vector<vector<float>> c;for(int i=0;i<m;i++){int n,h;if(fread(&n,4,1,f)!=1||fread(&h,4,1,f)!=1)break;vector<float> o(n*2+1);o[0]=h;if(fread(o.data()+1,4,n*2,f)!=(size_t)n*2)break;c.push_back(o);}DC.push_back(c);}fclose(f);}
const float DR=1.12f,DZ=.80f,TIP=.15f; // dipper radius / vertical semi-axis
static float dipperR(float z){ // z up, tip at z=0; grooved head
  float u=clampf((z-DZ)/DZ,-1,1);float e=z<DZ?DR*sqrtf(max(0.f,1-u*u)):DR;float gr=sstep(.10f,.20f,z);float x=fmodf(z*3.6f+.25f,1.f);float g=sstep(0,.16f,x)*(1-sstep(.42f,.58f,x));return max(0.f,e-gr*.26f*g*min(1.f,e*1.2f));}
// Bodies at an arbitrary time. Slow motion advances by less than one saved snapshot per
// frame, so neighbouring snapshots are blended; without this the drop falls in hops.
static vector<vector<float>> dropAt(float t){int k=clampf(t/5e-4f,0,DC.size()-1);auto cs=DC[k];float fr=clampf(t/5e-4f-k,0,1);if(k+1>=(int)DC.size()||fr<=0)return cs;
  auto near=[&](float z,bool tip){float b=.15f,d=0;for(auto&p:DC[k+1]){float e=(tip?p[p.size()-2]:p[1])-z;if(fabsf(e)<b){b=fabsf(e);d=e;}}return d;};
  for(auto&o:cs){int n=(o.size()-1)/2;bool held=o[0]>0;float z0=o[1],z1=o[2*n-1];
    const vector<float>*m=0;float best=.3f;for(auto&p:DC[k+1])if((p[0]>0)==held){float a=fabsf(p[1]-z0),b=fabsf(p[p.size()-2]-z1);if(a<.15f&&b<.15f&&a+b<best){best=a+b;m=&p;}}
    float d0=m?(*m)[1]-z0:held?0:near(z0,false),d1=m?(*m)[m->size()-2]-z1:near(z1,true);if(!m&&!held)d0=d1; // body splits or merges in between: just carry it along
    int pn=m?(m->size()-1)/2:0,j=0;float p0=m?(*m)[1]:0,p1=m?(*m)[m->size()-2]:1;
    for(int i=0;i<n;i++){float s=(o[1+2*i]-z0)/max(1e-9f,z1-z0);
      if(m&&i>0&&i<n-1){float x=p0+s*(p1-p0);while(j<pn-2&&(*m)[1+2*(j+1)]<x)j++;float za=(*m)[1+2*j],zb=(*m)[3+2*j],u=clampf((x-za)/max(1e-9f,zb-za),0,1);o[2+2*i]=mixf(o[2+2*i],mixf((*m)[2+2*j],(*m)[4+2*j],u),fr);}
      o[1+2*i]+=fr*mixf(d0,d1,s);}}
  return cs;}
static void dropFrame(float t){auto cs=dropAt(t);
  FM=Mesh();bool first=true;for(auto&o:cs){int n=(o.size()-1)/2;bool held=o[0]>0;vector<float> z(n),a(n);for(int i=0;i<n;i++){z[i]=o[1+2*i];a[i]=o[2+2*i];}
    vector<pair<float,float>> q; // (r, z up)
    // resample r^2(z) finely, smooth, keep round tips
    int M=held?900:700;float z0=z[0],z1=z[n-1];vector<float> A(M+1),Z(M+1);int j=0;for(int i=0;i<=M;i++){float s=(float)i/M;s=held?1-(1-s)*(1-s)*.35f-(1-s)*.65f:.5f-.5f*cosf(M_PI*s);float x=mixf(z0,z1,s);while(j<n-2&&z[j+1]<x)j++;float u=clampf((x-z[j])/max(1e-9f,z[j+1]-z[j]),0,1);
      auto tg=[&](int i){if(i<=0||i>=n-1)return 0.f;return (a[i+1]-a[i-1])/(z[i+1]-z[i-1]);};float h=z[j+1]-z[j],m0=tg(j)*h,m1=tg(j+1)*h;if(j==0)m0=a[1]-a[0];if(j==n-2)m1=a[n-1]-a[n-2];
      float u2=u*u,u3=u2*u;A[i]=max(0.f,(2*u3-3*u2+1)*a[j]+(u3-2*u2+u)*m0+(-2*u3+3*u2)*a[j+1]+(u3-u2)*m1);Z[i]=x;}
    for(int it=0;it<30;it++){float p=A[0];for(int i=1;i<M;i++){float c=A[i];A[i]=.25f*(p+A[i+1])+.5f*c;p=c;}}
    if(held){ // coat of syrup over the dipper, blended into the hanging thread
      vector<pair<float,float>> up;const float OV=.055f;
      auto coat=[&](float zz){float zt=zz-TIP,s=0,w=0;for(int k=-6;k<=6;k++){float q=dipperR(max(0.f,zt+k*.018f)),g=expf(-k*k/12.f);s+=q*g;w+=g;}return max(s/w,dipperR(max(0.f,zt)))+OV;};
      const float z1=TIP+.13f;float r1=coat(z1),dr=(coat(z1+.02f)-coat(z1-.02f))/.04f,ln=sqrtf(1+dr*dr);float ra=sqrtf(A[0]);int ks=1;while(ks<M&&Z[ks]<.03f)ks++;float sl=clampf((ra-sqrtf(A[ks]))/max(.01f,Z[ks]),0.f,2.f),cm=1/sqrtf(1+sl*sl);
      for(int i=0;i<=300;i++){float u=i/300.f,v=1-u,L0=.16f*cm,L1=.26f;up.push_back({v*v*v*ra+3*v*v*u*(ra+L0*sl)+3*v*u*u*(r1-dr/ln*L1)+u*u*u*r1,3*v*v*u*L0+3*v*u*u*(z1-L1/ln)+u*u*u*z1});}
      for(int i=1;i<=700;i++){float zz=z1+(1.7f+TIP-z1)*i/700;up.push_back({coat(zz),zz});}
      for(int i=M;i>=0;i--)q.push_back({sqrtf(A[i]),-Z[i]});q[0].first=0;for(size_t i=1;i<up.size();i++)q.push_back(up[i]);q.push_back({0,1.71f+TIP});
      // smooth the joint
      for(int it=0;it<400;it++){float p=q[M-90].first;for(int i=M-89;i<M+150;i++){float c=q[i].first;q[i].first=.25f*(p+q[i+1].first)+.5f*c;p=c;}}
    }else{for(int i=M;i>=0;i--)q.push_back({sqrtf(A[i]),-Z[i]});q[0].first=q[M].first=0;}
    revolve(FM,q,360,SYRUP,0,V3(0));first=false;}
  if(SM.p.empty()){vector<pair<float,float>> q;for(int i=0;i<=1200;i++){float z=1.69f*powf((float)i/1200,1.4f);q.push_back({i?dipperR(z):0.f,z+.004f+TIP});}q.push_back({0,1.70f+TIP});revolve(SM,q,420,WOOD,0,V3(0));SB.build(SM);}
  FB.build(FM);}
// ---------- shading
struct Surf{V3 p,n,ng;int mat,inst;V3 alb;float coat,rough;};
static void shade(const Hit&h,V3 o,V3 d,Surf&s,bool cheap=false){const uint32_t*I=&SM.idx[h.tri*3];V3 a=SM.p[I[0]],b=SM.p[I[1]],c=SM.p[I[2]];s.ng=norm(cross(b-a,c-a));s.n=norm(SM.n[I[0]]*(1-h.u-h.v)+SM.n[I[1]]*h.u+SM.n[I[2]]*h.v);
  s.p=a*(1-h.u-h.v)+b*h.u+c*h.v;s.mat=SM.mat[h.tri];s.inst=SM.inst[h.tri];if(dot(s.ng,d)>0){s.ng=-s.ng;}if(dot(s.n,s.ng)<0)s.n=-s.n;s.coat=0;s.rough=0;V3 p=s.p;
  auto bump=[&](auto f,float e,float k){float f0=f(p);V3 g(f(p+V3(e,0,0))-f0,f(p+V3(0,e,0))-f0,f(p+V3(0,0,e))-f0);g=g/e;s.n=norm(s.n-(g-s.n*dot(g,s.n))*k);};
  if(cheap){static const V3 A[]={V3(.62f,.36f,.14f),V3(.62f,.57f,.50f),V3(.13f,.055f,.022f),V3(.93f,.76f,.34f),V3(.07f,.08f,.17f),V3(.5f,.27f,.11f)};s.alb=A[s.mat];if(s.mat==PANCAKE)s.alb=mix(V3(.80f,.58f,.28f),V3(.50f,.23f,.07f),sstep(.6f,.95f,fabsf(s.n.z)));return;}
  switch(s.mat){
  case PANCAKE:{const Cake&c=CAKES[s.inst];V3 l=p-V3(c.cx,c.cy,c.cz);V3 q=l+V3(s.inst*11.3f,s.inst*3.1f,0);float r=sqrtf(l.x*l.x+l.y*l.y),R=cakeR(c,atan2f(l.y,l.x));l.z-=cakeWob(c,l.x,l.y);
    float edge=(R-r)/c.rr;float br=sstep(.10f,.80f,edge+.38f*fbm(q*2.3f,3))*sstep(.10f,.42f,fabsf(l.z)-.02f+.12f*vnoise(q*3.f)); // browned faces vs pale side
    float mo=fbm(q*1.15f,5),fi=fbm(q*V3(9,9,9),3),sp=sstep(.40f,.10f,worley(q*V3(2.6f,2.6f,.1f)))*sstep(-.1f,.5f,vnoise(q*.9f));
    V3 brown=mix(V3(.60f,.285f,.085f),V3(.33f,.115f,.030f),sstep(-.35f,.45f,mo+.35f*fi));brown=mix(brown,V3(.76f,.47f,.18f),.75f*sp);brown=mix(brown,V3(.70f,.38f,.13f),.5f*(1-sstep(.5f,2.2f,edge+mo)));
    V3 pale=mix(V3(.87f,.66f,.35f),V3(.78f,.52f,.22f),sstep(-.4f,.5f,fbm(q*V3(3,3,5),4)));float w=worley(q*V3(5.2f,5.2f,6.5f));pale=mix(V3(.70f,.43f,.17f),pale,sstep(.12f,.45f,w));
    s.alb=mix(pale,brown,br)*(1+.16f*fi);bump([&](V3 x){return fbm((x+V3(s.inst*11.3f,s.inst*3.1f,0))*24.f,2);},.012f,.011f);s.coat=.35f;s.rough=.42f;break;}
  case PLATE:s.alb=V3(.62f,.57f,.50f);s.coat=.8f;s.rough=.16f;break;
  case TABLE:{float pl=floorf(p.y/9.f+.35f);float fy=p.y/9.f+.35f-pl;V3 q(p.x*.05f+pl*17.3f,p.y*.9f,pl*3.7f);float g=fbm(q+V3(0,fbm(q*.7f,3)*2.2f,0),5);float ring=.5f+.5f*sinf(26*g+fbm(V3(p.x*.3f,p.y*6,1),3)*3);
    s.alb=mix(V3(.20f,.088f,.036f),V3(.085f,.032f,.013f),.65f*ring+.3f*vnoise(V3(pl*3.3f,1,2)));s.alb=s.alb*(.25f+.75f*sstep(0,.018f,min(fy,1-fy)));s.coat=.15f;s.rough=.5f;break;}
  case BUTTER:s.alb=V3(.93f,.76f,.34f);s.coat=.9f;s.rough=.18f;break;
  case BERRY:{const Berry&b=berries()[s.inst];V3 l=(p-b.c)/b.r;float f=acosf(clampf(dot(norm(l),b.axis),-1,1));float bl=sstep(-.35f,.45f,fbm(l*2.2f+V3(s.inst*3.f),4)+.10f);V3 skin(.018f,.016f,.055f),wax(.13f,.165f,.33f);s.alb=mix(skin,wax,.75f*bl);
    float in=1-sstep(.20f,.34f,f);s.alb=mix(s.alb,V3(.05f,.03f,.045f),in*.8f);s.coat=.8f*(1-.5f*bl);s.rough=.16f+.22f*bl;bump([&](V3 x){return fbm(x*16.f,2);},.02f,.006f);break;}
  case WOOD:{V3 q(p.x*2.2f,p.y*9.f,p.z*1.3f);float g=fbm(q*1.6f,4);s.alb=mix(V3(.62f,.36f,.16f),V3(.36f,.17f,.06f),sstep(-.35f,.4f,g));s.coat=.3f;s.rough=.35f;break;}}}
static V3 T3(V3 s,float t){return V3(expf(-s.x*t),expf(-s.y*t),expf(-s.z*t));}
static float fres(float c,float n1,float n2,float&ct){float r=n1/n2,s2=r*r*(1-c*c);if(s2>=1){ct=0;return 1;}ct=sqrtf(1-s2);float a=(n1*c-n2*ct)/(n1*c+n2*ct),b=(n1*ct-n2*c)/(n1*ct+n2*c);return .5f*(a*a+b*b);}
static void fluidN(const Hit&h,V3 d,V3&n,V3&ng){const uint32_t*I=&FM.idx[h.tri*3];V3 a=FM.p[I[0]],b=FM.p[I[1]],c=FM.p[I[2]];ng=norm(cross(b-a,c-a));n=norm(FM.n[I[0]]*(1-h.u-h.v)+FM.n[I[1]]*h.u+FM.n[I[2]]*h.v);if(dot(n,ng)<0)n=-n;}
static V3 shadowT(V3 p,V3 l,bool in,bool simple=false){Hit h;h.t=1e9;if(SB.trace<true>(p,l,1e-3f,h))return V3(0);V3 T(1);if(simple&&SHOT!=1)return T;
  for(int i=0;i<10;i++){h.t=1e9;if(!FB.trace<false>(p,l,1e-3f,h))break;V3 n,ng;fluidN(h,l,n,ng);bool leaving=dot(ng,l)>0;if(leaving)T*=T3(SIG,h.t);float c=fabsf(dot(n,l));float F=.04f+.96f*powf(1-c,5);T=T*(1-F);p=p+l*h.t;if(T.x<1e-3f)break;}
  return T;}
static V3 cosHemi(V3 n,Rng&r){float a=2*M_PI*r(),z=1-2*r(),s=sqrtf(max(0.f,1-z*z));return norm(n*1.0001f+V3(s*cosf(a),s*sinf(a),z));}
static V3 direct(V3 p,V3 n,V3 ng,bool in,Rng&r,bool one,V3 alb,V3 wo,float coat,float rough){V3 L(0);int s=0,e=LI.size();float w=1;if(one){s=min((int)(r()*e),e-1);w=e;e=s+1;}
  int pick=one?-1:1+(int)(r()*1.9999f);for(int i=s;i<e;i++){auto&l=LI[i];if(!one){if(i&&i!=pick)continue;w=i?2:1;}float c=1-r()*(1-l.cosA),q=sqrtf(max(0.f,1-c*c)),a=2*M_PI*r();V3 d=l.t*(q*cosf(a))+l.b*(q*sinf(a))+l.d*c;float nl=dot(n,d);if(nl<=0||dot(ng,d)<=0)continue;
    float pw=2*(1-l.cosA)*nl*lprof(l,c)*w;if(pw<=0)continue;V3 f=alb;if(coat>0){V3 h=norm(d+wo);float nh=max(0.f,dot(n,h)),nv=max(.05f,dot(n,wo)),a=rough*rough,a2=a*a,q=nh*nh*(a2-1)+1;float D=a2/(q*q),k=a*.5f,G=1/((nl*(1-k)+k)*(nv*(1-k)+k)),F=(in?.004f:.04f+.96f*powf(1-max(0.f,dot(h,d)),5));f+=V3(D*G*F*.25f*coat);}L+=l.c*f*shadowT(p+ng*1.5e-3f,d,in,one)*pw;}return L;} // radiance/pi folded in
struct Feat{V3 alb,n;float z;bool bg=false;};
static V3 trace(V3 o,V3 d,bool in,Rng&rng,int depth,int diff,bool spec,Feat*ft,const Cam*cam,V3 bg);
static V3 trace(V3 o,V3 d,bool in,Rng&rng,int depth,int diff,bool spec,Feat*ft,const Cam*cam,V3 bg){
  V3 T(1),L(0);float dist=0;bool prim=cam!=nullptr;V3 fa(1);
  for(;depth<16;depth++){
    Hit h;h.t=1e9;bool hs=SB.trace<false>(o,d,1e-4f,h);Hit hf;hf.t=h.t;bool hl=false;if(diff==0||SHOT==1)hl=FB.trace<false>(o,d,1e-4f,hf);else if(in){T*=T3(SIG,.18f);in=false;}
    if(!hs&&!hl){if(in)T*=T3(SIG,.3f);if(prim){L+=T*bg;if(ft){ft->alb=V3(1);ft->n=V3(0);ft->z=60;ft->bg=true;}}else{L+=T*(spec?fullEnv(d):ambient(d));if(ft)ft->alb=fa;}return L;}
    if(hl){V3 n,ng;fluidN(hf,d,n,ng);bool ent=dot(ng,d)<0;if(!ent)T*=T3(SIG,hf.t);if(ft&&dist==0&&prim){ft->n=n;ft->z=hf.t;}dist+=hf.t;V3 p=o+d*hf.t;V3 N=ent?n:-n;V3 NG=ent?ng:-ng;float c=-dot(N,d);if(c<.02f){N=norm(N+NG*(.1f));c=max(.02f,-dot(N,d));}
      float ct,F=fres(c,ent?1:IOR,ent?IOR:1,ct);V3 rd=norm(d+N*(2*c));if(dot(rd,NG)<=0)rd=norm(rd-NG*(2*dot(rd,NG)-1e-3f));float r=ent?1/IOR:IOR;V3 td=norm(d*r+N*(r*c-ct));
      if(ent&&prim&&ft){ // split the first interface: cheap way to kill Fresnel noise
        if(F>.002f)L+=T*F*trace(p+NG*2e-4f,rd,in,rng,depth+4,diff,true,nullptr,nullptr,V3(0));T=T*(1-F);if(F>=1)return L;o=p-NG*2e-4f;d=td;in=true;prim=false;
      }else if(rng()<F){o=p+NG*2e-4f;d=rd;in=!ent;}else{o=p-NG*2e-4f;d=td;in=ent;}
      prim=false;if(max(T.x,T.y)<.004f)return L;continue;}
    // --- opaque
    if(in)T*=T3(SIG,h.t);Surf s;shade(h,o,d,s,diff>0);
    if(ft){if(prim&&s.mat==TABLE){ft->n=V3(0);ft->z=60;ft->alb=V3(1);}else{if(prim){ft->n=s.n;ft->z=h.t;}ft->alb=T*s.alb;}ft=nullptr;}
    prim=false;V3 p=s.p;
    if(s.mat==BUTTER&&diff<2){ // short random walk for the buttery glow
      V3 q=p-s.ng*2e-3f,wd=-cosHemi(s.ng,rng);V3 al(.998f,.976f,.80f);V3 tt(1);bool ok=false;
      for(int k=0;k<48;k++){float st=-logf(max(1e-6f,1-rng()))*.045f;Hit w;w.t=st;if(SB.trace<false>(q,wd,1e-5f,w)&&w.t<st){Surf e;shade(w,q,wd,e,true);if(e.mat==BUTTER){p=e.p;s.ng=-e.ng;s.n=dot(e.n,s.ng)<0?-e.n:e.n;ok=true;}break;}
        q=q+wd*st;tt*=al;float z=1-2*rng(),a=2*M_PI*rng(),x=sqrtf(max(0.f,1-z*z));wd=V3(x*cosf(a),x*sinf(a),z);}
      if(ok){Hit w;w.t=1e9;s.alb=tt*V3(1,.92f,.70f);}else s.alb=s.alb*.8f;}
    float cv=max(.05f,-dot(s.n,d));float F=s.coat*(in?.004f:.04f+.96f*powf(1-cv,5)*(1-s.rough));
    L+=T*direct(p,s.n,s.ng,in,rng,diff>0,s.alb,-d,diff?0:s.coat,s.rough);
    if(F>.003f){ // glossy coat
      float pF=diff?F:max(F,.0f);if(rng()<pF){V3 m=s.n;float a=s.rough*s.rough,u=rng(),c=sqrtf((1-u)/(1+(a*a-1)*u)),q=sqrtf(max(0.f,1-c*c)),f=2*M_PI*rng();V3 t,b;basis(s.n,t,b);m=t*(q*cosf(f))+b*(q*sinf(f))+s.n*c;V3 rd=norm(d-m*(2*dot(m,d)));if(dot(rd,s.ng)<=0)return L;
        o=s.p+s.ng*1e-3f;d=rd;spec=false;if(++diff>4)return L;continue;}}
    T*=s.alb;if(++diff>2)return L;float q=max(T.x,max(T.y,T.z));if(diff>1){q=clampf(q,.05f,.95f);if(rng()>q)return L;T=T/q;}
    o=p+s.ng*1.5e-3f;d=cosHemi(s.n,rng);if(dot(d,s.ng)<=0)return L;spec=false;}
  return L;}
// ---------- denoiser: feature-guided NL-means on albedo-demodulated radiance
struct Buf{vector<float> c[3],v[3],a[3],n[3],z,av;};
static void denoise(int W,int H,Buf&b,float k){
  size_t N=(size_t)W*H;vector<float> ac[3],w(N,0.f);for(auto&x:ac)x.assign(N,0.f);const int R=7;const int TH=68;
  // smooth the variance estimate
  for(int c=0;c<3;c++){auto s=b.v[c];
    #pragma omp parallel for
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){float t=0,n=0;for(int j=max(0,y-2);j<=min(H-1,y+2);j++)for(int i=max(0,x-2);i<=min(W-1,x+2);i++){t+=s[j*W+i];n++;}b.v[c][y*W+x]=t/n;}}
  #pragma omp parallel for schedule(dynamic,1)
  for(int ty=0;ty<H;ty+=TH){int y0=ty,y1=min(H,ty+TH);vector<float> d2((TH+4)*W),bx((TH+4)*W),fw(TH*W);
    for(int dy=-R;dy<=R;dy++)for(int dx=-R;dx<=R;dx++){int xa=max(0,-dx),xb=min(W,W-dx);
      for(int y=y0-1;y<=y1;y++){float*D=&d2[(y-y0+1)*W];int yy=clampf(y,0,H-1),yq=clampf(yy+dy,0,H-1);size_t p=(size_t)yy*W,q=(size_t)yq*W+dx;
        #pragma omp simd
        for(int x=xa;x<xb;x++){float s=0;
          #define CH(Q){float A=b.c[Q][p+x],B=b.c[Q][q+x],va=b.v[Q][p+x],vb=b.v[Q][q+x];float d=A-B;s+=(d*d-(va+min(va,vb)))/(1e-5f+k*k*(va+vb)+4e-5f*A*A);}
          CH(0)CH(1)CH(2)
          D[x]=s*(1/3.f);}
        for(int x=0;x<xa;x++)D[x]=1e3f;for(int x=xb;x<W;x++)D[x]=1e3f;
        float*Bx=&bx[(y-y0+1)*W];
        #pragma omp simd
        for(int x=1;x<W-1;x++)Bx[x]=D[x-1]+D[x]+D[x+1];
        Bx[0]=D[0]*3;Bx[W-1]=D[W-1]*3;}
      for(int y=y0;y<y1;y++){int yq=y+dy;if(yq<0||yq>=H)continue;size_t p=(size_t)y*W,q=(size_t)yq*W+dx;float*B0=&bx[(y-y0)*W],*B1=B0+W,*B2=B1+W;
        #pragma omp simd
        for(int x=xa;x<xb;x++){float d=max(0.f,(B0[x]+B1[x]+B2[x])*(1/9.f));
          float na=b.n[0][p+x]-b.n[0][q+x],nb=b.n[1][p+x]-b.n[1][q+x],nc=b.n[2][p+x]-b.n[2][q+x];float f=(na*na+nb*nb+nc*nc)*9.f;
          float a0=b.a[0][p+x]-b.a[0][q+x],a1=b.a[1][p+x]-b.a[1][q+x],a2=b.a[2][p+x]-b.a[2][q+x];f+=(a0*a0+a1*a1+a2*a2)*12.f/(.02f+b.a[1][p+x]);
          float dz=(b.z[p+x]-b.z[q+x])/b.z[p+x];f+=dz*dz*900;f*=b.av[p+x];
          float e=d+f;float u=max(0.f,1-e*.25f);u*=u;float ww=u*u; // compact exp(-e)
          w[p+x]+=ww;ac[0][p+x]+=ww*b.c[0][q+x];ac[1][p+x]+=ww*b.c[1][q+x];ac[2][p+x]+=ww*b.c[2][q+x];}}}}
  for(int c=0;c<3;c++)for(size_t i=0;i<N;i++)b.c[c][i]=w[i]>1e-4f?ac[c][i]/w[i]:b.c[c][i];}
// Out-of-focus pixels average many surfaces, so their guide features are noisy:
// smooth the guides there, relax their weight, then divide albedo out of radiance.
static void prefilter(int W,int H,Buf&b){
  size_t N=(size_t)W*H;vector<float> m(N);const int R=6;
  auto box=[&](vector<float>&a){vector<float> t(N);
    #pragma omp parallel for
    for(int y=0;y<H;y++){float s=0;float*p=&a[(size_t)y*W];for(int x=-R;x<=R;x++)s+=p[(int)clampf(x,0,W-1)];for(int x=0;x<W;x++){t[(size_t)y*W+x]=s/(2*R+1);s+=p[min(W-1,x+R+1)]-p[max(0,x-R)];}}
    #pragma omp parallel for
    for(int bx=0;bx<W;bx+=64){int xe=min(W,bx+64);for(int x=bx;x<xe;x++){float s=0;for(int y=-R;y<=R;y++)s+=t[(size_t)clampf(y,0,H-1)*W+x];for(int y=0;y<H;y++){a[(size_t)y*W+x]=s/(2*R+1);s+=t[(size_t)min(H-1,y+R+1)*W+x]-t[(size_t)max(0,y-R)*W+x];}}}};
  m=b.av;box(m);for(auto&x:m)x=sstep(.0006f,.012f,x);auto f=m;
  for(auto*v:{&b.a[0],&b.a[1],&b.a[2],&b.n[0],&b.n[1],&b.n[2],&b.z}){auto t=*v;box(t);box(t);for(size_t i=0;i<N;i++)(*v)[i]=mixf((*v)[i],t[i],f[i]);}
  for(size_t i=0;i<N;i++){b.av[i]=1/(1+30*f[i]);for(int c=0;c<3;c++){float A=b.a[c][i]+.03f;b.c[c][i]/=A;b.v[c][i]/=A*A;}}}
// Edge-preserving 5x5 median on what is left of the sparkle in defocused areas.
static void despeckle(int W,int H,Buf&b){for(int it=0;it<2;it++)for(int c=0;c<3;c++){auto s=b.c[c];
  #pragma omp parallel for schedule(dynamic,8)
  for(int y=2;y<H-2;y++)for(int x=2;x<W-2;x++){size_t i=(size_t)y*W+x;if(b.av[i]>=.9f)continue;float m=clampf((.9f-b.av[i])/.5f,0,1);
    float v[25];int n=0;for(int j=-2;j<3;j++)for(int k=-2;k<3;k++)v[n++]=s[i+j*W+k];nth_element(v,v+12,v+25);b.c[c][i]=mixf(s[i],v[12],m);}}}
// ---------- cameras
static float ease(float x){x=clampf(x,0,1);return x*x*x*(x*(x*6-15)+10);}
static Cam look(V3 o,V3 t,float fovY,float lens,V3 focusP){Cam c;c.o=o;c.f=norm(t-o);c.r=norm(cross(c.f,V3(0,0,1)));c.u=cross(c.r,c.f);c.th=tanf(fovY*M_PI/360);c.lensR=lens;c.focus=dot(focusP-o,c.f);return c;}
static float dropTime(float s){ // screen seconds -> simulation seconds (high-speed-camera ramp)
static float tp=0;if(!tp){tp=.4f;for(size_t i=0;i<DC.size();i++)if(DC[i].size()>1){tp=DT[i];break;}}
  const float K[][2]={{0,.05f},{1.2f,.38f*tp},{2.4f,.67f*tp},{3.2f,.82f*tp},{4.0f,.925f*tp},{4.7f,tp-.006f},{5.4f,tp+.009f},{6.1f,tp+.022f}};const int n=8;
  auto S=[&](int i){return (K[i+1][1]-K[i][1])/(K[i+1][0]-K[i][0]);};auto M=[&](int i){if(i==0)return S(0);if(i==n-1)return S(n-2);float a=S(i-1),b=S(i);return 2*a*b/(a+b);};
  int i=0;while(i<n-2&&s>K[i+1][0])i++;float h=K[i+1][0]-K[i][0],u=(s-K[i][0])/h,u2=u*u,u3=u2*u;return (2*u3-3*u2+1)*K[i][1]+(u3-2*u2+u)*h*M(i)+(-2*u3+3*u2)*K[i+1][1]+(u3-u2)*h*M(i+1);}
static float tipZ(float t){float m=0;for(auto&o:dropAt(t))m=max(m,o[o.size()-2]);return m;}
static Cam camera(int fr){float t=fr/30.f;
  if(SHOT==1){float tp=0,w=0;for(int k=-12;k<=12;k++){float g=expf(-k*k/50.f);tp+=g*tipZ(dropTime(clampf(t+k/30.f,0,6)));w+=g;}tp/=w;
    float follow=max(0.f,tp-.62f);float lag=follow*mixf(.965f,.88f,ease((t-5.2f)/.9f));float a=-.10f+.035f*t;float D=mixf(9.2f,8.3f,ease(t/4));V3 q(0,0,-.30f-lag);
    return look(q+V3(D*sinf(a),-D*cosf(a),.22f),q,9.6f,.27f,V3(0,0,q.z)+V3(sinf(a),-cosf(a),0)*.12f);}
  if(SHOT==2){float u=ease((t-6)/8);V3 o=mix(V3(-3.6f,-17.2f,11.6f),V3(1.2f,-18.0f,9.2f),u),q=mix(V3(-.15f,-1.1f,6.25f),V3(.1f,-2.2f,5.15f),u);return look(o,q,mixf(24.f,25.5f,u),.36f,mix(V3(-.4f,-2.1f,6.1f),V3(0,-4.6f,5.8f),ease((t-7.6f)/3.2f)));}
  float u=sstep(0,1,(t-13.7f)/6.3f);V3 o=mix(V3(3.4f,-18.5f,7.6f),V3(-3.2f,-33.5f,13.6f),u),q=mix(V3(.7f,-3.6f,4.5f),V3(0,-.2f,3.75f),u);return look(o,q,mixf(22,24.5f,u),mixf(.44f,.62f,u),mix(V3(.8f,-5.5f,4.6f),V3(0,-3.6f,5.6f),u));}
static void setup(){LI.clear();BU.clear();
  if(SHOT==1){addL(V3(.55f,.85f,.42f),17,V3(15,9.6f,4.9f));addL(V3(-.92f,.35f,.25f),11,V3(8,5.0f,2.5f));addL(V3(-.55f,-.8f,.10f),22,V3(7.5f,6.0f,4.4f));SIG=V3(.50f,2.5f,8.0f);}
  else{addL(V3(.42f,.80f,.80f),15,V3(31,19.5f,9.8f));addL(V3(-.80f,.46f,.62f),11,V3(16,9.6f,4.8f));addL(V3(-.35f,-.75f,.95f),24,V3(1.55f,1.42f,1.28f));SIG=V3(.33f,1.15f,4.0f);}
  Rng r{77};for(int i=0;i<(SHOT==1?46:64);i++){float y=95+90*r(),az=(r()*2-1)*.62f;float x=y*az;float z=(SHOT==1?-34+72*r():-38+46*r());float w=r();V3 c=mix(V3(1.25f,.44f,.08f),V3(1.2f,.66f,.22f),w);if(r()<.12f)c=V3(1,.32f,.12f);float b=.35f+1.5f*r()*r();BU.push_back({V3(x,y,z),c*b});}}
static V3 tone(V3 c){auto f=[](float x){x=max(0.f,x);const float a=2.51f,b=.03f,cc=2.43f,d=.59f,e=.14f;x*=.62f;return clampf((x*(a*x+b))/(x*(cc*x+d)+e),0,1);};float l=dot(c,V3(.2126f,.7152f,.0722f));V3 o(f(c.x),f(c.y),f(c.z));float lt=f(l);V3 k=l>1e-6f?c*(lt/l):c;o=mix(o,V3(min(k.x,1.f),min(k.y,1.f),min(k.z,1.f)),.18f);auto g=[](float x){return x<=.0031308f?12.92f*x:1.055f*powf(x,1/2.4f)-.055f;};return V3(g(o.x),g(o.y),g(o.z));}
int main(int ac,char**av){
  string pd=av[1],od=av[3];int f0=atoi(av[4]),f1=atoi(av[5]),st=atoi(av[6]),spp=atoi(av[7]);float sc=ac>8?atof(av[8]):1;if(ac>9)SPC=atof(av[9])*.5f;if(ac>10)VH=atof(av[10]);
  int W=1920*sc,H=1080*sc;loadDrop(av[2]);int cur=0;
  for(int fr=f0;fr<=f1;fr+=st){double t0=omp_get_wtime();int sh=fr<180?1:fr<420?2:3;char fn[512];snprintf(fn,512,"%s/f%04d.ppm",od.c_str(),fr);
    if(FILE*e=fopen(fn,"rb")){fclose(e);continue;}
    if(sh!=cur){bool re=(cur==1||cur==0||sh==1);SHOT=sh;cur=sh;setup();if(re){SM=Mesh();SB=BVH();buildScene();if(sh!=1)SB.build(SM);}}
    if(sh==1)dropFrame(dropTime(fr/30.f));else loadPour(pd,fr-180);
    double t1=omp_get_wtime();Cam C=camera(fr);Buf b;size_t N=(size_t)W*H;for(int c=0;c<3;c++){b.c[c].resize(N);b.v[c].resize(N);b.a[c].resize(N);b.n[c].resize(N);}b.z.resize(N);b.av.resize(N);
    #pragma omp parallel for schedule(dynamic,1)
    for(int ty=0;ty<(H+15)/16*((W+15)/16);ty++){int bx=ty%((W+15)/16)*16,by=ty/((W+15)/16)*16;for(int y=by;y<min(H,by+16);y++)for(int x=bx;x<min(W,bx+16);x++){
      size_t i=(size_t)y*W+x;Rng r{(uint64_t)i*9781ULL+(uint64_t)fr*26699ULL*1000003ULL};r();r.s^=hash3(x,y,fr)*0x9E3779B97F4A7C15ULL;r();r();
      V3 sum(0),a(0),nn(0);float z=0,z2=0;V3 bat[4];V3 bg;{float px=(2*(x+.5f)/W-1)*C.th*W/H,py=(1-2*(y+.5f)/H)*C.th;bg=backdrop(C,norm(C.f+C.r*px+C.u*py));}
      float lx=r(),ly=r();int used=0;bool allbg=true;
      for(int s=0;s<spp;s++){if(s==8&&allbg)break;if(s==spp/2&&SHOT!=1&&z>s*59.9f)break;float jx=r(),jy=r();float px=(2*(x+jx)/W-1)*C.th*W/H,py=(1-2*(y+jy)/H)*C.th;V3 d=C.f+C.r*px+C.u*py;V3 fp=C.o+d*C.focus;
        float u=(s+r())/spp;float v=fmodf(s*.61803399f+lx,1.f);u=fmodf(u+ly,1.f);float rr=C.lensR*sqrtf(u);V3 o=C.o+C.r*(rr*cosf(2*M_PI*v))+C.u*(rr*sinf(2*M_PI*v));d=norm(fp-o);
        Feat f{V3(1),V3(0),60,false};V3 L=trace(o,d,false,r,0,0,true,&f,&C,bg);if(!(L.x+L.y+L.z<1e6f))L=V3(0);float m=max(L.x,max(L.y,L.z));if(m>9)L=L*(9/m);if(!f.bg)allbg=false;z2+=f.z*f.z;
        sum+=L;bat[s&3]+=L;a+=f.alb;nn+=f.n;z+=f.z;used++;}
      float iv=1.f/used;V3 al=a*iv;V3 A(1);b.av[i]=max(0.f,z2*iv-z*iv*z*iv)/max(1e-6f,z*iv*z*iv);V3 c=sum*iv;V3 va(0);for(int q=0;q<4;q++){V3 e=bat[q]*(4*iv)-c;va+=e*e;}va=va*(1/12.f);
      if(allbg)va=V3(0);
      for(int q=0;q<3;q++){float Aq=(&A.x)[q];b.c[q][i]=(&c.x)[q]/Aq;b.v[q][i]=(&va.x)[q]/(Aq*Aq);b.a[q][i]=(&al.x)[q];b.n[q][i]=(&nn.x)[q]*iv;}b.z[i]=z*iv;}}
    double t2=omp_get_wtime();prefilter(W,H,b);if(!getenv("RAW"))denoise(W,H,b,.55f);despeckle(W,H,b);double t3=omp_get_wtime();
    // --- finish: bloom, vignette, tone curve, fine grain
    vector<V3> im(N);for(size_t i=0;i<N;i++)im[i]=V3(b.c[0][i]*(b.a[0][i]+.03f),b.c[1][i]*(b.a[1][i]+.03f),b.c[2][i]*(b.a[2][i]+.03f));
    int w4=W/4,h4=H/4;vector<V3> bl(w4*h4),tm(w4*h4);for(int y=0;y<h4;y++)for(int x=0;x<w4;x++){V3 s(0);for(int j=0;j<4;j++)for(int i=0;i<4;i++){V3 c=im[(y*4+j)*W+x*4+i];float l=max(c.x,max(c.y,c.z));s+=c*(max(0.f,l-1.3f)/max(l,1e-4f));}bl[y*w4+x]=s/16;}
    int R=max(2,(int)(9*sc));for(int it=0;it<3;it++){
      #pragma omp parallel for
      for(int y=0;y<h4;y++)for(int x=0;x<w4;x++){V3 s(0);for(int k=-R;k<=R;k++)s+=bl[y*w4+(int)clampf(x+k,0,w4-1)];tm[y*w4+x]=s/(2*R+1);}
      #pragma omp parallel for
      for(int y=0;y<h4;y++)for(int x=0;x<w4;x++){V3 s(0);for(int k=-R;k<=R;k++)s+=tm[(int)clampf(y+k,0,h4-1)*w4+x];bl[y*w4+x]=s/(2*R+1);}}
    vector<uint8_t> o8(N*3);
    #pragma omp parallel for
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){float fx=clampf((x+.5f)/4-.5f,0,w4-1.001f),fy=clampf((y+.5f)/4-.5f,0,h4-1.001f);int X=fx,Y=fy;fx-=X;fy-=Y;V3 g=mix(mix(bl[Y*w4+X],bl[Y*w4+X+1],fx),mix(bl[Y*w4+w4+X],bl[Y*w4+w4+X+1],fx),fy);
      float u=(2*(x+.5f)/W-1),v=(2*(y+.5f)/H-1);float vg=1-.30f*sstep(.55f,1.55f,sqrtf(u*u+v*v*.8f));V3 c=(im[(size_t)y*W+x]+g*.30f)*vg;c=tone(c);uint32_t h=hash3(x,y,fr*7+3);float gn=(h01(h)+h01(h*0x9E3779B1u)-1)*.011f;
      for(int q=0;q<3;q++)o8[((size_t)y*W+x)*3+q]=clampf(((&c.x)[q]+gn)*255+.5f,0,255);}
    string tmp=string(fn)+".tmp";FILE*f=fopen(tmp.c_str(),"wb");fprintf(f,"P6\n%d %d\n255\n",W,H);fwrite(o8.data(),1,o8.size(),f);fclose(f);rename(tmp.c_str(),fn);
    printf("f%04d geom %.1f trace %.1f denoise %.1f syrupTris %zu\n",fr,t1-t0,t2-t1,t3-t2,FM.idx.size()/3);fflush(stdout);}
}
