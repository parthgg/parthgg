// Path tracer for "Rewind": Embree ray queries, GGX layered materials, environment + emitter sampling with MIS,
// thin lens, true motion blur, physically sized bokeh. OIDN removes residual noise. Output: linear half-float RGB.
#include "room.h"
#include <embree4/rtcore.h>
#include <immintrin.h>
#include <omp.h>
#include <sys/stat.h>
extern "C"{typedef void*OD;typedef void*OF;OD oidnNewDevice(int);void oidnCommitDevice(OD);OF oidnNewFilter(OD,const char*);void oidnSetSharedFilterImage(OF,const char*,void*,int,size_t,size_t,size_t,size_t,size_t);void oidnSetFilter1b(OF,const char*,bool);void oidnCommitFilter(OF);void oidnExecuteFilter(OF);int oidnGetDeviceError(OD,const char**);void oidnReleaseFilter(OF);}
struct Xf{V3 c0,c1;Q q0,q1;};
struct Scene{Mesh M;vector<Xf> X{Xf()};vector<V3> w0,w1;RTCScene s=nullptr;std::function<V3(V3,int)> bend;
  struct L{uint32_t t;float cdf;};vector<L> em;float emT=0;vector<float> emP;bool useEnv=true;}*S;
RTCDevice dev;
// ---- environment light map
int EW=0,EH=0;vector<V3> env;const int CW=1024,CH=512;vector<float> cMarg,cCond;vector<float> cPdf;
static V3 envAt(V3 d){float u=atan2f(d.y,d.x)*(.5f/PI);u-=floorf(u);float v=acosf(clampf(d.z,-1,1))/PI;float x=u*EW-.5f,y=v*EH-.5f;int X=floorf(x),Y=floorf(y);float a=x-X,b=y-Y;auto g=[&](int i,int j){i=(i%EW+EW)%EW;j=j<0?0:j>=EH?EH-1:j;return env[(size_t)j*EW+i];};return lerp(lerp(g(X,Y),g(X+1,Y),a),lerp(g(X,Y+1),g(X+1,Y+1),a),b);}
static void envBuild(){cPdf.assign(CW*CH,0);int k=EW/CW;for(int j=0;j<EH;j++)for(int i=0;i<EW;i++)cPdf[(j/k)*CW+i/k]+=lum(env[(size_t)j*EW+i])/(k*k);double tot=0;cMarg.assign(CH+1,0);cCond.assign((CW+1)*CH,0);
  float avg=0;for(float f:cPdf)avg+=f/(CW*CH);for(int j=0;j<CH;j++){float s=sinf((j+.5f)/CH*PI);double r=0;for(int i=0;i<CW;i++){cPdf[j*CW+i]=(cPdf[j*CW+i]+.05f*avg)*s;r+=cPdf[j*CW+i];cCond[j*(CW+1)+i+1]=r;}for(int i=0;i<=CW;i++)cCond[j*(CW+1)+i]/=r;tot+=r;cMarg[j+1]=tot;}
  for(auto&f:cMarg)f/=tot;for(int j=0;j<CH;j++){float s=sinf((j+.5f)/CH*PI);for(int i=0;i<CW;i++)cPdf[j*CW+i]=cPdf[j*CW+i]/tot*CW*CH/(2*PI*PI*s);}}
static float envPdf(V3 d){float u=atan2f(d.y,d.x)*(.5f/PI);u-=floorf(u);int i=min(CW-1,(int)(u*CW)),j=min(CH-1,(int)(acosf(clampf(d.z,-1,1))/PI*CH));return cPdf[j*CW+i];}
static V3 envSample(Rng&r,float&pdf){float a=r.f(),b=r.f();int j=std::upper_bound(cMarg.begin(),cMarg.end(),a)-cMarg.begin()-1;j=min(max(j,0),CH-1);float*c=&cCond[j*(CW+1)];int i=std::upper_bound(c,c+CW+1,b)-c-1;i=min(max(i,0),CW-1);float u=(i+r.f())/CW*2*PI,v=(j+r.f())/CH*PI;pdf=cPdf[j*CW+i];return{sinf(v)*cosf(u),sinf(v)*sinf(u),cosf(v)};}
// ---- textures
int TW=0,TH_=0;vector<uint8_t> letter;
static float letterAt(float u,float v){float x=u*TW-.5f,y=v*TH_-.5f;if(x<1||y<1||x>=TW-2||y>=TH_-2)return 0;int X=x,Y=y;float a=x-X,b=y-Y;uint8_t*p=&letter[(size_t)Y*TW+X];return((p[0]*(1-a)+p[1]*a)*(1-b)+(p[TW]*(1-a)+p[TW+1]*a)*b)/255.f;}
static float letterD(V3 l){float lon=atan2f(l.x,-l.y),lat=asinf(clampf(l.z/len(l),-1,1));return letterAt(lon/2.10f+.5f,.5f-(lat+.02f)/1.26f);}
static V3 blackbody(float t){return lerp(V3(1.f,.30f,.05f),V3(1.f,.62f,.28f),t);}
struct Surf{V3 n,diff,F0,emit;float a=.3f,coat=0,ca=.05f,trans=0;bool two=true;};
bool LETTER=false;static thread_local Rng tr(5);static float r_dummy(){return tr.f();}
static float woodRing(V3 p){int pl=floorf(p.y/8.6f);float o=h1(pl,1,2)*40,o2=h1(pl,5,2)*30;V3 q(p.x*.030f+o,p.y+o2,p.z);float cy=(fmodf(p.y+8600,8.6f)-4.3f)*(.55f+.3f*h1(pl,2,8))+5.5f*(h1(pl,9,4)-.3f);float w=1.9f*fbm(V3(p.x*.045f+o,p.y*.13f,o2),3)+.35f*fbm(V3(p.x*.16f,p.y*.8f+o,3),3);return sqrtf(cy*cy+1.2f+.004f*(p.x+o)*(p.x+o)*.35f)*2.3f+w*3.2f;}
static float woodH(V3 p){float e=fabsf(fmodf(p.y+8600,8.6f)-4.3f);float gap=sstep(4.23f,4.30f,e);float r=woodRing(p);float f=r-floorf(r);float late=powf(f,4);float pores=max(0.f,noise(V3(p.x*1.1f,p.y*26,1))-.25f)*(.3f+late);return -gap*.10f-pores*.010f+late*.0025f+.010f*fbm(V3(p.x*.12f,p.y*.35f,9),2)+.0009f*noise(V3(p.x*7,p.y*60,4));}
static Surf shade(int m,V3 l,V3 w,V3 n,V3 d){Surf s;s.n=n;s.emit=0;s.diff=0;s.F0=0;switch(m){
  case BALL:{V3 u=l*1.1f;float e=.0050f;V3 g(noise(u),noise(u+V3(19,0,0)),noise(u+V3(0,37,0)));V3 g2(noise(l*4.3f),noise(l*4.3f+V3(19,0,0)),noise(l*4.3f+V3(0,37,0)));s.F0=V3(.80f,.022f,.026f);s.a=.006f;s.coat=1;s.ca=.004f;float hz=.5f+.5f*fbm(l*1.7f+V3(3,3,3),4);V3 per=g*e+g2*.0009f;
      if(LETTER){float D=letterD(l);if(D>.42f){float k=sstep(.47f,.53f,D);float h=.004f;V3 t,b;basis(n,t,b);float dx=letterD(l+t*.02f)-letterD(l-t*.02f),dy=letterD(l+b*.02f)-letterD(l-b*.02f);float edge=1-sstep(.55f,.95f,D);V3 lf(noise(l*9.f),noise(l*9.f+V3(5,0,0)),noise(l*9.f+V3(0,9,0)));if(r_dummy()<k){s.F0=V3(1.0f,.64f,.21f);s.a=.19f;s.coat=0;s.n=norm(n-(t*dx+b*dy)*.9f*edge+lf*.05f);return s;}}}
      float dust=sstep(.62f,.95f,noise(l*23.f)*.5f+.5f)*.012f;s.diff=V3(.7f,.6f,.55f)*(dust*hz);s.n=norm(n+per);break;}
  case SILVER:{V3 g(noise(l*1.1f),noise(l*1.1f+V3(19,0,0)),noise(l*1.1f+V3(0,37,0)));s.n=norm(n+g*.012f);s.F0=V3(.93f,.90f,.86f);s.a=.03f;break;}
  case EDGE:s.diff=V3(.20f,.075f,.07f);s.F0=V3(.30f,.22f,.21f);s.a=.12f;s.coat=1;s.ca=.05f;break;
  case CAP:{float br=noise(V3(l.x*3,l.y*3,l.z*60));s.F0=V3(1.0f,.73f,.36f);s.a=.055f+.05f*fabsf(br);s.n=norm(n+V3(noise(l*7.f),noise(l*7.f+V3(9,0,0)),noise(l*7.f+V3(0,9,0)))*.035f);break;}
  case GLITTER:s.F0=V3(1.0f,.70f,.30f);s.a=.10f;s.diff=V3(.16f,.085f,.02f);break;
  case DUST:s.F0=V3(.92f,.60f,.58f);s.a=.05f;s.coat=1;break;
  case GOLDBALL:s.F0=V3(.98f,.74f,.42f);s.a=.16f;break;
  case TABLE:{if(n.z>.5f){float e=.012f;float h=woodH(w);float hx=(woodH(w+V3(e,0,0))-h)/e,hy=(woodH(w+V3(0,e,0))-h)/e;s.n=norm(V3(-hx,-hy,1));}int pl=floorf(w.y/8.6f);float r=woodRing(w),f=r-floorf(r);float late=sstep(.35f,.95f,f)*(1-sstep(.95f,1,f));float fib=noise(V3(w.x*.7f,w.y*22,2))*.5f+.5f;float pores=sstep(.25f,.7f,noise(V3(w.x*1.1f,w.y*26,1)));V3 c=lerp(V3(.150f,.066f,.028f),V3(.052f,.019f,.0085f),late*.85f);c=c*(.72f+.5f*fib)*(.75f+.5f*h1(pl,3,3))*(1-.55f*pores);c=c*(1+.35f*fbm(V3(w.x*.05f,w.y*.2f,8),3));float e=fabsf(fmodf(w.y+8600,8.6f)-4.3f);c=c*(1-.9f*sstep(4.2f,4.28f,e));s.diff=c;s.coat=.95f;s.ca=.10f+.10f*(.5f+.5f*fbm(w*.55f,4))+.05f*pores;break;}
  case NEEDLE:{float v=.5f+.5f*noise(w*.0f+l*1.3f);float v2=h1((int)floorf(l.x*4),(int)floorf(l.y*4),(int)floorf(l.z*4));s.diff=lerp(V3(.085f,.190f,.070f),V3(.20f,.31f,.095f),v)*(.75f+.5f*v2);if(n.z<-.2f)s.diff=lerp(s.diff,V3(.09f,.13f,.09f),.5f);s.coat=.9f;s.ca=.24f;s.trans=.38f;break;}
  case BARK:{float v=.5f+.5f*fbm(V3(l.x*3,l.y*9,l.z*9),4);s.diff=lerp(V3(.055f,.030f,.016f),V3(.19f,.115f,.06f),v);s.coat=.25f;s.ca=.4f;break;}
  case CORD:{s.F0=V3(.86f,.60f,.27f);s.a=.30f;s.diff=V3(.10f,.05f,.015f);s.n=norm(n+V3(noise(l*70.f),noise(l*70.f+V3(9,0,0)),noise(l*70.f+V3(0,9,0)))*.35f);break;}
  case BULB:s.emit=blackbody(.42f)*(S->useEnv?34.f:44.f);break;
  case WIRE:s.diff=V3(.015f,.03f,.012f);s.coat=1;s.ca=.2f;break;
  case WALL:{s.diff=V3(.34f,.245f,.185f)*(1+.08f*fbm(w*.03f,3));break;}
  case CEIL:s.diff=V3(.55f,.50f,.44f);break;
  case FLOOR:{float b=floorf(w.x/14);float g=.5f+.5f*noise(V3(w.x*1.1f,w.y*.05f,b));s.diff=lerp(V3(.10f,.048f,.021f),V3(.20f,.105f,.05f),g)*(.75f+.5f*h1(b,floorf((w.y+h1(b,4,4)*150)/150),2));s.coat=1;s.ca=.22f;break;}
  case TRIM:s.diff=V3(.62f,.57f,.50f);s.coat=.5f;s.ca=.3f;break;
  case FIRE:{float x=w.x*.055f,z=(w.z+110)/64;float t=fbm(V3(x*2.2f,z*1.3f-1.1f,3),5)*.75f+.05f;float tongues=.62f+.38f*sinf(x*5+3*t);float k=sstep(z*.95f-.12f,z*.95f+.30f,tongues*.62f+t*.55f);float hot=sstep(.15f,1.f,k*(1.1f-z));s.emit=lerp(V3(1.f,.16f,.018f),V3(1.f,.55f,.17f),hot)*(k*k*34*(1.15f-.7f*z))+V3(.02f,.008f,.003f);if(k<.08f&&w.y<360)s.emit=V3(-1);break;}
  case WINDOW:{float z=clampf((w.z+45)/170,0,1);float yy=w.x+w.y;float trees=sstep(.0f,.05f,z-(.22f+.12f*fbm(V3(yy*.035f,1,1),4)+.10f*fabsf(noise(V3(yy*.11f,2,1)))));V3 sky=lerp(V3(1.15f,.95f,1.05f),V3(.26f,.48f,1.12f),sstep(.15f,.95f,z));V3 snow=V3(.50f,.62f,.90f);s.emit=lerp(lerp(snow,V3(.07f,.10f,.16f),sstep(.08f,.13f,z)),sky,trees)*5.2f;break;}
  case SHADE:s.emit=V3(1.f,.62f,.30f)*9.f;break;
  case FLAME:s.emit=V3(1.f,.55f,.20f)*50.f;break;
  case FABRIC:s.diff=V3(.115f,.14f,.125f)*(1+.2f*noise(w*.6f));break;
  case BRICK:{float r=floorf(w.z/7);float bx=(w.x+w.y+(((int)r)&1)*9)/18;float e=max(fabsf(bx-floorf(bx)-.5f)*18-8.2f,fabsf(w.z/7-r-.5f)*7-2.8f);V3 c=lerp(V3(.21f,.075f,.05f),V3(.12f,.05f,.038f),h1(floorf(bx),r,3));s.diff=lerp(c,V3(.25f,.22f,.19f),sstep(-.3f,.2f,e));break;}
  case RNEEDLE:s.diff=V3(.028f,.060f,.024f);s.trans=.2f;s.coat=.5f;s.ca=.4f;break;
  case PICTURE:{float q=fbm(V3(w.x*.05f,w.y*.05f,w.z*.05f),3);s.diff=lerp(V3(.10f,.14f,.15f),V3(.42f,.36f,.27f),sstep(-.2f,.25f,q));break;}
  case STOCKING:s.diff=V3(.36f,.018f,.018f);s.coat=.35f;s.ca=.3f;break;
  case RUG:{float q=sinf(w.x*.25f)*sinf(w.y*.25f);s.diff=lerp(V3(.17f,.022f,.022f),V3(.21f,.06f,.04f),sstep(.1f,.5f,q))*(1+.25f*noise(w*.9f));break;}
  case WAX:s.diff=V3(.72f,.64f,.50f);s.trans=.3f;break;}
  return s;}
// ---- BSDF: optional dielectric coat over (metal | diffuse with thin transmission)
static float D_(float nh2t,float a){float a2=a*a;float t=nh2t;float k=1-t+t/a2;return 1/(PI*a2*k*k);} // t = sin^2(n,h)
static float G1(float c,float a){float c2=c*c;return 2*c/(c+sqrtf(a*a+(1-a*a)*c2));}
static float fr(float c,float f){float m=clampf(1-c,0,1);float m2=m*m;return f+(1-f)*m2*m2*m;}
static V3 fr3(float c,V3 f){float m=clampf(1-c,0,1);float m2=m*m;m=m2*m2*m;return f+(V3(1)-f)*m;}
struct Lobe{float pc,ps,pd;};
static Lobe lobes(const Surf&s,float nv){float c=s.coat*fr(nv,.045f),m=maxc(s.F0)*(1-c),d=maxc(s.diff)*(1-c);if(c>0)c=max(c,.12f);float t=c+m+d+1e-9f;return{c/t,m/t,d/t};}
static V3 evalB(const Surf&s,V3 v,V3 l,float&pdf,const Lobe&k){float nv=dot(s.n,v),nl=dot(s.n,l);pdf=0;V3 f=0;if(nv<=1e-4f)return 0;float co=s.coat*fr(nv,.045f);
  if(nl<=0){if(s.trans>0){pdf=k.pd*s.trans*-nl/PI;return s.diff*(s.trans*-nl/PI*(1-co));}return 0;}
  V3 h=norm(v+l);V3 cr=cross(s.n,h);float st=min(1.f,dot(cr,cr)),vh=max(1e-4f,dot(v,h));
  if(k.pc>0){float D=D_(st,s.ca),g=G1(nv,s.ca);f+=V3(s.coat*fr(vh,.045f)*D*g*G1(nl,s.ca)/(4*nv));pdf+=k.pc*D*g/(4*nv);}
  if(k.ps>0){float D=D_(st,s.a),g=G1(nv,s.a);f+=fr3(vh,s.F0)*(D*g*G1(nl,s.a)/(4*nv)*(1-co));pdf+=k.ps*D*g/(4*nv);}
  if(k.pd>0){f+=s.diff*((1-s.trans)*nl/PI*(1-co));pdf+=k.pd*(1-s.trans)*nl/PI;}return f;}
static V3 sampB(const Surf&s,V3 v,Rng&r,const Lobe&k){float u=r.f();V3 t,b;basis(s.n,t,b);if(u<k.pc+k.ps){float a=u<k.pc?s.ca:s.a;V3 w(dot(v,t),dot(v,b),dot(v,s.n));V3 e=norm(V3(a*w.x,a*w.y,w.z));V3 T1,T2;float l2=e.x*e.x+e.y*e.y;T1=l2>1e-12f?V3(-e.y,e.x,0)/sqrtf(l2):V3(1,0,0);T2=cross(e,T1);float q=sqrtf(r.f()),p=2*PI*r.f();float x=q*cosf(p),y=q*sinf(p),ss=.5f*(1+e.z);y=(1-ss)*sqrtf(max(0.f,1-x*x))+ss*y;V3 n=T1*x+T2*y+e*sqrtf(max(0.f,1-x*x-y*y));V3 h=norm(V3(a*n.x,a*n.y,max(1e-6f,n.z)));h=t*h.x+b*h.y+s.n*h.z;return h*(2*dot(v,h))-v;}
  float q=sqrtf(r.f()),p=2*PI*r.f();float z=sqrtf(max(0.f,1-q*q));if(r.f()<s.trans)z=-z;return norm(t*(q*cosf(p))+b*(q*sinf(p))+s.n*z);}
// ---- ray queries
static vector<uint32_t> gId[2];static vector<Tri> gT[2];
struct Hit{float t;uint32_t p;float u,v;V3 ng;};
static bool trace(V3 o,V3 d,float tm,float tn,Hit&h){RTCRayHit r;r.ray.org_x=o.x;r.ray.org_y=o.y;r.ray.org_z=o.z;r.ray.tnear=tn;r.ray.dir_x=d.x;r.ray.dir_y=d.y;r.ray.dir_z=d.z;r.ray.time=tm;r.ray.tfar=1e9f;r.ray.mask=-1;r.ray.flags=0;r.hit.geomID=RTC_INVALID_GEOMETRY_ID;r.hit.instID[0]=RTC_INVALID_GEOMETRY_ID;rtcIntersect1(S->s,&r);if(r.hit.geomID==RTC_INVALID_GEOMETRY_ID)return false;h={r.ray.tfar,gId[r.hit.geomID][r.hit.primID],r.hit.u,r.hit.v,V3(r.hit.Ng_x,r.hit.Ng_y,r.hit.Ng_z)};return true;}
static bool occl(V3 o,V3 d,float tm,float tf){RTCRay r;r.org_x=o.x;r.org_y=o.y;r.org_z=o.z;r.tnear=2e-3f;r.dir_x=d.x;r.dir_y=d.y;r.dir_z=d.z;r.time=tm;r.tfar=tf;r.mask=-1;r.flags=0;rtcOccluded1(S->s,&r);return r.tfar<0;}
static Surf surfAt(const Hit&h,V3 o,V3 d,float tm,V3&P,V3&ng){const Mesh&M=S->M;Tri t=M.t[h.p];int m=M.m[h.p];float w=1-h.u-h.v;V3 l=M.p[t.a]*w+M.p[t.b]*h.u+M.p[t.c]*h.v;V3 n=norm(M.n[t.a]*w+M.n[t.b]*h.u+M.n[t.c]*h.v);uint32_t xi=M.xf[t.a];
  if(m==BALL||m==SILVER){if(xi){n=norm(l)*(m==BALL?1.f:-1.f);}}
  const Xf&x=S->X[xi];if(xi)n=rot(nl(x.q0,x.q1,tm),n);P=o+d*h.t;ng=norm(h.ng);if(dot(ng,d)>0)ng=-ng;if(dot(n,ng)<0)n=-n;if(m==SILVER&&!xi){m=GOLDBALL;}
  Surf s=shade(m,l,P,n,d);if(dot(s.n,d)>-.01f){s.n=norm(s.n-d*(dot(s.n,d)+.02f));}return s;}
static V3 directL(const Surf&s,V3 P,V3 ng,V3 v,float tm,Rng&r,const Lobe&k){V3 L=0;float am=1;if(k.pc>0)am=min(am,s.ca);if(k.ps>0)am=min(am,s.a);if(k.pd<=0&&am<.03f)return 0;auto off=[&](V3 l){return P+ng*(dot(l,ng)>0?1.5e-3f:-1.5e-3f);};
  if(S->useEnv){float pe;V3 l=envSample(r,pe);float pb;V3 f=evalB(s,v,l,pb,k);if(maxc(f)>0&&(dot(l,ng)>0||s.trans>0)&&!occl(off(l),l,tm,1e9f))L+=f*envAt(l)*(1/(pe+pb));}
  if(S->em.size()){float u=r.f();size_t i=std::lower_bound(S->em.begin(),S->em.end(),u,[](const Scene::L&a,float b){return a.cdf<b;})-S->em.begin();i=min(i,S->em.size()-1);uint32_t ti=S->em[i].t;Tri t=S->M.t[ti];V3 a=S->w0[t.a],e1=S->w0[t.b]-a,e2=S->w0[t.c]-a;float q=sqrtf(r.f()),z=r.f();V3 p=a+e1*(1-q)+e2*(q*z);V3 g=cross(e1,e2);float A=len(g)*.5f;g=g/(2*A);V3 l=p-P;float d2=dot(l,l),d=sqrtf(d2);l=l/d;float c=fabsf(dot(l,g));if(c>1e-4f){float pl=S->emP[ti]/A*d2/c;float pb;V3 f=evalB(s,v,l,pb,k);if(maxc(f)>0&&(dot(l,ng)>0||s.trans>0)&&!occl(off(l),l,tm,d*(1-1e-3f)-2e-3f)){Surf es=shade(S->M.m[ti],p,p,g,l);if(es.emit.x>0)L+=f*es.emit*(1/(pl+pb));}}}
  return L;}
// ---- camera, with a background plate that is the light map convolved with the lens aperture
struct Cam{V3 o,t;float fov,foc,ap;};
struct Plate{int N=0;float half;V3 f,r,u;vector<V3> c;V3 at(V3 d){float z=dot(d,f);if(z<=.05f)return envAt(d);float x=(dot(d,r)/z/half*.5f+.5f)*N-.5f,y=(-dot(d,u)/z/half*.5f+.5f)*N-.5f;if(x<0||y<0||x>=N-1||y>=N-1)return envAt(d);int X=x,Y=y;float a=x-X,b=y-Y;V3*q=&c[(size_t)Y*N+X];return lerp(lerp(q[0],q[1],a),lerp(q[N],q[N+1],a),b);}}plate;
static void makePlate(V3 dir,float coc,float halfAng){Plate&p=plate;p.N=2000;p.half=tanf(halfAng);p.f=norm(dir);p.r=norm(cross(p.f,V3(0,0,1)));p.u=cross(p.r,p.f);int N=p.N;vector<V3> a((size_t)N*N);p.c.assign((size_t)N*N,V3(0));
  #pragma omp parallel for schedule(dynamic,8)
  for(int y=0;y<N;y++)for(int x=0;x<N;x++){V3 s=0;for(int k=0;k<9;k++){float X=((x+(k%3+.5f)/3)/N*2-1)*p.half,Y=-((y+(k/3+.5f)/3)/N*2-1)*p.half;s+=envAt(norm(p.f+p.r*X+p.u*Y));}a[(size_t)y*N+x]=s/9;}
  vector<V3> pre((size_t)(N+1)*N);
  #pragma omp parallel for
  for(int y=0;y<N;y++){V3 s=0;for(int x=0;x<N;x++){s+=a[(size_t)y*N+x];pre[(size_t)y*(N+1)+x+1]=s;}}
  float R0=coc/p.half*N*.5f;const int K=6;float rr[K]={1.0f,.985f,.97f,.955f,.90f,.80f},ww[K]={.30f,.26f,.22f,.14f,.05f,.03f};
  #pragma omp parallel for schedule(dynamic,8)
  for(int y=0;y<N;y++)for(int k=0;k<K;k++){float R=R0*rr[k];float ar=0;int iR=ceilf(R);for(int j=-iR;j<=iR;j++){float h=sqrtf(max(0.f,R*R-j*j));if(h<=0&&j)continue;/* nine-blade iris, slightly rounded */int w=max(0,(int)(h+.5f));ar+=2*w+1;}float g=ww[k]/ar;for(int j=-iR;j<=iR;j++){float h=R*R-j*j;if(h<0)continue;int w=(int)(sqrtf(h)+.5f);int yy=min(max(y+j,0),N-1);V3*q=&pre[(size_t)yy*(N+1)];for(int x=0;x<N;x++){int l=max(0,x-w),e=min(N,x+w+1);p.c[(size_t)y*N+x]+=(q[e]-q[l])*g;}}}}
struct Px{V3 c,a,n;};
static Px path(V3 o,V3 d,float tm,V3 pd,Rng&r){Px out;out.a=0;out.n=0;V3 T=1,L=0;float pb=0;bool spec=true;int nd=0;for(int b=0;b<8;b++){Hit h;if(!trace(o,d,tm,b?1e-3f:1.f,h)){V3 e=S->useEnv?(b?envAt(d):plate.at(pd)):V3(0);if(b==0){out.c=e;out.a=e/(1+maxc(e));return out;}float w=1;if(pb>0&&S->useEnv){w=pb/(pb+envPdf(d));}V3 q=T*e*w;float m=maxc(q),cl=spec?60:14;if(m>cl)q=q*(cl/m);L+=q;if(b==1&&spec)out.a=min(1.f,1.f)*(q/(1+maxc(q)));break;}
    V3 P,ng;Surf s=surfAt(h,o,d,tm,P,ng);
    if(s.emit.x<0){o=P+d*1e-2f;continue;}
    if(maxc(s.emit)>0){float w=1;if(pb>0&&S->em.size()){Tri t=S->M.t[h.p];float A=len(cross(S->w0[t.b]-S->w0[t.a],S->w0[t.c]-S->w0[t.a]))*.5f;float pl=S->emP[h.p]/A*h.t*h.t/max(1e-4f,fabsf(dot(ng,d)));w=pb/(pb+pl);}V3 q=T*s.emit*w;float m=maxc(q);if(b&&m>60)q=q*(60/m);L+=q;if(b==0){out.a=q/(1+maxc(q));out.n=s.n;}break;}
    V3 v=-d;float nv=max(1e-4f,dot(s.n,v));Lobe k=lobes(s,nv);if(b==0){out.n=s.n;out.a=s.diff+s.F0*(s.a>.05f?.8f:.25f);if(maxc(s.diff)<.02f&&s.a<.05f)out.a=s.F0*.2f;}
    V3 dl=T*directL(s,P,ng,v,tm,r,k);float m=maxc(dl);float cl=b?14:60;if(m>cl)dl=dl*(cl/m);L+=dl;
    V3 l=sampB(s,v,r,k);float p;V3 f=evalB(s,v,l,p,k);if(p<=1e-9f||maxc(f)<=0)break;if(dot(l,ng)<=0&&s.trans<=0)break;T*=f/p;float am=1;if(k.pc>0)am=min(am,s.ca);if(k.ps>0)am=min(am,s.a);bool sharp=(k.pd<=0&&am<.03f);pb=sharp?0:p;if(!sharp&&am>=.1f&&++nd>2)break;if(!sharp)spec=spec&&am<.1f&&k.pd<.3f;
    float q=min(1.f,maxc(T)*1.4f);if(b>1){if(r.f()>q)break;T=T/q;}o=P+ng*(dot(l,ng)>0?1.5e-3f:-1.5e-3f);d=l;}
  out.c=L;return out;}
static std::function<void(Scene*)> finalizeHook;
static void finalize(){Mesh&M=S->M;size_t n=M.p.size();S->w0.resize(n+1);S->w1.resize(n+1);
  #pragma omp parallel for
  for(size_t i=0;i<n;i++){const Xf&x=S->X[M.xf[i]];if(M.xf[i]){S->w0[i]=x.c0+rot(x.q0,M.p[i]);S->w1[i]=x.c1+rot(x.q1,M.p[i]);}else if(S->bend){S->w0[i]=S->bend(M.p[i],0);S->w1[i]=S->bend(M.p[i],1);}else S->w0[i]=S->w1[i]=M.p[i];}
  if(finalizeHook)finalizeHook(S);
  S->emP.assign(M.t.size(),0);double T=0;for(size_t i=0;i<M.t.size();i++){int m=M.m[i];float e=m==BULB?1:m==FIRE?.12f:m==WINDOW?.10f:m==SHADE?.12f:m==FLAME?1:0;if(e>0){Tri t=M.t[i];float A=len(cross(S->w0[t.b]-S->w0[t.a],S->w0[t.c]-S->w0[t.a]))*.5f;if(m==WINDOW)A*=.35f;S->emP[i]=A*e;T+=A*e;S->em.push_back({(uint32_t)i,(float)T});}}for(auto&l:S->em){l.cdf/=T;}for(auto&p:S->emP)p/=T;
  S->s=rtcNewScene(dev);rtcSetSceneFlags(S->s,RTC_SCENE_FLAG_ROBUST);for(int k=0;k<2;k++){gId[k].clear();gT[k].clear();}auto mv=[&](uint32_t i){V3 d=S->w1[i]-S->w0[i];return dot(d,d)>1e-14f;};for(size_t i=0;i<M.t.size();i++){Tri t=M.t[i];int k=(mv(t.a)||mv(t.b)||mv(t.c))?1:0;gId[k].push_back(i);gT[k].push_back(t);}
  for(int k=0;k<2;k++){if(gT[k].empty())gT[k].push_back({0,0,0}),gId[k].push_back(0);RTCGeometry g=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_TRIANGLE);rtcSetGeometryTimeStepCount(g,k+1);rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,S->w0.data(),0,12,n);if(k)rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,1,RTC_FORMAT_FLOAT3,S->w1.data(),0,12,n);rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,gT[k].data(),0,12,gT[k].size());rtcCommitGeometry(g);rtcAttachGeometryByID(S->s,g,k);rtcReleaseGeometry(g);}
  #pragma omp parallel
  rtcJoinCommitScene(S->s);}
static void clearScene(){if(S->s)rtcReleaseScene(S->s);}
OD od;static void denoise(int W,int H,vector<V3>&c,vector<V3>&a,vector<V3>&n){vector<V3> o((size_t)W*H);auto pre=[&](const char*nm,vector<V3>&x){vector<V3> y(x.size());OF f=oidnNewFilter(od,"RT");oidnSetSharedFilterImage(f,nm,x.data(),3,W,H,0,0,0);oidnSetSharedFilterImage(f,"output",y.data(),3,W,H,0,0,0);oidnCommitFilter(f);oidnExecuteFilter(f);oidnReleaseFilter(f);x.swap(y);};pre("albedo",a);pre("normal",n);
  OF f=oidnNewFilter(od,"RT");oidnSetSharedFilterImage(f,"color",c.data(),3,W,H,0,0,0);oidnSetSharedFilterImage(f,"albedo",a.data(),3,W,H,0,0,0);oidnSetSharedFilterImage(f,"normal",n.data(),3,W,H,0,0,0);oidnSetSharedFilterImage(f,"output",o.data(),3,W,H,0,0,0);oidnSetFilter1b(f,"hdr",true);oidnSetFilter1b(f,"cleanAux",true);oidnCommitFilter(f);oidnExecuteFilter(f);oidnReleaseFilter(f);const char*e=0;if(oidnGetDeviceError(od,&e))printf("OIDN %s\n",e);c.swap(o);}
#include "shots.h"
int main(int c,char**a){string wd=a[1],mode=a[2];dev=rtcNewDevice("threads=4,user_threads=4");od=oidnNewDevice(0);oidnCommitDevice(od);Scene sc;S=&sc;double t0=omp_get_wtime();
  if(mode=="room"){int W=atoi(a[3]),spp=atoi(a[4]),H=W/2;sc.useEnv=false;buildRoom(sc.M);finalize();printf("room tris %zu lights %zu\n",sc.M.t.size(),sc.em.size());vector<V3> C((size_t)W*H),A(C),N(C);
    #pragma omp parallel for schedule(dynamic,2)
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){Rng r((uint64_t)y*W+x+1);Px s;s.c=s.a=s.n=0;for(int k=0;k<spp;k++){float ph=(x+r.f())/W*2*PI,th=(y+r.f())/H*PI;V3 d(sinf(th)*cosf(ph),sinf(th)*sinf(ph),cosf(th));Px p=path(V3(0,0,0),d,0,d,r);s.c+=p.c;s.a+=p.a;s.n+=p.n;}size_t i=(size_t)y*W+x;C[i]=s.c/spp;A[i]=s.a/spp;N[i]=s.n/spp;}
    denoise(W,H,C,A,N);FILE*f=fopen((wd+"/room.bin").c_str(),"wb");fwrite(&W,4,1,f);fwrite(&H,4,1,f);fwrite(C.data(),12,C.size(),f);fclose(f);printf("room %.0fs\n",omp_get_wtime()-t0);return 0;}
  {FILE*f=fopen((wd+"/room.bin").c_str(),"rb");fread(&EW,4,1,f);fread(&EH,4,1,f);env.resize((size_t)EW*EH);fread(env.data(),12,env.size(),f);fclose(f);envBuild();f=fopen((wd+"/letter.bin").c_str(),"rb");if(f){fread(&TW,4,1,f);fread(&TH_,4,1,f);letter.resize((size_t)TW*TH_);fread(letter.data(),1,letter.size(),f);fclose(f);}}
  char sh=mode[0];int f0=atoi(a[3]),f1=atoi(a[4]),st=atoi(a[5]),spp=atoi(a[6]);float sca=atof(a[7]);string out=a[8];mkdir(out.c_str(),0755);int W=(int)(1080*sca+.5f)/2*2,H=(int)(1350*sca+.5f)/2*2;initShot(sh,wd);
  for(int fi=f0;fi<=f1;fi+=st){char fn[512];snprintf(fn,512,"%s/%c%04d.h16",out.c_str(),sh,fi);struct stat sb;if(stat(fn,&sb)==0&&sb.st_size==(long)W*H*6+8)continue;double t1=omp_get_wtime();Scene fs;S=&fs;Cam c0,c1;buildFrame(sh,fi,c0,c1);finalize();double t2=omp_get_wtime();
    if(!plate.N){Cam m=shotMid(sh);makePlate(m.t-m.o,m.ap/m.foc*.93f,27*PI/180);}
    vector<V3> C((size_t)W*H),A(C),N(C);
    #pragma omp parallel for schedule(dynamic,1) collapse(2)
    for(int by=0;by<H;by+=16)for(int bx=0;bx<W;bx+=16)for(int y=by;y<min(H,by+16);y++)for(int x=bx;x<min(W,bx+16);x++){uint64_t sd=((uint64_t)fi*2654435761u+(uint64_t)sh*977)^((uint64_t)(y*W+x)*0x9E3779B1ull);Rng r(sd);tr=Rng(sd+99);float o1=r.f(),o2=r.f(),o3=r.f(),o4=r.f(),o5=r.f();V3 s=0,al=0,no=0;int k=0,hit=0,lim=spp;
      for(;k<lim;k++){auto R1=[&](float o,double g){double v=o+k*g;return(float)(v-floor(v));};float jx=R1(o1,.8566748838545029),jy=R1(o2,.733891856627126),u1=R1(o3,.6287067210378087),u2=R1(o4,.5385972572236101),tm=R1(o5,.46140274277639);
        auto tent=[](float u){return u<.5f?sqrtf(2*u)-1:1-sqrtf(2-2*u);};V3 o=lerp(c0.o,c1.o,tm),t=lerp(c0.t,c1.t,tm);V3 f=norm(t-o),rt=norm(cross(f,V3(0,0,1))),up=cross(rt,f);float hf=tanf(c0.fov*.5f*PI/180);float X=((x+.5f+tent(jx)*.8f)/W*2-1)*hf*W/H,Y=-((y+.5f+tent(jy)*.8f)/H*2-1)*hf;V3 pd=norm(f+rt*X+up*Y);V3 fp=o+(f+rt*X+up*Y)*lerp(V3(c0.foc),V3(c1.foc),tm).x;float q=sqrtf(u1)*c0.ap,an=u2*2*PI;V3 lo=o+rt*(q*cosf(an))+up*(q*sinf(an));
        Px p=path(lo,norm(fp-lo),tm,pd,r);if(dot(p.n,p.n)>0)hit++;if(!(p.c.x<1e6f&&p.c.x>=0))p.c=0;s+=p.c;al+=p.a;no+=p.n;if(k==7&&hit==0){k++;break;}}
      size_t i=(size_t)y*W+x;C[i]=s/k;A[i]=al/k;N[i]=no/k;}
    double t3=omp_get_wtime();if(!getenv("RAW"))denoise(W,H,C,A,N);vector<uint16_t> h((size_t)W*H*3);for(size_t i=0;i<h.size();i++)h[i]=_cvtss_sh(((float*)C.data())[i],0);string tmp=string(fn)+".tmp";FILE*f=fopen(tmp.c_str(),"wb");fwrite(&W,4,1,f);fwrite(&H,4,1,f);fwrite(h.data(),2,h.size(),f);fclose(f);rename(tmp.c_str(),fn);printf("%c%04d tris %zu build %.1f trace %.1f denoise %.1f\n",sh,fi,fs.M.t.size(),t2-t1,t3-t2,omp_get_wtime()-t3);fflush(stdout);clearScene();}
}
