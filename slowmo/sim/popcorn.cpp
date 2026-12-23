// Popcorn: each kernel is a cluster of starch lobes. Rupture turns stored steam pressure into lobe growth and a
// venting jet; bonded soft-sphere dynamics with contacts and friction make the hop and tumble emerge.
// usage: popcorn <outdir> ; units: metres, seconds
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <random>
#include <algorithm>
using namespace std;typedef double D;
struct V{D x,y,z;V operator+(V b)const{return{x+b.x,y+b.y,z+b.z};}V operator-(V b)const{return{x-b.x,y-b.y,z-b.z};}V operator*(D s)const{return{x*s,y*s,z*s};}void operator+=(V b){x+=b.x;y+=b.y;z+=b.z;}};
D dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}D len(V a){return sqrt(dot(a,a));}V cr(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
struct Pt{V x,v,f,rest;D r,r0,r1,m;int k;};struct Bond{int a,b;D l0,l1;};
struct K{D pop;V jet;D size;int a,n;};
int main(int ac,char**av){
  mt19937 g(11);normal_distribution<D> nd(0,1);uniform_real_distribution<D>u(0,1);
  // x, y, size, pop time (ms, <0 = stays whole)
  vector<vector<D>> L={{0,0,1.12,34},{-.017,.006,1.,96},{.019,.004,1.,150},{-.006,-.0155,.95,-1},{.0125,-.013,1.,206},{-.028,-.009,.95,238},{.031,-.007,1.,-1},{.005,.021,1.,72},{-.036,.016,1.,176},{.037,.018,.95,122},{-.018,-.024,.9,-1},{.025,-.026,.92,-1},{-.046,-.004,1.,-1},{.050,.003,1.,262},{.021,.034,1.,190},{-.012,.036,1.,-1},{.002,-.030,.9,-1},{-.038,-.024,.9,-1},{.043,-.021,.92,-1}};
  
  for(int t_=0;t_<6000&&L.size()<46;t_++){D x=(u(g)-.5)*.15,y=-.036+u(g)*.12;bool ok=true;for(auto&l:L)if(hypot(l[0]-x,l[1]-y)<.0098)ok=false;if(ok)L.push_back({x,y,.88+.16*u(g),-1});}
  const int NK=L.size();const D RK=.0036;
  vector<Pt>p;vector<Bond>b;vector<K>k;
  for(int q=0;q<NK;q++){K c;c.size=L[q][2];c.pop=L[q][3]<0?1e9:L[q][3]*1e-3;c.a=p.size();D yaw=u(g)*6.283,pit=(u(g)-.5)*.5;
    V j={nd(g)*.35,nd(g)*.35-.1,-1};c.jet=j*(1/len(j));
    int n=34;for(int i=0;i<n;i++){ // Fibonacci shell plus core, squeezed to a kernel shape
      Pt s;V d;if(i<26){D z=1-2*(i+.5)/26,a=i*2.39996,r=sqrt(1-z*z);d={r*cos(a),r*sin(a),z};d=d*.62;}else{D z=1-2*(i-26+.5)/8,a=i*2.39996,r=sqrt(1-z*z);d=V{r*cos(a),r*sin(a),z}*.27;}
      D tp=1-.28*max(0.,d.x);V e={d.x*1.18,d.y*tp*.98,d.z*.72*tp};e=e*(RK*c.size);s.rest=e;
      V f={e.x*cos(pit)-e.z*sin(pit),e.y,e.x*sin(pit)+e.z*cos(pit)};s.x={f.x*cos(yaw)-f.y*sin(yaw)+L[q][0],f.x*sin(yaw)+f.y*cos(yaw)+L[q][1],f.z+RK*c.size*.8};
      s.v={0,0,0};s.r0=s.r=RK*c.size*.33;D big=u(g);s.r1=RK*c.size*(i<26?(big<.3?.95+.35*u(g):.48+.34*u(g)):.8);s.m=1.4e-4*c.size/n;s.k=q;p.push_back(s);}
    c.n=n;k.push_back(c);
    V lob[5];for(auto&v:lob){v={nd(g),nd(g),nd(g)};v=v*(1/len(v));}
    for(int i=c.a;i<c.a+n;i++)for(int j=i+1;j<c.a+n;j++){D l=len(p[i].x-p[j].x);if(l<RK*c.size*.85||j-c.a>=26)b.push_back({i,j,l,0});}
    // directional lobes: grown length depends on alignment with a few random petals -> butterfly flake
    for(auto&e:b)if(p[e.a].k==q){V d=p[e.a].rest+p[e.b].rest;d=d*(1/(len(d)+1e-9));D w=0;for(auto&v:lob)w=max(w,pow(max(0.,dot(d,v)),4));e.l1=(p[e.a].r1+p[e.b].r1)*(.74+.62*w);}
  }
  D t=0,dt=4e-6;const D fdt=.0030;
  auto step=[&](bool settle){for(auto&s:p)s.f={0,0,-9.81*s.m};
    vector<V> cm(NK,{0,0,0});vector<D>gf(NK),gd(NK);
    for(int q=0;q<NK;q++){for(int i=k[q].a;i<k[q].a+k[q].n;i++)cm[q]+=p[i].x*(1./k[q].n);D s=(t-k[q].pop)/.020;gf[q]=s<=0?0:1-exp(-s*(1+1.5*s));}
    for(auto&s:p){D w=max(0.,min(1.,gf[s.k]*(1.15)-.15*fmod(s.r1*7e4,1.)));s.r=s.r0+(s.r1-s.r0)*w;}
    for(auto&e:b){D w=gf[p[e.a].k];V d=p[e.b].x-p[e.a].x;D l=len(d)+1e-12;d=d*(1/l);D l0=e.l0+(e.l1-e.l0)*w,kk=(w>0?140.:420.);D vn=dot(p[e.b].v-p[e.a].v,d);V F=d*(kk*(l-l0)+.012*vn);p[e.a].f+=F;p[e.b].f+=F*-1;}
    for(int q=0;q<NK;q++){D s=(t-k[q].pop)*1e3;if(s>0&&s<9){ // steam jet, only pushes against the pan
        D T=.031*k[q].size*exp(-s/3.5)*min(1.,s/1.);for(int i=k[q].a;i<k[q].a+k[q].n;i++){p[i].f+=k[q].jet*(-T/k[q].n);V r=p[i].x-cm[q];p[i].f+=cr({k[q].jet.y*9,-k[q].jet.x*9,k[q].jet.x*6},r)*(T*4.);}}}
    for(int a=0;a<NK;a++){ // contacts between kernels, and starch lobes inside a popped one
      for(int c=a;c<NK;c++){if(a==c&&gf[a]<=0)continue;V d=cm[a]-cm[c];if(a!=c&&dot(d,d)>.035*.035)continue;
        for(int i=k[a].a;i<k[a].a+k[a].n;i++)for(int j=(a==c?i+1:k[c].a);j<k[c].a+k[c].n;j++){V e=p[j].x-p[i].x;D R=(p[i].r+p[j].r)*(a==c?.62:1.),l2=dot(e,e);if(l2>=R*R)continue;D l=sqrt(l2)+1e-12;e=e*(1/l);V dv=p[j].v-p[i].v;D vn=dot(dv,e);V F=e*(-(a==c?50.:160.)*(R-l)+.012*vn);if(a!=c)F+=(dv-e*vn)*.006;p[i].f+=F;p[j].f+=F*-1;}}}
    for(auto&s:p){D h=s.x.z-s.r;if(h<0){D N=max(0.,-260*h-.02*s.v.z);s.f.z+=N;V vt={s.v.x,s.v.y,0};D l=len(vt);if(l>1e-9)s.f+=vt*(-min(.45*N/l,.6*s.m/dt));}
      D sp=len(s.v);s.f+=s.v*(-(.6*3.14*s.r*s.r*.35*sp)-(settle?s.m*60:0));}
    for(auto&s:p){s.v+=s.f*(dt/s.m);s.x+=s.v*dt;}};
  for(auto&c:k)c.pop+=1e6;for(int i=0;i<30000;i++)step(true);for(auto&c:k)c.pop-=1e6;for(auto&s:p)s.v={0,0,0};
  t=0;D top=0;char fn[300];
  {snprintf(fn,300,"%s/meta.bin",av[1]);FILE*o=fopen(fn,"wb");for(auto&c:k){D a[2]={c.pop,c.size};fwrite(a,8,2,o);}for(auto&s:p)fwrite(&s.rest,8,3,o);fclose(o);}
  for(int f=0;f<=96;f++){while(t<f*fdt){step(false);t+=dt;}
    snprintf(fn,300,"%s/k%04d.bin",av[1],f);FILE*o=fopen(fn,"wb");for(auto&s:p){D a[8]={s.x.x,s.x.y,s.x.z,s.r,s.r0,s.v.x,s.v.y,s.v.z};fwrite(a,8,8,o);}fclose(o);
    if(f%8==0){printf("f%d t=%.0fms",f,t*1e3);for(int q:{0,7,1,9}){V c={0,0,0};D e=0;for(int i=k[q].a;i<k[q].a+34;i++)c+=p[i].x*(1/34.);for(int i=k[q].a;i<k[q].a+34;i++)e=max(e,len(p[i].x-c)+p[i].r);printf("  k%d z=%.1f R=%.1f",q,c.z*1e3,e*1e3);}puts("");fflush(stdout);}}
}
