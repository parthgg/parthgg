// Anisotropic-kernel surface field (Yu & Turk 2013). usage: surf in.bin out.f32 spacing voxel floorz
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <algorithm>
#include <omp.h>
using namespace std;
static void eig(double A[3][3],double V[3][3]){ // Jacobi
  for(int i=0;i<3;i++)for(int j=0;j<3;j++)V[i][j]=i==j;
  for(int s=0;s<8;s++)for(int p=0;p<2;p++)for(int q=p+1;q<3;q++){if(fabs(A[p][q])<1e-14)continue;
    double th=(A[q][q]-A[p][p])/(2*A[p][q]),t=(th<0?-1:1)/(fabs(th)+sqrt(th*th+1)),c=1/sqrt(t*t+1),s_=t*c;
    for(int k=0;k<3;k++){double a=A[k][p],b=A[k][q];A[k][p]=c*a-s_*b;A[k][q]=s_*a+c*b;}
    for(int k=0;k<3;k++){double a=A[p][k],b=A[q][k];A[p][k]=c*a-s_*b;A[q][k]=s_*a+c*b;}
    for(int k=0;k<3;k++){double a=V[k][p],b=V[k][q];V[k][p]=c*a-s_*b;V[k][q]=s_*a+c*b;}}}
int main(int ac,char**av){
  FILE*F=fopen(av[1],"rb");fseek(F,0,2);long n=ftell(F)/12;rewind(F);vector<float>x(3*n);if(fread(x.data(),12,n,F)!=(size_t)n)return 1;fclose(F);
  float s=atof(av[3]),h=atof(av[4]);float Rn=2.1f*s,H=1.75f*s;
  float lo[3]={1e9,1e9,1e9},hi[3]={-1e9,-1e9,-1e9};for(long p=0;p<n;p++)for(int d=0;d<3;d++){lo[d]=min(lo[d],x[3*p+d]);hi[d]=max(hi[d],x[3*p+d]);}
  int m[3];for(int d=0;d<3;d++){lo[d]-=3*s;m[d]=(hi[d]+3*s-lo[d])/Rn+1;}
  auto cid=[&](long p){long c=0;for(int d=0;d<3;d++)c=c*m[d]+min(m[d]-1,(int)((x[3*p+d]-lo[d])/Rn));return c;};
  vector<int> cs((long)m[0]*m[1]*m[2]+1,0);for(long p=0;p<n;p++)cs[cid(p)+1]++;for(size_t c=1;c<cs.size();c++)cs[c]+=cs[c-1];
  {vector<int>pos(cs.begin(),cs.end()-1);vector<float>y(3*n);for(long p=0;p<n;p++){int q=pos[cid(p)]++;for(int d=0;d<3;d++)y[3*q+d]=x[3*p+d];}x.swap(y);}
  int g[3];for(int d=0;d<3;d++)g[d]=(hi[d]+3*s-lo[d])/h+1;long G=(long)g[0]*g[1]*g[2];vector<float>f(G,0);
  const int full=36; const double iso=Rn*Rn/5;
  vector<float> cx(3*n),M(6*n),amp(n),ext(n);
  #pragma omp parallel for schedule(dynamic,4096)
  for(long p=0;p<n;p++){double mu[3]={0},C[3][3]={{0}},w=0;int cnt=0;int c[3];float*X=&x[3*p];
    for(int d=0;d<3;d++)c[d]=(X[d]-lo[d])/Rn;
    for(int i=max(0,c[0]-1);i<=min(m[0]-1,c[0]+1);i++)for(int j=max(0,c[1]-1);j<=min(m[1]-1,c[1]+1);j++){long a=((long)i*m[1]+j)*m[2];
      for(int q=cs[a+max(0,c[2]-1)];q<cs[a+min(m[2]-1,c[2]+1)+1];q++){double d[3]={x[3*q]-X[0],x[3*q+1]-X[1],x[3*q+2]-X[2]},r2=d[0]*d[0]+d[1]*d[1]+d[2]*d[2];if(r2>Rn*Rn)continue;
        double W=1;cnt++;w+=W;for(int e=0;e<3;e++){mu[e]+=W*d[e];for(int k=0;k<3;k++)C[e][k]+=W*d[e]*d[k];}}}
    for(int e=0;e<3;e++)mu[e]/=w;for(int e=0;e<3;e++)for(int k=0;k<3;k++)C[e][k]=C[e][k]/w-mu[e]*mu[k];
    double V[3][3],a[3];float sm=cnt>8?.85f:0;
    if(cnt>8){eig(C,V);for(int e=0;e<3;e++)a[e]=H*min(1.15,max(.42,sqrt(max(C[e][e],0.)/iso)));
      double lo_=min(a[0],min(a[1],a[2])),hi_=max(a[0],max(a[1],a[2]));if(lo_<.66*hi_)for(int e=0;e<3;e++)if(a[e]>.75*hi_)a[e]*=1.4;} // widen films in-plane
    else{for(int e=0;e<3;e++){a[e]=H*.62;for(int k=0;k<3;k++)V[e][k]=e==k;}}
    for(int e=0;e<3;e++)cx[3*p+e]=X[e]+sm*mu[e];
    double Q[3][3]={{0}};for(int i=0;i<3;i++)for(int j=0;j<3;j++)for(int e=0;e<3;e++)Q[i][j]+=V[i][e]*V[j][e]/(a[e]*a[e]);
    float*q=&M[6*p];q[0]=Q[0][0];q[1]=Q[1][1];q[2]=Q[2][2];q[3]=2*Q[0][1];q[4]=2*Q[0][2];q[5]=2*Q[1][2];
    ext[p]=max(a[0],max(a[1],a[2]));amp[p]=s*s*s*315./(64*M_PI)/(a[0]*a[1]*a[2]);}
  // splat, coloured slabs along x
  int B=ceil(2*(2.1f*s+1.65f*H)/h)+2,nb=g[0]/B+1;vector<vector<int>>bk(nb);for(long p=0;p<n;p++)bk[min(nb-1,max(0,(int)((cx[3*p]-lo[0])/h/B)))].push_back(p);
  for(int co=0;co<2;co++)
  #pragma omp parallel for schedule(dynamic)
  for(int b=co;b<nb;b+=2)for(int p:bk[b]){int l[3],u[3];float*X=&cx[3*p],*q=&M[6*p];
    for(int d=0;d<3;d++){l[d]=max(0,(int)ceil((X[d]-ext[p]-lo[d])/h));u[d]=min(g[d]-1,(int)((X[d]+ext[p]-lo[d])/h));}
    for(int i=l[0];i<=u[0];i++){float dx=lo[0]+i*h-X[0];for(int j=l[1];j<=u[1];j++){float dy=lo[1]+j*h-X[1];float*row=&f[((long)i*g[1]+j)*g[2]];
      float A=q[0]*dx*dx+q[1]*dy*dy+q[3]*dx*dy,Bz=q[4]*dx+q[5]*dy;
      for(int k=l[2];k<=u[2];k++){float dz=lo[2]+k*h-X[2],r=1-(A+Bz*dz+q[2]*dz*dz);if(r>0)row[k]+=amp[p]*r*r*r;}}}}
  F=fopen(av[2],"wb");fwrite(g,4,3,F);fwrite(lo,4,3,F);fwrite(&h,4,1,F);fwrite(f.data(),4,G,F);fclose(F);
}
