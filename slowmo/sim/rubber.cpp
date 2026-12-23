// Pre-stretched latex membrane on a water-filled balloon: neo-Hookean triangle FEM, node-splitting fracture.
// usage: rubber <outdir> <ico level> <threshold> ; frame times match the balloon ramp in flip.cpp
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <map>
#include <array>
#include <random>
#include <algorithm>
using namespace std;typedef double D;
struct V{D x,y,z;V operator+(V b)const{return{x+b.x,y+b.y,z+b.z};}V operator-(V b)const{return{x-b.x,y-b.y,z-b.z};}V operator*(D s)const{return{x*s,y*s,z*s};}void operator+=(V b){x+=b.x;y+=b.y;z+=b.z;}};
D dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}V cr(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}D len(V a){return sqrt(dot(a,a));}
D sd(V p){D r1=.06,r2=.0095,h=.092,qx=sqrt(p.x*p.x+p.y*p.y),qy=p.z,b=(r1-r2)/h,a=sqrt(1-b*b),k=-qx*b+qy*a;
  if(k<0)return sqrt(qx*qx+qy*qy)-r1;if(k>a*h)return sqrt(qx*qx+(qy-h)*(qy-h))-r2;return qx*a+qy*b-r1;}
V gr(V p){D e=1e-5;V g={sd(p+V{e,0,0})-sd(p-V{e,0,0}),sd(p+V{0,e,0})-sd(p-V{0,e,0}),sd(p+V{0,0,e})-sd(p-V{0,0,e})};return g*(1/(len(g)+1e-30));}
struct T{int v[3];D i[4],A,s1;V e1,fa,fb;};
int main(int ac,char**av){
  int L=atoi(av[2]);D thr=atof(av[3]);
  vector<V>x;vector<T>t;D ph=(1+sqrt(5))/2;D q[12][3]={{-1,ph,0},{1,ph,0},{-1,-ph,0},{1,-ph,0},{0,-1,ph},{0,1,ph},{0,-1,-ph},{0,1,-ph},{ph,0,-1},{ph,0,1},{-ph,0,-1},{-ph,0,1}};
  int F[20][3]={{0,11,5},{0,5,1},{0,1,7},{0,7,10},{0,10,11},{1,5,9},{5,11,4},{11,10,2},{10,7,6},{7,1,8},{3,9,4},{3,4,2},{3,2,6},{3,6,8},{3,8,9},{4,9,5},{2,4,11},{6,2,10},{8,6,7},{9,8,1}};
  for(auto&a:q){V p={a[0],a[1],a[2]};x.push_back(p*(1/len(p)));}
  vector<array<int,3>>f;for(auto&a:F)f.push_back({a[0],a[1],a[2]});
  for(int l=0;l<L;l++){map<pair<int,int>,int>m;auto mid=[&](int a,int b){auto k=minmax(a,b);auto i=m.find(k);if(i!=m.end())return i->second;V p=x[a]+x[b];x.push_back(p*(1/len(p)));return m[k]=x.size()-1;};
    vector<array<int,3>>g;for(auto&a:f){int p=mid(a[0],a[1]),q=mid(a[1],a[2]),r=mid(a[2],a[0]);g.push_back({a[0],p,r});g.push_back({a[1],q,p});g.push_back({a[2],r,q});g.push_back({p,q,r});}f=g;}
  mt19937 rg(3);normal_distribution<D> nd(0,1);uniform_real_distribution<D>ud(0,1);
  D el=.06*1.1/(1<<L);
  for(auto&p:x){p=p+V{nd(rg),nd(rg),nd(rg)}*(.12/(1<<L));p=p*(1/len(p));D a=0,b=.2;for(int i=0;i<50;i++){D c=(a+b)/2;(sd(p*c)<0?a:b)=c;}p=p*a;}
  // tangential smoothing so the elongated neck keeps well-shaped triangles
  for(int it=0;it<60;it++){vector<V>s(x.size(),{0,0,0});vector<int>c(x.size(),0);for(auto&a:f)for(int i=0;i<3;i++){s[a[i]]+=x[a[(i+1)%3]];c[a[i]]++;}
    for(size_t i=0;i<x.size();i++){x[i]=x[i]+(s[i]*(1./c[i])-x[i])*.4;for(int k=0;k<3;k++)x[i]=x[i]-gr(x[i])*sd(x[i]);}}
  int nv=x.size();vector<D>m(nv,0);vector<V>uvw=x;const D rho=930,th0=.00045,mu=4.5e5,eta=9.;
  for(auto&a:f){T e;V p=x[a[1]]-x[a[0]],r=x[a[2]]-x[a[0]];V n=cr(p,r);if(dot(n,x[a[0]])<0){swap(a[1],a[2]);swap(p,r);}
    D z=(x[a[0]].z+x[a[1]].z+x[a[2]].z)/3,lam=2.45-1.25*pow(max(0.,min(1.,(z-.02)/.078)),1.5);
    V u=p*(1/len(p));D c=dot(r,u),h=len(r-u*c),l=len(p);l/=lam;c/=lam;h/=lam;e.A=l*h/2;
    e.i[0]=1/l;e.i[1]=-c/(l*h);e.i[2]=0;e.i[3]=1/h;for(int i=0;i<3;i++){e.v[i]=a[i];m[a[i]]+=rho*th0*e.A/3;}t.push_back(e);}
  vector<V>v(nv,{0,0,0}),fo;vector<vector<int>>inc(nv);vector<char>bd(nv,0),pin(nv,0);vector<D>tough(nv);
  for(size_t i=0;i<t.size();i++)for(int k:t[i].v)inc[k].push_back(i);
  for(int i=0;i<nv;i++){pin[i]=x[i].z>.0965;tough[i]=1+.18*nd(rg)+.6*max(0.,(x[i].z-.05)/.05);}
  auto force=[&](){fo.resize(x.size());
    #pragma omp parallel for
    for(size_t z=0;z<t.size();z++){T&e=t[z];V a=x[e.v[1]]-x[e.v[0]],b=x[e.v[2]]-x[e.v[0]],va=v[e.v[1]]-v[e.v[0]],vb=v[e.v[2]]-v[e.v[0]];
      V F1=a*e.i[0]+b*e.i[2],F2=a*e.i[1]+b*e.i[3],G1=va*e.i[0]+vb*e.i[2],G2=va*e.i[1]+vb*e.i[3];
      D c11=dot(F1,F1),c22=dot(F2,F2),c12=dot(F1,F2),J=max(.12,c11*c22-c12*c12),k=1/(J*J);
      // P = mu (F - J^-2 F C^-1) + viscosity ; F C^-1 = F adj(C)/J
      V P1=F1*mu-(F1*c22-F2*c12)*(mu*k)+G1*eta,P2=F2*mu-(F2*c11-F1*c12)*(mu*k)+G2*eta;
      D w=e.A*th0;V fa=(P1*e.i[0]+P2*e.i[1])*w,fb=(P1*e.i[2]+P2*e.i[3])*w;e.fa=fa;e.fb=fb;
      D tr=c11+c22,dd=sqrt(max(0.,(c11-c22)*(c11-c22)+4*c12*c12)),l1=(tr+dd)/2;e.s1=sqrt(l1);D ang=.5*atan2(2*c12,c11-c22);e.e1=F1*cos(ang)+F2*sin(ang);e.e1=e.e1*(1/len(e.e1));}
    #pragma omp parallel for
    for(size_t i=0;i<x.size();i++){V s={0,0,0};for(int z:inc[i]){T&e=t[z];if(e.v[0]==(int)i)s+=e.fa+e.fb;else s+=(e.v[1]==(int)i?e.fa:e.fb)*-1;}fo[i]=s;}};
  setvbuf(stdout,0,_IOLBF,0);D dt=.27*el/2.45/45;
  V hit={-.045,-.045,.012};{D a=0,b=5;for(int i=0;i<50;i++){D c=(a+b)/2;(sd(hit*c)<0?a:b)=c;}hit=hit*a;}
  D fall=0,ti=0;
  auto step=[&](bool relax,D water){force();int n=x.size();
    #pragma omp parallel for
    for(int i=0;i<n;i++){if(pin[i])continue;V a=fo[i]*(1/m[i]);if(!relax)a.z-=9.81;v[i]+=a*dt;
      if(relax)v[i]=v[i]*.97;else{D s=len(v[i]);v[i]=v[i]*(1/(1+dt*(4+1.0*s)));}
      x[i]+=v[i]*dt;V p=x[i];p.z+=water;D d=sd(p);if(d<0){V g=gr(p);x[i]+=g*-d;D vn=dot(v[i],g)-g.z*(-9.81*sqrt(2*water/9.81));if(vn<0)v[i]+=g*-vn;v[i]=v[i]*(1-dt*25);}
      if(x[i].z<-.1045){x[i].z=-.1045;v[i]=v[i]*.9;if(v[i].z<0)v[i].z=0;}}};
  auto split=[&](int i,V d){vector<int>A,B;for(int e:inc[i]){V c=(x[t[e].v[0]]+x[t[e].v[1]]+x[t[e].v[2]])*(1./3)-x[i];(dot(c,d)>0?A:B).push_back(e);}
    if(A.empty()||B.empty())return false;int n=x.size();D ma=0,mb=0;for(int e:A)ma+=t[e].A;for(int e:B)mb+=t[e].A;D M=m[i];
    x.push_back(x[i]);v.push_back(v[i]);uvw.push_back(uvw[i]);pin.push_back(pin[i]);bd.push_back(1);tough.push_back(tough[i]);m.push_back(M*ma/(ma+mb));m[i]=M*mb/(ma+mb);inc.push_back(A);inc[i]=B;
    for(int e:A)for(int k=0;k<3;k++){if(t[e].v[k]==i)t[e].v[k]=n;else bd[t[e].v[k]]=1;}for(int e:B)for(int k:t[e].v)bd[k]=1;return true;};
  auto dump=[&](int fr){char fn[400];snprintf(fn,400,"%s/r%04d.bin",av[1],fr);FILE*o=fopen(fn,"wb");int h[2]={(int)x.size(),(int)t.size()};fwrite(h,4,2,o);
    for(auto*w:{&x,&uvw})for(auto&p:*w){float a[3]={(float)p.x,(float)p.y,(float)p.z};fwrite(a,4,3,o);}for(auto&e:t)fwrite(e.v,4,3,o);fclose(o);};
  auto vel=[&](int fr){char fn[400];snprintf(fn,400,"%s/v%04d.bin",av[1],fr);FILE*o=fopen(fn,"wb");for(size_t i=0;i<x.size();i++){float a[6]={(float)x[i].x,(float)x[i].y,(float)x[i].z,(float)v[i].x,(float)v[i].y,(float)v[i].z};fwrite(a,4,6,o);}fclose(o);};
  for(int i=0;i<3000;i++)step(true,0);uvw=x;for(auto&a:v)a={0,0,0};
  D s0=0;for(auto&e:t)if(x[e.v[0]].z<.02)s0=max(s0,e.s1);printf("verts %zu tris %zu dt %.2e rest stretch %.2f\n",x.size(),t.size(),dt,s0);
  for(int fr=0;fr<=14;fr++)dump(fr);
  {vector<int>s;for(int i=0;i<nv;i++)if(len(x[i]-hit)<.0045)s.push_back(i);for(int i:s)split(i,V{nd(rg),nd(rg),nd(rg)});}
  int ns=0;
  for(int fr=15;fr<=96;fr++){D a=max(0.,min(1.,(fr-30)/20.));a=a*a*(3-2*a);D end=ti+.0002+a*.0030;
    while(ti<end){step(false,.5*9.81*ti*ti);ti+=dt;
      if(++ns%6==0&&ti<.03){int n=x.size();for(int i=0;i<n;i++){if(!bd[i]||pin[i]||inc[i].size()<2)continue;D s=0,A=0;V d={0,0,0};D best=0;for(int e:inc[i]){s+=t[e].s1*t[e].A;A+=t[e].A;if(t[e].s1>best){best=t[e].s1;d=t[e].e1;}}
        if(s/A>thr*tough[i])split(i,d);}}}
    dump(fr);if(ti<.03)vel(fr);
    if(fr%9==0){D vm=0,sm=0;for(auto&p:v)vm=max(vm,len(p));for(auto&e:t)sm+=e.s1;printf("f%d t=%.2fms verts %zu vmax %.0f mean stretch %.2f\n",fr,ti*1e3,x.size(),vm,sm/t.size());}}
}
