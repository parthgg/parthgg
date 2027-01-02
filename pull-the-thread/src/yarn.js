// A small yarn renderer: every thread is a camera-facing ribbon shaded as a twisted, fuzzy cylinder, with real cast shadows.
// Units are pixels at z = 0; x right, y up, origin in the middle of a 1920x1080 frame.
import * as T from 'three';
export const W=1920,H=1080;
export const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
export const hex=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)/255),mix=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t),lerp=(a,b,t)=>a+(b-a)*t,cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const ramp=(...s)=>{const c=s.map(hex);return t=>{t=cl(t)*(c.length-1);const i=Math.min(c.length-2,Math.floor(t));return mix(c[i],c[i+1],t-i)}};
// smooth curve through points, evenly resampled
export function curve(P,step=5,closed=false){const c=new T.CatmullRomCurve3(P.map(p=>new T.Vector3(p[0],p[1],p[2]||0)),closed,'centripetal');c.arcLengthDivisions=P.length*24;const n=Math.max(2,Math.round(c.getLength()/step));return c.getSpacedPoints(n).map(p=>[p.x,p.y,p.z])}
const NOISE=`float h1(float n){return fract(sin(n)*43758.5453);}float h2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}`;
const SHADOW=`uniform sampler2D sh;uniform mat4 lm;uniform vec3 L;uniform vec2 shPx;uniform float jit,bs;
float occ(vec3 p,float r,float bias){vec4 q=lm*vec4(p,1.);vec2 uv=q.xy*.5+.5;float d=dot(p,L),a=h2(gl_FragCoord.xy+jit*17.)*6.283,o=0.;
for(int i=0;i<NS;i++){float k=(float(i)+.5)/float(NS),t=a+float(i)*2.39996;vec2 s=vec2(cos(t),sin(t))*sqrt(k)*r*shPx;float z=texture2D(sh,uv+s).r;o+=step(d+bias+bs+sqrt(k)*r*.55,z);}return o/float(NS);}`;
const RV=`attribute float side;attribute float rad;attribute vec3 col;attribute vec2 kind;uniform vec3 L;uniform float pass,now;
varying float v,l,r,vis;varying vec3 c,S,Tn,P;varying vec2 k;
#ifdef RAIL
uniform sampler2D rail;uniform vec3 ballC,shake;attribute vec4 rd;attribute vec4 rt;
vec3 at(float d){float i=clamp(d,0.,rd.z)/RSTEP+rd.y,f=floor(i);int a=int(f);vec3 p=mix(texelFetch(rail,ivec2(a%2048,a/2048),0).xyz,texelFetch(rail,ivec2((a+1)%2048,(a+1)/2048),0).xyz,i-f);return p+shake*smoothstep(620.,380.,distance(p.xy,ballC.xy));}
#else
attribute vec3 tangent3;attribute float len;attribute vec3 bd;
#endif
void main(){
#ifdef RAIL
float u=clamp((now-rt.z)/rt.w,0.,1.);u=u<.5?4.*u*u*u:1.-pow(-2.*u+2.,3.)*.5;float d=rd.x+u*rd.z;vis=max(rd.x/rd.w-(now-rt.x)/rt.y,d-rd.z+4.);vec3 p=at(d),t=normalize(at(d+6.)-at(d-6.)+vec3(1e-4,0.,0.));l=rd.x;float ms=1.;
#else
vec3 p=position,t=tangent3;l=len;vis=bd.x-(now-bd.y)/bd.z;float ms=length(modelMatrix[0].xyz);
#endif
vec3 wp=(modelMatrix*vec4(p,1.)).xyz;t=normalize(mat3(modelMatrix)*t);vec3 V=pass>.5?L:normalize(cameraPosition-wp);vec3 s=cross(t,V);float m=length(s);s=m>1e-4?s/m:vec3(1,0,0);
r=rad*ms;float w=kind.x>.5?1.:1.+max(.3,min(.6,4.2/r));v=side*w;c=col;S=s;Tn=t;k=kind;P=wp+s*side*w*r;gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);
#ifndef RAIL
if(now<bd.y)gl_Position=vec4(9.,9.,9.,1.);
#endif
}`;
const RF=`precision highp float;varying float v,l,r,vis;varying vec3 c,S,Tn,P;varying vec2 k;uniform float pass;${NOISE}${SHADOW}
void main(){if(vis>0.)discard;float a=abs(v);if(pass>.5){if(a>1.)discard;gl_FragColor=vec4(dot(P,L),0,0,1);return;}
vec3 V=normalize(cameraPosition-P),F=normalize(cross(S,Tn));if(dot(F,V)<0.)F=-F;vec3 Hv=normalize(L+V);
if(k.x>1.5){gl_FragColor=vec4(c,1.);return;}
if(k.x>.5){vec3 N=normalize(S*v+F*sqrt(max(0.,1.-v*v)));float d=dot(N,L);vec3 R=reflect(-V,N);float e=smoothstep(-.2,.9,R.y)*.55+smoothstep(.55,.6,R.x+R.y*.4)*.5+.16;float s=occ(P+N*2.,5.,3.);gl_FragColor=vec4(c*(e+.35*max(d,0.))*(1.-.5*s)+pow(max(dot(N,Hv),0.),90.)*1.1,1.);return;}
float x=l/r,hw=max(.3,min(.6,4.2/r));
if(a>1.){float q=(a-1.)/hw,sd=sign(v)*17.;float f=vn(vec2(l*.62+(a-1.)*r*.8,k.y*91.+sd+q*.8))*.6+vn(vec2(l*1.35-(a-1.)*r*1.3,k.y*37.+sd+q))*.5;if(f<.50+q*.50)discard;}
float vv=clamp(v,-1.,1.);float an=asin(vv);vec3 N=normalize(S*vv+F*sqrt(max(.0,1.-vv*vv)));
float ph=x*.42+an*.52+k.y*7.;float s=fract(ph);float g=sin(3.14159*s);vec3 pd=normalize(Tn*.8+S*.6);
N=normalize(N+pd*(s-.5)*-.62);
float fib=vn(vec2((ph*9.)+x*.0,x*1.1+an*1.5))*.6+vn(vec2(ph*23.,x*2.3))*.4;
float shn=occ(P+F*r*.5,4.+r*.25,r*.55+1.),shs=occ(P+F*r*.4,34.,r*.8+3.);
float df=clamp(dot(N,L)*.62+.42,0.,1.);float sp=pow(max(0.,sqrt(max(0.,1.-pow(dot(normalize(pd+N*.15),Hv),2.)))),26.)*max(0.,dot(N,Hv));
float ao=mix(.70,1.,pow(g,.6))*mix(.72,1.,sqrt(max(0.,1.-vv*vv)));
vec3 b=c*(.76+.42*fib);vec3 o=b*(df*1.08*ao+.14);vec3 dk=mix(c*c,c,.45);o=mix(o,dk*ao*.62*(.8+.35*fib),clamp(.62*shn*(1.-.3*shs)+.44*shs,0.,1.));o+=mix(c,vec3(1.,.95,.86),.55)*sp*.13*(1.-shn)*g;
// light bleeding through the fuzz at the edge
o+=c*pow(min(a,1.3)/1.3,4.)*.14*(1.-shs);gl_FragColor=vec4(o,1.);}`;
const CV=`varying vec2 u;varying vec3 P;varying vec2 q;void main(){u=uv;q=position.xy;vec4 w=modelMatrix*vec4(position,1.);P=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`;
const CF=`precision highp float;varying vec2 u;varying vec3 P;varying vec2 q;uniform float pass,hasMap,per,amp;uniform sampler2D map;uniform vec3 ra[10],rb[10];uniform float rx[10];uniform vec2 mpx,res;${NOISE}${SHADOW}
void main(){vec4 m=vec4(1);if(hasMap>.5){m=texture2D(map,u);if(m.a<.5)discard;}if(pass>.5){gl_FragColor=vec4(dot(P,L),0,0,1);return;}
vec3 b;if(hasMap>.5)b=m.rgb/m.a;else{vec3 A=ra[0],B=rb[0];for(int i=1;i<10;i++){float k=smoothstep(rx[i-1],rx[i],P.x);A=mix(A,ra[i],k);B=mix(B,rb[i],k);}b=mix(B,A,smoothstep(-700.,700.,P.y));}
vec2 wob=vec2(vn(q*.012),vn(q*.012+9.))*3.;vec2 g=(q+wob)/per;vec2 i=floor(g),f=fract(g)-.5;float ov=mod(i.x+i.y,2.);
float al=ov>.5?f.x:f.y,ac=ov>.5?f.y:f.x;float slub=ov>.5?vn(vec2(i.y*.9,g.x*.09)):vn(vec2(i.x*.9+50.,g.y*.09));
vec3 N=normalize(vec3((ov>.5?vec2(al*.9,ac*1.7):vec2(ac*1.7,al*.9))*amp,1.));
float fold=vn(q*.0021+3.)+.5*vn(q*.0052);vec2 e=vec2(4.,0.);float fx=(vn((q+e.xy)*.0021+3.)+.5*vn((q+e.xy)*.0052)-fold),fy=(vn((q+e.yx)*.0021+3.)+.5*vn((q+e.yx)*.0052)-fold);N=normalize(N-vec3(fx,fy,0.)*(hasMap>.5?6.:16.));
float gap=smoothstep(.62,.36,max(abs(ac),abs(al)*.9));float d=clamp(dot(N,L)*.78+.56,0.,1.35);
float sn=occ(P,7.,1.2),ss=occ(P,52.,2.5);
vec3 o=b*d*mix(1.-.34*amp,1.,gap)*(.95+.10*slub);o+=b*(h2(floor(q*1.6))-.5)*.05;
vec3 shc=mix(vec3(1.),mix(b,vec3(dot(b,vec3(.33))),.25)*vec3(.80,.62,.72),.8);o*=mix(vec3(1.),shc*.82,clamp(.55*sn+.62*ss,0.,1.)*.86);
if(hasMap>.5){float h=texture2D(map,u+vec2(-2.4,2.4)*mpx).a,w=texture2D(map,u+vec2(2.6,-2.6)*mpx).a;o*=mix(1.13,1.,smoothstep(.4,.9,h));o*=mix(.80,1.,smoothstep(.4,.9,w));}
vec2 z=gl_FragCoord.xy/res-.5;o*=1.07-.24*dot(z,z);
gl_FragColor=vec4(o,1.);}`;
const DISC_V=`attribute vec2 off;attribute vec3 col;attribute vec3 dat;uniform vec3 L;uniform float now;varying vec2 q;varying vec3 P,c;varying float lit;void main(){float u=clamp((now-dat.x)/.55,0.,1.);lit=smoothstep(0.,.45,u);float sc=1.+.42*sin(3.14159*u)*(1.-u*.5);q=position.xy*2.;float a=dat.y,cs=cos(a),sn=sin(a);vec2 p=mat2(cs,sn,-sn,cs)*position.xy*dat.z*sc;P=vec3(off+p,9.+26.*sin(3.14159*u));c=col;gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);}`;
const DISC_F=`precision highp float;varying vec2 q;varying vec3 P,c;varying float lit;uniform float pass;uniform vec2 res;${NOISE}${SHADOW}
void main(){float d=length(q);if(d>1.)discard;if(pass>.5){gl_FragColor=vec4(dot(P,L),0,0,1);return;}
vec2 e=vec2(abs(q.x)-.27,q.y-.20);float eye=length(e);float mc=mix(-.24,-.20-.20*(1.-q.x*q.x*4.2),lit);float mouth=max(abs(q.y-mc)-mix(.045,.07,lit),abs(q.x)-mix(.2,.43,lit));
vec2 n=d>1e-3?q/d:vec2(0.);float rim=smoothstep(.70,.80,d)*1.2-smoothstep(.86,1.,d)*3.-smoothstep(.62,.74,d)*(1.-smoothstep(.74,.82,d))*1.9;vec3 N=normalize(vec3(n*-rim*.55,1.));vec3 V=normalize(cameraPosition-P),H=normalize(L+V);
vec3 b=mix(vec3(.90,.83,.74),c,lit);b*=.96+.08*vn(q*3.+P.xy*.01);float df=clamp(dot(N,L)*.8+.42,0.,1.4);vec3 o=b*df+pow(max(dot(N,H),0.),60.)*.35;
o=mix(o,b*.30,smoothstep(.135,.105,eye));o+=.5*smoothstep(.05,.03,length(e-vec2(-.03,.035)))*lit;o=mix(o,mix(b*.55,vec3(.23,.09,.22),lit),smoothstep(.02,-.01,mouth));
o*=1.-.28*occ(P,26.,4.);vec2 z=gl_FragCoord.xy/res-.5;o*=1.14-.24*dot(z,z);gl_FragColor=vec4(o,1.);}`;
export class Stage{
  constructor(ss=1,ns=8){this.ss=ss;this.R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});this.R.setPixelRatio(1);this.R.setSize(W*ss,H*ss,false);this.R.outputColorSpace=T.LinearSRGBColorSpace;this.R.autoClear=false;this.ns=ns;
    this.cam=new T.PerspectiveCamera(30,W/H,20,20000);this.D=H/2/Math.tan(Math.PI/12);
    this.L=new T.Vector3(-.50,.62,.86).normalize();this.lc=new T.OrthographicCamera(-1500,1500,1000,-1000,10,16000);this.lc.up.set(0,1,0);
    const sw=2400,sh=1600;this.sw=sw;this.rt=new T.WebGLRenderTarget(sw,sh,{type:T.FloatType,format:T.RedFormat,minFilter:T.NearestFilter,magFilter:T.NearestFilter});
    this.u={sh:{value:null},lm:{value:new T.Matrix4()},L:{value:this.L},shPx:{value:new T.Vector2()},pass:{value:0},jit:{value:0},bs:{value:0},res:{value:new T.Vector2(W*ss,H*ss)},now:{value:0}};
    this.rm=this.mat();this.s=new T.Scene;this.g=this.s;this.th=[]}
  mat(extra={},def={}){return new T.ShaderMaterial({vertexShader:RV,fragmentShader:RF,uniforms:{...this.u,...extra},defines:{NS:this.ns,...def},side:T.DoubleSide})}
  group(x=0,y=0,z=0){const g=new T.Group;g.position.set(x,y,z);this.s.add(g);this.g=g;return g}
  // born/dur: when the thread is sewn and how long it takes; arc: reveal by distance instead (see hero thread)
  thread(pts,r,col,o={}){this.th.push({pts,r,col,kind:o.kind||0,seed:o.seed??this.th.length*.6180339%1,born:o.born??this.born??-99,dur:o.dur||.09,arc:o.arc});return this}
  geo(){let n=0,m=0;for(const t of this.th){n+=t.pts.length*2;m+=(t.pts.length-1)*6}const p=new Float32Array(n*3),tg=new Float32Array(n*3),sd=new Float32Array(n),ln=new Float32Array(n),rd=new Float32Array(n),cc=new Float32Array(n*3),kd=new Float32Array(n*2),bd=new Float32Array(n*3),ix=new Uint32Array(m);let i=0,j=0;
    for(const t of this.th){const P=t.pts,N=P.length;let l=t.seed*400,arc=0;for(let a=0;a<N;a++){const A=P[a?a-1:0],B=P[a<N-1?a+1:a],q=P[a];let tx=B[0]-A[0],ty=B[1]-A[1],tz=B[2]-A[2];const d=Math.sqrt(tx*tx+ty*ty+tz*tz)||1;if(a){const e=Math.hypot(q[0]-A[0],q[1]-A[1],q[2]-A[2]);l+=e;arc+=e}const u=a/(N-1),r=typeof t.r==='function'?t.r(u,q,arc):t.r,c=typeof t.col==='function'?t.col(u,q,arc):t.col;
      for(let s=-1;s<2;s+=2){p[i*3]=q[0];p[i*3+1]=q[1];p[i*3+2]=q[2];tg[i*3]=tx/d;tg[i*3+1]=ty/d;tg[i*3+2]=tz/d;sd[i]=s;ln[i]=l;rd[i]=r;cc[i*3]=c[0];cc[i*3+1]=c[1];cc[i*3+2]=c[2];kd[i*2]=t.kind;kd[i*2+1]=t.seed;bd[i*3]=t.arc?arc:u;bd[i*3+1]=t.arc?-1:t.born;bd[i*3+2]=t.arc?1:t.dur;i++}
      if(a<N-1){const b=i-2;ix[j++]=b;ix[j++]=b+1;ix[j++]=b+2;ix[j++]=b+1;ix[j++]=b+3;ix[j++]=b+2}}}
    const g=new T.BufferGeometry;const S=(k,a,n)=>g.setAttribute(k,new T.BufferAttribute(a,n));S('position',p,3);S('tangent3',tg,3);S('side',sd,1);S('len',ln,1);S('rad',rd,1);S('col',cc,3);S('kind',kd,2);S('bd',bd,3);g.setIndex(new T.BufferAttribute(ix,1));this.th=[];return g}
  flush(m=this.rm){if(!this.th.length)return;const M=new T.Mesh(this.geo(),m);M.frustumCulled=false;this.g.add(M);return M}
  // strands that slide along their own rails: [{rail:[[x,y,z]..],len,r,col,born,dur,t0,slide}]
  rails(L,step,ballC){let tot=0,n=0,m=0;for(const s of L){s.base=tot;tot+=s.rail.length+2;s.n=Math.ceil(s.len/step)+1;n+=s.n*2;m+=(s.n-1)*6}const h=Math.ceil(tot/2048),tx=new Float32Array(2048*h*4),sd=new Float32Array(n),rd=new Float32Array(n),cc=new Float32Array(n*3),kd=new Float32Array(n*2),a1=new Float32Array(n*4),a2=new Float32Array(n*4),ix=new Uint32Array(m);let i=0,j=0;
    L.forEach((s,si)=>{const e=s.rail.length;for(let a=0;a<e+2;a++){const q=s.rail[Math.min(a,e-1)];tx.set([q[0],q[1],q[2],1],(s.base+a)*4)}const total=(e-1)*step;for(let a=0;a<s.n;a++){const d=Math.min(a*step,s.len);const c=s.col(d/s.len);for(const S of[-1,1]){sd[i]=S;rd[i]=s.r;cc.set(c,i*3);kd[i*2+1]=si*.618%1;a1.set([d,s.base,total,s.len],i*4);a2.set([s.born,s.dur,s.t0,s.slide],i*4);i++}if(a<s.n-1){const b=i-2;ix.set([b,b+1,b+2,b+1,b+3,b+2],j);j+=6}}});
    const t=new T.DataTexture(tx,2048,h,T.RGBAFormat,T.FloatType);t.needsUpdate=true;const g=new T.BufferGeometry,S=(k,a,n)=>g.setAttribute(k,new T.BufferAttribute(a,n));S('position',new Float32Array(n*3),3);S('side',sd,1);S('rad',rd,1);S('col',cc,3);S('kind',kd,2);S('rd',a1,4);S('rt',a2,4);g.setIndex(new T.BufferAttribute(ix,1));const x={rail:{value:t},ballC:{value:new T.Vector3(...ballC)},shake:{value:new T.Vector3()}},M=new T.Mesh(g,this.mat(x,{RAIL:1,RSTEP:step.toFixed(2)}));M.frustumCulled=false;M.shake=x.shake.value;this.g.add(M);return M}
  cloth(w,h,z,o){const R=o.ramp||[[0,'#ffffff','#ffffff']],pad=Array.from({length:10},(_,i)=>R[Math.min(i,R.length-1)]),last=R[R.length-1][0];const m=new T.ShaderMaterial({vertexShader:CV,fragmentShader:CF,defines:{NS:this.ns},side:T.DoubleSide,uniforms:{...this.u,map:{value:null},hasMap:{value:0},per:{value:o.per||5},amp:{value:o.amp??.55},mpx:{value:new T.Vector2(1/w,1/h)},ra:{value:pad.map(p=>new T.Vector3(...hex(p[1])))},rb:{value:pad.map(p=>new T.Vector3(...hex(p[2])))},rx:{value:pad.map((p,i)=>i<R.length?p[0]:last+i*10)}}});
    if(o.map){const t=new T.CanvasTexture(o.map);t.colorSpace=T.NoColorSpace;t.premultiplyAlpha=true;t.anisotropy=8;m.uniforms.map.value=t;m.uniforms.hasMap.value=1}
    const M=new T.Mesh(new T.PlaneGeometry(w,h),m);M.position.set(o.x||0,o.y||0,z);M.rotation.z=o.rot||0;this.g.add(M);return M}
  // sewing buttons: [{x,y,c,t,a,s}]
  discs(L){const n=L.length,g=new T.InstancedBufferGeometry,q=new T.PlaneGeometry(1,1);g.index=q.index;g.setAttribute('position',q.attributes.position);g.instanceCount=n;const I=(k,f,z)=>g.setAttribute(k,new T.InstancedBufferAttribute(new Float32Array(L.flatMap(f)),z));I('off',d=>[d.x,d.y],2);I('col',d=>d.c,3);I('dat',d=>[d.t,d.a,d.s],3);const M=new T.Mesh(g,new T.ShaderMaterial({vertexShader:DISC_V,fragmentShader:DISC_F,uniforms:this.u,defines:{NS:this.ns},side:T.DoubleSide}));M.frustumCulled=false;this.g.add(M);return M}
  // view: target x,y; zoom = screen px per unit; roll; pitch leans the camera back over the cloth
  view(x,y,zoom,roll=0,pitch=0,jx=0,jy=0){const d=this.D/zoom,c=this.cam;c.position.set(x+Math.sin(roll)*Math.sin(pitch)*d,y-Math.cos(roll)*Math.sin(pitch)*d,Math.cos(pitch)*d);c.up.set(-Math.sin(roll),Math.cos(roll),0);c.lookAt(x,y,0);c.setViewOffset(W,H,jx,jy,W,H);c.updateMatrixWorld();
    const k=(.86+1.1*Math.abs(Math.sin(pitch)))/zoom,l=this.lc;l.left=-1180*k;l.right=1180*k;l.top=787*k;l.bottom=-787*k;l.near=10;l.far=12000;l.position.set(x,y,0).addScaledVector(this.L,5000);l.lookAt(x,y,0);l.updateProjectionMatrix();l.updateMatrixWorld();this.u.lm.value.multiplyMatrices(l.projectionMatrix,l.matrixWorldInverse);this.u.shPx.value.set(1/(2360*k),1/(1574*k));this.u.bs.value=Math.max(0,2360*k/this.sw-.75)*1.1}
  project(x,y,z){const v=new T.Vector3(x,y,z).project(this.cam);return[(v.x+1)/2*W,(1-v.y)/2*H]}
  render(){const R=this.R,gl=R.getContext();this.u.pass.value=1;this.u.sh.value=null;R.setRenderTarget(this.rt);R.state.buffers.depth.setMask(true);R.state.buffers.color.setMask(true);R.clear();gl.clearBufferfv(gl.COLOR,0,new Float32Array([-1e5,0,0,1]));R.render(this.s,this.lc);
    this.u.sh.value=this.rt.texture;this.u.pass.value=0;R.setRenderTarget(null);R.clear();R.render(this.s,this.cam);return R.domElement}
}
// ---- sewing ----
export const mask=(w,h,draw)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d',{willReadFrequently:true});draw(g);return c};
// satin stitch: fill a drawn shape with side by side threads. draw(g) paints opaque on a w*h canvas whose top left sits at x,y
export function satin(st,w,h,x,y,draw,o){const{ang=-.32,gap=3.1,z=2,lift=5,col}=o,c=mask(w,h,draw),d=c.getContext('2d').getImageData(0,0,w,h).data,on=(a,b)=>a>=0&&b>=0&&a<w&&b<h&&d[((b|0)*w+(a|0))*4+3]>127,ca=Math.cos(ang),sa=Math.sin(ang),D=Math.hypot(w,h)/2,R=rng(o.seed||7),r=o.r||gap*.66;
  for(let v=-D;v<D;v+=gap){let s=null;for(let u=-D;u<=D;u+=.5){const a=w/2+u*ca-v*sa,b=h/2+u*sa+v*ca,q=on(a,b);if(q&&s===null)s=u;if(!q&&s!==null){const e=u,L=e-s;if(L>2.2){const parts=Math.max(1,Math.round(L/(o.max||120))),sh=R();for(let k=0;k<parts;k++){let u0=s+L*k/parts,u1=s+L*(k+1)/parts;if(parts>1){const j=((v/gap|0)%3-1)*L/parts*.22;if(k>0)u0+=j;if(k<parts-1)u1+=j}u0-=.6+R()*.9;u1+=.6+R()*.9;const n=Math.max(4,Math.min(9,Math.round((u1-u0)/7))),P=[];for(let i=0;i<=n;i++){const t=i/n,U=lerp(u0,u1,t);P.push([x+w/2+U*ca-v*sa,y-(h/2+U*sa+v*ca),z+lift*Math.pow(Math.sin(Math.PI*t),.55)+sh*.5])}const fx=(w/2+((u0+u1)/2)*ca-v*sa)/w,q=typeof col==='function'?col(fx,(h/2+((u0+u1)/2)*sa+v*ca)/h):col,f=.94+.12*R();st.thread(P,r,q.map(c=>c*f),o.born?{born:lerp(o.born[0],o.born[1],cl(fx)),dur:.1}:{})}}s=null}}}}
export const textW=(t,font)=>{const g=mask(8,8,()=>{}).getContext('2d');g.font=font;return g.measureText(t).width};
// stitched words; x,y = left end of the baseline
export function words(st,t,x,y,size,o){const font=`${o.wt||800} ${size}px ${o.fam||'Bricolage'}`,w=Math.ceil(textW(t,font)+size*.3),h=Math.ceil(size*1.4);satin(st,w,h,x-size*.1,y+size,g=>{g.font=font;g.letterSpacing=(o.ls||0)+'px';g.fillText(t,size*.1,size)},o);return w-size*.3}
// running stitch along a path
export function running(st,P,o){const{len=15,gap=8,r=2.4,z=1,col}=o;let acc=0,on=true,cur=[P[0]],at=0;const N=P.length;const step=(q)=>{const n=cur.length;if(n>2)st.thread(cur.map((p,i)=>[p[0],p[1],(p[2]||0)+z-1.2+ (r*1.3+1.2)*Math.pow(Math.sin(Math.PI*i/(n-1)),.5)]),r,typeof col==='function'?col(cur[0]):col,o.born?{born:typeof o.born==='function'?o.born(cur[0],at/N):lerp(o.born[0],o.born[1],at/N),dur:.07}:{})};
  for(let i=1;i<P.length;i++){acc+=Math.hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]);if(on)cur.push(P[i]);if(acc>(on?len:gap)){if(on)step();on=!on;acc=0;at=i;cur=[P[i]]}}}
export const rrect=(x,y,w,h,r,step=2)=>{const P=[],arc=(cx,cy,a)=>{for(let i=0;i<=8;i++){const t=a+i/8*Math.PI/2;P.push([cx+r*Math.cos(t),cy+r*Math.sin(t),0])}};arc(x+w-r,y+h-r,0);arc(x+r,y+h-r,Math.PI/2);arc(x+r,y+r,Math.PI);arc(x+w-r,y+r,Math.PI*1.5);P.push(P[0]);const O=[];for(let i=1;i<P.length;i++){const a=P[i-1],b=P[i],n=Math.max(1,Math.round(Math.hypot(b[0]-a[0],b[1]-a[1])/step));for(let k=0;k<n;k++)O.push([lerp(a[0],b[0],k/n),lerp(a[1],b[1],k/n),0])}O.push(P[0]);return O};
export function needle(st,x,y,z,a,L=300,o={}){const c=Math.cos(a),s=Math.sin(a),e=o.pitch||0,R=o.r||8,col=hex(o.col||'#F0C071'),at=t=>[x+c*L*t,y+s*L*t,z+e*t];st.thread(Array.from({length:26},(_,i)=>at(i/25)),t=>t<.06?R*(.55+.45*t/.06):t<.16?R*1.12:R*Math.pow(1-(t-.16)/.84,.62)+.5,col,{kind:1});st.thread([at(.045),at(.075),at(.105),at(.135)].map(p=>[p[0],p[1],p[2]+R*1.05]),u=>R*.42*Math.pow(Math.sin(Math.PI*cl(u,.08,.92)),.4),[.16,.09,.08],{kind:2});return at(.09)}
