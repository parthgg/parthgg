// Path tracer for "One Take" (derived from the Rewind renderer): Embree ray queries, GGX layered materials, environment + emitter sampling with MIS,
// thin lens, true motion blur, physically sized bokeh. OIDN removes residual noise. Output: linear half-float RGB.
#include "mesh.h"
#include "fire.h"
#include <embree4/rtcore.h>
#include <immintrin.h>
#include <omp.h>
#include <sys/stat.h>
extern "C"{typedef void*OD;typedef void*OF;OD oidnNewDevice(int);void oidnCommitDevice(OD);OF oidnNewFilter(OD,const char*);void oidnSetSharedFilterImage(OF,const char*,void*,int,size_t,size_t,size_t,size_t,size_t);void oidnSetFilter1b(OF,const char*,bool);void oidnCommitFilter(OF);void oidnExecuteFilter(OF);int oidnGetDeviceError(OD,const char**);void oidnReleaseFilter(OF);}
struct Xf{V3 c0,c1;Q q0,q1;};
struct Scene{Mesh M;vector<Xf> X{Xf()};vector<V3> w0,w1;RTCScene s=nullptr;std::function<V3(V3,int)> bend;
  struct L{uint32_t t;float cdf;};vector<L> em;float emT=0;vector<float> emP;bool useEnv=false;}*S;
static vector<float> triE;static float FT=0;/* film time, s */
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
const float X0_=-260,X1_=300;static thread_local float FWK=.0011f;static thread_local float FW=.01f; // footprint of the pixel on the surface, cm
static float vis(float f){return 1-sstep(.22f,.75f,FW*f);}
template<class H>static V3 bump(H h,V3 p,V3 n,float e,float k=1){if(FWK>.002f)return n;e=max(e,FW*.6f);float a=h(p);V3 g((h(p+V3(e,0,0))-a)/e,(h(p+V3(0,e,0))-a)/e,(h(p+V3(0,0,e))-a)/e);g=(g-n*dot(g,n))*k;float l=len(g);if(l>1.2f)g=g*(1.2f/l);return norm(n-g);}
static float ridge(V3 p){return 1-fabsf(noise(p));}
static float hair(float x,float y,float cell,int sd,float w){int X=floorf(x/cell),Y=floorf(y/cell);float m=0;for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){int a=X+i,b=Y+j;float q=h1(a,b,sd);if(q>.55f)continue;float cx=(a+h1(a,b,sd+1))*cell,cy=(b+h1(a,b,sd+2))*cell,t=h1(a,b,sd+3)*PI,L=cell*(.25f+.7f*h1(a,b,sd+4));float dx=x-cx,dy=y-cy,u=dx*cosf(t)+dy*sinf(t),v=-dx*sinf(t)+dy*cosf(t)+.03f*u*u/cell*(q-.3f);if(fabsf(u)<L)m=max(m,(1-fabsf(v)/w)*(1-fabsf(u)/L));}return max(0.f,m);}
static float dustUp(V3 w,V3 n,float d){float up=sstep(.15f,.95f,n.z);float sp=sstep(.60f,.80f,noise(w*13.f))*vis(13)+.10f;return up*d*sp*(.4f+.9f*max(0.f,fbm(w*.5f,3)+.4f));}
static void glass(Surf&s,V3 l,V3 w,V3 n,float r0){ // handled glass ornament: waviness, smears, fingerprints, dust
  V3 g(noise(l*1.1f),noise(l*1.1f+V3(19,0,0)),noise(l*1.1f+V3(0,37,0)));V3 g2(noise(l*5.f),noise(l*5.f+V3(19,0,0)),noise(l*5.f+V3(0,37,0)));s.n=norm(n+g*.009f+g2*(.0018f*vis(5)));
  float sm=sstep(.05f,.45f,fbm(l*.55f+V3(4,1,7),4));V3 c(floorf(l.x*.35f),floorf(l.y*.35f),floorf(l.z*.35f));V3 f=l*.35f-c-V3(.3f+.4f*h1(c.x,c.y,c.z+3),.3f+.4f*h1(c.x+5,c.y,c.z),.3f+.4f*h1(c.x,c.y+5,c.z));float pr=h1(c.x,c.y,c.z)<.35f?(1-sstep(.12f,.24f,len(f)))*(.5f+.5f*sinf(len(f+V3(.1f,.05f,0))*190))*vis(8):0;
  s.coat=1;s.ca=r0+.028f*sm+.03f*pr;s.diff=V3(.62f,.55f,.48f)*(dustUp(w,n,.16f)+.010f*sm+.014f*pr);}
static Surf shade(int m,V3 l,V3 w,V3 n,V3 d){Surf s;s.n=n;s.emit=0;s.diff=0;s.F0=0;switch(m){
  case BALL:{s.F0=V3(.78f,.018f,.022f);s.a=.008f;glass(s,l,w,n,.004f);if(LETTER){float D=letterD(l);if(D>.42f){float k=sstep(.47f,.53f,D);V3 t,b;basis(n,t,b);V3 ln=norm(l);V3 lt,lb;basis(ln,lt,lb);float ed=1-sstep(.55f,.95f,D);float dx=letterD(l+lt*.02f)-letterD(l-lt*.02f),dy=letterD(l+lb*.02f)-letterD(l-lb*.02f);if(r_dummy()<k){s.F0=V3(1.f,.64f,.21f);s.a=.17f+.08f*noise(l*6.f);s.coat=0;s.diff=0;s.n=norm(n-(t*dx+b*dy)*.7f*ed+V3(noise(l*9.f),noise(l*9.f+V3(5,0,0)),noise(l*9.f+V3(0,9,0)))*.06f);}}}}break;
  case SILVER:{V3 g(noise(l*1.1f),noise(l*1.1f+V3(19,0,0)),noise(l*1.1f+V3(0,37,0)));s.n=norm(n+g*.012f);s.F0=V3(.93f,.90f,.86f);s.a=.03f;break;}
  case EDGE:s.diff=V3(.20f,.075f,.07f);s.F0=V3(.30f,.22f,.21f);s.a=.12f;s.coat=1;s.ca=.05f;break;
  case CAP:{float br=noise(V3(l.x*3,l.y*3,l.z*60));s.F0=V3(1.0f,.73f,.36f);s.a=.055f+.05f*fabsf(br);s.n=norm(n+V3(noise(l*7.f),noise(l*7.f+V3(9,0,0)),noise(l*7.f+V3(0,9,0)))*.035f);break;}
  case GLITTER:s.F0=V3(1.0f,.70f,.30f);s.a=.10f;s.diff=V3(.16f,.085f,.02f);break;
  case DUST:s.F0=V3(.92f,.60f,.58f);s.a=.05f;s.coat=1;break;
  case GOLDBALL:{s.F0=V3(.92f,.66f,.34f);s.a=.15f+.10f*sstep(-.2f,.5f,fbm(l*.8f,4));s.n=bump([](V3 p){return .0012f*noise(p*22.f)*vis(22)+.004f*noise(p*1.7f);},l,n,.012f);s.diff=V3(.6f,.5f,.4f)*dustUp(w,n,.12f);}break;
  case TABLE:{if(n.z>.5f){float e=.012f;float h=woodH(w);float hx=(woodH(w+V3(e,0,0))-h)/e,hy=(woodH(w+V3(0,e,0))-h)/e;s.n=norm(V3(-hx,-hy,1));}int pl=floorf(w.y/8.6f);float r=woodRing(w),f=r-floorf(r);float late=sstep(.35f,.95f,f)*(1-sstep(.95f,1,f));float fib=noise(V3(w.x*.7f,w.y*22,2))*.5f+.5f;float pores=sstep(.25f,.7f,noise(V3(w.x*1.1f,w.y*26,1)));V3 c=lerp(V3(.150f,.066f,.028f),V3(.052f,.019f,.0085f),late*.85f);c=c*(.72f+.5f*fib)*(.75f+.5f*h1(pl,3,3))*(1-.55f*pores);c=c*(1+.35f*fbm(V3(w.x*.05f,w.y*.2f,8),3));float e=fabsf(fmodf(w.y+8600,8.6f)-4.3f);c=c*(1-.9f*sstep(4.2f,4.28f,e));s.diff=c;s.coat=.95f;s.ca=.10f+.10f*(.5f+.5f*fbm(w*.55f,4))+.05f*pores;break;}
  case NEEDLE:{float v=.5f+.5f*noise(w*.0f+l*1.3f);float v2=h1((int)floorf(l.x*4),(int)floorf(l.y*4),(int)floorf(l.z*4));s.diff=lerp(V3(.075f,.200f,.066f),V3(.17f,.32f,.085f),v)*(.75f+.5f*v2);if(n.z<-.2f)s.diff=lerp(s.diff,V3(.09f,.13f,.09f),.5f);s.coat=.9f;s.ca=.24f;s.trans=.38f;break;}
  case BARK:{auto H=[](V3 p){return .18f*fbm(p*1.4f,4);};s.n=bump(H,l,n,.06f);float v=.5f+.5f*fbm(V3(l.x*3,l.y*9,l.z*9),4);s.diff=lerp(V3(.045f,.025f,.014f),V3(.16f,.098f,.052f),v);s.coat=.25f;s.ca=.4f;}break;
  case CORD:{s.F0=V3(.86f,.60f,.27f);s.a=.30f;s.diff=V3(.10f,.05f,.015f);s.n=norm(n+V3(noise(l*70.f),noise(l*70.f+V3(9,0,0)),noise(l*70.f+V3(0,9,0)))*.35f);break;}
  case BULB:s.emit=blackbody(.80f)*85.f;break;
  case WIRE:s.diff=V3(.015f,.03f,.012f);s.coat=1;s.ca=.2f;break;
  case WALL:{auto H=[](V3 p){return .055f*fbm(V3(p.x*.55f,p.y*.55f,p.z*.8f),4)+.035f*ridge(p*.33f+V3(4,2,9))+.010f*noise(p*5.f)*vis(5);};s.n=bump(H,w,n,.12f);float g=fbm(w*.018f,4),h=fbm(w*.6f,3);s.diff=V3(.215f,.185f,.150f)*(1+.30f*g+.14f*h);float cn=min(min(w.x-X0_,X1_-w.x),min(fabsf(w.y-380),165-w.z));(void)cn;s.diff=s.diff*(.70f+.30f*sstep(0,28,165-w.z));s.coat=.12f;s.ca=.45f;}break;
  case CEIL:{auto H=[](V3 p){return .07f*fbm(p*.45f,4)+.03f*ridge(p*.25f);};s.n=bump(H,w,n,.15f);s.diff=V3(.30f,.27f,.23f)*(1+.25f*fbm(w*.02f,4));}break;
  case FLOOR:{const float PW=13.4f;float X=w.x+3000,Y=w.y+4000;int pl=floorf(X/PW);float x=X-(pl+.5f)*PW;float off=h1(pl,7,1)*150;int bd=floorf((Y+off)/150);float y=Y+off-(bd+.5f)*150;int id=pl*31+bd;float k1=h1(id,1,4),k2=h1(id,2,4),k3=h1(id,3,4);
    auto ringv=[&](float a,float b){float c=(k1-.5f)*13;float wr=1.5f*fbm(V3(a*.16f+k2*50,b*.016f,k3*9),3)+.22f*noise(V3(a*1.1f+k1*30,b*.05f,3));return 1.35f*sqrtf((a-c)*(a-c)+1.5f+(b-60*(k2-.5f))*(b-60*(k2-.5f))*.0032f)+wr*1.5f;};
    float R=ringv(x,y),f=R-floorf(R),late=sstep(.30f,.92f,f)*(1-sstep(.93f,1.f,f))*vis(1.6f)+.35f*(1-vis(1.6f));float pore=sstep(.18f,.62f,noise(V3(X*11,Y*.55f,k1*9)))*(.45f+.55f*late)*vis(10);float fib=noise(V3(X*24,Y*.35f,2))*vis(22)+.6f*noise(V3(X*5,Y*.09f,8))*vis(5);
    V3 c=lerp(V3(.215f,.118f,.058f),V3(.088f,.040f,.0185f),late*.75f);c=c*(.55f+.85f*k3)*(1+.42f*fib)*(1-.80f*pore);c=lerp(c,V3(lum(c))*V3(1.15f,1,.82f),.25f*k2);c=c*(1+.4f*fbm(V3(X*.05f,Y*.03f,k1*7),3));
    float ex=PW/2-fabsf(x),ey=75-fabsf(y),ed=min(ex,ey);float gap=1-sstep(.03f,.07f+FW*.5f,ed);c=c*(1-.93f*gap)*(1-.35f*(1-sstep(.05f,.5f,ed)));
    float sc=max(hair(X,Y,11,40,.022f+FW*.5f)*vis(6),.7f*hair(X,Y,4.3f,60,.011f+FW*.5f)*vis(12));float sm=sstep(-.05f,.42f,fbm(V3(X*.045f,Y*.045f,5),4)),sm2=sstep(.0f,.4f,fbm(V3(X*.35f,Y*.22f,1),3));
    float sp=h1(floorf(X*7),floorf(Y*7),3);float du=(sp>.965f?1.f:0.f)*vis(5)*.5f+.02f+.045f*sm;c=lerp(c,V3(.30f,.26f,.215f),clampf(du*.42f+sc*.30f,0,1));
    if(n.z>.5f&&FWK<.002f){float e=max(.012f,FW*.5f);auto H=[&](float a,float b){float R=ringv(a,b),f=R-floorf(R);float XX=a+(pl+.5f)*PW,YY=b-off+(bd+.5f)*150;return .0060f*f*f*vis(1.6f)-.0065f*max(0.f,noise(V3(XX*11,YY*.55f,k1*9))-.1f)*vis(10)+.016f*fbm(V3(XX*.20f,YY*.06f,4),3)+.0012f*noise(V3(XX*24,YY*.35f,2))*vis(22);};float h0=H(x,y),gx=(H(x+e,y)-h0)/e,gy=(H(x,y+e)-h0)/e;
      gx+=-(k2-.5f)*.020f+x*.0022f;gy+=(k1-.5f)*.006f;if(ex<.22f)gx+=(x>0?-1:1)*.55f*(1-ex/.22f)*vis(2.5f);if(ey<.18f)gy+=(y>0?-1:1)*.45f*(1-ey/.18f)*vis(2.5f);s.n=norm(V3(-gx,-gy,1));}
    s.diff=c;s.coat=1-.9f*gap;s.ca=.085f+.10f*sm+.05f*sm2+.05f*pore+.12f*sc+.10f*sstep(.965f,.97f,sp)*vis(5);}break;
  case TRIM:{auto H=[](V3 p){return .010f*noise(V3(p.x*2.2f,p.y*2.2f,p.z*2.2f))+.0035f*noise(V3(p.x*.4f,p.y*.4f,p.z*9))*vis(9);};s.n=bump(H,w,n,.05f);float gr=sstep(.05f,.5f,fbm(w*.25f,4));s.diff=V3(.50f,.465f,.405f)*(1-.17f*gr)*(1+.05f*noise(w*3.f));if(w.z<-98&&w.z>-110)s.diff=s.diff*(.72f+.28f*sstep(-109.5f,-103,w.z));s.coat=.8f;s.ca=.22f+.14f*gr;}break;
  case FIRE:s.emit=V3(1.f,.44f,.13f);break; // sampling proxy for the flame volume, never seen directly
  case WINDOW:{bool w1=w.y<0;float py=(w.y-(w1?-175:28))/(w1?120:110)*3,pz=(w.z+45)/170*4;float fy=(py-floorf(py)),fz=(pz-floorf(pz));float ed=min(min(fy,1-fy)*38,min(fz,1-fz)*42);float cr=min(fz*42,38*min(fy,1-fy)+10);float fr0=(1-sstep(0.f,11.f,min(ed,cr)+1.5f+5*fbm(w*.16f,4)+.8f*noise(w*1.7f)))*.55f;
      float z=clampf((w.z+45)/170,0,1),yy=w.y;float tl=.24f+.10f*fbm(V3(yy*.03f,1,1),4)+.05f*fabsf(noise(V3(yy*.13f,2,1)));V3 sky=lerp(V3(.085f,.115f,.185f),V3(.022f,.036f,.080f),sstep(.1f,1.f,z));V3 tr(.006f,.009f,.017f),snow(.060f,.080f,.125f);V3 e=lerp(lerp(snow,tr,sstep(.03f,.17f,z)),sky,sstep(-.05f,.09f,z-tl));s.emit=lerp(e*.42f,V3(.026f,.033f,.047f),fr0);s.diff=V3(.30f)*fr0;s.coat=1;s.ca=.004f+.25f*fr0;
      s.n=norm(n+V3(0,noise(V3(floorf(py),floorf(pz),1)*7.3f),noise(V3(floorf(pz),floorf(py),5)*7.7f))*.006f+V3(0,noise(w*.09f),noise(w*.09f+V3(7,0,0)))*.0022f);break;}
  case SHADE:s.emit=V3(1.f,.55f,.23f)*(6.5f*(.8f+.25f*noise(V3(w.x*2,w.y*2,w.z*.2f))));break;
  case FLAME:s.emit=V3(1.f,.55f,.20f)*(90.f*(1+.16f*noise(V3(FT*5,floorf(w.x*.05f),floorf(w.y*.05f)))));break;
  case FABRIC:{auto H=[](V3 p){return .022f*sinf(p.x*9+p.y*9)*sinf(p.z*9+p.y*2)*vis(2.5f)+.03f*fbm(p*.7f,3);};s.n=bump(H,w,n,.04f);s.diff=V3(.070f,.085f,.078f)*(1+.35f*fbm(w*.12f,3)+.25f*sinf(w.x*9+w.y*9)*sinf(w.z*9)*vis(2.5f));}break;
  case BRICK:{auto B=[](V3 p,float&id,float&e){float r=floorf(p.z/7);float bx=(p.x+p.y+(((int)r)&1)*9)/18;float wob=.35f*noise(p*.6f);e=max(fabsf(bx-floorf(bx)-.5f)*18-8.3f,fabsf(p.z/7-r-.5f)*7-2.85f)+wob;id=h1(floorf(bx),r,3);};auto H=[&](V3 p){float id,e;B(p,id,e);return -.75f*sstep(-.25f,.28f,e)+.16f*fbm(p*1.1f,4)-.22f*sstep(.42f,.6f,noise(p*1.7f))+(id-.5f)*.4f;};s.n=bump(H,w,n,.10f);float id,e;B(w,id,e);float m=sstep(-.2f,.2f,e);V3 c=lerp(V3(.225f,.078f,.045f),V3(.085f,.034f,.026f),id);c=c*(1+.6f*fbm(w*.8f,4));s.diff=lerp(c,V3(.20f,.175f,.145f)*(1+.35f*noise(w*2.f)),m);float so=sstep(-.1f,.6f,fbm(w*.05f,3)+.7f*(1-sstep(12,60,len(w-V3(40,346,-40))-20)));s.diff=s.diff*(1-.55f*so);}break;
  case RNEEDLE:s.diff=V3(.028f,.060f,.024f);s.trans=.2f;s.coat=.5f;s.ca=.4f;break;
  case PICTURE:s.F0=V3(.80f,.79f,.75f);s.a=.012f;s.diff=V3(.012f,.011f,.009f)*(1+fbm(w*.3f,3));break;
  case STOCKING:{auto H=[](V3 p){float a=(p.x+p.y)*4.2f,z=p.z*5+1.1f*fabsf(sinf(a));return .10f*fabsf(sinf(z*1.6f))*fabsf(sinf(a))*vis(1.6f);};s.n=bump(H,w,n,.04f);s.diff=V3(.27f,.012f,.013f)*(1+.3f*noise(w*3.f));}break;
  case RUG:{auto H=[](V3 p){return .28f*noise(p*2.6f)+.14f*noise(p*6.f);};s.n=bump(H,w,n,.05f);s.diff=V3(.62f,.57f,.49f)*(1+.25f*noise(w*5.f));break;}
  case REDB:s.F0=V3(.74f,.018f,.022f);s.a=.012f;glass(s,l,w,n,.005f);break;
  case GREENB:s.F0=V3(.018f,.22f,.085f);s.a=.014f;glass(s,l,w,n,.005f);break;
  case SILVB:s.F0=V3(.86f,.83f,.79f);s.a=.022f+.05f*sstep(-.1f,.5f,fbm(l*.8f,4));glass(s,l,w,n,.02f);s.coat=.2f;break;
  case SATIN:{s.F0=V3(.60f,.035f,.035f);s.a=.26f+.08f*fbm(l*.9f,3);s.n=bump([](V3 p){return .0016f*noise(p*24.f)*vis(24)+.004f*noise(p*2.f);},l,n,.012f);s.diff=V3(.6f,.5f,.45f)*dustUp(w,n,.12f)+V3(.05f,.003f,.003f);}break;
  case GLIT:{V3 q=l*(vis(16)>.5f?16.f:9.f);V3 c(floorf(q.x),floorf(q.y),floorf(q.z));V3 j(h1(c.x,c.y,c.z)-.5f,h1(c.x+7,c.y,c.z)-.5f,h1(c.x,c.y+9,c.z)-.5f);s.n=norm(n+j*.85f);float v=h1(c.x+3,c.y+1,c.z);s.F0=lerp(V3(.92f,.56f,.20f),V3(1.f,.80f,.50f),v);s.a=.10f+.14f*v;s.diff=V3(.24f,.13f,.035f)*(.4f+v);}break;
  case STAR:{s.F0=V3(1.f,.74f,.36f);s.a=.10f;s.emit=V3(1.f,.66f,.27f)*(.10f+1.25f*powf(fabsf(n.x*.62f-n.y*.62f+n.z*.48f),3));break;}
  case DOOR:{auto H=[](V3 p){return .007f*noise(V3(p.x*6,p.y*6,p.z*.25f))*vis(6)+.012f*fbm(p*.4f,3);};s.n=bump(H,w,n,.05f);float gr=sstep(0,.5f,fbm(w*.10f,4));float lo=1-sstep(-109,-88,w.z);s.diff=V3(.36f,.335f,.285f)*(1-.04f*gr-.16f*lo*(.5f+.5f*noise(w*.6f)))*(1+.08f*noise(V3(w.x*6,w.y*6,w.z*.25f))*vis(6));s.coat=1;s.ca=.19f+.04f*gr;}break;
  case GIFT0:{auto H=[](V3 p){float a=ridge(p*.17f+V3(2,7,1)),b=ridge(p*.55f);return .085f*powf(a,6)+.018f*powf(b,8)+.0025f*noise(p*6.f)*vis(6);};s.n=bump(H,l,n,.05f);float cr=powf(ridge(l*.55f),14)+powf(ridge(l*.17f+V3(2,7,1)),26);float k=sstep(.42f,.46f,fabsf(fmodf(fabsf(l.x+l.y+l.z)*.22f,1.f)-.5f)*2-.1f);s.diff=lerp(V3(.33f,.013f,.016f),V3(.54f,.49f,.40f),k*.95f)*(1+.06f*noise(l*9.f)*vis(9));s.diff=lerp(s.diff,V3(.55f,.42f,.36f),cr*.14f)+V3(dustUp(w,n,.05f));s.coat=1;s.ca=.13f+.08f*fbm(l*.5f,3)+.10f*cr;}break;
  case GIFT1:{auto H=[](V3 p){float a=ridge(p*.17f+V3(2,7,1)),b=ridge(p*.55f);return .085f*powf(a,6)+.018f*powf(b,8)+.0025f*noise(p*6.f)*vis(6);};s.n=bump(H,l,n,.05f);float cr=powf(ridge(l*.55f),14)+powf(ridge(l*.17f+V3(2,7,1)),26);V3 q=l*.32f;V3 c(floorf(q.x),floorf(q.y),floorf(q.z));V3 f=q-c-V3(.5f);float k=1-sstep(.17f,.19f,len(f));if(r_dummy()<k){s.F0=V3(.92f,.64f,.28f);s.a=.20f;break;}s.diff=V3(.012f,.062f,.034f)*(1+.10f*noise(l*9.f)*vis(9));s.diff=lerp(s.diff,V3(.20f,.30f,.24f),cr*.14f)+V3(dustUp(w,n,.05f));s.coat=1;s.ca=.14f+.08f*fbm(l*.5f,3)+.10f*cr;}break;
  case GIFT2:{auto H=[](V3 p){float a=ridge(p*.17f+V3(2,7,1)),b=ridge(p*.6f);return .08f*powf(a,6)+.02f*powf(b,8);};s.n=bump(H,l,n,.05f);s.F0=V3(.86f,.58f,.26f);s.a=.17f+.09f*fbm(l*.5f,3)+.0f;s.diff=V3(dustUp(w,n,.06f));}break;
  case GIFT3:{auto H=[](V3 p){float a=ridge(p*.17f+V3(2,7,1)),b=ridge(p*.55f);return .085f*powf(a,6)+.018f*powf(b,8)+.0025f*noise(p*6.f)*vis(6);};s.n=bump(H,l,n,.05f);float cr=powf(ridge(l*.55f),14)+powf(ridge(l*.17f+V3(2,7,1)),26);float g=fbm(l*.8f,4);float fb=sstep(.45f,.7f,noise(V3(l.x*3+noise(l*2.f)*2,l.y*3,l.z*11)))*vis(9);s.diff=V3(.285f,.180f,.098f)*(1+.30f*g)*(1+.18f*noise(l*10.f)*vis(10))*(1-.35f*fb);s.diff=lerp(s.diff,V3(.40f,.30f,.20f),cr*.35f);s.coat=.30f;s.ca=.42f;}break;
  case RIBBON:{auto H=[](V3 p){return .004f*sinf((p.x+p.y)*70+p.z*70)*vis(12)+.05f*noise(p*.8f);};s.n=bump(H,l,n,.012f);s.F0=V3(.56f,.022f,.024f);s.a=.23f+.05f*noise(l*4.f);s.diff=V3(.10f,.004f,.005f);s.trans=.1f;}break;
  case CANEW:{s.n=bump([](V3 p){return .02f*noise(p*2.2f);},l,n,.05f);s.diff=V3(.66f,.60f,.52f);s.coat=1;s.ca=.05f+.09f*sstep(0,.4f,fbm(l,3));}break;
  case CANER:{s.n=bump([](V3 p){return .02f*noise(p*2.2f);},l,n,.05f);s.diff=V3(.42f,.012f,.014f);s.coat=1;s.ca=.05f+.09f*sstep(0,.4f,fbm(l,3));}break;
  case MOON:s.emit=V3(.40f,.54f,.84f)*4.f;break;
  case PANEL:{bool vx=fabsf(n.y)>.5f;auto H=[](V3 p){return .006f*noise(V3(p.x*7,p.y*7,p.z*.35f))*vis(7)+.012f*fbm(p*.5f,3)+.004f*noise(V3(p.x*1.4f,p.y*1.4f,p.z*.1f));};s.n=bump(H,w,n,.05f);float gr=sstep(0,.45f,fbm(w*.12f,4)),ch=sstep(.50f,.60f,fbm(w*.9f+V3(3,3,3),4)+.32f*(1-sstep(-109,-100,w.z)));s.diff=lerp(V3(.040f,.072f,.060f)*(1-.35f*gr),V3(.24f,.19f,.13f),ch*.7f);s.diff=s.diff*(1+.10f*noise(V3(w.x*7,w.y*7,w.z*.35f))*vis(7));s.coat=1;s.ca=.17f+.16f*gr;break;}
  case BEAM:{auto H=[](V3 p){return .12f*fbm(V3(p.x*.9f,p.y*.05f,p.z*.9f),4)-.10f*sstep(.35f,.5f,noise(V3(p.x*1.3f,p.y*.03f,p.z*1.3f)));};s.n=bump(H,w,n,.08f);float g=.5f+.5f*fbm(V3(w.x*1.6f,w.y*.05f,w.z*1.6f),4);s.diff=lerp(V3(.035f,.020f,.011f),V3(.135f,.078f,.040f),g);s.coat=.4f;s.ca=.36f;break;}
  case LOG:{float bd=1e9,u=0;int id=0;for(int i=0;i<4;i++){float t,d=logD(FL[i],w,&t);if(d<bd)bd=d,id=i,u=t;}V3 ax=norm(FL[id].b-FL[id].a);auto H=[&](V3 p){float al=dot(p,ax);V3 q=p-ax*(al*.72f);float ck=ridge(q*.55f+V3(id*7,0,0));return .55f*fbm(q*.9f,4)-.75f*sstep(.80f,.97f,ck);};s.n=bump(H,w,n,.06f,.9f);float al=dot(w,ax);V3 q=w-ax*(al*.72f);float ck=sstep(.86f,.985f,ridge(q*.55f+V3(id*7,0,0)));bool end=fabsf(dot(n,ax))>.8f;float ch=sstep(-.25f,.35f,fbm(w*.13f,3)+.35f-fabsf(u-.5f)*.9f);s.diff=lerp(V3(.15f,.095f,.058f)*(.6f+.8f*(.5f+.5f*fbm(q*1.5f,3))),V3(.020f,.018f,.017f),ch);if(end)s.diff=V3(.20f,.13f,.075f)*(.6f+.4f*sinf(bd*9));
      float ash=sstep(.1f,.5f,fbm(w*.8f,4))*max(0.f,n.z)*ch;s.diff=lerp(s.diff,V3(.24f,.23f,.22f),ash*.7f);float gl=(ck*.9f+.35f*max(0.f,-n.z))*ch*(1-ash*.5f)*(.55f+.45f*noise(w*.5f+V3(0,0,FT*.6f)));s.emit=V3(1.f,.17f,.022f)*(gl*gl*3.2f);s.coat=.1f;s.ca=.5f;break;}
  case COAL:{auto H=[](V3 p){return .22f*fbm(p*2.2f,3);};s.n=bump(H,w,n,.05f);float ht=sstep(-.35f,.55f,fbm(w*.6f+V3(0,0,FT*.18f),3)+.25f-.5f*n.z);float a=sstep(-.1f,.3f,fbm(w*2.5f,3));s.diff=lerp(V3(.018f),V3(.22f,.21f,.20f),a*max(0.f,n.z));float g=ht*(1-.75f*a*max(0.f,n.z));s.emit=lerp(V3(1.f,.10f,.010f),V3(1.f,.33f,.07f),g)*(g*g*3.6f);break;}
  case SOOT:{Surf b=shade(BRICK,l,w,n,d);s=b;float k=.05f+.12f*sstep(-.2f,.5f,fbm(w*.10f,4))+.12f*(1-sstep(-105,-70,w.z));s.diff=V3(lum(b.diff))*V3(1.1f,.97f,.86f)*k;s.coat=.15f;s.ca=.5f;break;}
  case IRON:{auto H=[](V3 p){return .03f*fbm(p*3.f,3);};s.n=bump(H,w,n,.04f);s.F0=V3(.10f,.095f,.09f);s.a=.42f;s.diff=V3(.022f,.019f,.017f);break;}
  case CONE:{auto H=[](V3 p){return .02f*fbm(p*5.f,3)*vis(7);};s.n=bump(H,l,n,.02f);float g=.5f+.5f*noise(l*3.2f);s.diff=lerp(V3(.045f,.022f,.011f),V3(.23f,.135f,.070f),g*g)+V3(.35f)*sstep(.62f,.75f,noise(l*7.f)*.5f+.5f)*max(0.f,n.z)*.5f;s.coat=.5f;s.ca=.32f;break;}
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
  const Xf&x=S->X[xi];if(xi)n=rot(nl(x.q0,x.q1,tm),n);P=o+d*h.t;ng=norm(h.ng);if(dot(ng,d)>0)ng=-ng;FW=max(.0015f,h.t*FWK/max(.12f,-dot(ng,d)));if(dot(n,ng)<0)n=-n;if(m==SILVER&&!xi){m=GOLDBALL;}
  Surf s=shade(m,l,P,n,d);if(dot(s.n,d)>-.01f){s.n=norm(s.n-d*(dot(s.n,d)+.02f));}return s;}
static const float SH=.075f; // roughness below which lobes are 'sharp'
struct LP{V3 p,g,e;bool two,bulb;};
// bulbs closer than NR are summed from a grid as small point lights; the pool handles everything else
struct Bl{V3 c;float A,key;};static vector<Bl> bulbs;static const float NR=15;static vector<float> bOn;static vector<vector<uint32_t>> bG;static const int BX=40,BY=62,BZ=20;
static float nearW(float d2){return 1-sstep(NR*.45f,NR*.98f,sqrtf(d2));}
static int bCell(V3 p){int x=(p.x+262)/NR,y=(p.y+270)/NR,z=(p.z+112)/NR;if(p.x<-262||p.y<-270||p.z<-112||x>=BX||y>=BY||z>=BZ)return -1;return(z*BY+y)*BX+x;}
static void bBuild(){bG.assign(BX*BY*BZ,{});for(uint32_t i=0;i<bulbs.size();i++){V3 c=bulbs[i].c;for(int a=-1;a<2;a++)for(int b=-1;b<2;b++)for(int d=-1;d<2;d++){int k=bCell(c+V3(a*NR,b*NR,d*NR));if(k>=0)bG[k].push_back(i);}}}
const int NPOOL=32768;static vector<LP> pool;
static V3 directL(const Surf&s0,V3 P,V3 ng,V3 v,float tm,Rng&r,int NC){Surf s=s0;if(s.ca<SH)s.coat*=0;if(s.a<SH)s.F0=0;float cw=s0.ca<SH?1-s0.coat*fr(dot(s0.n,v),.045f):1;Lobe k=lobes(s,max(1e-4f,dot(s.n,v)));if(k.pc+k.ps+k.pd<.5f||S->em.empty())return 0;
  V3 bp,bf;float sw=0,bph=0;bool df=k.pc+k.ps<=0;for(int c=0;c<NC;c++){const LP&L=pool[r.next()&(NPOOL-1)];V3 l=L.p-P;float nw=1;if(L.bulb){nw=1-nearW(dot(l,l));if(nw<=0)continue;}float d2=max(dot(l,l),.02f),nl0=dot(l,s.n);if(nl0<=0&&s.trans<=0)continue;float cl=-dot(l,L.g);if(L.two)cl=fabsf(cl);if(cl<=0)continue;if(dot(l,ng)<=0&&s.trans<=0)continue;float id=1/sqrtf(d2);l=l*id;cl*=id;V3 f;if(df)f=s.diff*((nl0>0?(1-s.trans):s.trans)*fabsf(nl0)*id/PI);else{float pb;f=evalB(s,v,l,pb,k);}V3 F=f*L.e*(cl*nw/d2);float w=lum(F);if(!(w>0))continue;sw+=w;if(r.f()*sw<w){bp=L.p;bf=F;bph=w;}}
  V3 near=0;{int gc=bCell(P);if(gc>=0&&!bG[gc].empty()){float w2=0,ph=0;V3 nf,np;for(uint32_t i:bG[gc]){float on=bOn[i];if(on<=0)continue;V3 l=bulbs[i].c-P;float d2=dot(l,l);if(d2>NR*NR||d2<.3f)continue;l=l/sqrtf(d2);if(dot(l,ng)<=0&&s.trans<=0)continue;float pb;V3 f=evalB(s,v,l,pb,k);V3 F=f*blackbody(.80f)*(85.f*nearW(d2)*bulbs[i].A*.25f*on/max(d2,1.2f));float w=lum(F);if(!(w>0))continue;w2+=w;if(r.f()*w2<w){nf=F;np=bulbs[i].c;ph=w;}}if(w2>0){V3 l=np-P;float d=len(l);l=l/d;if(!occl(P+ng*(dot(l,ng)>0?2e-3f:-2e-3f),l,tm,d-.55f))near=nf*(cw*w2/ph);}}}
  if(sw<=0)return near;V3 l=bp-P;float d=len(l);l=l/d;if(occl(P+ng*(dot(l,ng)>0?2e-3f:-2e-3f),l,tm,d*(1-1e-3f)-4e-3f))return near;return near+bf*(cw*sw/(NC*bph));}
// ---- camera, with a background plate that is the light map convolved with the lens aperture
struct Cam{V3 o,t;float fov,foc,ap,roll=0;};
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
struct Px{bool mir=false;V3 c,a,n;};
static const V3 ML=norm(V3(-1.f,-.36f,.74f));
// simulated flames: emission marched through the volume, two film frames blended for the shutter
static vector<uint8_t> fv0,fv1;static float fireGain=1;
static void loadFire(const string&wd,int f){size_t n=(size_t)FNX*FNY*FNZ;auto rd=[&](int k,vector<uint8_t>&v){v.assign(n,0);FILE*h=fopen((wd+"/fire.bin").c_str(),"rb");if(!h){fprintf(stderr,"no fire.bin\n");exit(1);}fseek(h,0,SEEK_END);int c=ftell(h)/n;k=min(k,c-1);fseek(h,(long)k*n,SEEK_SET);fread(v.data(),1,n,h);fclose(h);};rd(f,fv0);rd(f+1,fv1);double s=0;for(auto b:fv0)s+=b;s/=255.;static const float ref=22000;fireGain=clampf(.45f+.55f*s/ref,.6f,1.5f);}
static float fsmp(const vector<uint8_t>&v,float x,float y,float z){x=clampf(x-.5f,0,FNX-1.01f);y=clampf(y-.5f,0,FNY-1.01f);z=clampf(z-.5f,0,FNZ-1.01f);int i=x,j=y,k=z;float a=x-i,b=y-j,c=z-k;const uint8_t*p=&v[(size_t)(k*FNY+j)*FNX+i];const int dy=FNX,dz=FNX*FNY;return(((p[0]*(1-a)+p[1]*a)*(1-b)+(p[dy]*(1-a)+p[dy+1]*a)*b)*(1-c)+((p[dz]*(1-a)+p[dz+1]*a)*(1-b)+(p[dz+dy]*(1-a)+p[dz+dy+1]*a)*b)*c)/255.f;}
static V3 flames(V3 o,V3 d,float D,float tm,Rng&r,float&tr){tr=1;float t0=0,t1=D;V3 hi=FO+V3(FNX,FNY,FNZ)*FH;const float*O=&o.x,*E=&d.x,*A=&FO.x,*B=&hi.x;for(int i=0;i<3;i++){float iv=1/(fabsf(E[i])<1e-7f?1e-7f:E[i]);float a=(A[i]-O[i])*iv,b=(B[i]-O[i])*iv;if(a>b)std::swap(a,b);t0=max(t0,a);t1=min(t1,b);}if(t0>=t1)return 0;V3 L=0;const float st=.42f;for(float t=t0+st*r.f();t<t1;t+=st){V3 p=(o+d*t-FO)/FH;float b=fsmp(fv0,p.x,p.y,p.z)*(1-tm)+fsmp(fv1,p.x,p.y,p.z)*tm;if(b<.05f)continue;float h=p.z/FNZ;
    float sh=sstep(.07f,.26f,b)*(1-.80f*sstep(.74f,.97f,b));V3 c=lerp(V3(1.f,.135f,.010f),V3(1.f,.40f,.075f),sstep(.12f,.65f,b));V3 e=c*(sh*(.11f+.20f*sstep(.2f,.7f,b)))+V3(.004f,.009f,.030f)*(sstep(.8f,.97f,b)*(1-sstep(.05f,.25f,h)));L+=e*(st*tr);tr*=expf(-st*.045f*sh);}return L;}
static float moonVis(V3 P,V3 ng,float tm,Rng&r){V3 l=norm(ML+r.dir()*.055f);if(ng.x*ng.x+ng.y*ng.y+ng.z*ng.z>0&&dot(ng,l)<=0)return 0;float t=(X0_+7.5f-P.x)/l.x;if(t<=0)return 0;V3 q=P+l*t;if(q.z<-45||q.z>125||!((q.y>-175&&q.y<-55)||(q.y>28&&q.y<138)))return 0;auto bar=[](float a,float lo,float hi,int n){float f=(a-lo)/(hi-lo)*n;float d=fabsf(f-roundf(f))*(hi-lo)/n;return d<1.4f;};if(bar(q.z,-45,125,4)||(q.y<0?bar(q.y,-175,-55,3):bar(q.y,28,138,3)))return 0;return occl(P+ng*2e-3f,l,tm,t-.5f)?0.f:1.f;}
static const V3 ME=V3(.58f,.74f,1.f)*.62f;
static V3 moonL(const Surf&s0,V3 P,V3 ng,V3 v,float tm,Rng&r){float c=dot(s0.n,ML);if(c<=0)return 0;Surf s=s0;s.a=max(s.a,.09f);s.ca=max(s.ca,.09f);Lobe k=lobes(s,max(1e-4f,dot(s.n,v)));float pb;V3 f=evalB(s,v,ML,pb,k);if(maxc(f)<=0)return 0;return f*ME*moonVis(P,ng,tm,r);}
static V3 haze(V3 o,V3 d,float D,float tm,Rng&r){D=min(D,900.f);float x=D*r.f();V3 P=o+d*x;const float sg=.00006f;V3 L=0;float c=dot(d,ML);float g=.55f,ph=(1-g*g)/(4*PI*powf(1+g*g-2*g*c,1.5f));if(moonVis(P,V3(0),tm,r)>0)L+=ME*(ph*.9f);
  const LP&q=pool[r.next()&(NPOOL-1)];V3 l=q.p-P;float d2=max(dot(l,l),400.f),id=1/sqrtf(d2);l=l*id;float cl=-dot(l,q.g);if(q.two)cl=fabsf(cl);if(cl>0){c=dot(d,l);ph=(1-g*g)/(4*PI*powf(1+g*g-2*g*c,1.5f));if(!occl(P,l,tm,1/id-.3f))L+=q.e*(cl/d2*ph);}return L*(sg*D);}
static Px path(V3 o,V3 d,float tm,Rng&r){Px out;out.a=0;out.n=0;V3 T=1,L=0;bool cnt=true,fol=false;int skip=0;V3 fa=0;V3 fT;int nd=0;for(int b=0;b<6;b++){Hit h;FWK=b?.004f:.0011f;bool ok=trace(o,d,tm,b?1e-3f:.2f,h);V3 fl=0;if(cnt&&o.y+d.y*2000>340){float tr;fl=flames(o,d,ok?h.t:1e4f,tm,r,tr);L+=T*fl;T=T*tr;}if(!ok)break;if(b==0){V3 hz=haze(o,d,h.t,tm,r);float m=maxc(hz);if(m>1.5f)hz=hz*(1.5f/m);L+=hz;}V3 P,ng;Surf s=surfAt(h,o,d,tm,P,ng);if(s.emit.x<0||S->M.m[h.p]==FIRE){o=P+d*1e-2f;b--;if(++skip>6)break;continue;}if(b==0)fa=fl/(1+maxc(fl));
    if(maxc(s.emit)>0){if(cnt){V3 q=T*s.emit*triE[h.p];if(S->M.m[h.p]==BULB){float c=max(0.f,-dot(s.n,d));q=q*(lerp(V3(.026f,.0135f,.0065f),V3(.105f,.090f,.070f),c*c*c));}if(S->M.m[h.p]==FLAME){float c=max(0.f,-dot(s.n,d)),z=clampf(s.n.z*.5f+.5f,0,1);q=T*lerp(V3(.9f,.34f,.10f),V3(2.6f,1.75f,.78f),c*c)*mixf(.25f,1.f,sstep(.0f,.45f,z));}if(S->M.m[h.p]==STAR)q=q*V3(.090f,.060f,.030f);float m=maxc(q);if(b&&m>40)q=q*(40/m);L+=q;if(b==0||fol){out.a=q/(1+maxc(q));out.n=s.n;fol=false;}}if(S->M.m[h.p]!=STAR&&S->M.m[h.p]!=WINDOW&&S->M.m[h.p]!=LOG&&S->M.m[h.p]!=COAL&&!(S->M.m[h.p]==BULB&&triE[h.p]<.02f))break;}
    V3 v=-d;float nv=max(1e-4f,dot(s.n,v));Lobe k=lobes(s,nv);if(fol){out.a=fT*(s.diff+s.F0*.6f)+V3(.02f);out.n=s.n;fol=false;}if(b==0){out.mir=(s.a<SH&&maxc(s.F0)>.1f)||(S->M.m[h.p]==WINDOW);out.n=s.n;out.a=s.diff+s.F0*(s.a>.05f?.8f:.25f);}
    V3 dl=T*(directL(s,P,ng,v,tm,r,b?4:14)+moonL(s,P,ng,v,tm,r));float m=maxc(dl),cl=b?5:60;if(m>cl)dl=dl*(cl/m);L+=dl;
    V3 l=sampB(s,v,r,k);float p;V3 f=evalB(s,v,l,p,k);if(p<=1e-9f||maxc(f)<=0)break;if(dot(l,ng)<=0&&s.trans<=0)break;T*=f/p;
    // classify the sampled direction: only near-mirror directions may collect emitters directly
    V3 hv=norm(v+l);V3 cr=cross(s.n,hv);float st=dot(cr,cr);float am=9;if(k.pc>0&&s.ca<SH)am=s.ca;if(k.ps>0&&s.a<SH)am=min(am,s.a);cnt=am<SH&&dot(l,s.n)>0&&st<am*am*30;if(b==0&&out.mir&&cnt){fol=true;fT=s.F0;if(maxc(fT)<.1f)fT=.1f;}if(!cnt&&++nd>2){L+=T*V3(.0050f,.0034f,.0026f);break;}
    if(b>0){float q=min(1.f,maxc(T)*1.6f);if(r.f()>q)break;T=T/q;}o=P+ng*(dot(l,ng)>0?2e-3f:-2e-3f);d=l;}
  out.a=out.a*(1-.6f*maxc(fa))+fa;out.c=L;return out;}
static size_t nStatV=0,nStatT=0;static float emitScale(int m){return m==BULB?1.f:m==FIRE?.12f:m==WINDOW?.03f:m==SHADE?.05f:m==FLAME?1.f:m==MOON?.02f:m==STAR?.05f:0;}
static void addGeom(uint32_t id,size_t t0,size_t t1,bool mb){Mesh&M=S->M;gId[id].clear();for(size_t i=t0;i<t1;i++)gId[id].push_back(i);if(t0==t1)return;RTCGeometry g=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_TRIANGLE);rtcSetGeometryTimeStepCount(g,mb?2:1);rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,S->w0.data(),0,12,M.p.size());if(mb)rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,1,RTC_FORMAT_FLOAT3,S->w1.data(),0,12,M.p.size());rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,M.t.data(),t0*12,12,t1-t0);rtcCommitGeometry(g);RTCScene s=rtcNewScene(dev);rtcAttachGeometryByID(S->s,g,id);rtcReleaseGeometry(g);rtcReleaseScene(s);}
static void finalize(){Mesh&M=S->M;size_t n=M.p.size();S->w0.resize(n+1);S->w1.resize(n+1);bool first=!S->s;
  #pragma omp parallel for
  for(size_t i=first?0:nStatV;i<n;i++){const Xf&x=S->X[M.xf[i]];if(M.xf[i]){S->w0[i]=x.c0+rot(x.q0,M.p[i]);S->w1[i]=x.c1+rot(x.q1,M.p[i]);}else S->w0[i]=S->w1[i]=M.p[i];}
  S->emP.assign(M.t.size(),0);S->em.clear();double T=0;for(size_t i=0;i<M.t.size();i++){float e=emitScale(M.m[i])*triE[i];if(e>1e-3f){Tri t=M.t[i];float A=len(cross(S->w0[t.b]-S->w0[t.a],S->w0[t.c]-S->w0[t.a]))*.5f;if(A<=0)continue;S->emP[i]=A*e;T+=A*e;S->em.push_back({(uint32_t)i,(float)T});}}for(auto&l:S->em){l.cdf/=T;}for(auto&p:S->emP)p/=T;
  pool.resize(NPOOL);static Rng pr(1);uint64_t sd=pr.next();
  #pragma omp parallel for
  for(int c=0;c<NPOOL;c++){Rng r(sd*131+c);float u=(c+r.f())/NPOOL;size_t i=std::lower_bound(S->em.begin(),S->em.end(),u,[](const Scene::L&a,float b){return a.cdf<b;})-S->em.begin();i=min(i,S->em.size()-1);uint32_t ti=S->em[i].t;Tri t=M.t[ti];V3 a=S->w0[t.a],e1=S->w0[t.b]-a,e2=S->w0[t.c]-a;float q=sqrtf(r.f()),z=r.f();V3 p=a+e1*(1-q)+e2*(q*z);V3 g=cross(e1,e2);float A=len(g)*.5f;g=g/(2*A);if((M.m[ti]==BULB||M.m[ti]==FLAME)&&dot(g,M.n[t.a])<0)g=-g;Surf es=shade(M.m[ti],p,p,g,-g);if(es.emit.x<0)es.emit=0;if(M.m[ti]==FIRE)es.emit=V3(1.f,.44f,.13f)*(10.f*fireGain);if(M.m[ti]==WINDOW)es.emit=V3(.17f,.215f,.30f);pool[c]={p,g,es.emit*(triE[ti]*A/S->emP[ti]),M.m[ti]!=BULB&&M.m[ti]!=FLAME,M.m[ti]==BULB};}
  if(first){S->s=rtcNewScene(dev);rtcSetSceneFlags(S->s,RTC_SCENE_FLAG_ROBUST);addGeom(0,0,nStatT,false);}else rtcDetachGeometry(S->s,1);addGeom(1,nStatT,M.t.size(),true);
  #pragma omp parallel
  rtcJoinCommitScene(S->s);}
OD od;static void denoise(int W,int H,vector<V3>&c,vector<V3>&a,vector<V3>&n){vector<V3> o((size_t)W*H);auto pre=[&](const char*nm,vector<V3>&x){vector<V3> y(x.size());OF f=oidnNewFilter(od,"RT");oidnSetSharedFilterImage(f,nm,x.data(),3,W,H,0,0,0);oidnSetSharedFilterImage(f,"output",y.data(),3,W,H,0,0,0);oidnCommitFilter(f);oidnExecuteFilter(f);oidnReleaseFilter(f);x.swap(y);};pre("albedo",a);pre("normal",n);
  OF f=oidnNewFilter(od,"RT");oidnSetSharedFilterImage(f,"color",c.data(),3,W,H,0,0,0);oidnSetSharedFilterImage(f,"albedo",a.data(),3,W,H,0,0,0);oidnSetSharedFilterImage(f,"normal",n.data(),3,W,H,0,0,0);oidnSetSharedFilterImage(f,"output",o.data(),3,W,H,0,0,0);oidnSetFilter1b(f,"hdr",true);oidnSetFilter1b(f,"cleanAux",true);oidnCommitFilter(f);oidnExecuteFilter(f);oidnReleaseFilter(f);const char*e=0;if(oidnGetDeviceError(od,&e))printf("OIDN %s\n",e);c.swap(o);}
#include "take.h"
int main(int c,char**a){string wd=a[1];dev=rtcNewDevice("threads=4,user_threads=4");od=oidnNewDevice(0);oidnCommitDevice(od);Scene sc;S=&sc;LETTER=true;
  {FILE*f=fopen((wd+"/letter.bin").c_str(),"rb");fread(&TW,4,1,f);fread(&TH_,4,1,f);letter.resize((size_t)TW*TH_);fread(letter.data(),1,letter.size(),f);fclose(f);}
  int f0=atoi(a[2]),f1=atoi(a[3]),st=atoi(a[4]),spp=atoi(a[5]);float sca=atof(a[6]);string out=a[7];mkdir(out.c_str(),0755);int W=(int)(1080*sca+.5f)/2*2,H=(int)(1350*sca+.5f)/2*2;buildStatic(sc.M);bBuild();printf("static tris %zu\n",nStatT);
  if(getenv("CHECK"))return checkScene();
  for(int fi=f0;fi<=f1;fi+=st){char fn[512];snprintf(fn,512,"%s/T%04d.h16",out.c_str(),fi);struct stat sb;if(stat(fn,&sb)==0&&sb.st_size==(long)W*H*6+8)continue;double t1=omp_get_wtime();FT=fi/60.f;loadFire(wd,fi);Cam c0,c1;buildFrame(fi,c0,c1);finalize();double t2=omp_get_wtime();vector<V3> C((size_t)W*H),A(C),N(C);
    #pragma omp parallel for schedule(dynamic,1) collapse(2)
    for(int by=0;by<H;by+=16)for(int bx=0;bx<W;bx+=16)for(int y=by;y<min(H,by+16);y++)for(int x=bx;x<min(W,bx+16);x++){Rng r(((uint64_t)fi*2654435761u)^((uint64_t)(y*W+x)*0x9E3779B1ull));tr=Rng(r.next()+99);float o1=r.f(),o2=r.f(),o3=r.f(),o4=r.f(),o5=r.f();V3 s=0,al=0,no=0;int NS=spp;bool ext=false;
      for(int k=0;k<NS;k++){auto R1=[&](float o,double g){double v=o+k*g;return(float)(v-floor(v));};float jx=R1(o1,.8566748838545029),jy=R1(o2,.733891856627126),u1=R1(o3,.6287067210378087),u2=R1(o4,.5385972572236101),tm=R1(o5,.46140274277639);
        auto tent=[](float u){return u<.5f?sqrtf(2*u)-1:1-sqrtf(2-2*u);};V3 o=lerp(c0.o,c1.o,tm),t=lerp(c0.t,c1.t,tm);float roll=mixf(c0.roll,c1.roll,tm);V3 f=norm(t-o),rt=norm(cross(f,V3(0,0,1))),up=cross(rt,f);V3 r2=rt*cosf(roll)+up*sinf(roll);up=up*cosf(roll)-rt*sinf(roll);rt=r2;float hf=tanf(mixf(c0.fov,c1.fov,tm)*.5f*PI/180);float X=((x+.5f+tent(jx)*.8f)/W*2-1)*hf*W/H,Y=-((y+.5f+tent(jy)*.8f)/H*2-1)*hf;V3 fp=o+(f+rt*X+up*Y)*mixf(c0.foc,c1.foc,tm);float q=sqrtf(u1)*c0.ap,an=u2*2*PI;V3 lo=o+rt*(q*cosf(an))+up*(q*sinf(an));
        Px p=path(lo,norm(fp-lo),tm,r);if(!(p.c.x<1e6f&&p.c.x>=0))p.c=0;s+=p.c;al+=p.a;no+=p.n;ext|=p.mir;if(k==spp-1&&ext)NS=spp*2;}
      size_t i=(size_t)y*W+x;C[i]=s/NS;A[i]=al/NS;N[i]=no/NS;}
    double t3=omp_get_wtime();denoise(W,H,C,A,N);vector<uint16_t> h((size_t)W*H*3);for(size_t i=0;i<h.size();i++)h[i]=_cvtss_sh(((float*)C.data())[i],0);string tmp=string(fn)+".tmp";FILE*f=fopen(tmp.c_str(),"wb");fwrite(&W,4,1,f);fwrite(&H,4,1,f);fwrite(h.data(),2,h.size(),f);fclose(f);rename(tmp.c_str(),fn);printf("T%04d build %.1f trace %.1f denoise %.1f\n",fi,t2-t1,t3-t2,omp_get_wtime()-t3);fflush(stdout);}
}
