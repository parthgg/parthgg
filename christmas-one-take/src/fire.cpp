// Wood fire: buoyant gas on a staggered grid (MacCormack advection, SOR pressure solve, vorticity confinement)
// burning off the log surfaces. Writes one byte volume of "burning gas" per film frame.
#include "common.h"
#include "fire.h"
#include <omp.h>
const int X=FNX,Y=FNY,Z=FNZ,SX=X+1,SY=Y+1,N=SX*SY*(Z+1);typedef vector<float> F;
#define I(i,j,k) ((k)*SX*SY+(j)*SX+(i))
F u(N),v(N),w(N),B(N),T(N),p(N),dv(N),a(N),b(N),c(N);vector<uint8_t> sol(N);
#define ALL _Pragma("omp parallel for") for(int k=0;k<Z;k++)for(int j=0;j<Y;j++)for(int i=0;i<X;i++)
static float smp(const F&f,float x,float y,float z,float*lo=0,float*hi=0){x=clampf(x,0,X-.001f);y=clampf(y,0,Y-.001f);z=clampf(z,0,Z-.001f);int i=x,j=y,k=z;float a=x-i,b=y-j,c=z-k;int q=I(i,j,k);float v0=f[q],v1=f[q+1],v2=f[q+SX],v3=f[q+SX+1],v4=f[q+SX*SY],v5=f[q+SX*SY+1],v6=f[q+SX*SY+SX],v7=f[q+SX*SY+SX+1];if(lo){*lo=min(min(min(v0,v1),min(v2,v3)),min(min(v4,v5),min(v6,v7)));*hi=max(max(max(v0,v1),max(v2,v3)),max(max(v4,v5),max(v6,v7)));}return(((v0*(1-a)+v1*a)*(1-b)+(v2*(1-a)+v3*a)*b)*(1-c)+((v4*(1-a)+v5*a)*(1-b)+(v6*(1-a)+v7*a)*b)*c);}
static V3 vel(float x,float y,float z){return{smp(u,x+.5f,y,z),smp(v,x,y+.5f,z),smp(w,x,y,z+.5f)};} // cell-centred coordinates
static void adv(F&f,F&o,V3 off,float s){ // off: position of the sample inside the cell-centred frame
  static F t1(N);
  #pragma omp parallel for
  for(int k=0;k<=Z;k++)for(int j=0;j<=Y;j++)for(int i=0;i<=X;i++){V3 q(i+off.x,j+off.y,k+off.z);V3 m=q-vel(q.x,q.y,q.z)*(s*.5f);V3 e=q-vel(m.x,m.y,m.z)*s;t1[I(i,j,k)]=smp(f,e.x-off.x,e.y-off.y,e.z-off.z);}
  #pragma omp parallel for
  for(int k=0;k<=Z;k++)for(int j=0;j<=Y;j++)for(int i=0;i<=X;i++){V3 q(i+off.x,j+off.y,k+off.z);V3 V=vel(q.x,q.y,q.z);V3 m=q-V*(s*.5f);V3 e=q-vel(m.x,m.y,m.z)*s;V3 g=q+V*s;float lo,hi;smp(f,e.x-off.x,e.y-off.y,e.z-off.z,&lo,&hi);float bk=smp(t1,g.x-off.x,g.y-off.y,g.z-off.z);float c1=t1[I(i,j,k)]+.5f*(f[I(i,j,k)]-bk);o[I(i,j,k)]=c1<lo||c1>hi?t1[I(i,j,k)]:c1;}}
int main(int ac,char**av){int frames=atoi(av[2]);FILE*out=fopen(av[1],"wb");Rng r(4);
  vector<float> src(N);ALL{V3 P=FO+V3(i+.5f,j+.5f,k+.5f)*FH;float d=1e9;for(auto&l:FL)d=min(d,logD(l,P));int q=I(i,j,k);sol[q]=d<0;src[q]=d>=0&&d<1.0f?1:0;if(k<2&&P.x>14&&P.x<64&&P.y>354)src[q]=.8f;}
  const float dt=1/120.f,s=dt/FH;int warm=150;vector<uint8_t> o8(X*Y*Z);
  for(int st=0;st<(warm+frames)*2;st++){float t=st*dt;
    ALL{int q=I(i,j,k);if(src[q]>0){float X_=i*FH,Z_=k*FH;float n=noise(V3(X_*.16f,j*FH*.22f,t*1.1f))+.55f*noise(V3(X_*.5f,Z_*.4f+3,t*2.7f+j*.2f));float edge=sstep(0,14,X_-4)*sstep(0,14,68-X_);float e=sstep(.10f,.50f,n+.34f*edge-.18f)*src[q];B[q]=max(B[q],e);T[q]=max(T[q],e);}if(sol[q])B[q]=T[q]=0;}
    // buoyancy
    #pragma omp parallel for
    for(int k=1;k<Z;k++)for(int j=0;j<Y;j++)for(int i=0;i<X;i++)w[I(i,j,k)]+=dt*1500*.5f*(T[I(i,j,k)]+T[I(i,j,k-1)]);
    // vorticity confinement
    {static F ox(N),oy(N),oz(N),om(N);ALL{if(!i||!j||!k||i==X-1||j==Y-1||k==Z-1)continue;int q=I(i,j,k);auto U=[&](int q){return .5f*(u[q]+u[q+1]);};auto V=[&](int q){return .5f*(v[q]+v[q+SX]);};auto W=[&](int q){return .5f*(w[q]+w[q+SX*SY]);};ox[q]=.5f*(W(q+SX)-W(q-SX)-V(q+SX*SY)+V(q-SX*SY));oy[q]=.5f*(U(q+SX*SY)-U(q-SX*SY)-W(q+1)+W(q-1));oz[q]=.5f*(V(q+1)-V(q-1)-U(q+SX)+U(q-SX));om[q]=sqrtf(ox[q]*ox[q]+oy[q]*oy[q]+oz[q]*oz[q]);}
     ALL{if(i<2||j<2||k<2||i>X-3||j>Y-3||k>Z-3)continue;int q=I(i,j,k);V3 g(om[q+1]-om[q-1],om[q+SX]-om[q-SX],om[q+SX*SY]-om[q-SX*SY]);g=g/(len(g)+1e-4f);V3 f=cross(g,V3(ox[q],oy[q],oz[q]))*(1.3f*dt);u[q]+=f.x;v[q]+=f.y;w[q]+=f.z;}}
    // projection, with expansion where gas burns
    auto wall=[&](){
      #pragma omp parallel for
      for(int k=0;k<Z;k++)for(int j=0;j<Y;j++)for(int i=0;i<X;i++){int q=I(i,j,k);if(sol[q]){u[q]=u[q+1]=v[q]=v[q+SX]=w[q]=w[q+SX*SY]=0;}if(!i)u[q]=0;if(i==X-1)u[q+1]=0;if(j==Y-1)v[q+SX]=0;if(!k)w[q]=0;}};wall();
    ALL{int q=I(i,j,k);dv[q]=(u[q+1]-u[q]+v[q+SX]-v[q]+w[q+SX*SY]-w[q])-(src[q]>0?B[q]*1.5f:0);}
    for(int it=0;it<32;it++)for(int c0=0;c0<2;c0++){
      #pragma omp parallel for
      for(int k=0;k<Z;k++)for(int j=0;j<Y;j++)for(int i=(j+k+c0)&1;i<X;i+=2){int q=I(i,j,k);if(sol[q])continue;float sm=0,n=0;auto A=[&](bool in,bool open,int o){if(in){if(!sol[o]){sm+=p[o];n++;}}else if(open)n++;};A(i>0,false,q-1);A(i<X-1,false,q+1);A(j>0,true,q-SX);A(j<Y-1,false,q+SX);A(k>0,false,q-SX*SY);A(k<Z-1,true,q+SX*SY);if(n>0)p[q]+=1.6f*((sm-dv[q])/(n*1.004f)-p[q]);}}
    #pragma omp parallel for
    for(int k=0;k<=Z;k++)for(int j=0;j<=Y;j++)for(int i=0;i<=X;i++){int q=I(i,j,k);auto P=[&](int i,int j,int k){return(i<0||j<0||k<0||i>=X||j>=Y||k>=Z)?0.f:p[I(i,j,k)];};if(j<Y&&k<Z&&i>0&&i<X&&!sol[q]&&!sol[q-1])u[q]-=P(i,j,k)-P(i-1,j,k);if(i<X&&k<Z&&j<Y&&!sol[q]&&(j==0||!sol[q-SX]))v[q]-=P(i,j,k)-P(i,j-1,k);if(i<X&&j<Y&&k>0&&(k==Z||!sol[q])&&!sol[q-SX*SY])w[q]-=P(i,j,k)-P(i,j,k-1);}
    wall();
    adv(B,a,{0,0,0},s);std::swap(B,a);adv(T,a,{0,0,0},s);std::swap(T,a);adv(u,a,{-.5f,0,0},s);adv(v,b,{0,-.5f,0},s);adv(w,c,{0,0,-.5f},s);std::swap(u,a);std::swap(v,b);std::swap(w,c);
    #pragma omp parallel for
    for(int q=0;q<N;q++){B[q]=max(0.f,B[q]-dt*(1.55f+1.5f*(1-B[q])));T[q]*=1-dt*1.6f;u[q]=clampf(u[q]*.996f,-420,420);v[q]=clampf(v[q]*.996f,-420,420);w[q]=clampf(w[q]*.997f,-420,620);p[q]=clampf(p[q],-3000,3000);}
    if(st>=warm*2&&(st&1)==0){ALL o8[(k*Y+j)*X+i]=clampf(B[I(i,j,k)],0,1)*255;fwrite(o8.data(),1,o8.size(),out);}
    if(st%120==0){float mw=0,sb=0;for(int q=0;q<N;q++)mw=max(mw,fabsf(w[q])),sb+=B[q];printf("step %d max up %.0f cm/s burning %.0f\n",st,mw,sb);fflush(stdout);if(!(mw<1e4)){printf("UNSTABLE\n");return 1;}}}
  fclose(out);}
