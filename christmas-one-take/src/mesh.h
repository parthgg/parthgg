// Procedural geometry: every vertex carries an object-space position/normal and a transform id.
#pragma once
#include "common.h"
enum Mat:uint8_t{BALL,SILVER,EDGE,CAP,GLITTER,DUST,TABLE,NEEDLE,BARK,CORD,BULB,WALL,FLOOR,TRIM,FIRE,WINDOW,SHADE,FABRIC,BRICK,RNEEDLE,CEIL,GOLDBALL,PICTURE,FLAME,STOCKING,RUG,WAX,WIRE,REDB,GREENB,SILVB,SATIN,GLIT,STAR,DOOR,GIFT0,GIFT1,GIFT2,GIFT3,RIBBON,CANEW,CANER,MOON,PANEL,BEAM,CONE,LOG,COAL,SOOT,IRON};
struct Tri{uint32_t a,b,c;};
struct Mesh{vector<float> lit;/* bulb switch-on key per triangle, sparse tail filled with 0 */vector<V3> p,n;vector<uint32_t> xf;vector<Tri> t;vector<uint8_t> m;
  uint32_t v(V3 P,V3 N,uint32_t x=0){p.push_back(P);n.push_back(N);xf.push_back(x);return p.size()-1;}
  void f(uint32_t a,uint32_t b,uint32_t c,uint8_t k){t.push_back({a,b,c});m.push_back(k);}
  void add(const Mesh&o,std::function<V3(V3)> P=nullptr,std::function<V3(V3)> N=nullptr){uint32_t b=p.size();for(size_t i=0;i<o.p.size();i++)v(P?P(o.p[i]):o.p[i],N?N(o.n[i]):o.n[i],o.xf[i]);for(size_t i=0;i<o.t.size();i++)f(o.t[i].a+b,o.t[i].b+b,o.t[i].c+b,o.m[i]);}
  void quad(V3 o,V3 u,V3 w,uint8_t k,uint32_t x=0){V3 N=norm(cross(u,w));uint32_t a=v(o,N,x),b=v(o+u,N,x),c=v(o+u+w,N,x),d=v(o+w,N,x);f(a,b,c,k);f(a,c,d,k);}
  void box(V3 a,V3 b,uint8_t k){V3 d=b-a;V3 X(d.x,0,0),Y(0,d.y,0),Z(0,0,d.z);quad(a,Y,X,k);quad(a+Z,X,Y,k);quad(a,X,Z,k);quad(a+Y,Z,X,k);quad(a,Z,Y,k);quad(a+X,Y,Z,k);}
  void sphere(V3 c,float r,int nu,int nv,uint8_t k,uint32_t x=0,V3 sc=V3(1)){uint32_t b=p.size();for(int j=0;j<=nv;j++)for(int i=0;i<=nu;i++){float th=PI*j/nv,ph=2*PI*i/nu;V3 d(sinf(th)*cosf(ph),sinf(th)*sinf(ph),cosf(th));v(c+d*sc*r,norm(V3(d.x/sc.x,d.y/sc.y,d.z/sc.z)),x);}
    for(int j=0;j<nv;j++)for(int i=0;i<nu;i++){uint32_t a=b+j*(nu+1)+i,d=a+nu+1;if(j)f(a,d,a+1,k);if(j<nv-1)f(a+1,d,d+1,k);}}
  void tube(const vector<V3>&P,const vector<float>&r,int ns,uint8_t k,uint32_t x=0,float twist=0){uint32_t b=p.size();V3 T=norm(P[1]-P[0]),A,B;basis(T,A,B);int n1=P.size();for(int i=0;i<n1;i++){V3 t=norm(P[min(i+1,n1-1)]-P[max(i-1,0)]);A=norm(A-t*dot(A,t));B=cross(t,A);for(int j=0;j<=ns;j++){float a=2*PI*j/ns;V3 d=A*cosf(a)+B*sinf(a);v(P[i]+d*r[i],d,x);}}
    for(int i=0;i+1<n1;i++)for(int j=0;j<ns;j++){uint32_t a=b+i*(ns+1)+j,d=a+ns+1;f(a,d,a+1,k);f(a+1,d,d+1,k);}}
  void lathe(const vector<V3>&prof,int nu,uint8_t k,float fl,int nf,uint32_t x=0){// profile (r,0,z); fluted when nf>0
    uint32_t b=p.size();int m1=prof.size();for(int j=0;j<m1;j++){V3 d=prof[min(j+1,m1-1)]-prof[max(j-1,0)];for(int i=0;i<=nu;i++){float ph=2*PI*i/nu;float w=prof[j].y;float q=1+fl*w*cosf(nf*ph),dq=-fl*w*nf*sinf(nf*ph);V3 e(cosf(ph),sinf(ph),0),tt(-sinf(ph),cosf(ph),0);V3 N=norm((e-tt*(dq/q))*d.z+V3(0,0,-d.x));v(e*(prof[j].x*q)+V3(0,0,prof[j].z),-N*-1.f,x);}}
    for(int j=0;j+1<m1;j++)for(int i=0;i<nu;i++){uint32_t a=b+j*(nu+1)+i,d=a+nu+1;f(a,a+1,d,k);f(a+1,d+1,d,k);}}
};
// One fir needle: flat, slightly curved blade.
inline void needle(Mesh&M,V3 o,V3 d,V3 side,float L,float w,uint8_t k,uint32_t x=0){V3 up=norm(cross(side,d));const int K=5;uint32_t b=M.p.size();for(int i=0;i<=K;i++){float u=i/(float)K;float ww=w*(i==0?.45f:sqrtf(max(0.f,1-powf(u,5)))+.02f);V3 c=o+d*(L*u)+up*(-.09f*L*u*u);V3 s=side*(ww*.5f),h=up*(ww*.22f);M.v(c-s,norm(-side+up*.25f),x);M.v(c+h,up,x);M.v(c+s,norm(side+up*.25f),x);M.v(c-h,-up,x);}
  for(int i=0;i<K;i++)for(int j=0;j<4;j++){uint32_t a=b+i*4+j,c=b+i*4+(j+1)%4;M.f(a,a+4,c,k);M.f(c,a+4,c+4,k);}}
inline void twig(Mesh&M,V3 a,V3 dir,float L,float r0,Rng&r,float nl,float dens,uint8_t nk=NEEDLE){V3 d=norm(dir);vector<V3> P;vector<float> R;V3 p=a;V3 bend=r.dir()*.05f;int K=max(6,(int)(L/.5f));for(int i=0;i<=K;i++){P.push_back(p);R.push_back(r0*(1-.55f*i/K));p+=d*(L/K);d=norm(d+bend*.35f+r.dir()*.02f+V3(0,0,-.006f));}
  M.tube(P,R,8,BARK);int n=L*dens;V3 up(0,0,1);for(int i=0;i<n;i++){float u=(i+r.f())/n;float q=u*K;int j=min(K-1,(int)q);V3 c=lerp(P[j],P[j+1],q-j);V3 t=norm(P[j+1]-P[j]);V3 s=norm(cross(t,up)),h=cross(s,t);float ph=(i&1?0:PI)+r.g()*.55f+(r.f()<.35f?(r.f()<.7f?.5f*PI:-.5f*PI)*(i&1?1:-1):0);V3 o=s*cosf(ph)+h*sinf(ph);float fw=.55f+.9f*u*u+r.r(-.12f,.15f);V3 nd=norm(o+t*fw);V3 sd=norm(cross(nd,h+s*.01f+r.dir()*.35f));float tl=nl*(1-.45f*powf(u,6))*(.55f+.45f*sstep(0,.12f,u))*r.r(.8f,1.12f);needle(M,c+o*(R[j]*.8f),nd,sd,tl,nl*.075f,nk);}
  for(int i=0;i<9;i++){V3 t=norm(P[K]-P[K-1]);V3 nd=norm(t+r.dir()*.5f),A,B;basis(nd,A,B);needle(M,P[K],nd,A,nl*r.r(.5f,.8f),nl*.075f,nk);}}
inline void bough(Mesh&M,V3 a,V3 dir,float L,Rng&r,float nl=1.75f,float dens=26){V3 d=norm(dir),up(0,0,1);twig(M,a,d,L,.17f,r,nl,dens);V3 s=norm(cross(d,up));int n=L/2.1f;for(int i=1;i<n;i++){float u=i/(float)n;for(int k=-1;k<=1;k+=2){V3 q=norm(d*.95f+s*(float)k*r.r(.75f,1.0f)+up*r.r(-.18f,.12f));twig(M,a+d*(L*(u+r.r(-.03f,.03f)))+V3(0,0,-.006f*L*u*u*L*.12f),q,L*(1-u)*.62f+1.2f,.09f,r,nl*.92f,dens);}}}
// The metal cap with its wire ring, in bauble space (sphere centre at origin)
inline void addCap(Mesh&M,uint32_t x,V3 off=0){Mesh c;vector<V3> P;auto q=[&](float r,float w,float z){P.push_back(V3(r,w,z));};
  q(.80f,1,3.86f);q(.795f,1,3.90f);q(.77f,1,3.97f);q(.755f,1,4.05f);q(.75f,1,4.2f);q(.75f,1,4.35f);q(.75f,1,4.5f);q(.745f,.8f,4.56f);q(.72f,.5f,4.61f);q(.67f,.2f,4.645f);q(.60f,0,4.66f);q(.45f,0,4.665f);q(.3f,0,4.67f);q(.15f,0,4.672f);q(.001f,0,4.672f);
  c.lathe(P,360,CAP,.028f,30);vector<V3> W;vector<float> R;for(int i=0;i<=40;i++){float a=-.32f*PI+1.64f*PI*i/40;W.push_back(V3(.36f*cosf(a),0,5.0f+.40f*sinf(a)));R.push_back(.042f);}W.insert(W.begin(),V3(.20f,0,4.6f));R.push_back(.042f);W.push_back(V3(-.20f,0,4.6f));R.push_back(.042f);c.tube(W,R,14,CAP);
  M.add(c,[&](V3 p){return p-off;});for(size_t i=M.xf.size()-c.p.size();i<M.xf.size();i++)M.xf[i]=x;}
inline void cord(Mesh&M,const vector<V3>&P,float r,uint32_t x=0){// two-ply twisted metallic cord
  vector<V3> C;for(size_t i=0;i+1<P.size();i++)for(int k=0;k<8;k++){float t=k/8.f;V3 a=P[i?i-1:0],b=P[i],c=P[i+1],d=P[min(i+2,P.size()-1)];C.push_back((b*2+(c-a)*t+(a*2-b*5+c*4-d)*t*t+(b*3-a-c*3+d)*t*t*t)*.5f);}C.push_back(P.back());
  V3 T=norm(C[1]-C[0]),A,B;basis(T,A,B);vector<V3> s[2];float l=0;for(size_t i=0;i<C.size();i++){V3 t=norm(C[min(i+1,C.size()-1)]-C[i?i-1:0]);A=norm(A-t*dot(A,t));B=cross(t,A);if(i)l+=len(C[i]-C[i-1]);float a=l*17;V3 o=A*cosf(a)+B*sinf(a);s[0].push_back(C[i]+o*r*.55f);s[1].push_back(C[i]-o*r*.55f);}
  vector<float> R(C.size(),r*.62f);M.tube(s[0],R,7,CORD,x);M.tube(s[1],R,7,CORD,x);}

// two-triangle needle for dense foliage
inline void needleS(Mesh&M,V3 o,V3 d,V3 s,float L,float w,uint8_t k){V3 n=norm(cross(s,d));uint32_t a=M.v(o-s*w*.35f,norm(n-s*.5f)),b=M.v(o+s*w*.35f,norm(n+s*.5f)),c=M.v(o+d*L*.6f+s*w*.5f,norm(n+s*.5f)),e=M.v(o+d*L*.6f-s*w*.5f,norm(n-s*.5f)),t=M.v(o+d*L-n*L*.05f,n);M.f(a,b,c,k);M.f(a,c,e,k);M.f(e,c,t,k);}
inline void twigS(Mesh&M,V3 a,V3 dir,float L,float r0,Rng&r,float nl,float dens){V3 d=norm(dir),p=a;vector<V3> P;vector<float> R;int K=max(3,(int)(L/4));V3 bd=r.dir()*.06f;for(int i=0;i<=K;i++){P.push_back(p);R.push_back(r0*(1-.7f*i/K));p+=d*(L/K);d=norm(d+bd+V3(0,0,.012f));}M.tube(P,R,5,BARK);int n=L*dens;for(int i=0;i<n;i++){float q=(i+r.f())/n*K;int j=min(K-1,(int)q);V3 c=lerp(P[j],P[j+1],q-j),t=norm(P[j+1]-P[j]),s=norm(cross(t,V3(0,0,1))),h=cross(s,t);float ph=2*PI*r.f();V3 o=s*cosf(ph)+h*sinf(ph)*.8f;V3 nd=norm(o+t*r.r(.6f,1.1f));needleS(M,c,nd,norm(cross(nd,r.dir())),nl*r.r(.75f,1.15f),nl*.075f,NEEDLE);}}
