// Shot 1: axisymmetric Lagrangian free-surface solver for a dripping viscous
// thread. The liquid is a chain of fluid slices of conserved volume; nodes feel
// gravity, the Trouton viscous stress 3*mu*A*dv/dz, and the exact gradient of the
// surface energy gamma*Area. The thread is severed at pinch-off and both sides
// carry on as independent bodies (recoil + free fall).
#include <cstdio>
#include <vector>
#include <cmath>
#include <algorithm>
using namespace std;
const double PI=M_PI,RHO=1.33,GAM=58,G=981;
struct Chain{vector<double> z,v,V;bool held;};   // z,v: n+1 nodes; V: n slice volumes. z points down
double NU=3.2,R0=.27;
static void step(Chain&c,double dt,double u0){
  int n=c.V.size();static vector<double> r,dz,zc,f,dEr;r.resize(n);dz.resize(n);zc.resize(n);dEr.assign(n,0);f.assign(n+1,0);
  for(int i=0;i<n;i++){dz[i]=max(c.z[i+1]-c.z[i],1e-7);r[i]=sqrt(c.V[i]/(PI*dz[i]));zc[i]=.5*(c.z[i]+c.z[i+1]);}
  auto fz=[&](int i,double g){f[i]-=g*.5;f[i+1]-=g*.5;}; // dE/dzc -> nodes
  for(int i=0;i+1<n;i++){double a=r[i]+r[i+1],d=r[i+1]-r[i],h=zc[i+1]-zc[i],L=sqrt(d*d+h*h)+1e-12;
    dEr[i]+=GAM*PI*(L-a*d/L);dEr[i+1]+=GAM*PI*(L+a*d/L);double g=GAM*PI*a*h/L;fz(i+1,g);fz(i,-g);}
  auto tip=[&](int i,int node,double s){double h=fabs(c.z[node]-zc[i]),L=sqrt(r[i]*r[i]+h*h)+1e-12;
    dEr[i]+=GAM*PI*(L+r[i]*r[i]/L);double g=GAM*PI*r[i]*h/L*s;f[node]-=g;fz(i,-g);};
  tip(n-1,n,1);if(!c.held)tip(0,0,-1);
  if(c.held){ // surface energy linking the first slice to the pinned contact ring (z=0, r=R0)
    double q=r[0]+R0,d=r[0]-R0,h=zc[0],L=sqrt(d*d+h*h)+1e-12;dEr[0]+=GAM*PI*(L+q*d/L);fz(0,GAM*PI*q*h/L);}
  for(int i=0;i<n;i++){double g=dEr[i]*(-r[i]/(2*dz[i]));f[i+1]-=g;f[i]+=g;
    double t=3*NU*RHO*PI*r[i]*r[i]*(c.v[i+1]-c.v[i])/dz[i];f[i]+=t;f[i+1]-=t;}
  for(int i=0;i<=n;i++){double m=RHO*.5*((i?c.V[i-1]:0)+(i<n?c.V[i]:0));c.v[i]+=dt*(f[i]/m+G);}
  if(c.held){c.v[0]=u0;}
  for(int i=0;i<=n;i++)c.z[i]+=dt*c.v[i];
  if(c.held){ // slice crossing z=0: reservoir feeds the first slice at radius R0
    double adv=c.z[0];c.z[0]=0;c.V[0]+=PI*R0*R0*adv;
    if(c.z[1]>.016){double s=.5*c.z[1];double vv=.5*(c.v[0]+c.v[1]);double V=c.V[0];c.V[0]=V*.5;c.V.insert(c.V.begin()+1,V*.5);c.z.insert(c.z.begin()+1,s);c.v.insert(c.v.begin()+1,vv);}
  }}
static void remesh(Chain&c){
  for(size_t i=1;i+1<c.V.size();i++){double d=c.z[i+1]-c.z[i];
    if(d>.02){double vl=c.V[i-1]/(c.z[i]-c.z[i-1]),vr=c.V[i+1]/(c.z[i+2]-c.z[i+1]);double s=(vr-vl)/(vr+vl+1e-30)*.12;s=max(-.1,min(.1,s));double V=c.V[i];
      c.V[i]=V*(.5-s*.5);c.V.insert(c.V.begin()+i+1,V*(.5+s*.5));c.z.insert(c.z.begin()+i+1,c.z[i]+d*.5);c.v.insert(c.v.begin()+i+1,.5*(c.v[i]+c.v[i+1]));i++;}
    else if(d<.0022&&i+2<c.V.size()){double m1=c.V[i]+c.V[i+1];c.V[i]=m1;c.V.erase(c.V.begin()+i+1);c.z.erase(c.z.begin()+i+1);c.v.erase(c.v.begin()+i+1);}}}
int main(int ac,char**av){
  FILE*fo=fopen(av[1],"wb");vector<Chain> cs(1);Chain&c=cs[0];c.held=true;
  int n=40;double L=.16;for(int i=0;i<=n;i++){c.z.push_back(L*i/n);c.v.push_back(0);}
  for(int i=0;i<n;i++){double z=L*(i+.5)/n;c.V.push_back(PI*R0*R0*(1-pow(z/L,2))*L/n);}
  double dt=2.5e-7,t=0,next=0,out=5e-4,tp=-1;long it=0;double Q0=.075;
  while(t<1.4&&(tp<0||t<tp+.16)){
    double Q=Q0*(t<.02?t/.02:1);if(tp>0)Q*=exp(-(t-tp)/.03);
    for(auto&k:cs)step(k,dt,Q/(PI*R0*R0));
    if(it%40==0){for(auto&k:cs)remesh(k);
      for(size_t k=0;k<cs.size();k++){auto&a=cs[k];int n=a.V.size();for(int i=6;i<n-6;i++){double r2=a.V[i]/(PI*(a.z[i+1]-a.z[i]));
        if(r2<.0042*.0042){if(tp<0){tp=t;printf("pinch t=%.4f z=%.3f tip=%.3f\n",t,a.z[i],a.z[n]);}
          Chain b;b.held=false;b.z.assign(a.z.begin()+i+1,a.z.end());b.v.assign(a.v.begin()+i+1,a.v.end());b.V.assign(a.V.begin()+i+1,a.V.end());
          a.z.resize(i+1);a.v.resize(i+1);a.V.resize(i);cs.push_back(b);break;}}}
      for(size_t k=1;k<cs.size();)if(cs[k].V.size()<8)cs.erase(cs.begin()+k);else k++;}
    if(t>=next){next+=out;int m=cs.size();float ft=t;fwrite(&ft,4,1,fo);fwrite(&m,4,1,fo);
      for(auto&k:cs){int n=k.V.size()+2;int h=k.held;fwrite(&n,4,1,fo);fwrite(&h,4,1,fo);vector<float> o;
        o.push_back(k.z[0]);o.push_back(h?R0*R0:0);for(size_t i=0;i<k.V.size();i++){o.push_back(.5*(k.z[i]+k.z[i+1]));o.push_back(k.V[i]/(PI*(k.z[i+1]-k.z[i])));}
        o.push_back(k.z.back());o.push_back(0);fwrite(o.data(),4,o.size(),fo);}
      if(int(t/out+.5)%50==0||(tp>0&&int(t/out+.5)%20==0)){double mr=0,rn=1;auto&k=cs.back();for(size_t i=0;i<k.V.size();i++)mr=max(mr,sqrt(k.V[i]/(PI*(k.z[i+1]-k.z[i]))));
        printf("t=%.3f chains=%zu n=%zu tip=%.3f maxr=%.3f vtip=%.1f\n",t,cs.size(),k.V.size(),k.z.back(),mr,k.v.back());if(!(mr<9))return 1;}}
    t+=dt;it++;}
  fclose(fo);printf("tp=%.4f\n",tp);}
