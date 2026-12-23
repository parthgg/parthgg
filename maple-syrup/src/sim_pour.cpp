// Shots 2-3: 3D weakly compressible viscous free-surface solver (MLS-MPM / APIC),
// with CSF surface tension and no-slip contact against the pancake-stack SDF.
#include "scene.h"
#include <immintrin.h>
#include <omp.h>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
using namespace std;
struct P{float x[4];float v[4];float C[3][4];}; // x[3]=J ; C stored by column
static float DX=.1f;const float LX=21.6f,LZ=13.2f,RHO=1.33f;
int main(int ac,char**av){
  string out=av[1];DX=atof(av[2]);int nfr=atoi(av[3]);float slow=ac>4?atof(av[4]):.5f;float nu=ac>5?atof(av[5]):3.f;
  const float idx=1/DX;int NX=((int)(LX/DX)+7)/4*4,NZ=((int)(LZ/DX)+7)/4*4;int BX=NX/4,BZ=NZ/4;size_t N=(size_t)NX*NX*NZ;
  auto ID=[&](int i,int j,int k){return ((size_t)i*NX+j)*NZ+k;};
  vector<__m128> g(N,_mm_setzero_ps()),nn(N,_mm_setzero_ps());vector<float> sd(N),psi(N);
  auto pos=[&](int i,int j,int k){return V3(i*DX-LX/2,j*DX-LX/2,k*DX);};
  #pragma omp parallel for
  for(int i=0;i<NX;i++)for(int j=0;j<NX;j++)for(int k=0;k<NZ;k++){float s=sdScene(pos(i,j,k));sd[ID(i,j,k)]=s;psi[ID(i,j,k)]=clampf(.5f-s*idx,0,1);}
  auto sds=[&](const float*x){float a[3],f[3];int b[3];for(int d=0;d<3;d++){a[d]=(x[d]+(d<2?LX/2:0))*idx;b[d]=(int)a[d];f[d]=a[d]-b[d];}
    float r=0;for(int c=0;c<8;c++)r+=((c&1)?f[0]:1-f[0])*((c&2)?f[1]:1-f[1])*((c&4)?f[2]:1-f[2])*sd[ID(b[0]+(c&1),b[1]+((c>>1)&1),b[2]+(c>>2))];return r;};
  const float cs=520,K=RHO*cs*cs,GAM=55,mu=nu*RHO;float dt=min(.30f*DX/(cs+150),.11f*DX*DX/nu);
  const float sp=DX/2,V0=sp*sp*sp,m=V0*RHO;
  const float r0=.34f,v0=48,zE=12.6f,t0=.10f,tEnd=4.75f;
  vector<P> ps,tmp;ps.reserve(2500000);
  vector<int> bst((size_t)BX*BX*BZ+1),act,own[8];vector<uint8_t> mark((size_t)BX*BX*BZ);
  auto BI=[&](int i,int j,int k){return ((size_t)i*BX+j)*BZ+k;};
  auto blk=[&](const P&p){int i=clampf((p.x[0]+LX/2)*idx/4,0,BX-1),j=clampf((p.x[1]+LX/2)*idx/4,0,BX-1),k=clampf(p.x[2]*idx/4,0,BZ-1);return BI(i,j,k);};
  float drift=1e9;double t=0;float emitD=0;double T0=omp_get_wtime();long steps=0;
  auto clearAct=[&]{
    #pragma omp parallel for schedule(static)
    for(size_t a=0;a<act.size();a++){int b=act[a],k=b%BZ,j=b/BZ%BX,i=b/BZ/BX;for(int x=0;x<4;x++)for(int y=0;y<4;y++){memset(&g[ID(i*4+x,j*4+y,k*4)],0,64);memset(&nn[ID(i*4+x,j*4+y,k*4)],0,64);}}};
  for(int fr=0;fr<nfr;fr++){
    double tn=(fr+1)/30.*slow;float vmax=0;
    { // write frame
      char fn[512];snprintf(fn,512,"%s/p%04d.bin",out.c_str(),fr);FILE*f=fopen(fn,"wb");int n=ps.size();fwrite(&n,4,1,f);vector<uint16_t> q(n*3);
      for(int i=0;i<n;i++)for(int d=0;d<3;d++)q[i*3+d]=clampf((ps[i].x[d]+(d<2?LX/2:0))/LX*65535.f+.5f,0,65535);fwrite(q.data(),2,q.size(),f);fclose(f);}
    while(t<tn){
      // --- emitter: lattice layers, slight slow wander of the stream
      if(t>t0&&t<tEnd){float tail=1-sstep(tEnd-.5f,tEnd,t);float rr=r0*(.45f+.55f*tail)*sstep(-.02f,.05f,t-t0);emitD+=v0*dt;while(emitD>=sp){emitD-=sp;
        float cx=-.55f+.42f*sinf(t*1.55f),cy=-1.95f+.30f*sinf(t*1.1f+.6f)-.0f;int q=ceilf(rr/sp);static int lay=0;lay++;
        for(int a=-q;a<=q;a++)for(int b=-q;b<=q;b++){float x=(a+.25f+.5f*(lay&1)-.25f)*sp,y=(b+.5f*(lay&1))*sp;{float q=lay*2.39996f,c=cosf(q),s=sinf(q),X=c*x-s*y;y=s*x+c*y;x=X;}if(x*x+y*y>rr*rr)continue;
          P p;memset(&p,0,sizeof p);auto jt=[&]{return (rand()/(float)RAND_MAX-.5f)*.7f*sp;};p.x[0]=cx+x+jt();p.x[1]=cy+y+jt();p.x[2]=zE-emitD+jt();p.x[3]=1;p.v[2]=-v0;ps.push_back(p);drift=1e9;}}}
      if(drift>.42f){size_t w=0;for(size_t i=0;i<ps.size();i++){float r=hypotf(ps[i].x[0],ps[i].x[1]);if(!(r>9.5f&&ps[i].x[2]>3.0f))ps[w++]=ps[i];}ps.resize(w);}
      if(ps.empty()){t+=dt;continue;}
      clearAct();
      if(drift>.42f){ // counting sort into 4^3 blocks, rebuild active set and colours
        size_t nb=bst.size()-1;fill(bst.begin(),bst.end(),0);static vector<int> key;key.resize(ps.size());
        #pragma omp parallel for
        for(size_t i=0;i<ps.size();i++)key[i]=blk(ps[i]);
        for(int k:key)bst[k+1]++;for(size_t i=0;i<nb;i++)bst[i+1]+=bst[i];
        static vector<int> cur;cur.assign(bst.begin(),bst.end()-1);tmp.resize(ps.size());static vector<int> dst;dst.resize(ps.size());
        for(size_t i=0;i<ps.size();i++)dst[i]=cur[key[i]]++;
        #pragma omp parallel for
        for(size_t i=0;i<ps.size();i++)tmp[dst[i]]=ps[i];
        ps.swap(tmp);
        fill(mark.begin(),mark.end(),0);act.clear();for(auto&o:own)o.clear();
        for(size_t b=0;b<nb;b++)if(bst[b+1]>bst[b]){int k=b%BZ,j=b/BZ%BX,i=b/BZ/BX;own[(i&1)*4+(j&1)*2+(k&1)].push_back(b);
          for(int x=-1;x<2;x++)for(int y=-1;y<2;y++)for(int z=-1;z<2;z++){int I=i+x,J=j+y,Q=k+z;if(I<0||J<0||Q<0||I>=BX||J>=BX||Q>=BZ)continue;auto&mm=mark[BI(I,J,Q)];if(!mm){mm=1;act.push_back(BI(I,J,Q));}}}
        drift=0;}
      const float iv=1/(RHO*DX*DX*DX);
      #pragma omp parallel
      {
        // --- P2G
        for(int c=0;c<8;c++){
          #pragma omp for schedule(dynamic,8)
          for(size_t a=0;a<own[c].size();a++)for(int q=bst[own[c][a]];q<bst[own[c][a]+1];q++){P&p=ps[q];
            float X[3]={(p.x[0]+LX/2)*idx,(p.x[1]+LX/2)*idx,p.x[2]*idx};int b[3];float w[3][3];
            for(int d=0;d<3;d++){b[d]=(int)(X[d]-.5f);float f=X[d]-b[d];w[0][d]=.5f*(1.5f-f)*(1.5f-f);w[1][d]=.75f-(f-1)*(f-1);w[2][d]=.5f*(f-.5f)*(f-.5f);}
            float J=p.x[3],pr=J<1?K*(1/J-1):0;float s=-dt*V0*4*idx*idx;__m128 A[3];float S[3][4]={};
            for(int c=0;c<3;c++)for(int r=0;r<3;r++)S[c][r]=s*(mu*(p.C[c][r]+p.C[r][c])-(r==c?pr:0))+m*p.C[c][r];
            for(int c=0;c<3;c++)A[c]=_mm_loadu_ps(S[c]);
            __m128 mv=_mm_mul_ps(_mm_loadu_ps(p.v),_mm_set1_ps(m));mv=_mm_blend_ps(mv,_mm_set1_ps(m),8);
            mv=_mm_sub_ps(mv,_mm_add_ps(_mm_add_ps(_mm_mul_ps(A[0],_mm_set1_ps((X[0]-b[0])*DX)),_mm_mul_ps(A[1],_mm_set1_ps((X[1]-b[1])*DX))),_mm_mul_ps(A[2],_mm_set1_ps((X[2]-b[2])*DX))));
            __m128 ax=_mm_mul_ps(A[0],_mm_set1_ps(DX)),ay=_mm_mul_ps(A[1],_mm_set1_ps(DX)),az=_mm_mul_ps(A[2],_mm_set1_ps(DX));
            __m128 mi=mv;for(int i=0;i<3;i++,mi=_mm_add_ps(mi,ax)){__m128 mj=mi;for(int j=0;j<3;j++,mj=_mm_add_ps(mj,ay)){__m128*G=&g[ID(b[0]+i,b[1]+j,b[2])];float wi=w[i][0]*w[j][1];
              __m128 mk=mj;for(int k=0;k<3;k++){G[k]=_mm_fmadd_ps(mk,_mm_set1_ps(wi*w[k][2]),G[k]);mk=_mm_add_ps(mk,az);}}}
          }}
        // --- surface normals from the colour field (solid counts partially: wetting)
        auto col=[&](size_t id){return min(((float*)&g[id])[3]*iv,1.f)+.95f*psi[id];};
        #pragma omp for schedule(static)
        for(size_t a=0;a<act.size();a++){int b=act[a],bk=b%BZ,bj=b/BZ%BX,bi=b/BZ/BX;if(bi<1||bj<1||bk<1||bi>=BX-1||bj>=BX-1||bk>=BZ-1)continue;
          for(int x=0;x<4;x++)for(int y=0;y<4;y++)for(int z=0;z<4;z++){size_t id=ID(bi*4+x,bj*4+y,bk*4+z);size_t sx=(size_t)NX*NZ,sy=NZ;
            float gx=col(id+sx)-col(id-sx),gy=col(id+sy)-col(id-sy),gz=col(id+1)-col(id-1);float l=sqrtf(gx*gx+gy*gy+gz*gz);
            if(l>.08f)nn[id]=_mm_set_ps(l*.5f*idx,gz/l,gy/l,gx/l);}}
        // --- grid forces and boundary conditions
        #pragma omp for schedule(static)
        for(size_t a=0;a<act.size();a++){int b=act[a],bk=b%BZ,bj=b/BZ%BX,bi=b/BZ/BX;
          for(int x=0;x<4;x++)for(int y=0;y<4;y++)for(int z=0;z<4;z++){int i=bi*4+x,j=bj*4+y,k=bk*4+z;size_t id=ID(i,j,k);float*u=(float*)&g[id];float mm=u[3];if(mm<=1e-12f)continue;
            if(sd[id]<0||i<2||j<2||k<2||i>NX-3||j>NX-3||k>NZ-3){u[0]=u[1]=u[2]=0;continue;}
            float im=1/mm;float vx=u[0]*im,vy=u[1]*im,vz=u[2]*im-981*dt;
            size_t sx=(size_t)NX*NZ,sy=NZ;auto*n=(float*)&nn[id];
            if(n[3]>0){auto f=[&](size_t q,int c){return ((float*)&nn[q])[c];};
              float kap=-(f(id+sx,0)-f(id-sx,0)+f(id+sy,1)-f(id-sy,1)+f(id+1,2)-f(id-1,2))*.5f*idx;kap=clampf(kap,-.7f*idx,.7f*idx);
              float rh=max(mm*iv,.35f)*RHO;float s=dt*GAM*kap*n[3]/rh;vx+=s*n[0];vy+=s*n[1];vz+=s*n[2];}
            u[0]=vx;u[1]=vy;u[2]=vz;}}
        // --- G2P
        #pragma omp for schedule(static) reduction(max:vmax)
        for(size_t q=0;q<ps.size();q++){P&p=ps[q];float X[3]={(p.x[0]+LX/2)*idx,(p.x[1]+LX/2)*idx,p.x[2]*idx};int b[3];float w[3][3];
          for(int d=0;d<3;d++){b[d]=(int)(X[d]-.5f);float f=X[d]-b[d];w[0][d]=.5f*(1.5f-f)*(1.5f-f);w[1][d]=.75f-(f-1)*(f-1);w[2][d]=.5f*(f-.5f)*(f-.5f);}
          __m128 v=_mm_setzero_ps(),c0=v,c1=v,c2=v;float pw=0;
          for(int i=0;i<3;i++)for(int j=0;j<3;j++){size_t id=ID(b[0]+i,b[1]+j,b[2]);__m128*G=&g[id];float*S=&psi[id];float wi=w[i][0]*w[j][1];__m128 r=_mm_setzero_ps();
            for(int k=0;k<3;k++){float ww=wi*w[k][2];__m128 gv=_mm_mul_ps(G[k],_mm_set1_ps(ww));r=_mm_add_ps(r,gv);c2=_mm_fmadd_ps(gv,_mm_set1_ps(b[2]+k-X[2]),c2);pw+=ww*S[k];}
            v=_mm_add_ps(v,r);c0=_mm_fmadd_ps(r,_mm_set1_ps(b[0]+i-X[0]),c0);c1=_mm_fmadd_ps(r,_mm_set1_ps(b[1]+j-X[1]),c1);}
          float vv[4];_mm_storeu_ps(vv,v);__m128 s=_mm_set1_ps(4*idx);_mm_storeu_ps(p.C[0],_mm_mul_ps(c0,s));_mm_storeu_ps(p.C[1],_mm_mul_ps(c1,s));_mm_storeu_ps(p.C[2],_mm_mul_ps(c2,s));
          float rho=vv[3]*iv+pw;float J=p.x[3]*(1+dt*(p.C[0][0]+p.C[1][1]+p.C[2][2]));J=min(J,1.f);J+=.02f*(min(1/max(rho,.3f),1.f)-J);p.x[3]=clampf(J,.7f,1);
          float sm=0;for(int d=0;d<3;d++){p.v[d]=vv[d];p.x[d]+=dt*vv[d];sm=max(sm,fabsf(vv[d]));}
          float hs=LX/2-3*DX;p.x[0]=clampf(p.x[0],-hs,hs);p.x[1]=clampf(p.x[1],-hs,hs);p.x[2]=clampf(p.x[2],3*DX,LZ-3*DX);
          float s0=sds(p.x);if(s0<.15f*DX){float e=.5f*DX;V3 n;for(int d=0;d<3;d++){float y[3]={p.x[0],p.x[1],p.x[2]};y[d]+=e;float a=sds(y);y[d]-=2*e;((float*)&n)[d]=a-sds(y);}n=norm(n);float h=.15f*DX-s0;p.x[0]+=n.x*h;p.x[1]+=n.y*h;p.x[2]+=n.z*h;sm=max(sm,1.f);}
          vmax=max(vmax,sm);}
      }
      drift+=vmax*dt*idx+.001f;vmax=0;t+=dt;steps++;
    }
    if(fr%10==0){float zmax=0;double mj=0;for(auto&p:ps){mj+=p.x[3];float r=hypotf(p.x[0],p.x[1]);if(p.x[2]>4)zmax=max(zmax,r);}
      float lo=99;for(auto&p:ps)lo=min(lo,p.x[2]);
      printf("fr %d t=%.3f n=%zu rTop=%.2f zmin=%.2f J=%.3f act=%zu steps=%ld wall=%.0f\n",fr,t,ps.size(),zmax,lo,ps.empty()?1:mj/ps.size(),act.size(),steps,omp_get_wtime()-T0);fflush(stdout);}
  }}
