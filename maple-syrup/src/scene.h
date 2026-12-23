// Shared scene description (units: cm, z up). Used by the fluid solver for
// collisions and by the renderer for geometry, so the two always agree.
#pragma once
#include <cmath>
#include <cstdint>
#include <vector>
#include <algorithm>
struct V3{float x,y,z;V3(float a=0):x(a),y(a),z(a){}V3(float a,float b,float c):x(a),y(b),z(c){}};
inline V3 operator+(V3 a,V3 b){return{a.x+b.x,a.y+b.y,a.z+b.z};}
inline V3 operator-(V3 a,V3 b){return{a.x-b.x,a.y-b.y,a.z-b.z};}
inline V3 operator*(V3 a,V3 b){return{a.x*b.x,a.y*b.y,a.z*b.z};}
inline V3 operator*(V3 a,float s){return{a.x*s,a.y*s,a.z*s};}
inline V3 operator*(float s,V3 a){return a*s;}
inline V3 operator/(V3 a,float s){return a*(1/s);}
inline V3 operator-(V3 a){return{-a.x,-a.y,-a.z};}
inline V3&operator+=(V3&a,V3 b){a=a+b;return a;}
inline V3&operator*=(V3&a,V3 b){a=a*b;return a;}
inline float dot(V3 a,V3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline V3 cross(V3 a,V3 b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline float len(V3 a){return sqrtf(dot(a,a));}
inline V3 norm(V3 a){return a/std::max(len(a),1e-20f);}
inline float clampf(float x,float a,float b){return x<a?a:x>b?b:x;}
inline float sstep(float a,float b,float x){x=clampf((x-a)/(b-a),0,1);return x*x*(3-2*x);}
inline float mixf(float a,float b,float t){return a+(b-a)*t;}
inline V3 mix(V3 a,V3 b,float t){return a+(b-a)*t;}
inline uint32_t hash3(int x,int y,int z){uint32_t h=x*0x8da6b343u^y*0xd8163841u^z*0xcb1ab31fu;h^=h>>15;h*=0x2c1b3c6du;h^=h>>12;h*=0x297a2d39u;h^=h>>15;return h;}
inline float h01(uint32_t h){return (h>>8)*(1.f/16777216.f);}
inline float vnoise(V3 p){ // value noise in [-1,1]
  float fx=floorf(p.x),fy=floorf(p.y),fz=floorf(p.z);int X=fx,Y=fy,Z=fz;
  float x=p.x-fx,y=p.y-fy,z=p.z-fz;x=x*x*x*(x*(x*6-15)+10);y=y*y*y*(y*(y*6-15)+10);z=z*z*z*(z*(z*6-15)+10);
  float r[2];for(int k=0;k<2;k++){float a=mixf(h01(hash3(X,Y,Z+k)),h01(hash3(X+1,Y,Z+k)),x),b=mixf(h01(hash3(X,Y+1,Z+k)),h01(hash3(X+1,Y+1,Z+k)),x);r[k]=mixf(a,b,y);}
  return mixf(r[0],r[1],z)*2-1;}
inline float fbm(V3 p,int o){float a=.5,s=0;for(int i=0;i<o;i++){s+=a*vnoise(p);p=V3(p.y*2.03f+7.1f,p.z*2.01f+3.7f,p.x*2.05f+1.3f);a*=.5;}return s;}
inline float worley(V3 p){ // distance to nearest feature point
  int X=floorf(p.x),Y=floorf(p.y),Z=floorf(p.z);float b=9;
  for(int i=-1;i<2;i++)for(int j=-1;j<2;j++)for(int k=-1;k<2;k++){uint32_t h=hash3(X+i,Y+j,Z+k);
    V3 q(X+i+h01(h),Y+j+h01(h*0x9E3779B1u),Z+k+h01(h*0x85EBCA77u));q=q-p;b=std::min(b,dot(q,q));}
  return sqrtf(b);}
// ---------- layout
struct Cake{float cx,cy,cz,R,H,rr;int seed;};
static const Cake CAKES[5]={
 { .15f, .05f,1.02f,6.05f,.57f,.44f,1},{-.18f, .12f,2.10f,5.85f,.57f,.45f,2},{ .20f,-.08f,3.18f,5.95f,.56f,.43f,3},
 {-.10f,-.10f,4.25f,5.75f,.57f,.45f,4},{ .06f, .04f,5.33f,5.70f,.57f,.44f,5}};
inline float cakeR(const Cake&c,float th){float s=c.seed*1.7f;return c.R*(1+.018f*sinf(2*th+s)+.012f*sinf(3*th+2.3f*s)+.007f*sinf(5*th+s*3.1f)+.004f*sinf(9*th+s));}
inline float cakeWob(const Cake&c,float x,float y){return .075f*vnoise(V3(x*.33f+c.seed*5.2f,y*.33f,c.seed*.31f))-.0035f*(x*x+y*y)*.6f;}
inline float sdCake(const Cake&c,V3 p){float x=p.x-c.cx,y=p.y-c.cy;float r=sqrtf(x*x+y*y),R=cakeR(c,atan2f(y,x));
  float z=p.z-c.cz-cakeWob(c,x,y);float a=r-(R-c.rr),b=fabsf(z)-(c.H-c.rr);
  float m=std::max(a,0.f),n=std::max(b,0.f);return sqrtf(m*m+n*n)+std::min(std::max(a,b),0.f)-c.rr;}
inline float topZ(float x,float y){const Cake&c=CAKES[4];return c.cz+c.H+cakeWob(c,x-c.cx,y-c.cy);}
struct Butter{V3 c;float hx,hy,hz,rr,rot;};
inline Butter butter(){return{V3(.25f,.75f,topZ(.25f,.75f)+.33f),1.15f,1.05f,.36f,.16f,.32f};}
inline V3 toButter(const Butter&b,V3 p){p=p-b.c;float c=cosf(b.rot),s=sinf(b.rot);return V3(c*p.x+s*p.y,-s*p.x+c*p.y,p.z);}
inline float sdButter(const Butter&b,V3 p){p=toButter(b,p);V3 q(fabsf(p.x)-b.hx+b.rr,fabsf(p.y)-b.hy+b.rr,fabsf(p.z)-b.hz+b.rr);
  V3 m(std::max(q.x,0.f),std::max(q.y,0.f),std::max(q.z,0.f));return len(m)+std::min(std::max(q.x,std::max(q.y,q.z)),0.f)-b.rr;}
inline float plateTop(float r){return .42f+.95f*powf(sstep(6.6f,12.2f,r),1.f)*1.35f;}
struct Berry{V3 c;float r;V3 axis;int seed;};
inline const std::vector<Berry>&berries(){static std::vector<Berry> v;if(v.empty()){
  auto top=[&](float x,float y,float r,V3 a){v.push_back({V3(x,y,topZ(x,y)+r*.93f),r,norm(a),(int)v.size()});};
  auto pl=[&](float x,float y,float r,V3 a){v.push_back({V3(x,y,plateTop(sqrtf(x*x+y*y))+r*.95f),r,norm(a),(int)v.size()});};
  top(-2.05f,.95f,.66f,V3(-.3f,-.75f,.6f));top(-1.45f,2.25f,.62f,V3(.5f,-.2f,.9f));top(2.35f,1.45f,.68f,V3(.45f,-.6f,.65f));
  top(1.45f,2.65f,.60f,V3(-.2f,-.1f,1));top(-3.0f,2.1f,.58f,V3(-.6f,.1f,.7f));top(2.75f,.12f,.56f,V3(-.1f,-.9f,.35f));
  v.push_back({V3(.05f,2.72f,topZ(.05f,2.72f)+.61f),.65f,norm(V3(.1f,-.6f,.8f)),(int)v.size()});
  pl(-7.35f,-3.2f,.66f,V3(.2f,-.5f,.8f));pl(-8.25f,-2.1f,.60f,V3(-.6f,-.5f,.5f));pl(7.7f,-2.7f,.67f,V3(-.4f,-.6f,.6f));
  pl(6.75f,-4.2f,.58f,V3(.5f,-.2f,.8f));pl(8.35f,-1.35f,.6f,V3(.1f,.3f,.9f));}
  return v;}
inline float sdScene(V3 p){float d=(p.z-plateTop(sqrtf(p.x*p.x+p.y*p.y)))*.95f;
  for(auto&c:CAKES)if(fabsf(p.z-c.cz)<2)d=std::min(d,sdCake(c,p));
  static const Butter b=butter();d=std::min(d,sdButter(b,p));for(auto&q:berries())d=std::min(d,len(p-q.c)-q.r);return d;}
