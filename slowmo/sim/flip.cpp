// Free-surface liquid: APIC particles on a MAC grid, ghost-fluid pressure solve with surface tension.
// usage: flip <milk|balloon> <outdir> <res scale> <frame count> [membrane dir]
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <vector>
#include <string>
#include <random>
#include <algorithm>
#include <omp.h>
using namespace std;
typedef vector<float> VF;
struct V3{float x,y,z;};
static inline V3 operator+(V3 a,V3 b){return{a.x+b.x,a.y+b.y,a.z+b.z};}
static inline V3 operator-(V3 a,V3 b){return{a.x-b.x,a.y-b.y,a.z-b.z};}
static inline V3 operator*(V3 a,float s){return{a.x*s,a.y*s,a.z*s};}
static inline float dot(V3 a,V3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
struct P{V3 x,v,c[3];};

int nx,ny,nz; float dx; V3 org; long N;
inline long id(int i,int j,int k){return ((long)i*ny+j)*nz+k;}
vector<P> ps,tmp; vector<int> start_;
VF U[3],W[3]; vector<unsigned char> solid,valid[3],tv;
VF phi,col,curv,dens,press; vector<int> lid;
float rho=1000,sigma=.05f,g=9.81f;
int off[3][3]={{1,0,0},{0,1,0},{0,0,1}}; long st[3];

void sortP(){
  // drop escaped particles, counting sort by cell
  size_t n=ps.size(); vector<int> key(n);
  start_.assign(N+1,0);
  #pragma omp parallel for
  for(size_t p=0;p<n;p++){V3 q=(ps[p].x-org)*(1/dx);int i=floor(q.x),j=floor(q.y),k=floor(q.z);
    key[p]=(i<2||j<2||k<1||i>=nx-2||j>=ny-2||k>=nz-2||!(dot(ps[p].v,ps[p].v)<1e4))?-1:(int)id(i,j,k);}
  for(size_t p=0;p<n;p++) if(key[p]>=0) start_[key[p]+1]++;
  for(long c=0;c<N;c++) start_[c+1]+=start_[c];
  tmp.resize(start_[N]); vector<int> pos(start_.begin(),start_.end()-1);
  for(size_t p=0;p<n;p++) if(key[p]>=0) tmp[pos[key[p]]++]=ps[p];
  ps.swap(tmp);
}
void p2g(){
  for(int a=0;a<3;a++){
    #pragma omp parallel for
    for(long c=0;c<N;c++){U[a][c]=0;W[a][c]=0;}
  }
  const int B=4; float r=dx*.88f;
  #pragma omp parallel for
  for(long c=0;c<N;c++){phi[c]=3*dx;dens[c]=0;}
  for(int color=0;color<2;color++)
  #pragma omp parallel for schedule(dynamic)
  for(int b=color;b<(nx+B-1)/B;b+=2){
    long c0=id(b*B,0,0),c1=min(N,(long)id((b+1)*B,0,0));
    for(int p=start_[c0];p<start_[c1];p++){
      const P&q=ps[p]; V3 s=(q.x-org)*(1/dx); float sp[3]={s.x,s.y,s.z},v[3]={q.v.x,q.v.y,q.v.z};
      for(int a=0;a<4;a++){ // 3 velocity comps + cell-centred density
        float f[3];int b0[3];
        for(int d=0;d<3;d++){float t=sp[d]-(d==a?0:.5f);b0[d]=floor(t);f[d]=t-b0[d];}
        for(int i=0;i<2;i++)for(int j=0;j<2;j++)for(int k=0;k<2;k++){
          float w=(i?f[0]:1-f[0])*(j?f[1]:1-f[1])*(k?f[2]:1-f[2]);
          long c=id(b0[0]+i,b0[1]+j,b0[2]+k);
          if(a==3){dens[c]+=w/8;continue;}
          V3 d={(i-f[0])*dx,(j-f[1])*dx,(k-f[2])*dx};
          U[a][c]+=w*(v[a]+dot(q.c[a],d));W[a][c]+=w;
        }
      }
      int ci=s.x,cj=s.y,ck=s.z;
      for(int i=ci-1;i<=ci+1;i++)for(int j=cj-1;j<=cj+1;j++)for(int k=max(0,ck-1);k<=ck+1;k++){
        V3 d={(i+.5f-s.x)*dx,(j+.5f-s.y)*dx,(k+.5f-s.z)*dx};long c=id(i,j,k);
        phi[c]=min(phi[c],sqrtf(dot(d,d))-r);}
    }
  }
  for(int a=0;a<3;a++){
    #pragma omp parallel for
    for(long c=0;c<N;c++) if(W[a][c]>1e-6f)U[a][c]/=W[a][c];
  }
}
void blur(VF&f,VF&t){ for(int a=0;a<3;a++){long s=st[a];
  #pragma omp parallel for
  for(int i=1;i<nx-1;i++)for(int j=1;j<ny-1;j++)for(int k=1;k<nz-1;k++){long c=id(i,j,k);t[c]=.5f*f[c]+.25f*(f[c-s]+f[c+s]);}
  f.swap(t);} }
VF t1,t2;
// Keep films connected (after Ando et al. 2012): fill a gap inside a thin sheet with midpoints of opposing particles.
long sheet(unsigned seed,float zmin){
  vector<vector<P>> add(nx); long dirs[13];int nd=0;
  for(int i=0;i<=1;i++)for(int j=-1;j<=1;j++)for(int k=-1;k<=1;k++){if(i==0&&(j<0||(j==0&&k<=0)))continue;dirs[nd++]=i*st[0]+j*st[1]+k*st[2];}
  #pragma omp parallel for schedule(dynamic)
  for(int i=3;i<nx-3;i++){mt19937 r(seed*7919u+i);for(int j=3;j<ny-3;j++)for(int k=2;k<nz-3;k++){long c=id(i,j,k);
    if(org.z+k*dx<zmin||start_[c+1]-start_[c]>1||solid[c]||phi[c]>1.2f*dx)continue;
    int pr[13],np=0,cnt=0;for(int d=0;d<13;d++){int a=start_[c+dirs[d]+1]-start_[c+dirs[d]],b=start_[c-dirs[d]+1]-start_[c-dirs[d]];cnt+=(a>0)+(b>0);if(a>0&&b>0)pr[np++]=d;}
    if(np<3||cnt>17)continue;
    for(int e=0;e<3;e++){long d=dirs[pr[r()%np]];const P&a=ps[start_[c+d]+r()%(start_[c+d+1]-start_[c+d])],&b=ps[start_[c-d]+r()%(start_[c-d+1]-start_[c-d])];
      V3 dv=a.v-b.v;if(dot(dv,dv)>.6f)continue;
      P q=a;q.x=(a.x+b.x)*.5f;q.v=(a.v+b.v)*.5f;for(int m=0;m<3;m++)q.c[m]=(a.c[m]+b.c[m])*.5f;add[i].push_back(q);}}}
  long n=0;for(auto&l:add)n+=l.size();
  // conserve volume exactly: each inserted particle replaces one drawn at random from full cells deep in the bulk
  static vector<int> bulk;bulk.clear();if(n){for(long c=0;c<N;c++)if(start_[c+1]-start_[c]>=7&&phi[c+st[0]]<0&&phi[c-st[0]]<0&&phi[c+st[1]]<0&&phi[c-st[1]]<0&&dens[c+1]>.85f)bulk.push_back(start_[c]);
    mt19937 r(seed);shuffle(bulk.begin(),bulk.end(),r);size_t q=0;n=0;for(auto&l:add)for(auto&p:l){if(q>=bulk.size())break;ps[bulk[q++]]=p;n++;}}
  return n;}
void curvature(){
  #pragma omp parallel for
  for(int i=0;i<nx;i++)for(int j=0;j<ny;j++)for(int k=0;k<nz;k++){long c=id(i,j,k);col[c]=min(1.f,dens[c]);
    if(solid[c]){ // 90 degree contact: mirror neighbour above floor
      int kk=k;while(kk<nz-1&&solid[id(i,j,kk)])kk++; col[c]=min(1.f,dens[id(i,j,min(nz-1,kk+1))]);}}
  blur(col,t1);blur(col,t1);
  #pragma omp parallel for
  for(int i=2;i<nx-2;i++)for(int j=2;j<ny-2;j++)for(int k=2;k<nz-2;k++){long c=id(i,j,k);curv[c]=0;
    if(phi[c]>1.8f*dx||phi[c]<-.86f*dx) continue;
    long X=st[0],Y=st[1],Z=st[2];const VF&f=col;
    float gx=(f[c+X]-f[c-X])/2,gy=(f[c+Y]-f[c-Y])/2,gz=(f[c+Z]-f[c-Z])/2,m2=gx*gx+gy*gy+gz*gz,m=sqrtf(m2);
    if(m<.03f)continue;
    float xx=f[c+X]+f[c-X]-2*f[c],yy=f[c+Y]+f[c-Y]-2*f[c],zz=f[c+Z]+f[c-Z]-2*f[c];
    float xy=(f[c+X+Y]-f[c+X-Y]-f[c-X+Y]+f[c-X-Y])/4,xz=(f[c+X+Z]-f[c+X-Z]-f[c-X+Z]+f[c-X-Z])/4,yz=(f[c+Y+Z]-f[c+Y-Z]-f[c-Y+Z]+f[c-Y-Z])/4;
    float k_=-(m2*(xx+yy+zz)-(gx*gx*xx+gy*gy*yy+gz*gz*zz+2*(gx*gy*xy+gx*gz*xz+gy*gz*yz)))/(m2*m)/dx;
    curv[c]=max(-.7f/dx,min(.7f/dx,k_));}
}
int iters;
void project(float dt){
  vector<long> cells; 
  { vector<vector<long>> loc(nx);
    #pragma omp parallel for schedule(dynamic)
    for(int i=1;i<nx-1;i++)for(int j=1;j<ny-1;j++)for(int k=1;k<nz-1;k++){long c=id(i,j,k);lid[c]=-1;if(!solid[c]&&phi[c]<0)loc[i].push_back(c);}
    for(auto&l:loc)cells.insert(cells.end(),l.begin(),l.end()); }
  int n=cells.size();
  #pragma omp parallel for
  for(int r=0;r<n;r++)lid[cells[r]]=r;
  vector<int> nb(6*(size_t)n);VF dg(n),b(n,0.f),x(n),r(n),z(n),p(n),Ap(n);
  float kst=sigma*dt/(rho*dx);
  long nbo[6]={-st[0],st[0],-st[1],st[1],-st[2],st[2]};
  auto ghost=[&](long c,long e,float&th){th=max(.1f,phi[c]/(phi[c]-phi[e]));
    float k=(curv[c]!=0&&curv[e]!=0)?.5f*(curv[c]+curv[e]):(curv[c]+curv[e]); return k*kst;};
  #pragma omp parallel for
  for(int q=0;q<n;q++){long c=cells[q];float d=0,div=0;int nl=0,na=0;
    for(int m=0;m<6;m++){long e=c+nbo[m];int a=m/2;bool hi=m&1;long face=hi?e:c;nb[6*(size_t)q+m]=-1;
      if(solid[e]){U[a][face]=0;continue;}
      div+=(hi?1:-1)*U[a][face];
      if(lid[e]>=0&&phi[e]<0){nb[6*(size_t)q+m]=lid[e];d+=1;nl++;}
      else {na++;float th,pg=ghost(c,e,th);d+=1/th;b[q]+=pg/th;}}
    if(nl==0)b[q]=0;
    float over=dens[c]-1; if(over>0||na==0) {if(over<0)over=max(over,-.1f)*.3f; div-=min(over,.6f)*.12f*dx/dt;}
    b[q]-=div;dg[q]=max(d,1e-3f);x[q]=press[c]*dt;}
  auto mul=[&](VF&v,VF&o){
    #pragma omp parallel for
    for(int q=0;q<n;q++){float s=dg[q]*v[q];const int*m=&nb[6*(size_t)q];for(int a=0;a<6;a++)if(m[a]>=0)s-=v[m[a]];o[q]=s;}};
  auto dt_=[&](VF&a,VF&c){double s=0;
    #pragma omp parallel for reduction(+:s)
    for(int q=0;q<n;q++)s+=(double)a[q]*c[q];return s;};
  mul(x,Ap);
  #pragma omp parallel for
  for(int q=0;q<n;q++){r[q]=b[q]-Ap[q];z[q]=r[q]/dg[q];p[q]=z[q];}
  double rz=dt_(r,z),bb=dt_(b,b)+1e-20;
  for(iters=0;iters<500;iters++){ if(dt_(r,r)<4e-7*bb)break;
    mul(p,Ap);double al=rz/dt_(p,Ap);
    #pragma omp parallel for
    for(int q=0;q<n;q++){x[q]+=al*p[q];r[q]-=al*Ap[q];z[q]=r[q]/dg[q];}
    double r2=dt_(r,z);float be=r2/rz;rz=r2;
    #pragma omp parallel for
    for(int q=0;q<n;q++)p[q]=z[q]+be*p[q];}
  #pragma omp parallel for
  for(long c=0;c<N;c++){press[c]=0;valid[0][c]=valid[1][c]=valid[2][c]=0;}
  // face update: lower faces of liquid cells, plus upper faces towards non-liquid cells
  #pragma omp parallel for
  for(int q=0;q<n;q++){long c=cells[q];press[c]=x[q]/dt;const int*m=&nb[6*(size_t)q];int nl=0;for(int a=0;a<6;a++)nl+=m[a]>=0;
    for(int a=0;a<6;a++){long e=c+nbo[a];bool hi=a&1;long f=hi?e:c;
      if(m[a]>=0){if(!hi){U[a/2][f]-=x[q]-x[m[a]];valid[a/2][f]=1;}continue;}
      valid[a/2][f]=1; if(solid[e]){U[a/2][f]=0;continue;}
      float th,pg=ghost(c,e,th);if(!nl)pg=0;
      float gr=(pg-x[q])/th;U[a/2][f]-=hi?gr:-gr;}}
}
void extrapolate(int L){
  for(int a=0;a<3;a++)for(int l=0;l<L;l++){
    unsigned char mk=l+1;
    #pragma omp parallel for
    for(int i=1;i<nx-1;i++)for(int j=1;j<ny-1;j++)for(int k=1;k<nz-1;k++){long c=id(i,j,k);if(valid[a][c])continue;
      float s=0;int n=0;for(int d=0;d<3;d++)for(int e=-1;e<2;e+=2){long q=c+e*st[d];unsigned char v=valid[a][q];if(v&&v<=mk){s+=U[a][q];n++;}}
      if(n){U[a][c]=s/n;valid[a][c]=mk+1;}}
    if(l==L-1){
      #pragma omp parallel for
      for(long c=0;c<N;c++)if(!valid[a][c])U[a][c]=0;}
  }
}
V3 samp(V3 x,V3*C=0){V3 s=(x-org)*(1/dx);float sp[3]={s.x,s.y,s.z},o[3];
  for(int a=0;a<3;a++){float f[3];int b[3];int lim[3]={nx,ny,nz};
    for(int d=0;d<3;d++){float t=sp[d]-(d==a?0:.5f);t=max(0.f,min(t,lim[d]-1.01f));b[d]=t;f[d]=t-b[d];}
    float s=0;V3 gr={0,0,0};
    for(int i=0;i<2;i++)for(int j=0;j<2;j++)for(int k=0;k<2;k++){float wx=i?f[0]:1-f[0],wy=j?f[1]:1-f[1],wz=k?f[2]:1-f[2],u=U[a][id(b[0]+i,b[1]+j,b[2]+k)];
      s+=wx*wy*wz*u;gr.x+=(i?1:-1)*wy*wz*u;gr.y+=(j?1:-1)*wx*wz*u;gr.z+=(k?1:-1)*wx*wy*u;}
    o[a]=s;if(C)C[a]=gr*(1/dx);}
  return{o[0],o[1],o[2]};}

// round-cone balloon profile
float sdBalloon(V3 p){float r1=.06f,r2=.0095f,h=.092f,qx=sqrtf(p.x*p.x+p.y*p.y),qy=p.z,b=(r1-r2)/h,a=sqrtf(1-b*b),k=-qx*b+qy*a;
  if(k<0)return sqrtf(qx*qx+qy*qy)-r1; if(k>a*h)return sqrtf(qx*qx+(qy-h)*(qy-h))-r2; return qx*a+qy*b-r1;}

int main(int ac,char**av){
  string sc=av[1],out=av[2];float rs=atof(av[3]);int nf=atoi(av[4]);bool milk=sc=="milk";
  V3 size;float zf=0; float R=.031f,poolh=.0030f,D=.0056f,vimp=ac>5?atof(av[5]):2.5f,h0;
  vector<float> T(nf+1);
  if(milk){dx=.00025f/rs;size={.066f,.066f,.036f};org={-.033f,-.033f,-4*dx};sigma=.047f;
    for(int f=0;f<=nf;f++)T[f]=f*.0007f;}
  else{dx=.0021f/rs;size={.46f,.46f,.27f};org={-.23f,-.23f,-3*dx};sigma=.072f;
    // speed ramp: 0.2 ms per frame while the rubber tears, easing to 3.2 ms per frame for the fall
    for(int f=1;f<=nf;f++){float a=max(0.f,min(1.f,(f-30)/20.f));a=a*a*(3-2*a);T[f]=T[f-1]+(f<=14?0:.0002f+a*.0030f);}}
  nx=ceil(size.x/dx);ny=ceil(size.y/dx);nz=ceil(size.z/dx);N=(long)nx*ny*nz;st[0]=(long)ny*nz;st[1]=nz;st[2]=1;
  for(int a=0;a<3;a++){U[a].assign(N,0);W[a].assign(N,0);valid[a].assign(N,0);}
  solid.assign(N,0);phi.assign(N,0);col=curv=dens=press=t1=phi;lid.assign(N,-1);
  float bz=.105f; // balloon centre height
  for(int i=0;i<nx;i++)for(int j=0;j<ny;j++)for(int k=0;k<nz;k++){V3 p={org.x+(i+.5f)*dx,org.y+(j+.5f)*dx,org.z+(k+.5f)*dx};
    solid[id(i,j,k)]=p.z<0||(milk&&sqrtf(p.x*p.x+p.y*p.y)>R&&p.z<.0038f);}
  mt19937 rg(7);uniform_real_distribution<float> u01(0,1);
  h0=poolh+D*.5f+.014f;
  for(long c=0;c<N;c++){if(solid[c])continue;int k=c%nz,j=(c/nz)%ny,i=c/nz/ny;
    for(int s=0;s<8;s++){P p;memset(&p,0,sizeof p);p.x={org.x+(i+((s&1)+.1f+.8f*u01(rg))/2)*dx,org.y+(j+((s>>1&1)+.1f+.8f*u01(rg))/2)*dx,org.z+(k+((s>>2)+.1f+.8f*u01(rg))/2)*dx};
      if(milk){V3 d=p.x-V3{0,0,h0};
        if(p.x.z<poolh)ps.push_back(p);
        else if(dot(d,d)<D*D/4){p.v={.06f,0,-vimp};ps.push_back(p);}}
      else if(sdBalloon(p.x-V3{0,0,bz})<-.1f*dx)ps.push_back(p);}}
  fprintf(stderr,"%s grid %dx%dx%d particles %zu, span %.1f ms\n",av[1],nx,ny,nz,ps.size(),T[nf]*1e3);
  VF mw,mv[3];
  double t0=omp_get_wtime();
  for(int f=0;f<=nf;f++){
    int ns=0,it=0;static long added=0;
    if(f&&T[f]>T[f-1]){float t=T[f-1];
      bool mem=ac>5; vector<float> mb;int nm=0;
      if(mem){char fn[400];snprintf(fn,400,"%s/v%04d.bin",av[5],f);FILE*F=fopen(fn,"rb");if(!F)mem=false;else{fseek(F,0,2);nm=ftell(F)/24;rewind(F);mb.resize(nm*6);if(fread(mb.data(),24,nm,F)!=(size_t)nm)mem=false;fclose(F);}}
      if(mem){mw.assign(N,0);for(int a=0;a<3;a++)mv[a].assign(N,0);
        for(int q=0;q<nm;q++){V3 s={(mb[q*6]-org.x)/dx,(mb[q*6+1]-org.y)/dx,(mb[q*6+2]+bz-org.z)/dx};
          int i=s.x,j=s.y,k=s.z;if(i<2||j<2||k<2||i>nx-3||j>ny-3||k>nz-3)continue;
          for(int e=0;e<27;e++){long c=id(i+e%3-1,j+e/3%3-1,k+e/9-1);if(phi[c]>dx)continue;mw[c]+=1;for(int a=0;a<3;a++)mv[a][c]+=mb[q*6+3+a];}}}
      while(t<T[f]-1e-9f){
        float vm=0;
        #pragma omp parallel for reduction(max:vm)
        for(size_t p=0;p<ps.size();p++)vm=max(vm,dot(ps[p].v,ps[p].v));
        vm=sqrtf(vm)+.01f;float dt=min(min(1.8f*dx/vm,.8f*sqrtf(rho*dx*dx*dx/(2*3.14159f*sigma))),T[f]-T[f-1]);
        float rem=T[f]-t;int k=ceil(rem/dt-1e-4f);dt=rem/max(k,1);
        sortP();p2g(); if(milk||t>.012f){long a=sheet(ns+f*64,milk?.0038f:.004f);added+=a;if(a){sortP();p2g();}}
        #pragma omp parallel for
        for(long c=0;c<N;c++)U[2][c]-=g*dt;
        if(mem){ // viscous drag of the sliding rubber: boundary layer sqrt(nu t) out of one cell
          float lay=sqrtf(1e-6f*.002f)/dx, rate=1-expf(-lay*dt/.0004f*.7f);
          #pragma omp parallel for
          for(long c=0;c<N;c++)if(mw[c]>0)for(int a=0;a<3;a++){float d=mv[a][c]/mw[c]-U[a][c];U[a][c]+=d*rate;}}
        curvature();project(dt);extrapolate(4);
        #pragma omp parallel for schedule(static)
        for(size_t p=0;p<ps.size();p++){P&q=ps[p];q.v=samp(q.x,q.c);
          V3 m=q.x+q.v*(dt/2);q.x=q.x+samp(m)*dt;
          if(q.x.z<.05f*dx){q.x.z=.05f*dx;if(q.v.z<0)q.v.z=0;}
          if(milk){float rr=sqrtf(q.x.x*q.x.x+q.x.y*q.x.y);if(q.x.z<.0038f&&rr>R-.05f*dx){float s=(R-.05f*dx)/rr;if(rr<R+2*dx){q.x.x*=s;q.x.y*=s;}else q.x.z=.0038f;}}}
        t+=dt;ns++;it+=iters;}
    }
    char fn[400];snprintf(fn,400,"%s/p%04d.bin",out.c_str(),f);FILE*F=fopen(fn,"wb");VF o(ps.size()*3);
    for(size_t p=0;p<ps.size();p++){o[3*p]=ps[p].x.x;o[3*p+1]=ps[p].x.y;o[3*p+2]=ps[p].x.z;}
    fwrite(o.data(),12,ps.size(),F);fclose(F);
    {float ft=f<nf?T[f+1]-T[f]:T[f]-T[f-1];for(size_t p=0;p<ps.size();p++){o[3*p]=ps[p].v.x*ft;o[3*p+1]=ps[p].v.y*ft;o[3*p+2]=ps[p].v.z*ft;}
     snprintf(fn,400,"%s/d%04d.bin",out.c_str(),f);F=fopen(fn,"wb");fwrite(o.data(),12,ps.size(),F);fclose(F);}
    if(f%8==0||f==nf)fprintf(stderr,"f%d t=%.2fms sub=%d cg=%d n=%zu add=%ld wall=%.0fs\n",f,T[f]*1e3,ns,ns?it/ns:0,ps.size(),added,omp_get_wtime()-t0);
  }
}
