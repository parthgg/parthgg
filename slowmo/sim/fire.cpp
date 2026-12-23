// Match flare: buoyant gas on a MAC grid, conserved-scalar (Burke-Schumann) diffusion flame, soot growth/oxidation,
// a reaction front that travels over the head driving gas jets, and burning ember particles.
// usage: fire <outdir> <n across> <frames>
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <cstring>
#include <vector>
#include <string>
#include <random>
#include <algorithm>
#include <omp.h>
using namespace std;typedef vector<float> F;
struct V{float x,y,z;V operator+(V b)const{return{x+b.x,y+b.y,z+b.z};}V operator-(V b)const{return{x-b.x,y-b.y,z-b.z};}V operator*(float s)const{return{x*s,y*s,z*s};}};
float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}float len(V a){return sqrtf(dot(a,a));}
int n,nz;long N;float dx;V org;inline long id(int i,int j,int k){return((long)i*n+j)*nz+k;}
const float Zs=.14f;
float Tof(float Z){return Z<Zs?Z/Zs:1-(Z-Zs)/(1-Zs)*.8f;} // 0..1 of (Tad-T0)
static inline float smp(const F&f,float x,float y,float z,float*lo=0,float*hi=0){x=max(0.f,min(x,n-1.01f));y=max(0.f,min(y,n-1.01f));z=max(0.f,min(z,nz-1.01f));int i=x,j=y,k=z;x-=i;y-=j;z-=k;long c=id(i,j,k),X=(long)n*nz,Y=nz;
  float a=f[c],b=f[c+1],d=f[c+Y],e=f[c+Y+1],g=f[c+X],h=f[c+X+1],p=f[c+X+Y],q=f[c+X+Y+1];if(lo){*lo=min(min(min(a,b),min(d,e)),min(min(g,h),min(p,q)));*hi=max(max(max(a,b),max(d,e)),max(max(g,h),max(p,q)));}
  return((a*(1-z)+b*z)*(1-y)+(d*(1-z)+e*z)*y)*(1-x)+((g*(1-z)+h*z)*(1-y)+(p*(1-z)+q*z)*y)*x;}
F U[3],T1,T2,O[3];
static V vel(const F*u,float x,float y,float z){ // index space, cell centres at integer
  return{smp(u[0],x+.5f,y,z),smp(u[1],x,y+.5f,z),smp(u[2],x,y,z+.5f)};}
void advect(F&f,int st,float dt,const F*u){ // MacCormack with clamping
  float ox=st==0?-.5f:0,oy=st==1?-.5f:0,oz=st==2?-.5f:0,s=dt/dx;
  auto back=[&](int i,int j,int k,float sg){V p={i+ox,j+oy,k+oz},a=vel(u,p.x,p.y,p.z);V m=p-a*(.5f*s*sg);a=vel(u,m.x,m.y,m.z);return p-a*(s*sg)-V{ox,oy,oz};};
  #pragma omp parallel for
  for(int i=0;i<n;i++)for(int j=0;j<n;j++)for(int k=0;k<nz;k++){V b=back(i,j,k,1);T1[id(i,j,k)]=smp(f,b.x,b.y,b.z);}
  #pragma omp parallel for
  for(int i=0;i<n;i++)for(int j=0;j<n;j++)for(int k=0;k<nz;k++){long c=id(i,j,k);if(i<2||j<2||k<2||i>n-3||j>n-3||k>nz-3){T2[c]=T1[c];continue;}
    if(fabsf(f[c])<1e-6f&&fabsf(T1[c])<1e-6f){T2[c]=0;continue;}
    V a=back(i,j,k,-1);float e=smp(T1,a.x,a.y,a.z),lo,hi;V b=back(i,j,k,1);smp(f,b.x,b.y,b.z,&lo,&hi);T2[c]=max(lo,min(hi,T1[c]+.5f*(f[c]-e)));}
  f.swap(T2);}
// Multigrid, cell-centred, p = 0 on the domain faces at every level (mirror ghost = -p), trilinear prolongation.
struct Lv{int a,b;F p,r;};vector<Lv>mg;
static inline float nsum(const Lv&l,long c,int i,int j,int k,float&d){int a=l.a,b=l.b;long X=(long)a*b,Y=b;float q=0;d=6;const float*p=l.p.data();
  if(i)q+=p[c-X];else d++;if(i<a-1)q+=p[c+X];else d++;if(j)q+=p[c-Y];else d++;if(j<a-1)q+=p[c+Y];else d++;if(k)q+=p[c-1];else d++;if(k<b-1)q+=p[c+1];else d++;return q;}
void smooth(Lv&l,int it,bool rev=false){int a=l.a,b=l.b;for(int s=0;s<2*it;s++){
  #pragma omp parallel for
  for(int i=0;i<a;i++)for(int j=0;j<a;j++){long c0=((long)i*a+j)*b;for(int k=(i+j+s+rev)&1;k<b;k+=2){float d,q=nsum(l,c0+k,i,j,k,d);l.p[c0+k]=(q-l.r[c0+k])/d;}}}}
double resid(Lv&l){double m=0;for(int i=0;i<l.a;i++)for(int j=0;j<l.a;j++)for(int k=0;k<l.b;k++){long c=((long)i*l.a+j)*l.b+k;float d,q=nsum(l,c,i,j,k,d);double e=l.r[c]-(q-d*l.p[c]);m+=e*e;}return sqrt(m);}
void vcyc(int L){Lv&l=mg[L];if(L==(int)mg.size()-1){smooth(l,40);return;}smooth(l,2);Lv&m=mg[L+1];int a=l.a,b=l.b;
  #pragma omp parallel for
  for(int i=0;i<m.a;i++)for(int j=0;j<m.a;j++)for(int k=0;k<m.b;k++){float s=0;for(int e=0;e<8;e++){int p=2*i+(e&1),q=2*j+(e>>1&1),r=2*k+(e>>2);long c=((long)p*a+q)*b+r;float d,w=nsum(l,c,p,q,r,d);s+=l.r[c]-(w-d*l.p[c]);}long c=((long)i*m.a+j)*m.b+k;m.r[c]=s*.5f;m.p[c]=0;}
  vcyc(L+1);
  auto g=[&](int i,int j,int k){float s=1;if(i<0){i=0;s=-s;}if(j<0){j=0;s=-s;}if(k<0){k=0;s=-s;}if(i>=m.a){i=m.a-1;s=-s;}if(j>=m.a){j=m.a-1;s=-s;}if(k>=m.b){k=m.b-1;s=-s;}return s*m.p[((long)i*m.a+j)*m.b+k];};
  #pragma omp parallel for
  for(int i=0;i<a;i++)for(int j=0;j<a;j++)for(int k=0;k<b;k++){int I=i/2,J=j/2,K=k/2,x=i&1?1:-1,y=j&1?1:-1,z=k&1?1:-1;
    l.p[((long)i*a+j)*b+k]+=(27*g(I,J,K)+9*(g(I+x,J,K)+g(I,J+y,K)+g(I,J,K+z))+3*(g(I+x,J+y,K)+g(I+x,J,K+z)+g(I,J+y,K+z))+g(I+x,J+y,K+z))/64;}
  smooth(l,2,true);}
int main(int ac,char**av){
  if(string(av[1])=="mgtest"){int q=atoi(av[2]);for(int a=q,b=q*3/2;;a/=2,b/=2){mg.push_back({a,b,F((long)a*a*b,0),F((long)a*a*b,0)});if(a%2||b%2||a<=8)break;}
    mt19937 g(1);normal_distribution<float>d(0,1);for(auto&x:mg[0].r)x=d(g)+.02f;printf("n=%d levels %zu |r|",q,mg.size());for(int i=0;i<7;i++){printf(" %.2e",resid(mg[0]));vcyc(0);}puts("");return 0;}
  n=atoi(av[2]);nz=n*3/2;int nf=atoi(av[3]);dx=.064f/n;org={-.032f,-.032f,-.020f};N=(long)n*n*nz;
  for(auto*f:{&U[0],&U[1],&U[2],&T1,&T2,&O[0],&O[1],&O[2]})f->assign(N,0);F Z(N,0),S(N,0),M(N,0),cx(N,0),cy(N,0),cz(N,0),cm(N,0);
  for(int a=n,b=nz;;a/=2,b/=2){mg.push_back({a,b,F((long)a*a*b,0),F((long)a*a*b,0)});if(a%2||b%2||a<=8)break;}
  // head: ellipsoid at the origin; stick: 2.1 mm square below. Ignition low on the camera-left side.
  const V er={.00175f,.00175f,.0026f};V ig={-.0012f,-.0010f,-.0010f};const float vf=.075f;
  mt19937 g(5);normal_distribution<float>nd(0,1);uniform_real_distribution<float>u(0,1);
  auto front=[&](V p,float t){return t-.012f-len(p-ig)/vf;}; // local burning age
  struct J{V p,d;float t0,T,s,w;};vector<J>js;for(int i=0;i<46;i++){V d={nd(g),nd(g),nd(g)*.8f+.25f};d=d*(1/len(d));V p={d.x*er.x,d.y*er.y,d.z*er.z};float a=.012f+len(p-ig)/vf;js.push_back({p,d,a+u(g)*.05f,.012f+.035f*u(g),2.f+3.f*u(g),6.283f*u(g)});}
  struct E{V x,v;float h,life,r;};vector<E>es;
  vector<long>sh;F ssd(N,1);
  for(int i=0;i<n;i++)for(int j=0;j<n;j++)for(int k=0;k<nz;k++){V p={org.x+(i+.5f)*dx,org.y+(j+.5f)*dx,org.z+(k+.5f)*dx};float l=len({p.x/er.x,p.y/er.y,p.z/er.z}),d=(l-1)*er.x;
    if(p.z<-.0015f){float s=max(fabsf(p.x),fabsf(p.y))-.00105f;d=min(d,max(s,p.z+.0015f));}ssd[id(i,j,k)]=d;}
  float t=0;const float fdt=.0036f;double w0=omp_get_wtime();char fn[300];
  for(int f=0;f<=nf;f++){
    float te=f*fdt;int ns=0;
    while(t<te-1e-7f){
      float vm=.5f;
      #pragma omp parallel for reduction(max:vm)
      for(long c=0;c<N;c++)vm=max(vm,max(fabsf(U[0][c]),max(fabsf(U[1][c]),fabsf(U[2][c]))));
      float dt=min(2.6f*dx/vm,.0008f);int k_=ceil((te-t)/dt);dt=(te-t)/k_;t+=dt;ns++;
      O[0]=U[0];O[1]=U[1];O[2]=U[2];
      advect(Z,3,dt,O);advect(S,3,dt,O);advect(M,3,dt,O);for(int a=0;a<3;a++)advect(U[a],a,dt,O);
      float dc=min(.15f,2.0e-4f*dt/(dx*dx));long X=(long)n*nz,Y=nz;
      for(int r=0;r<3;r++){
        #pragma omp parallel for
        for(int i=1;i<n-1;i++)for(int j=1;j<n-1;j++)for(int k=1;k<nz-1;k++){long c=id(i,j,k);T1[c]=Z[c]+dc*(Z[c-X]+Z[c+X]+Z[c-Y]+Z[c+Y]+Z[c-1]+Z[c+1]-6*Z[c]);}
        for(long c=0;c<N;c++){int k=c%nz,j=c/nz%n,i=c/nz/n;if(!i||!j||!k||i==n-1||j==n-1||k==nz-1)T1[c]=0;}
        Z.swap(T1);}
      Lv&L=mg[0];
      #pragma omp parallel for
      for(int i=1;i<n-1;i++)for(int j=1;j<n-1;j++)for(int k=1;k<nz-1;k++){long c=id(i,j,k);
        if(i<3||j<3||i>n-4||j>n-4||k>nz-4||k<2){Z[c]=S[c]=M[c]=0;}float z=Z[c]=max(0.f,min(1.f,Z[c])),T=Tof(z);
        U[2][c]+=dt*9.81f*4.6f*.5f*(T+Tof(max(0.f,Z[c-1])));
        float form=z>Zs*1.1f?min(1.f,(z-Zs*1.1f)*7)*T*T*150:0,ox=z<Zs*1.25f?330*(1-max(0.f,(z-Zs)/(Zs*.25f))):0;
        S[c]=max(0.f,(S[c]+dt*form*(1-S[c]))/(1+dt*ox));M[c]*=1-dt*1.2f;
        cx[c]=(U[2][c+Y]-U[2][c-Y]-U[1][c+1]+U[1][c-1])/(2*dx);cy[c]=(U[0][c+1]-U[0][c-1]-U[2][c+X]+U[2][c-X])/(2*dx);cz[c]=(U[1][c+X]-U[1][c-X]-U[0][c+Y]+U[0][c-Y])/(2*dx);cm[c]=sqrtf(cx[c]*cx[c]+cy[c]*cy[c]+cz[c]*cz[c]);}
      #pragma omp parallel for
      for(int i=2;i<n-2;i++)for(int j=2;j<n-2;j++)for(int k=2;k<nz-2;k++){long c=id(i,j,k);if(cm[c]<20)continue;V q={cm[c+X]-cm[c-X],cm[c+Y]-cm[c-Y],cm[c+1]-cm[c-1]};q=q*(1/(len(q)+1e-6f));float e=.10f*dx*dt;
        U[0][c]+=e*(q.y*cz[c]-q.z*cy[c]);U[1][c]+=e*(q.z*cx[c]-q.x*cz[c]);U[2][c]+=e*(q.x*cy[c]-q.y*cx[c]);}
      fill(L.r.begin(),L.r.end(),0.f);
      auto force=[&](bool src){
      #pragma omp parallel for
      for(int i=n/2-(int)(.007f/dx);i<n/2+(int)(.007f/dx);i++)for(int j=n/2-(int)(.007f/dx);j<n/2+(int)(.007f/dx);j++)for(int k=0;k<(int)(.027f/dx);k++){long c=id(i,j,k);float d=ssd[c];
        if(d<0){for(int a=0;a<3;a++){U[a][c]=0;U[a][c+(a==0?X:a==1?Y:1)]=0;}if(src){Z[c]=0;S[c]=0;}}
        V p={org.x+(i+.5f)*dx,org.y+(j+.5f)*dx,org.z+(k+.5f)*dx};
        if(src&&d>=0&&d<1.5f*dx){float a=front(p,t),q=0;
          if(p.z>-.0026f){if(a>0){float m=.75f+.25f*sinf(a*260+p.x*4000+p.y*3000);q=min(1.f,a/.008f)*(1.05f*m*expf(-a/.045f)+.055f);if(a<.13f)M[c]=max(M[c],.9f*min(1.f,a/.004f)*expf(-a/.05f));}}
          else {float b=t-.17f+(p.z+.0026f)/.030f;if(b>0)q=.05f*min(1.f,b/.06f);} // wood starts to gasify and the flame creeps down
          if(q>0){L.r[c]+=q/(1.5f*dx)*dx*dx;Z[c]+=(1-Z[c])*min(1.f,q*dt/dx*3);}}
        for(auto&J:js){float a=t-J.t0;if(a<0||a>J.T)continue;V e=p-J.p;float al=dot(e,J.d),R=len(e-J.d*al);if(al>0&&al<.0018f&&R<.00065f&&d>=0){float s=J.s*sinf(3.1416f*a/J.T)*(1+.35f*sinf(a*1900+J.w));U[0][c]=J.d.x*s;U[1][c]=J.d.y*s;U[2][c]=J.d.z*s;if(src){Z[c]=max(Z[c],.75f);M[c]=max(M[c],.8f);}}}}};
      force(true);
      #pragma omp parallel for
      for(int i=0;i<n;i++)for(int j=0;j<n;j++)for(int k=0;k<nz;k++){long c=id(i,j,k);float dv=(i<n-1?U[0][c+X]:U[0][c])-U[0][c]+(j<n-1?U[1][c+Y]:U[1][c])-U[1][c]+(k<nz-1?U[2][c+1]:U[2][c])-U[2][c];L.r[c]=dv*dx-L.r[c];}
      // open boundary: outermost cells have no matching outer face, so carry no divergence there and damp a thin sponge
      #pragma omp parallel for
      for(int i=0;i<n;i++)for(int j=0;j<n;j++)for(int k=0;k<nz;k++){int e=min(min(min(i,j),min(n-1-i,n-1-j)),min(k,nz-1-k));if(e<2)L.r[id(i,j,k)]=0;if(e<6){float w=1-.12f*(1-e/6.f);for(int a=0;a<3;a++)U[a][id(i,j,k)]*=w;}}
      vcyc(0);vcyc(0);
      #pragma omp parallel for
      for(int i=1;i<n;i++)for(int j=1;j<n;j++)for(int k=1;k<nz;k++){long c=id(i,j,k);U[0][c]-=(L.p[c]-L.p[c-X])/dx;U[1][c]-=(L.p[c]-L.p[c-Y])/dx;U[2][c]-=(L.p[c]-L.p[c-1])/dx;}
      force(false);
      // embers
      float rate=t<.012f?900:7000*expf(-max(0.f,t-.05f)/.045f);if(u(g)<rate*dt*1.f||(rate*dt>1)){int m=max(1,(int)(rate*dt));for(int q=0;q<m;q++){V d,p;for(int tr=0;tr<40;tr++){d={nd(g),nd(g),nd(g)+.2f};d=d*(1/len(d));p={d.x*er.x,d.y*er.y,d.z*er.z};float a=front(p,t+.004f);if(a>0&&a<.05f)break;if(tr==39)p.z=9;}if(p.z>1)continue;
        float s=.5f+2.6f*u(g)*u(g)+.5f*u(g);es.push_back({p*1.05f,d*s+V{nd(g),nd(g),nd(g)}*.3f,1,.02f+.10f*u(g)*u(g),.00005f+.00011f*u(g)*u(g)});}}
      for(auto&e:es){V q=(e.x-org)*(1/dx);V a=vel(O,q.x-.5f,q.y-.5f,q.z-.5f);float tau=.018f+e.r*320;e.v=e.v+(a-e.v)*(dt/tau)+V{0,0,-9.81f*dt};e.x=e.x+e.v*dt;e.h-=dt/e.life;}
      es.erase(remove_if(es.begin(),es.end(),[](E&e){return e.h<=0;}),es.end());
    }
    snprintf(fn,300,"%s/g%04d.bin",av[1],f);FILE*o=fopen(fn,"wb");int h[3]={n,n,nz};fwrite(h,4,3,o);for(auto*q:{&Z,&S,&M})fwrite(q->data(),4,N,o);fclose(o);
    snprintf(fn,300,"%s/e%04d.bin",av[1],f);o=fopen(fn,"wb");fwrite(es.data(),sizeof(E),es.size(),o);fclose(o);
    if(f%6==0){double sz=0,ss=0;float top=0;for(long c=0;c<N;c++){ss+=S[c];if(S[c]>.05f)top=max(top,org.z+(c%nz)*dx);}printf("f%d sub=%d soot=%.0f top=%.1fmm embers=%zu wall=%.0f\n",f,ns,ss,top*1e3,es.size(),omp_get_wtime()-w0);fflush(stdout);}
  }
}
