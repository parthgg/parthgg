// Triangle mesh + 8-wide BVH (binned SAH, AVX2 traversal).
#pragma once
#include "scene.h"
#include <immintrin.h>
#include <omp.h>
#include <cstring>
struct Mesh{std::vector<V3> p,n;std::vector<uint32_t> idx;std::vector<uint8_t> mat;std::vector<uint8_t> inst;
  void append(const Mesh&m){uint32_t b=p.size();p.insert(p.end(),m.p.begin(),m.p.end());n.insert(n.end(),m.n.begin(),m.n.end());for(uint32_t i:m.idx)idx.push_back(i+b);mat.insert(mat.end(),m.mat.begin(),m.mat.end());inst.insert(inst.end(),m.inst.begin(),m.inst.end());}};
struct Hit{float t,u,v;uint32_t tri;};
struct alignas(32) Node8{float lo[3][8],hi[3][8];int child[8];int cnt[8];}; // cnt>0 leaf (packet index child), cnt==0 inner, -1 empty
struct alignas(32) Tri8{float v0[3][8],e1[3][8],e2[3][8];uint32_t id[8];};
struct BVH{
  std::vector<Node8> nodes;std::vector<Tri8> tris;
  struct B2{V3 lo,hi;int l,r,s,e;};
  void build(const Mesh&m){
    int n=m.idx.size()/3;nodes.clear();tris.clear();if(!n)return;
    std::vector<V3> lo(n),hi(n);std::vector<int> id(n);
    #pragma omp parallel for
    for(int i=0;i<n;i++){V3 a=m.p[m.idx[3*i]],b=m.p[m.idx[3*i+1]],c=m.p[m.idx[3*i+2]];id[i]=i;
      lo[i]=V3(std::min(a.x,std::min(b.x,c.x)),std::min(a.y,std::min(b.y,c.y)),std::min(a.z,std::min(b.z,c.z)));
      hi[i]=V3(std::max(a.x,std::max(b.x,c.x)),std::max(a.y,std::max(b.y,c.y)),std::max(a.z,std::max(b.z,c.z)));}
    std::vector<B2> t(2*n+2);std::atomic<int> cnt{1};
    #pragma omp parallel
    #pragma omp single
    rec(t,cnt,lo,hi,id,0,0,n);
    nodes.reserve(n/4+16);tris.reserve(n/5+16);nodes.emplace_back();collapse(m,t,id,0,0);
  }
  static float area(V3 a,V3 b){V3 d=b-a;return d.x*d.y+d.y*d.z+d.z*d.x;}
  static V3 mn(V3 a,V3 b){return V3(std::min(a.x,b.x),std::min(a.y,b.y),std::min(a.z,b.z));}
  static V3 mx(V3 a,V3 b){return V3(std::max(a.x,b.x),std::max(a.y,b.y),std::max(a.z,b.z));}
  void rec(std::vector<B2>&t,std::atomic<int>&cnt,std::vector<V3>&lo,std::vector<V3>&hi,std::vector<int>&id,int me,int s,int e){
    V3 a(1e30f),b(-1e30f),ca(1e30f),cb(-1e30f);for(int i=s;i<e;i++){a=mn(a,lo[id[i]]);b=mx(b,hi[id[i]]);V3 c=lo[id[i]]+hi[id[i]];ca=mn(ca,c);cb=mx(cb,c);}
    B2&q=t[me];q.lo=a;q.hi=b;q.s=s;q.e=e;q.l=-1;if(e-s<=8)return;
    const int NB=16;float best=1e30f;int bd=-1,bs=0;
    for(int d=0;d<3;d++){float o=(&ca.x)[d],w=(&cb.x)[d]-o;if(w<=1e-9f)continue;float k=NB*.9999f/w;V3 bl[NB],bh[NB];int bc[NB]={};for(int i=0;i<NB;i++){bl[i]=V3(1e30f);bh[i]=V3(-1e30f);}
      for(int i=s;i<e;i++){int j=id[i];int x=(((&lo[j].x)[d]+(&hi[j].x)[d])-o)*k;bc[x]++;bl[x]=mn(bl[x],lo[j]);bh[x]=mx(bh[x],hi[j]);}
      float ra[NB];int rc[NB];V3 x(1e30f),y(-1e30f);int c=0;for(int i=NB-1;i>0;i--){x=mn(x,bl[i]);y=mx(y,bh[i]);c+=bc[i];ra[i]=c?area(x,y):0;rc[i]=c;}
      x=V3(1e30f);y=V3(-1e30f);c=0;for(int i=0;i<NB-1;i++){x=mn(x,bl[i]);y=mx(y,bh[i]);c+=bc[i];if(!c||!rc[i+1])continue;float co=area(x,y)*c+ra[i+1]*rc[i+1];if(co<best){best=co;bd=d;bs=i;}}}
    int mid;if(bd<0)mid=(s+e)/2;else{float o=(&ca.x)[bd],k=NB*.9999f/((&cb.x)[bd]-o);mid=std::partition(id.begin()+s,id.begin()+e,[&](int j){return (int)((((&lo[j].x)[bd]+(&hi[j].x)[bd])-o)*k)<=bs;})-id.begin();}
    int l=cnt.fetch_add(2);q.l=l;q.r=l+1;
    if(e-s>20000){
      #pragma omp task shared(t,cnt,lo,hi,id)
      rec(t,cnt,lo,hi,id,l,s,mid);
      rec(t,cnt,lo,hi,id,l+1,mid,e);
      #pragma omp taskwait
    }else{rec(t,cnt,lo,hi,id,l,s,mid);rec(t,cnt,lo,hi,id,l+1,mid,e);}}
  void collapse(const Mesh&m,std::vector<B2>&t,std::vector<int>&id,int b,int me){
    int c[8],k=0;if(t[b].l<0)c[k++]=b;else{c[k++]=t[b].l;c[k++]=t[b].r;}
    while(k<8){int bi=-1;float ba=0;for(int i=0;i<k;i++)if(t[c[i]].l>=0){float a=area(t[c[i]].lo,t[c[i]].hi);if(a>=ba){ba=a;bi=i;}}if(bi<0)break;int x=c[bi];c[bi]=t[x].l;c[k++]=t[x].r;}
    Node8 nd;for(int i=0;i<8;i++){nd.cnt[i]=-1;nd.child[i]=0;for(int d=0;d<3;d++){nd.lo[d][i]=1e30f;nd.hi[d][i]=-1e30f;}}
    int inner[8];
    for(int i=0;i<k;i++){B2&q=t[c[i]];for(int d=0;d<3;d++){nd.lo[d][i]=(&q.lo.x)[d]-1e-5f;nd.hi[d][i]=(&q.hi.x)[d]+1e-5f;}
      inner[i]=-1;if(q.l<0){Tri8 T;memset(&T,0,sizeof T);for(int j=q.s;j<q.e;j++){int x=j-q.s,f=id[j];V3 a=m.p[m.idx[3*f]],e1=m.p[m.idx[3*f+1]]-a,e2=m.p[m.idx[3*f+2]]-a;for(int d=0;d<3;d++){T.v0[d][x]=(&a.x)[d];T.e1[d][x]=(&e1.x)[d];T.e2[d][x]=(&e2.x)[d];}T.id[x]=f;}
        nd.child[i]=tris.size();nd.cnt[i]=q.e-q.s;tris.push_back(T);}
      else{nd.child[i]=nodes.size();nd.cnt[i]=0;inner[i]=c[i];nodes.emplace_back();}}
    nodes[me]=nd;for(int i=0;i<k;i++)if(inner[i]>=0)collapse(m,t,id,inner[i],nd.child[i]);}
  // closest (ANY=false) or any hit
  template<bool ANY>bool trace(V3 o,V3 d,float tmin,Hit&h)const{
    if(nodes.empty())return false;bool found=false;struct E{int n;float t;};E st[256];int sp=0;st[sp++]={0,tmin};
    V3 inv(1/(fabsf(d.x)<1e-12f?1e-12f:d.x),1/(fabsf(d.y)<1e-12f?1e-12f:d.y),1/(fabsf(d.z)<1e-12f?1e-12f:d.z));
    __m256 ox=_mm256_set1_ps(o.x),oy=_mm256_set1_ps(o.y),oz=_mm256_set1_ps(o.z),ix=_mm256_set1_ps(inv.x),iy=_mm256_set1_ps(inv.y),iz=_mm256_set1_ps(inv.z);
    __m256 dx=_mm256_set1_ps(d.x),dy=_mm256_set1_ps(d.y),dz=_mm256_set1_ps(d.z),tm=_mm256_set1_ps(tmin);
    bool nx=inv.x<0,ny=inv.y<0,nz=inv.z<0;
    while(sp){E e=st[--sp];if(e.t>h.t)continue;const Node8&n=nodes[e.n];
      __m256 a=_mm256_mul_ps(_mm256_sub_ps(_mm256_load_ps(nx?n.hi[0]:n.lo[0]),ox),ix),b=_mm256_mul_ps(_mm256_sub_ps(_mm256_load_ps(ny?n.hi[1]:n.lo[1]),oy),iy),c=_mm256_mul_ps(_mm256_sub_ps(_mm256_load_ps(nz?n.hi[2]:n.lo[2]),oz),iz);
      __m256 A=_mm256_mul_ps(_mm256_sub_ps(_mm256_load_ps(nx?n.lo[0]:n.hi[0]),ox),ix),B=_mm256_mul_ps(_mm256_sub_ps(_mm256_load_ps(ny?n.lo[1]:n.hi[1]),oy),iy),C=_mm256_mul_ps(_mm256_sub_ps(_mm256_load_ps(nz?n.lo[2]:n.hi[2]),oz),iz);
      __m256 t0=_mm256_max_ps(_mm256_max_ps(a,b),_mm256_max_ps(c,tm)),t1=_mm256_min_ps(_mm256_min_ps(A,B),_mm256_min_ps(C,_mm256_set1_ps(h.t)));
      int mk=_mm256_movemask_ps(_mm256_cmp_ps(t0,t1,_CMP_LE_OQ));if(!mk)continue;alignas(32)float tt[8];_mm256_store_ps(tt,t0);
      int s0=sp;
      while(mk){int i=__builtin_ctz(mk);mk&=mk-1;if(n.cnt[i]<0)continue;
        if(n.cnt[i]>0){if(tt[i]>h.t)continue;const Tri8&T=tris[n.child[i]];
          #define L(q) _mm256_load_ps(q)
          __m256 e1x=L(T.e1[0]),e1y=L(T.e1[1]),e1z=L(T.e1[2]),e2x=L(T.e2[0]),e2y=L(T.e2[1]),e2z=L(T.e2[2]);
          __m256 px=_mm256_fmsub_ps(dy,e2z,_mm256_mul_ps(dz,e2y)),py=_mm256_fmsub_ps(dz,e2x,_mm256_mul_ps(dx,e2z)),pz=_mm256_fmsub_ps(dx,e2y,_mm256_mul_ps(dy,e2x));
          __m256 det=_mm256_fmadd_ps(e1x,px,_mm256_fmadd_ps(e1y,py,_mm256_mul_ps(e1z,pz)));__m256 id=_mm256_div_ps(_mm256_set1_ps(1),det);
          __m256 sx=_mm256_sub_ps(ox,L(T.v0[0])),sy=_mm256_sub_ps(oy,L(T.v0[1])),sz=_mm256_sub_ps(oz,L(T.v0[2]));
          __m256 u=_mm256_mul_ps(id,_mm256_fmadd_ps(sx,px,_mm256_fmadd_ps(sy,py,_mm256_mul_ps(sz,pz))));
          __m256 qx=_mm256_fmsub_ps(sy,e1z,_mm256_mul_ps(sz,e1y)),qy=_mm256_fmsub_ps(sz,e1x,_mm256_mul_ps(sx,e1z)),qz=_mm256_fmsub_ps(sx,e1y,_mm256_mul_ps(sy,e1x));
          __m256 v=_mm256_mul_ps(id,_mm256_fmadd_ps(dx,qx,_mm256_fmadd_ps(dy,qy,_mm256_mul_ps(dz,qz))));
          __m256 t=_mm256_mul_ps(id,_mm256_fmadd_ps(e2x,qx,_mm256_fmadd_ps(e2y,qy,_mm256_mul_ps(e2z,qz))));
          #undef L
          __m256 z=_mm256_setzero_ps();
          __m256 ok=_mm256_and_ps(_mm256_and_ps(_mm256_cmp_ps(u,z,_CMP_GE_OQ),_mm256_cmp_ps(v,z,_CMP_GE_OQ)),_mm256_and_ps(_mm256_cmp_ps(_mm256_add_ps(u,v),_mm256_set1_ps(1),_CMP_LE_OQ),_mm256_and_ps(_mm256_cmp_ps(t,tm,_CMP_GT_OQ),_mm256_cmp_ps(t,_mm256_set1_ps(h.t),_CMP_LT_OQ))));
          ok=_mm256_and_ps(ok,_mm256_cmp_ps(_mm256_mul_ps(det,det),_mm256_set1_ps(1e-30f),_CMP_GT_OQ));
          int k=_mm256_movemask_ps(ok)&((1<<n.cnt[i])-1);if(!k)continue;if(ANY)return true;
          alignas(32)float ta[8],ua[8],va[8];_mm256_store_ps(ta,t);_mm256_store_ps(ua,u);_mm256_store_ps(va,v);
          while(k){int q=__builtin_ctz(k);k&=k-1;if(ta[q]<h.t){h.t=ta[q];h.u=ua[q];h.v=va[q];h.tri=T.id[q];found=true;}}
        }else{E x={n.child[i],tt[i]};int j=sp++;while(j>s0&&st[j-1].t<x.t){st[j]=st[j-1];j--;}st[j]=x;}}}
    return found;}
};
