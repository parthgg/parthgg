// The living room the bauble reflects. Origin = bauble. Rendered once to a lat-long light map.
#pragma once
#include "mesh.h"
inline void buildRoom(Mesh&M){Rng r(77);const float x0=-260,x1=300,y0=-260,y1=380,z0=-110,z1=165;
  M.quad({x0,y0,z0},{x1-x0,0,0},{0,y1-y0,0},FLOOR);M.quad({x0,y0,z1},{0,y1-y0,0},{x1-x0,0,0},CEIL);
  M.quad({x0,y1,z0},{x1-x0,0,0},{0,0,z1-z0},WALL);M.quad({x0,y0,z0},{0,0,z1-z0},{x1-x0,0,0},WALL);M.quad({x1,y0,z0},{0,0,z1-z0},{0,y1-y0,0},WALL);M.quad({x0,y0,z0},{0,y1-y0,0},{0,0,z1-z0},WALL);
  for(int k=0;k<4;k++){V3 a[4]={{x0,y1-2,z0},{x0,y0,z0},{x0,y0,z0},{x1-2,y0,z0}},b[4]={{x1,y1,z0+13},{x1,y0+2,z0+13},{x0+2,y1,z0+13},{x1,y1,z0+13}};M.box(a[k],b[k],TRIM);for(auto*q:{a,b}){}V3 u=a[k],w=b[k];u.z=z1-9;w.z=z1;M.box(u,w,TRIM);}
  auto windowX=[&](float X,float s,float ya,float yb,float za,float zb,int nv,int nh){M.quad({X+s*1.f,ya,za},s>0?V3(0,yb-ya,0):V3(0,0,zb-za),s>0?V3(0,0,zb-za):V3(0,yb-ya,0),WINDOW);auto B=[&](float a,float b,float c,float d,float t){M.box({min(X,X+s*t),a,c},{max(X,X+s*t),b,d},TRIM);};
    B(ya-9,ya,za-9,zb+9,7);B(yb,yb+9,za-9,zb+9,7);B(ya-9,yb+9,zb,zb+9,7);B(ya-14,yb+14,za-10,za,15);for(int i=1;i<nv;i++){float y=ya+(yb-ya)*i/nv;B(y-1.4f,y+1.4f,za,zb,5);}for(int i=1;i<nh;i++){float z=za+(zb-za)*i/nh;B(ya,yb,z-1.4f,z+1.4f,5);}
    for(int k=0;k<2;k++){float yc=k?yb+4:ya-4,w=k?34:-34;const int N=60;uint32_t b=M.p.size();for(int i=0;i<=N;i++){float u=i/(float)N;float d=9+5*sinf(u*34+k)+2*sinf(u*71);for(int j=0;j<2;j++)M.v({X+s*d,yc+w*u,j?zb+16:z0+2},norm(V3(s,-(5*34*cosf(u*34+k))/34.f*(k?1:-1),0)));}for(int i=0;i<N;i++){uint32_t a=b+2*i;M.f(a,a+1,a+2,FABRIC);M.f(a+1,a+3,a+2,FABRIC);}}};
  windowX(x0,1,-175,-55,-45,125,3,4);windowX(x0,1,60,170,-45,125,3,4);
  // second soft window behind camera, on the y0 wall
  {float X0=60,X1=170,za=-45,zb=120;M.quad({X0,y0+1,za},{0,0,zb-za},{X1-X0,0,0},WINDOW);for(int i=0;i<=3;i++){float x=X0+(X1-X0)*i/3;M.box({x-(i%3?1.4f:8),y0,za-6},{x+(i%3?1.4f:8),y0+6,zb+6},TRIM);}for(int i=0;i<=4;i++){float z=za+(zb-za)*i/4;M.box({X0,y0,z-(i%4?1.4f:7)},{X1,y0+6,z+(i%4?1.4f:7)},TRIM);}}
  // fireplace
  {float a=78,b=218,Y=y1-34;M.box({a,Y,z0},{a+32,y1,-22},BRICK);M.box({b-32,Y,z0},{b,y1,-22},BRICK);M.box({a,Y,-42},{b,y1,-18},BRICK);M.box({a-10,Y-10,-18},{b+10,y1,-11},TRIM);M.box({a+20,Y+6,-11},{b-20,y1,z1},BRICK);
    M.quad({a+32,y1-6,z0},{b-a-64,0,0},{0,0,64},FIRE);M.quad({a+32,Y+12,z0+3},{b-a-64,0,0},{0,0,38},FIRE);for(int i=0;i<4;i++){vector<V3> P={{a+36,Y+10+i*4.f,z0+5+(i&1)*7.f},{b-36,Y+13-i*1.f+i*4,z0+7+(i&1)*7.f}};M.tube(P,{5,5},12,BARK);}
    for(int i=0;i<7;i++){float x=a+4+i*(b-a-8)/6;float h=9+7*h1(i,3,1);M.tube({{x,Y+4,-11},{x,Y+4,-11+h}},{2.2f,2.2f},14,WAX);M.sphere({x,Y+4,-11+h+2.6f},1.1f,10,8,FLAME,0,V3(.8f,.8f,2.2f));}
    for(int i=0;i<4;i++){float x=a+22+i*32;M.sphere({x,Y-12,-32},7.5f,16,12,STOCKING,0,V3(1,.45f,2.0f));M.sphere({x+4,Y-13,-46},7,16,12,STOCKING,0,V3(1.4f,.5f,.7f));M.box({x-8.5f,Y-16.5f,-21},{x+8.5f,Y-8,-14},TRIM);}
    for(int i=0;i<900;i++){float u=r.f();V3 c(a-12+u*(b-a+24),Y-9+r.r(-5,3),-11+r.r(-5,6)-7*sinf(u*PI*3)*sinf(u*PI*3));V3 d=r.dir(),A,B;basis(d,A,B);needle(M,c,d,A,r.r(6,11),1.0f,RNEEDLE);}
    for(int i=0;i<44;i++){float u=(i+.5f)/44;M.sphere({a-12+u*(b-a+24),Y-14+r.r(-2,2),-12-7*sinf(u*PI*3)*sinf(u*PI*3)+r.r(-2,3)},.62f,8,6,BULB);}
    M.box({a+42,Y+3,30},{b-42,Y+6,95},TRIM);M.box({a+47,Y+2.4f,35},{b-47,Y+4,90},PICTURE);}
  // tree
  {V3 c(-38,300,z0);float H=232,RR=86;M.tube({c,c+V3(0,0,H)},{6,1},12,BARK);
    for(int i=0;i<26000;i++){float u=1-sqrtf(r.f());float h=22+u*(H-22);float tier=.86f+.14f*cosf(h*.42f);float ph=r.r(0,2*PI);float rr=RR*(1-u)*tier*powf(r.f(),.28f)+1.5f;V3 o(cosf(ph),sinf(ph),0);V3 p=c+o*rr+V3(0,0,h-rr*.16f);V3 d=norm(o*1.1f+V3(0,0,-.25f)+r.dir()*.8f),A,B;basis(d,A,B);needle(M,p,d,A,r.r(5,10),1.1f,RNEEDLE);}
    for(int i=0;i<620;i++){float u=1-sqrtf(1-(i+.5f)/620);u=1-sqrtf(r.f());float ph=i*2.39996f;float h=22+u*(H-24);float rr=RR*(1-u)*(.86f+.14f*cosf(h*.42f))+3.5f;M.sphere(c+V3(cosf(ph)*rr,sinf(ph)*rr,h-rr*.16f),.72f,8,6,BULB);}
    for(int i=0;i<85;i++){float u=1-sqrtf(r.f());float ph=i*2.39996f+1;float h=20+u*(H-30);float rr=RR*(1-u)+3;M.sphere(c+V3(cosf(ph)*rr,sinf(ph)*rr,h-rr*.16f-4),r.r(3,4.6f),24,16,i%3?(i%3==1?GOLDBALL:STOCKING):SILVER);}
    M.sphere(c+V3(0,0,H+7),4.5f,16,12,FLAME);
    uint8_t gm[4]={STOCKING,TRIM,GOLDBALL,FABRIC};for(int i=0;i<9;i++){float ph=PI+r.r(-.2f,PI+.2f),d=r.r(60,105);V3 p=c+V3(cosf(ph)*d,sinf(ph)*d,0);float s=r.r(11,20),h=r.r(12,26);M.box(p-V3(s,s*.8f,0),p+V3(s,s*.8f,h),gm[i%4]);M.box(p+V3(-2,-s*.82f,0),p+V3(2,s*.82f,h+.5f),GOLDBALL);}}
  // festoon lights along the ceiling line of back and right walls
  for(int i=0;i<60;i++){float u=i/59.f;float s=fabsf(sinf(u*PI*5));M.sphere({x0+20+u*(x1-x0-40),y1-5,z1-14-16*s},.8f,8,6,BULB);}
  for(int i=0;i<60;i++){float u=i/59.f;float s=fabsf(sinf(u*PI*5));M.sphere({x1-5,y0+20+u*(y1-y0-40),z1-14-16*s},.8f,8,6,BULB);}
  // lamps
  for(V3 l:{V3(215,-150,0),V3(250,250,0)}){M.tube({{l.x,l.y,z0},{l.x,l.y,18}},{1.2f,1.2f},10,GOLDBALL);M.tube({{l.x,l.y,14},{l.x,l.y,48}},{25,17},40,SHADE);M.sphere({l.x,l.y,z0+1},14,20,8,GOLDBALL,0,V3(1,1,.15f));}
  // sofa, armchair, rug, shelf, pictures
  M.box({185,-60,z0+8},{285,150,z0+42},FABRIC);M.box({262,-60,z0+8},{290,150,z0+84},FABRIC);M.box({185,-78,z0+8},{288,-60,z0+60},FABRIC);M.box({185,150,z0+8},{288,168,z0+60},FABRIC);for(int i=0;i<3;i++)M.sphere({246,-25+i*62.f,z0+62},22,20,14,i==1?STOCKING:TRIM,0,V3(.45f,1,.9f));
  M.box({-150,40,z0},{170,250,z0+1.2f},RUG);
  M.box({-60,y0,z0},{30,y0+30,60},BARK);for(int s=0;s<4;s++)for(int i=0;i<16;i++){float x=-56+i*5.2f;float h=20+9*h1(i,s,5);M.box({x,y0+26,z0+8+s*40.f},{x+4.4f,y0+33,z0+8+s*40+h},i%4==0?STOCKING:i%4==1?GOLDBALL:i%4==2?FABRIC:TRIM);}
  M.box({x1-4,40,15},{x1,130,80},BARK);M.box({x1-5,45,20},{x1-3,125,75},PICTURE);M.box({-215,y0,10},{-120,y0+4,85},BARK);M.box({-210,y0+3,15},{-125,y0+5,80},PICTURE);
}
