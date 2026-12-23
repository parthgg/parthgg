#pragma once
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <string>
#include <algorithm>
#include <functional>
using std::vector; using std::min; using std::max; using std::string;
const float PI=3.14159265f;
struct V3{float x=0,y=0,z=0;V3(){}V3(float a):x(a),y(a),z(a){}V3(float a,float b,float c):x(a),y(b),z(c){}};
inline V3 operator+(V3 a,V3 b){return{a.x+b.x,a.y+b.y,a.z+b.z};}
inline V3 operator-(V3 a,V3 b){return{a.x-b.x,a.y-b.y,a.z-b.z};}
inline V3 operator-(V3 a){return{-a.x,-a.y,-a.z};}
inline V3 operator*(V3 a,V3 b){return{a.x*b.x,a.y*b.y,a.z*b.z};}
inline V3 operator*(V3 a,float s){return{a.x*s,a.y*s,a.z*s};}
inline V3 operator*(float s,V3 a){return a*s;}
inline V3 operator/(V3 a,float s){return a*(1/s);}
inline V3&operator+=(V3&a,V3 b){a=a+b;return a;}
inline V3&operator-=(V3&a,V3 b){a=a-b;return a;}
inline V3&operator*=(V3&a,V3 b){a=a*b;return a;}
inline float dot(V3 a,V3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline V3 cross(V3 a,V3 b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline float len(V3 a){return sqrtf(dot(a,a));}
inline V3 norm(V3 a){float l=len(a);return l>0?a/l:V3(0,0,1);}
inline V3 lerp(V3 a,V3 b,float t){return a+(b-a)*t;}
inline float mixf(float a,float b,float t){return a+(b-a)*t;}
inline float clampf(float x,float a,float b){return x<a?a:x>b?b:x;}
inline float sstep(float a,float b,float x){float t=clampf((x-a)/(b-a),0,1);return t*t*(3-2*t);}
inline float lum(V3 c){return .2126f*c.x+.7152f*c.y+.0722f*c.z;}
inline float maxc(V3 c){return max(c.x,max(c.y,c.z));}
inline void basis(V3 n,V3&t,V3&b){float s=n.z>=0?1.f:-1.f,a=-1/(s+n.z),c=n.x*n.y*a;t=V3(1+s*n.x*n.x*a,s*c,-s*n.x);b=V3(c,s+n.y*n.y*a,-n.y);}
struct Rng{uint64_t s;Rng(uint64_t a=1){s=a*0x9E3779B97F4A7C15ull+0x1234567;next();next();}
  uint32_t next(){s=s*6364136223846793005ull+1442695040888963407ull;uint32_t x=((s>>18)^s)>>27,r=s>>59;return(x>>r)|(x<<((-r)&31));}
  float f(){return(next()>>8)*(1.f/16777216.f);} float r(float a,float b){return a+(b-a)*f();}
  V3 dir(){float z=r(-1,1),p=r(0,2*PI),q=sqrtf(max(0.f,1-z*z));return{q*cosf(p),q*sinf(p),z};}
  float g(){return sqrtf(-2*logf(f()+1e-9f))*cosf(2*PI*f());}};
struct Q{float w=1,x=0,y=0,z=0;};
inline Q operator*(Q a,Q b){return{a.w*b.w-a.x*b.x-a.y*b.y-a.z*b.z,a.w*b.x+a.x*b.w+a.y*b.z-a.z*b.y,a.w*b.y-a.x*b.z+a.y*b.w+a.z*b.x,a.w*b.z+a.x*b.y-a.y*b.x+a.z*b.w};}
inline Q qn(Q q){float l=1/sqrtf(q.w*q.w+q.x*q.x+q.y*q.y+q.z*q.z);return{q.w*l,q.x*l,q.y*l,q.z*l};}
inline Q aa(V3 a,float t){a=norm(a);float s=sinf(t/2);return{cosf(t/2),a.x*s,a.y*s,a.z*s};}
inline Q nl(Q a,Q b,float t){float d=a.w*b.w+a.x*b.x+a.y*b.y+a.z*b.z,s=d<0?-t:t,u=1-t;return qn({a.w*u+b.w*s,a.x*u+b.x*s,a.y*u+b.y*s,a.z*u+b.z*s});}
inline V3 rot(Q q,V3 v){V3 u(q.x,q.y,q.z);V3 t=cross(u,v)*2.f;return v+t*q.w+cross(u,t);}
inline Q conj(Q q){return{q.w,-q.x,-q.y,-q.z};}
// ---- noise
inline uint32_t hsh(int x,int y,int z){uint32_t h=x*374761393u+y*668265263u+z*2147483647u*3u+z*1274126177u;h=(h^(h>>13))*1274126177u;h^=h>>16;h*=0x85ebca6bu;return h^(h>>13);}
inline float h1(int x,int y,int z){return (hsh(x,y,z)&0xffffff)/16777216.f;}
inline float noise(V3 p){int X=floorf(p.x),Y=floorf(p.y),Z=floorf(p.z);float a=p.x-X,b=p.y-Y,c=p.z-Z;auto s=[](float t){return t*t*t*(t*(t*6-15)+10);};float u=s(a),v=s(b),w=s(c);
  auto L=[](float a,float b,float t){return a+(b-a)*t;};
  return L(L(L(h1(X,Y,Z),h1(X+1,Y,Z),u),L(h1(X,Y+1,Z),h1(X+1,Y+1,Z),u),v),L(L(h1(X,Y,Z+1),h1(X+1,Y,Z+1),u),L(h1(X,Y+1,Z+1),h1(X+1,Y+1,Z+1),u),v),w)*2-1;}
inline float fbm(V3 p,int o){float s=0,a=.5f;for(int i=0;i<o;i++){s+=a*noise(p);p=p*2.03f+V3(17.1f,3.7f,9.2f);a*=.5f;}return s;}
