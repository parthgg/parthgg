// Shipped: a truck carries the order across a small 3D map, from the supplier to the pin.
import * as T from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {W,H,C,cl,lerp,seg,outE,out3,io,rng,canvas,sans,mono,txt,rr,mesh,clock,ramp,mixAt,HOT,back} from './core.js';
const GW=84,GH=58,PX=96,K={};let R;
const lin=c=>new T.Color().setRGB(...c.map(v=>v/255),T.SRGBColorSpace);
const route=new T.CatmullRomCurve3([[-20,-2.5],[-15,-2.5],[-10.5,-3.4],[-7.6,-7],[-3.6,-8.4],[.2,-6.6],[3.4,-3],[7.4,-1.8],[11.2,-3],[13.4,-6.4],[17,-7.6],[20,-7.6]].map(([x,z])=>new T.Vector3(x,0,z)),false,'centripetal');
const river=new T.CatmullRomCurve3([[-4,-32],[-1,-18],[3.6,-10],[1.2,-3.4],[3.2,4],[9,11],[8,32]].map(([x,z])=>new T.Vector3(x,0,z)),false,'centripetal');
const smp=(c,n)=>c.getSpacedPoints(n),RP=smp(route,260),VP=smp(river,160);
const near=(P,x,z)=>{let m=99;for(const p of P)m=Math.min(m,Math.hypot(p.x-x,p.z-z));return m};
const END=4.05;const prog=s=>{const u=cl(s/END);return .012+.908*(u*u*(3-2*u)*.75+u*.25*(u<.15?u/.15:1)*(u>.85?1:1))};
export function initTruck(renderer,env){R=renderer;const s=K.s=new T.Scene();s.environment=env;s.environmentIntensity=.55;K.c=new T.PerspectiveCamera(30,W/H,.1,300);
  K.bg=new T.CanvasTexture(canvas(384,216)[0]);K.bg.colorSpace=T.SRGBColorSpace;K.bg.generateMipmaps=false;K.bg.minFilter=T.LinearFilter;
  // ground: painted once as a map
  const[c,g]=canvas(GW*PX,GH*PX);g.scale(PX,PX);g.translate(GW/2,GH/2);
  const q=g.createLinearGradient(-30,-20,30,20);q.addColorStop(0,'#C4D6FF');q.addColorStop(.45,'#DDD6FF');q.addColorStop(.75,'#FFD9DF');q.addColorStop(1,'#FFE0C4');g.fillStyle=q;g.fillRect(-GW/2,-GH/2,GW,GH);
  g.strokeStyle='rgba(255,255,255,.85)';g.lineWidth=.42;g.beginPath();for(let x=-42;x<=42;x+=4){g.moveTo(x,-29);g.lineTo(x,29)}for(let z=-28;z<=28;z+=4){g.moveTo(-42,z);g.lineTo(42,z)}g.stroke();
  const path=P=>{g.beginPath();P.forEach((p,i)=>i?g.lineTo(p.x,p.z):g.moveTo(p.x,p.z))};g.lineJoin=g.lineCap='round';
  const r0=rng(77);for(let i=0;i<9;i++){const x=(r0()-.5)*56,z=(r0()-.5)*36;if(near(RP,x,z)<4||near(VP,x,z)<4)continue;g.fillStyle=ramp(g,['#A6E8D4','#9AD2F2'],x-2,z-2,x+2,z+2);rr(g,Math.round((x-1.8)/4)*4+.25,Math.round((z-1.8)/4)*4+.25,3.5,3.5,.7);g.fill()}
  path(VP);g.strokeStyle='rgba(255,255,255,.75)';g.lineWidth=3.5;g.stroke();path(VP);g.strokeStyle=ramp(g,['#62C4FF','#6F8DFF','#A58BFF'],0,-28,0,28);g.lineWidth=3;g.stroke();
  path(RP);g.strokeStyle='rgba(70,70,190,.28)';g.lineWidth=2.35;g.stroke();path(RP);g.strokeStyle='#FFFFFF';g.lineWidth=2.1;g.stroke();path(RP);g.strokeStyle='#3A3F8C';g.lineWidth=1.8;g.stroke();
  path(RP);g.setLineDash([.5,.55]);g.lineCap='butt';g.strokeStyle='rgba(255,255,255,.75)';g.lineWidth=.07;g.stroke();g.setLineDash([]);
  const gt=new T.CanvasTexture(c);gt.colorSpace=T.SRGBColorSpace;gt.anisotropy=16;
  const FADE=`float fd=max(abs(vW.x)/40.,abs(vW.z)/27.);gl_FragColor.a*=1.-smoothstep(.72,.98,fd);`;
  const fade=m=>{m.transparent=true;m.onBeforeCompile=h=>{h.vertexShader=h.vertexShader.replace('void main() {','varying vec3 vW;varying float vH;void main() {vH=position.y+.5;').replace('#include <project_vertex>','#include <project_vertex>\nvec4 wq=vec4(position,1.);\n#ifdef USE_INSTANCING\nwq=instanceMatrix*wq;\n#endif\nvW=(modelMatrix*wq).xyz;');
    h.fragmentShader=h.fragmentShader.replace('void main() {','varying vec3 vW;varying float vH;void main() {').replace('#include <dithering_fragment>',FADE);if(m.userData.grad)h.fragmentShader=h.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\ndiffuseColor.rgb*=mix(vec3(.34,.33,.80),vec3(.60),vH);')};return m};
  const gr=new T.Mesh(new T.PlaneGeometry(GW,GH),fade(new T.MeshBasicMaterial({map:gt,toneMapped:false})));gr.rotation.x=-Math.PI/2;gr.renderOrder=-5;s.add(gr);
  const sh=new T.Mesh(new T.PlaneGeometry(GW,GH),new T.ShadowMaterial({color:0x2a2a9e,opacity:.34,transparent:true}));sh.rotation.x=-Math.PI/2;sh.position.y=.012;sh.receiveShadow=true;sh.renderOrder=-4;s.add(sh);
  // glowing route: what has been driven
  const n=RP.length,pos=[],u=[],ix=[];RP.forEach((p,i)=>{const a=RP[Math.max(0,i-1)],b=RP[Math.min(n-1,i+1)],dx=b.x-a.x,dz=b.z-a.z,l=Math.hypot(dx,dz),w=.9;for(const k of[-1,1]){pos.push(p.x-dz/l*w*k,.03,p.z+dx/l*w*k);u.push(i/(n-1),k)}if(i<n-1){const j=i*2;ix.push(j,j+1,j+2,j+1,j+3,j+2)}});
  const rg=new T.BufferGeometry();rg.setAttribute('position',new T.Float32BufferAttribute(pos,3));rg.setAttribute('uv',new T.Float32BufferAttribute(u,2));rg.setIndex(ix);
  K.tr=new T.ShaderMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,uniforms:{p:{value:0}},vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`varying vec2 v;uniform float p;vec3 hot(float u){u=clamp(u,0.,1.)*3.;vec3 A=vec3(.60,.27,1.),B=vec3(1.,.25,.48),D=vec3(1.,.44,.27),E=vec3(1.,.70,.28);return u<1.?mix(A,B,u):u<2.?mix(B,D,u-1.):mix(D,E,u-2.);}
    void main(){float e=smoothstep(1.,.9,abs(v.y)),on=smoothstep(p+.001,p-.001,v.x);float core=smoothstep(.0,1.,1.-abs(v.y));gl_FragColor=vec4(hot(v.x/max(p,.05))+core*.12,on*e*.96);}`});
  const tr=new T.Mesh(rg,K.tr);tr.renderOrder=-3;tr.frustumCulled=false;s.add(tr);
  // buildings
  const r=rng(9),cells=[];for(let bx=-42;bx<42;bx+=4)for(let bz=-28;bz<28;bz+=4)for(const[dx,dz]of[[1.15,1.15],[2.85,1.15],[1.15,2.85],[2.85,2.85]]){const x=bx+dx,z=bz+dz,dr=near(RP,x,z);if(dr<2.1||near(VP,x,z)<2.5||r()<.22)continue;const park=c.getContext('2d');const front=RP.some(p=>Math.abs(p.x-x)<3.4&&z>p.z&&z-p.z<9);const tall=front?.22+r()*.38:dr<4?.35+r()*.75:.5+Math.pow(r(),2)*2.6;cells.push({x,z,h:tall,w:1.05+r()*.4,d:1.05+r()*.4,k:r()})}
  const bm=new T.InstancedMesh(new T.BoxGeometry(1,1,1),fade(Object.assign(new T.MeshStandardMaterial({roughness:.55,toneMapped:false}),{userData:{grad:1}})),cells.length),M=new T.Matrix4();cells.forEach((b,i)=>{M.compose(new T.Vector3(b.x,b.h/2,b.z),new T.Quaternion(),new T.Vector3(b.w,b.h,b.d));bm.setMatrixAt(i,M);bm.setColorAt(i,lin(mixAt(['#B9D2FF','#D3C6FF','#FFC2D6','#FFDDB8'],cl(b.x/56+.5+(b.k-.5)*.35))))});bm.castShadow=bm.receiveShadow=true;bm.frustumCulled=false;s.add(bm);
  // trees along the road
  const trs=[];for(let i=6;i<n-6;i+=5)for(const k of[-1,1]){if(r()<.4)continue;const p=RP[i],a=RP[i-1],b=RP[i+1],l=Math.hypot(b.x-a.x,b.z-a.z),x=p.x-(b.z-a.z)/l*1.7*k,z=p.z+(b.x-a.x)/l*1.7*k;if(near(RP,x,z)<1.6||near(VP,x,z)<1.9)continue;trs.push([x,z,.15+r()*.12])}
  const tm=new T.InstancedMesh(new T.IcosahedronGeometry(1,1),new T.MeshStandardMaterial({roughness:.7,flatShading:true}),trs.length);trs.forEach(([x,z,q],i)=>{M.compose(new T.Vector3(x,q*1.15,z),new T.Quaternion(),new T.Vector3(q,q*1.25,q));tm.setMatrixAt(i,M);tm.setColorAt(i,lin(mixAt(['#5FD9B8','#58B9F0','#8F9BFF'],r())))});tm.castShadow=true;tm.frustumCulled=false;s.add(tm);
  // the two ends
  const box=(w,h,d,col,x,y,z,o=s,rad=.12)=>{const m=new T.Mesh(new RoundedBoxGeometry(w,h,d,4,rad),col instanceof T.Material?col:new T.MeshStandardMaterial({color:col,roughness:.4}));m.position.set(x,y,z);m.castShadow=m.receiveShadow=true;o.add(m);return m};
  box(4.6,1.7,2.6,0x4d5cf0,-20.4,.85,-5.6);box(4.8,.2,2.8,0xffffff,-20.4,1.78,-5.6);for(let i=0;i<3;i++)box(.95,1.05,.1,0xffc078,-21.8+i*1.4,.6,-4.3,s,.04);
  box(2.4,3.6,2.4,0x8a4bf0,20.6,1.8,-11.4);box(1.8,2.5,1.9,0xff6f91,18.3,1.25,-11.6);const win=new T.MeshStandardMaterial({color:0xfff0cf,emissive:0xffc46a,emissiveIntensity:.9});for(let i=0;i<4;i++)for(let j=0;j<3;j++)box(.42,.42,.06,win,19.9+j*.7,.7+i*.8,-10.18,s,.02);
  // truck. Front is +x.
  const t=K.t=new T.Group();s.add(t);K.b=new T.Group();t.add(K.b);
  const side=(f)=>{const[c,g]=canvas(1120,520);g.drawImage(mesh('hot',8.5),0,0,1120,520);f(g);const x=new T.CanvasTexture(c);x.colorSpace=T.SRGBColorSpace;x.anisotropy=8;return new T.MeshStandardMaterial({map:x,emissiveMap:x,emissive:0xffffff,emissiveIntensity:.5,color:0x9a9a9a,roughness:.35})};
  const plain=side(()=>{}),lab=side(g=>{txt(g,'Kestrel',70,290,sans(200,600),'#fff','left',-7);txt(g,'SUPPLIES',80,400,mono(66,600),'#fff','left',6)});
  const cargo=new T.Mesh(new T.BoxGeometry(2.24,1.1,1.02),[plain,plain,plain,plain,lab,lab]);cargo.position.set(-.5,.95,0);cargo.castShadow=true;K.b.add(cargo);
  const wht=new T.MeshPhysicalMaterial({color:0xffffff,roughness:.25,clearcoat:1}),dk=new T.MeshStandardMaterial({color:0x10143c,roughness:.3}),gl=new T.MeshPhysicalMaterial({color:0x1b2aa0,roughness:.06,clearcoat:1});
  box(3.1,.14,.8,dk,-.06,.34,0,K.b,.05);box(.86,.94,.98,wht,1.12,.82,0,K.b,.14);box(.34,.5,.96,wht,1.55,.6,0,K.b,.12);
  const ws=box(.08,.44,.84,gl,1.545,1.03,0,K.b,.03);ws.rotation.z=.12;for(const k of[-1,1]){box(.46,.36,.04,gl,1.16,1.03,k*.49,K.b,.015);const hl=box(.05,.13,.2,new T.MeshBasicMaterial({color:0xfff2c8,toneMapped:false}),1.73,.56,k*.32,K.b,.02);hl.castShadow=false;const tl=box(.04,.12,.14,new T.MeshBasicMaterial({color:0xff3f6a,toneMapped:false}),-1.64,.5,k*.38,K.b,.02);tl.castShadow=false}
  K.w=[];const wg=new T.CylinderGeometry(.27,.27,.2,28);wg.rotateX(Math.PI/2);const hg=new T.CylinderGeometry(.14,.14,.22,6);hg.rotateX(Math.PI/2);for(const x of[-1.15,-.52,1.2])for(const k of[-1,1]){const w=new T.Group();const a=new T.Mesh(wg,dk),b=new T.Mesh(hg,new T.MeshStandardMaterial({color:0xcfd6ff,roughness:.3,metalness:.4}));a.castShadow=true;w.add(a,b);w.position.set(x,.27,k*.43);t.add(w);K.w.push(w)}
  // headlight pools
  const[lc,lg]=canvas(256,128);const lq=lg.createRadialGradient(20,64,4,90,64,120);lq.addColorStop(0,'rgba(255,236,180,.9)');lq.addColorStop(1,'rgba(255,220,150,0)');lg.fillStyle=lq;lg.beginPath();lg.moveTo(0,50);lg.lineTo(256,0);lg.lineTo(256,128);lg.lineTo(0,78);lg.fill();const lt=new T.CanvasTexture(lc);lt.colorSpace=T.SRGBColorSpace;const lp=new T.Mesh(new T.PlaneGeometry(2.6,1.5),new T.MeshBasicMaterial({map:lt,transparent:true,depthWrite:false,toneMapped:false,opacity:.75}));lp.rotation.x=-Math.PI/2;lp.position.set(3.0,.045,0);t.add(lp);
  // pin
  K.pin=new T.Group();const pm=new T.MeshPhysicalMaterial({color:0xff3f6e,emissive:0xff3060,emissiveIntensity:.35,roughness:.25,clearcoat:1});const ph=new T.Mesh(new T.SphereGeometry(.78,40,30),pm);ph.position.y=2.5;const pc=new T.Mesh(new T.ConeGeometry(.66,1.9,40),pm);pc.rotation.x=Math.PI;pc.position.y=1.15;const pi=new T.Mesh(new T.SphereGeometry(.36,30,20),new T.MeshBasicMaterial({color:0xffffff,toneMapped:false}));pi.position.set(0,2.72,.55);ph.castShadow=pc.castShadow=true;K.pin.add(ph,pc,pi);K.pin.position.set(20.3,0,-7.5);s.add(K.pin);
  K.rings=[0,1].map(()=>{const m=new T.Mesh(new T.RingGeometry(.9,1,64),new T.MeshBasicMaterial({color:0xff3f6e,transparent:true,toneMapped:false,depthWrite:false}));m.rotation.x=-Math.PI/2;m.position.set(20.3,.05,-7.5);s.add(m);return m});
  const l=new T.DirectionalLight(0xfff3ea,2.9);l.position.set(-16,30,16);l.castShadow=true;l.shadow.mapSize.set(4096,4096);l.shadow.radius=4;l.shadow.bias=-.0005;Object.assign(l.shadow.camera,{left:-32,right:32,top:24,bottom:-24,near:1,far:80});s.add(l);s.add(new T.HemisphereLight(0xdfe6ff,0xffc9d6,1.1));
}
const V=new T.Vector3(),scr=(x,y,z)=>{V.set(x,y,z).project(K.c);return[(V.x+1)*W/2,(1-V.y)*H/2]};
// pose everything for s seconds into the shot; returns screen positions for the 2D layer
export function truckAt(s){
  const p=prog(Math.max(0,s)),P=route.getPointAt(p),D=route.getTangentAt(p),L=route.getLength();K.p=p;
  K.t.position.set(P.x,0,P.z);K.t.rotation.y=-Math.atan2(D.z,D.x);const v=seg(s,0,.5)*(1-seg(s,END-.5,END)),d2=route.getTangentAt(Math.min(1,p+.02)),turn=D.x*d2.z-D.z*d2.x;
  K.b.position.y=.018*Math.sin(s*21)*v+.05*Math.exp(-Math.max(0,s-.22)*9)*Math.sin((s-.22)*26)*(s>.22?-1:0);K.b.rotation.x=turn*.35;K.b.rotation.z=.035*(1-seg(s,.1,.9))*seg(s,0,.2)-.04*Math.sin(Math.PI*seg(s,END-.35,END+.25));K.w.forEach(w=>w.rotation.z=-p*L/.27);
  const a=io(seg(s,.35,2.1)),b=io(seg(s,1.9,4.15)),az=lerp(lerp(.62,-.42,a),0,b)+.02*s,el=lerp(lerp(.30,.50,a),.84,b),dist=lerp(lerp(10.5,15.5,a),51,b);
  const tx=lerp(P.x+.7,.2,b),ty=lerp(.9,0,b),tz=lerp(P.z,-2.2,b);K.c.position.set(tx+Math.sin(az)*Math.cos(el)*dist,ty+Math.sin(el)*dist,tz+Math.cos(az)*Math.cos(el)*dist);K.c.setViewOffset(W,H,-lerp(250,0,b),lerp(150,95,b),W,H);K.c.lookAt(tx,ty,tz);K.c.updateMatrixWorld();
  const at=seg(s,END-.35,END+.15),hop=back(out3(seg(s,1.6,2.3)),1.6)*(1+.22*Math.sin(Math.PI*at));K.pin.scale.setScalar(Math.max(.001,hop*1.15));K.pin.position.y=.5*Math.sin(Math.PI*at);
  K.rings.forEach((m,i)=>{const u=seg(s,END-.1+i*.18,END+.6+i*.18);m.scale.setScalar(1+outE(u)*4.5);m.material.opacity=u>0?(1-u)*.9:0});
  return{box:scr(P.x-D.x*.5,1.5,P.z-D.z*.5),pin:scr(20.3,4.9,-7.5),head:scr(20.3,3.1,-7.3),from:scr(-20.4,2.2,-5.6),s};
}
let last,cur;export function renderTruck(s){const done=s>=5.2;if(done&&last)return last;if(cur&&cur.s===s&&R.info.render.frame===cur.fr)return cur;const q=truckAt(Math.min(s,5.2));K.tr.uniforms.p.value=K.p-.02;if(K.at!==clock.t){K.at=clock.t;K.bg.image=mesh('dawn',clock.t);K.bg.needsUpdate=true;K.s.background=K.bg}
  R.render(K.s,K.c);const o=cur={...q,s,img:R.domElement,fr:R.info.render.frame};if(done){const[c,g]=canvas(W,H);g.drawImage(R.domElement,0,0);last={...o,img:c}}return last||o}
