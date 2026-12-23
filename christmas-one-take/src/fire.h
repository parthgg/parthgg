// The hearth: log layout shared by the gas simulation and the renderer, and the simulated flame volume.
#pragma once
const int FNX=120,FNY=46,FNZ=108;const float FH=.6f;const V3 FO(4,349,-107);
struct FLog{V3 a,b;float r;};
static const FLog FL[4]={{{11,372,-101},{69,370,-100.5f},5.6f},{{9,358.5f,-101.5f},{66,360,-101},4.9f},{{20,362,-91.6f},{63,369,-90.4f},4.5f},{{27,371,-91.5f},{52,359,-83.6f},3.2f}};
static float logD(const FLog&l,V3 p,float*u=nullptr){V3 d=l.b-l.a;float t=clampf(dot(p-l.a,d)/dot(d,d),0,1);if(u)*u=t;return len(p-l.a-d*t)-l.r;}
