// Bauble impact: spherical Voronoi fracture of a thin glass shell, rigid-body shards with frictional
// contact, air-dragged gold glitter and glass dust, and a Verlet hanging cord. Units cm, s. z up.
#include "common.h"
const float R=4.f,TH=.032f,V0=262.f,G=981.f,DT=4e-5f; const float T0=-.075f,T1=.110f; // t=0 is first contact
struct Shard{V3 s;vector<V3> poly;float d;V3 c;float m;float J[6];float Ji[9];vector<V3> cp;float pr;V3 x,v,w;Q q;bool free=false;float rel;};
static void inv3(const float*a,float*o){// symmetric xx,yy,zz,xy,xz,yz
  double A=a[0],B=a[3],C=a[4],D=a[1],E=a[5],F=a[2];double det=A*(D*F-E*E)-B*(B*F-E*C)+C*(B*E-D*C);det=1/det;
  o[0]=(D*F-E*E)*det;o[1]=(C*E-B*F)*det;o[2]=(B*E-C*D)*det;o[3]=o[1];o[4]=(A*F-C*C)*det;o[5]=(B*C-A*E)*det;o[6]=o[2];o[7]=o[5];o[8]=(A*D-B*B)*det;}
int main(int c,char**a){string out=a[1];Rng r(20261225);
  // --- seeds: fine near the impact pole, coarse near the cap
  vector<Shard> S;for(int k=0;k<60000;k++){V3 p=r.dir();float th=acosf(-p.z);float rad=(.34f+1.55f*powf(th/PI,.8f))*r.r(.75f,1.2f);bool ok=true;for(auto&s:S)if(len(s.s-p)*R<rad){ok=false;break;}if(ok){Shard s;s.s=p;S.push_back(s);}}
  // --- cells: clip a tangent polygon by great-circle bisectors
  for(size_t i=0;i<S.size();i++){V3 n=S[i].s,t,b;basis(n,t,b);vector<V3> P;for(int k=0;k<24;k++){float f=2*PI*k/24;P.push_back(n+(t*cosf(f)+b*sinf(f))*1.4f);}
    for(size_t j=0;j<S.size();j++)if(j!=i&&dot(S[j].s,n)>-.5f){V3 m=S[i].s-S[j].s;vector<V3> Qv;for(size_t k=0;k<P.size();k++){V3 A=P[k],B=P[(k+1)%P.size()];float da=dot(A,m),db=dot(B,m);if(da>=0)Qv.push_back(A);if((da>=0)!=(db>=0))Qv.push_back(lerp(A,B,da/(da-db)));}P=Qv;if(P.size()<3)break;}
    for(auto&p:P)p=norm(p);S[i].poly=P;}
  // secondary cracks: split cells along random great circles into angular splinters
  {vector<Shard> Z;std::function<void(vector<V3>,float)> cut=[&](vector<V3> P,float pr){V3 c=0;for(auto&p:P)c+=p;c=norm(c);float mr=0;for(auto&p:P)mr=max(mr,len(p-c)*R);if(r.f()<pr&&mr>.34f&&P.size()>2){V3 a=P[r.next()%P.size()];V3 o=norm(c+r.dir()*(mr/R*.35f));V3 n=norm(cross(norm(a+r.dir()*(mr/R*.25f)),o));vector<V3> A,B;for(size_t k=0;k<P.size();k++){V3 p=P[k],q=P[(k+1)%P.size()];float d=dot(p,n),e=dot(q,n);(d>=0?A:B).push_back(p);if((d>=0)!=(e>=0)){V3 x=norm(lerp(p,q,d/(d-e)));A.push_back(x);B.push_back(x);}}if(A.size()>2&&B.size()>2){cut(A,pr*.62f);cut(B,pr*.62f);return;}}Shard s;s.s=c;s.poly=P;Z.push_back(s);};
    for(auto&s:S)cut(s.poly,.92f);S=Z;}
  FILE*f=fopen((out+"/shards.bin").c_str(),"wb");int n=S.size();
  // the cap (metal crown) is one extra rigid body, index n
  for(auto&s:S){V3 cen=0;for(auto&p:s.poly)cen+=p;cen=norm(cen);vector<V3> pts;vector<float> w;float A=0;int K=6;V3 com=0;
    for(size_t k=0;k<s.poly.size();k++){V3 p=s.poly[k],q=s.poly[(k+1)%s.poly.size()];for(int i=0;i<K;i++)for(int j=0;j<K;j++){float u=(i+.5f)/K,v=(j+.5f)/K;V3 x=norm(lerp(cen,lerp(p,q,v),u))*(R-TH/2);float ar=len(cross(p-cen,q-cen))*.5f*R*R*2*u/(K*K);pts.push_back(x);w.push_back(ar);A+=ar;com+=x*ar;}}
    com=com/A;s.c=com;s.m=A*TH*2.5f;float J[6]={};for(size_t k=0;k<pts.size();k++){V3 d=pts[k]-com;float m=w[k]*TH*2.5f;J[0]+=m*(d.y*d.y+d.z*d.z+TH*TH/12);J[1]+=m*(d.x*d.x+d.z*d.z+TH*TH/12);J[2]+=m*(d.x*d.x+d.y*d.y+TH*TH/12);J[3]-=m*d.x*d.y;J[4]-=m*d.x*d.z;J[5]-=m*d.y*d.z;}
    for(int k=0;k<6;k++){s.J[k]=J[k];}inv3(J,s.Ji);
    for(size_t k=0;k<s.poly.size();k++){V3 p=s.poly[k],q=s.poly[(k+1)%s.poly.size()];s.cp.push_back(p*R-com);s.cp.push_back(p*(R-TH)-com);if(len(p-q)*R>.6f)s.cp.push_back(norm(p+q)*R-com);}
    s.cp.push_back(cen*R-com);s.d=acosf(clampf(-s.s.z,-1,1))*R;s.pr=sqrtf(A/PI);}
  {Shard s;s.s=V3(0,0,1);s.c=V3(0,0,4.35f);s.m=.9f;for(int k=0;k<3;k++)s.J[k]=s.m*.22f;s.J[3]=s.J[4]=s.J[5]=0;inv3(s.J,s.Ji);for(int k=0;k<12;k++){float p=2*PI*k/12;s.cp.push_back({.72f*cosf(p),.72f*sinf(p),-.5f});s.cp.push_back({.5f*cosf(p),.5f*sinf(p),.4f});}s.cp.push_back({0,0,1.05f});s.cp.push_back({.3f,0,.8f});s.cp.push_back({-.3f,0,.8f});s.d=PI*R;s.pr=.5f;S.push_back(s);}
  int N=S.size();for(int i=0;i<N;i++)for(int j=0;j<i;j++){float d=len(S[i].c-S[j].c);float t=S[i].pr+S[j].pr;if(d<t){float k=d/t*.96f;S[i].pr=min(S[i].pr,S[i].pr*k);S[j].pr=min(S[j].pr,S[j].pr*k);}}
  fwrite(&n,4,1,f);for(int i=0;i<n;i++){int k=S[i].poly.size();fwrite(&k,4,1,f);fwrite(&S[i].c,12,1,f);fwrite(S[i].poly.data(),12,k,f);}fclose(f);
  // --- glitter + dust
  struct P{V3 x,v;float tau,rel;int kind;V3 ax;float w,size;};vector<P> D;
  for(int i=0;i<16000;i++){P p;p.kind=i<13500?0:1;do{p.x=V3(r.r(-1,1),r.r(-1,1),r.r(-1,1));}while(len(p.x)>.95f);if(p.kind==0){p.x.z=p.x.z*.75f-.22f;if(len(p.x)>.95f)p.x=p.x*(.9f/len(p.x));p.x=p.x*R;p.tau=.008f+.05f*powf(r.f(),2);p.size=r.r(.022f,.055f)*(r.f()<.06f?1.7f:1);}
    else{p.x=r.dir();p.x.z=-fabsf(p.x.z)*(r.f()<.7f?1:-1);p.x=norm(p.x)*(R-TH/2);p.tau=.12f+.3f*r.f();p.size=.02f+.075f*powf(r.f(),2.5f);}
    p.rel=1e9;p.v=0;p.ax=r.dir();p.w=r.g()*(p.kind?160:260);D.push_back(p);}
  // --- cord loop (Verlet), hangs from the cap ring
  const int NR=33;V3 rp[NR],ro[NR];auto cordRest=[&](int i){float u=i/(NR-1.f),p=2*PI*u;return V3(.62f*sinf(p)*(1-.25f*cosf(p)),.10f*sinf(2*p),5.35f+2.9f*(1-cosf(p))*.5f);};float seg[NR];
  float cz=R-V0*T0;for(int i=0;i<NR;i++){rp[i]=cordRest(i)+V3(0,0,cz);ro[i]=rp[i]+V3(0,0,V0*DT);}for(int i=0;i+1<NR;i++)seg[i]=len(rp[i+1]-rp[i]);
  for(auto&s:S){s.rel=max(0.f,(s.d-.2f)/7000.f);s.x=s.c+V3(0,0,cz);s.v={0,0,-V0};s.w=0;}
  FILE*fs=fopen((out+"/traj.bin").c_str(),"wb"),*fp=fopen((out+"/parts.bin").c_str(),"wb"),*fr=fopen((out+"/cord.bin").c_str(),"wb");
  int every=5,pe=10;int steps=(T1-T0)/DT;int nf=0,npf=0;int hdr[2]={0,N};float th[2]={T0,DT*every};fwrite(hdr,4,2,fs);fwrite(th,4,2,fs);
  int hp[2]={0,(int)D.size()};float tp[2]={T0,DT*pe};fwrite(hp,4,2,fp);fwrite(tp,4,2,fp);for(auto&p:D){float q[6]={(float)p.kind,p.size,p.ax.x,p.ax.y,p.ax.z,p.w};fwrite(q,4,6,fp);}
  V3 bc(0,0,cz);
  auto IiW=[&](Shard&s,V3 L){V3 l=rot(conj(s.q),L);const float*m=s.Ji;return rot(s.q,V3(m[0]*l.x+m[1]*l.y+m[2]*l.z,m[3]*l.x+m[4]*l.y+m[5]*l.z,m[6]*l.x+m[7]*l.y+m[8]*l.z));};
  for(int st=0;st<=steps;st++){float t=T0+st*DT;
    if(st%every==0){for(auto&s:S){fwrite(&s.x,12,1,fs);fwrite(&s.q,16,1,fs);}fwrite(rp,12,NR,fr);nf++;}
    if(st%pe==0){for(auto&p:D){V3 x=p.rel<1e8?p.x:p.x+bc;fwrite(&x,12,1,fp);}npf++;}
    bc.z-=V0*DT;
    #pragma omp parallel for schedule(static)
    for(int i=0;i<N;i++){Shard&s=S[i];if(!s.free){if(t>=s.rel){s.free=true;Rng q(i*7+3);V3 n=norm(s.c);float e=expf(-s.d/3.2f);float up=q.f()<.30f?q.r(120,470):q.r(0,120);float burst=q.r(70,250)+q.r(60,330)*e*q.f()*1.3f;V3 k=n;k.z=max(k.z,0.f)*.4f+.12f+.9f*e*q.f();s.v=V3(0,0,-V0*(.62f-.40f*e)+up*(.45f+.75f*e))+k*burst+q.dir()*q.r(8,40);if(i==N-1)s.v=V3(14,-6,-V0*.96f);float sz=max(.25f,s.pr*1.6f);s.w=q.dir()*(q.r(14,60)/sz*(i==N-1?.15f:1));}else{s.x.z-=V0*DT;continue;}}
      s.v.z-=G*DT;s.v=s.v*(1-DT*1.2f);
      for(int it=0;it<3;it++){for(auto&cp:s.cp){V3 q=rot(s.q,cp);float pen=-(s.x.z+q.z);if(pen<=0)continue;V3 vc=s.v+cross(s.w,q);float vn=vc.z;V3 nn(0,0,1);float bias=min(60.f,pen*1500.f);float target=vn<-25?-.33f*vn:0;target=max(target,bias);if(vn>=target)continue;V3 rn=cross(q,nn);float k=1/s.m+dot(cross(IiW(s,rn),q),nn);float j=(target-vn)/k;V3 J=nn*j;V3 vt=V3(vc.x,vc.y,0);float vl=len(vt);if(vl>1e-3f){V3 td=vt/vl;V3 rt=cross(q,td);float kt=1/s.m+dot(cross(IiW(s,rt),q),td);float jt=min(.32f*j,vl/kt);J-=td*jt;}s.v+=J/s.m;s.w+=IiW(s,cross(q,J));}}
      float wl=len(s.w);if(wl>420)s.w=s.w*(420/wl);}
    // shard-shard proxies
    if(t>0)for(int i=0;i<N;i++)if(S[i].free)for(int j=0;j<i;j++)if(S[j].free){V3 d=S[i].x-S[j].x;float rr=S[i].pr*.8f+S[j].pr*.8f;float l2=dot(d,d);if(l2>rr*rr||l2<1e-8f)continue;float l=sqrtf(l2);d=d/l;float vn=dot(S[i].v-S[j].v,d);if(vn>=0)continue;float mu=1/(1/S[i].m+1/S[j].m);V3 J=d*(-1.25f*vn*mu*.6f);S[i].v+=J/S[i].m;S[j].v-=J/S[j].m;}
    #pragma omp parallel for schedule(static)
    for(int i=0;i<N;i++){Shard&s=S[i];if(!s.free)continue;s.x+=s.v*DT;Q w{0,s.w.x*DT*.5f,s.w.y*DT*.5f,s.w.z*DT*.5f};Q d=w*s.q;s.q=qn({s.q.w+d.w,s.q.x+d.x,s.q.y+d.y,s.q.z+d.z});}
    #pragma omp parallel for schedule(static)
    for(size_t i=0;i<D.size();i++){P&p=D[i];if(p.rel>1e8f){float d=len(p.x-V3(0,0,-R));if(t<d/7000.f)continue;p.rel=t;p.x+=bc;Rng q(i*13+5);float e=expf(-d/4.f);V3 o=norm(p.x-V3(0,0,1.2f));p.v=V3(0,0,-V0*(.30f-.30f*e)+q.r(0,190))+o*(p.kind?q.r(20,340)*(.4f+e):q.r(60,640)*powf(q.f(),1.1f))+q.dir()*60;}
      V3 rel=p.x-V3(0,0,2.f);float rl=len(rel)+.5f;V3 u=rel*(260.f*expf(-t/.010f)*4.f/(rl*rl+8));u+=V3(noise(p.x*.35f+V3(0,0,t*8)),noise(p.x*.35f+V3(31,0,t*8)),noise(p.x*.35f+V3(0,57,t*8))+.25f)*38.f;
      p.v+=((u-p.v)*(1/p.tau)-V3(0,0,G))*DT;p.x+=p.v*DT;if(p.x.z<p.size*.4f){p.x.z=p.size*.4f;if(p.v.z<0){p.v.z*=-(p.kind?.42f:.22f);p.v.x*=.8f;p.v.y*=.8f;}}}
    // cord
    {Shard&cp=S[N-1];V3 A=cp.x+rot(cp.q,V3(0,0,1.0f));for(int i=0;i<NR;i++){V3 v=rp[i]-ro[i];v.z-=G*DT*DT;v=v*(1-DT*2);ro[i]=rp[i];rp[i]+=v;}for(int it=0;it<25;it++){rp[0]=A;rp[NR-1]=A;for(int i=0;i+1<NR;i++){V3 d=rp[i+1]-rp[i];float l=len(d);V3 k=d*((l-seg[i])/l*.5f);rp[i]+=k;rp[i+1]-=k;}for(int i=0;i+2<NR;i++){V3 d=rp[i+2]-rp[i];float l=len(d),m=seg[i]*1.9f;if(l<m){V3 k=d*((l-m)/l*.02f);rp[i]+=k;rp[i+2]-=k;}}for(int i=0;i<NR;i++)if(rp[i].z<.05f)rp[i].z=.05f;}}
  }
  rewind(fs);hdr[0]=nf;fwrite(hdr,4,2,fs);rewind(fp);hp[0]=npf;fwrite(hp,4,2,fp);fclose(fs);fclose(fp);fclose(fr);
  float mx=0,mz=0;for(auto&s:S){mx=max(mx,hypotf(s.x.x,s.x.y));mz=max(mz,s.x.z);}printf("shards %d  frames %d  spread %.1f  height %.1f\n",n,nf,mx,mz);}
