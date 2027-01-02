// The two real 3D scenes: the exploded card (into and out of the "o") and the budget city.
import * as T from 'three';
import opentype from 'opentype.js';
import {W,H,C,cl,lerp,seg,outE,out3,in3,io,io5,glide,sway,dive,rng,canvas,sans,mono,txt,rr,CARD,CAM,NUM,fragAt,cardBase,cardText,cardAmount,money,ramp,rgb,mixAt,mesh,paint,hold,clock,HOT,BTN} from './core.js';
import {initTruck} from './truck.js';import {initPanels} from './panels.js';
let R,env;const FOV=30,TAN=Math.tan(FOV/2*Math.PI/180),D0=5.4/TAN;
export const A={},B={};
const tex=(w,h,f,sc=2)=>{const[c,g]=canvas(w*sc,h*sc);g.scale(sc,sc);g.translate(w/2,h/2);f(g);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;t.generateMipmaps=true;return t};
const flat=(w,h,f,sc)=>{const m=new T.Mesh(new T.PlaneGeometry(w/100,h/100),new T.MeshBasicMaterial({map:tex(w,h,f,sc),transparent:true,toneMapped:false,depthWrite:false}));return m};
function roundShape(w,h,r){const s=new T.Shape(),x=-w/2,y=-h/2;s.moveTo(x+r,y);s.lineTo(x+w-r,y);s.quadraticCurveTo(x+w,y,x+w,y+r);s.lineTo(x+w,y+h-r);s.quadraticCurveTo(x+w,y+h,x+w-r,y+h);s.lineTo(x+r,y+h);s.quadraticCurveTo(x,y+h,x,y+h-r);s.lineTo(x,y+r);s.quadraticCurveTo(x,y,x+r,y);return s}
export async function init3D(){
  R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setSize(W,H,false);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.toneMapping=T.ACESFilmicToneMapping;R.toneMappingExposure=1.05;
  // studio: dark room with soft strip lights, for reflections
  const es=new T.Scene();es.background=new T.Color(0x08080a);const strip=(x,y,z,w,h,c,i)=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({color:new T.Color(c).multiplyScalar(i),side:T.DoubleSide}));m.position.set(x,y,z);m.lookAt(0,0,0);es.add(m)};
  strip(0,9,2,14,4,0xe8ecff,7);strip(-10,2,5,2,9,0x8fa8ff,8);strip(10,1,3,1.6,9,0xff9ac0,7);strip(0,-9,4,12,2,0xff5a50,3);strip(3,4,10,3,1,0xffffff,8);
  env=new T.PMREMGenerator(R).fromScene(es,.02).texture;
  const font=opentype.parse(await(await fetch('fonts/Geist-SemiBold.ttf')).arrayBuffer());
  initCard(font);initCity();initTruck(R,env);initPanels(R,env);
}
function initCard(font){
  const s=A.s=new T.Scene();s.environment=env;s.environmentIntensity=.75;A.c=new T.PerspectiveCamera(FOV,W/H,.004,200);
  // backdrop: paper outside the ripple, ink inside it (or the reverse on release)
  A.bg=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:{a:{value:0},k0:{value:0},r:{value:0},c:{value:new T.Vector2(.58,.35)},tm:{value:0}},
    vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,1.,1.);}',
    fragmentShader:`varying vec2 v;uniform float r,tm;uniform vec2 c;uniform sampler2D a,k0;vec3 hot(float u){u=clamp(u,0.,1.)*3.;vec3 A=vec3(1.,.70,.28),B=vec3(1.,.44,.27),D=vec3(1.,.25,.48),E=vec3(.60,.27,1.);return u<1.?mix(A,B,u):u<2.?mix(B,D,u-1.):mix(D,E,u-2.);}void main(){vec2 p=(v-c)*vec2(1.7778,1.);float d=length(p);vec3 P=texture2D(a,v).rgb,K=texture2D(k0,v).rgb,Q=hot(.5+.5*sin(atan(p.y,p.x)+.6));
      float e=smoothstep(r+.004,r-.004,d);vec3 k=K;vec3 o=mix(P,k,e);
      float w=exp(-pow((d-r)*18.,2.))*step(.001,r)*smoothstep(2.4,.2,r);o=mix(o,Q,w);
      for(int i=1;i<4;i++){float q=r-float(i)*.13;float l=smoothstep(.0045,.0,abs(d-q))*step(0.,q)*smoothstep(2.2,.4,r)*.5;o=mix(o,Q,l);}
      gl_FragColor=vec4(o,1.);}`}));A.bg.frustumCulled=false;A.bg.renderOrder=-10;s.add(A.bg);
  // card body
  const body=new T.ExtrudeGeometry(roundShape(CARD.w/100,CARD.h/100,.34),{depth:.1,bevelEnabled:true,bevelSize:.012,bevelThickness:.012,bevelSegments:2,curveSegments:16});body.translate(0,0,-.112);
  A.base=new T.Group();A.base.add(new T.Mesh(body,new T.MeshStandardMaterial({color:0xb9bdf0,roughness:.5})));const face=flat(CARD.w,CARD.h,g=>cardBase(g,0));face.position.z=.004;A.base.add(face);
  const sh=new T.Mesh(new T.ShapeGeometry(roundShape(7.58,4.78,.33),16),new T.ShadowMaterial({color:0x2a1f9e,opacity:.26,transparent:true}));sh.position.z=.008;sh.receiveShadow=true;A.base.add(sh);s.add(A.base);
  A.text=flat(CARD.w,CARD.h,g=>cardText(g,0));A.amt=flat(CARD.w,CARD.h,g=>cardAmount(g,0));A.chip=flat(420,150,g=>{g.fillStyle=C.white;rr(g,-210,-75,420,150,30);g.fill()});s.add(A.chip);A.chip.renderOrder=1;A.amt.renderOrder=2;s.add(A.text,A.amt);
  // thin glass panes that carry the lifted type
  const pane=()=>{const m=new T.Mesh(new T.ShapeGeometry(roundShape(7.6,4.8,.34),16),new T.MeshPhysicalMaterial({color:0xffffff,transparent:true,opacity:.0,roughness:.06,metalness:0,clearcoat:1,side:T.DoubleSide,depthWrite:false}));s.add(m);return m};A.p1=pane();A.p2=pane();
  // button and extruded letters
  const b=CARD.btn;const bg=new T.ExtrudeGeometry(roundShape(b.w/100-.06,b.h/100-.06,.26),{depth:.3,bevelEnabled:true,bevelSize:.03,bevelThickness:.05,bevelSegments:5,curveSegments:20});bg.translate(0,0,-.35);
  {const p=bg.attributes.position,uv=bg.attributes.uv;for(let i=0;i<p.count;i++)uv.setXY(i,cl(p.getX(i)/(b.w/100)+.5),cl(p.getY(i)/(b.h/100)+.5))}const bt=tex(b.w,b.h,g=>{g.fillStyle=ramp(g,BTN,-b.w/2,-b.h/2,b.w/2,b.h/2);g.fillRect(-b.w,-b.h,b.w*2,b.h*2)});
  A.btnM=new T.MeshPhysicalMaterial({map:bt,emissiveMap:bt,emissive:0xffffff,roughness:.3,clearcoat:.8,clearcoatRoughness:.1,toneMapped:false});A.btn=new T.Mesh(bg,A.btnM);A.btn.castShadow=A.btn.receiveShadow=true;s.add(A.btn);
  const size=CARD.label/100,tw=font.getAdvanceWidth('Approve',size);A.let=new T.Group();
  const white=A.white=new T.MeshPhysicalMaterial({color:0xffffff,roughness:.25,clearcoat:.6,clearcoatRoughness:.1,emissive:0xffffff,toneMapped:false});
  // the walls of the letters are a deep gradient, so the word stays crisp and the way through the o is lit
  const side=new T.ShaderMaterial({vertexShader:'varying vec3 p,n;void main(){p=position;n=normal;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`varying vec3 p,n;void main(){float u=clamp(p.y*2.6+.45,0.,1.),z=clamp(p.z/.12,0.,1.),l=.5+.5*dot(normalize(n),normalize(vec3(-.5,.8,.2)));vec3 a=mix(vec3(.14,.20,.78),vec3(.52,.18,.90),u),b=mix(vec3(.95,.24,.52),vec3(1.,.62,.36),u);vec3 c=mix(a,b,l*l*.85)*(.62+.38*z);gl_FragColor=vec4(c,1.);}`});
  font.getPaths('Approve',-tw/2,.15,size).forEach((p,i)=>{const sp=new T.ShapePath();for(const c of p.commands){if(c.type==='M')sp.moveTo(c.x,-c.y);else if(c.type==='L')sp.lineTo(c.x,-c.y);else if(c.type==='Q')sp.quadraticCurveTo(c.x1,-c.y1,c.x,-c.y);else if(c.type==='C')sp.bezierCurveTo(c.x1,-c.y1,c.x2,-c.y2,c.x,-c.y)}
    const shapes=sp.toShapes(font.outlinesFormat==='cff'),geo=new T.ExtrudeGeometry(shapes,{depth:.12,bevelEnabled:true,bevelSize:.0035,bevelThickness:.008,bevelSegments:3,curveSegments:24});const m=new T.Mesh(geo,[white,side]);m.castShadow=true;A.let.add(m);m.userData.i=i;
    if(i===4){const hs=new T.Shape(shapes[0].holes[0].getPoints(40));const hg=new T.ShapeGeometry(hs);hg.computeBoundingBox();const bb=hg.boundingBox;A.o=new T.Vector3((bb.min.x+bb.max.x)/2,(bb.min.y+bb.max.y)/2,0);
      A.portT=new T.CanvasTexture(canvas(W,H)[0]);A.portT.generateMipmaps=false;A.portT.minFilter=T.LinearFilter;
      A.port=new T.Mesh(hg,new T.ShaderMaterial({uniforms:{m:{value:A.portT},k:{value:1}},vertexShader:'void main(){gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`uniform sampler2D m;uniform float k;void main(){vec3 c=texture2D(m,gl_FragCoord.xy/vec2(${W}.,${H}.)).rgb;gl_FragColor=vec4(mix(vec3(1.,.28,.42),c,k),1.);}`}));A.port.position.z=.02;A.let.add(A.port)}});
  s.add(A.let);
  // frozen fragments of the 47
  const nt=new T.CanvasTexture(NUM.cv);nt.colorSpace=T.SRGBColorSpace;A.fr=NUM.fr.map(f=>{const g=new T.Group(),c=NUM.c/100;for(let k=0;k<5;k++){const p=new T.PlaneGeometry(c,c),uv=p.attributes.uv;for(let i=0;i<4;i++)uv.setXY(i,(f.x+uv.getX(i)*NUM.c)/NUM.w,1-(f.y+(1-uv.getY(i))*NUM.c)/NUM.h);
      const m=new T.Mesh(p,k===4?A.fm||(A.fm=new T.MeshStandardMaterial({map:nt,emissiveMap:nt,emissive:0xffffff,alphaTest:.5,side:T.DoubleSide,roughness:.35,metalness:.1,toneMapped:false})):A.fs||(A.fs=new T.MeshStandardMaterial({map:nt,emissiveMap:nt,emissive:0xffffff,alphaTest:.5,side:T.DoubleSide,roughness:.5,toneMapped:false})));m.position.z=-k*.045;g.add(m)}s.add(g);return g});
  const l=A.key=new T.DirectionalLight(0xeef1ff,2.4);l.position.set(-5,8,10);l.castShadow=true;l.shadow.mapSize.set(2048,2048);l.shadow.radius=6;l.shadow.bias=-.0004;Object.assign(l.shadow.camera,{left:-6,right:6,top:5,bottom:-5,near:1,far:30});s.add(l);
  A.rim=new T.PointLight(0xff4f8a,0,14,1.6);s.add(A.rim);A.blu=new T.PointLight(0x4f6bff,0,22,1.4);A.blu.position.set(-6,-3,5);s.add(A.blu);A.tP=new T.CanvasTexture(canvas(W,H)[0]);A.tN=new T.CanvasTexture(canvas(384,216)[0]);for(const x of[A.tP,A.tN]){x.generateMipmaps=false;x.minFilter=T.LinearFilter}A.bg.material.uniforms.a.value=A.tP;A.bg.material.uniforms.k0.value=A.tN;
}
export const grid=g=>{paint(g,'dawn');g.strokeStyle='rgba(40,48,160,.055)';g.lineWidth=1.5;g.beginPath();for(let x=0;x<=W;x+=96){g.moveTo(x,0);g.lineTo(x,H)}for(let y=12;y<=H;y+=96){g.moveTo(0,y);g.lineTo(W,y)}g.stroke()};
// ex: explode 0..1, rip: ripple radius, portal: 2D canvas seen through the o
export function renderCard(t,portal){
  const back=t>12,b=CARD.btn;let ex,az,el,dist,foc,px,py,rip,inv=0;const oz=[];
  if(!back){const u=io(seg(t,2.52,3.4)),v=seg(t,3.35,4.86),w=io(cl(v*1.25));ex=outE(seg(t,2.52,3.5));
    az=lerp(-.56*u-.05*seg(t,2.5,4),0,w);el=lerp(.24*u,0,w);const d1=lerp(D0/CAM.s,12.6,u);dist=d1*Math.pow(.07/d1,Math.pow(v,1.35));foc=lerp(u*.5,1,io(seg(t,3.0,3.9)));rip=glide(seg(t,2.46,3.5))*2.35;
  }else{const v=seg(t,17.5,18.96),e=1-Math.pow(1-v,2.1);ex=1-io(seg(t,18.15,18.93));const d1=D0/CAM.s;dist=.07*Math.pow(d1/.07,e);az=.62*Math.sin(Math.PI*seg(t,17.9,18.96))*1;el=.26*Math.sin(Math.PI*seg(t,17.9,18.96));foc=1-io(seg(t,18.0,18.95));rip=2.4}
  const press=back?1:glide(seg(t,2.46,2.62));
  A.base.position.z=-.85*ex;A.text.position.z=.012-.75*ex;A.amt.position.z=.03+.95*ex;A.chip.position.set(1.66,.3,.02+.93*ex);A.chip.material.opacity=ex;A.p1.position.z=.35*ex;A.p2.position.z=1.7*ex;A.p1.material.opacity=.05*ex;A.p2.visible=false;
  // type flips from ink to paper once its card falls away behind it
  A.text.visible=A.amt.visible=true;
  const bz=.05+.38*ex;A.btn.position.set(b.x/100,-b.y/100,bz);A.btn.scale.setScalar(1-.05*press);
  A.let.position.set(b.x/100,-b.y/100,bz+.13*ex);A.let.children.forEach(m=>{if(m.userData.i!=null)m.position.z=ex*.035*Math.sin(m.userData.i*1.7+t*1.5)*(m.userData.i===4?0:1)});A.let.scale.setScalar(1-.05*press);
  A.port.material.uniforms.k.value=back?1:seg(t,2.9,3.5);
  A.fr.forEach((g,i)=>{const f=NUM.fr[i],[x,y,r]=fragAt(f,2.5),q=ex;g.position.set(x/100*(1+.12*q),-y/100*(1+.1*q),-.3+f.z*3.2*q);g.rotation.set(q*(f.g-.5)*2.2+t*.04,q*(f.g*7%1-.5)*2.4+t*.05,-r)});
  A.fm.color.setScalar(ex*.9);A.fm.emissive.setScalar(lerp(1,.75,ex));A.fm.envMapIntensity=ex;A.fs.color.setScalar(ex*.5);A.fs.emissive.setScalar(lerp(1,.35,ex));A.fs.envMapIntensity=ex;
  A.btnM.color.setScalar(ex*.42);A.btnM.emissive.setScalar(lerp(1,.66,ex));A.btnM.envMapIntensity=ex*.5;A.btnM.clearcoat=.8*ex;A.white.color.setScalar(ex*.5);A.white.emissive.setScalar(lerp(1,.5,ex));A.white.envMapIntensity=ex*.6;A.white.clearcoat=.6*ex;A.blu.intensity=40*ex;
  hold('bgs',(()=>{if(A.at!==clock.t){A.at=clock.t;const g=A.tP.image.getContext('2d');grid(g);A.tN.image=mesh('night',clock.t);A.tP.needsUpdate=A.tN.needsUpdate=true}return 1})());
  A.rim.position.set(b.x/100-.6,-b.y/100+1.2,1.6);A.rim.intensity=26*ex;
  const o=A.o,tx=lerp(CAM.x/100,b.x/100+o.x*.95,foc),ty=lerp(-CAM.y/100,-b.y/100+o.y*.95,foc),tz=lerp(0,A.let.position.z+.06,foc);
  A.c.position.set(tx+Math.sin(az)*Math.cos(el)*dist,ty+Math.sin(el)*dist,tz+Math.cos(az)*Math.cos(el)*dist);A.c.near=Math.min(.6,dist*.12);A.c.far=60;A.c.updateProjectionMatrix();A.c.up.set(Math.sin(az*.18),1,0);A.c.lookAt(tx,ty,tz);
  A.bg.material.uniforms.r.value=rip;
  A.portT.image=portal;A.portT.needsUpdate=true;R.render(A.s,A.c);return R.domElement;
}
// ---------------- city
const P=1.15,N=46,BH=2.3,FADE='gl_FragColor.a*=1.-smoothstep(26.,50.,vFogDepth);';
function initCity(){const s=B.s=new T.Scene();B.bgT=new T.CanvasTexture(canvas(384,216)[0]);B.bgT.colorSpace=T.SRGBColorSpace;B.bgT.generateMipmaps=false;B.bgT.minFilter=T.LinearFilter;s.fog=new T.Fog('#10165A',24,70);s.environment=env;s.environmentIntensity=.5;B.c=new T.PerspectiveCamera(FOV,W/H,.1,200);
  const r=rng(21);B.cells=[];for(let j=0;j<N;j++)for(let i=0;i<N;i++){const x=i-N/2+.5,z=j-N/2+.5;const plot=Math.abs(x)<5&&z>-5&&z<1.9;const street=!plot&&(Math.abs(x)<6&&z>-6&&z<5||i%7===3||j%6===2);if(plot&&Math.abs(x)<2&&z>-.2)continue;
      const d=Math.hypot(x,z);const h=plot?BH:street?.08:.5+Math.pow(r(),2.2)*(2.2+d*.24);B.cells.push({x:x*P,z:z*P,h,plot,street,d:Math.hypot(x,z-.9)*P,r:r()})}
  B.m=new T.InstancedMesh(new T.BoxGeometry(P-.09,1,P-.09),Object.assign(new T.MeshStandardMaterial({roughness:.36,metalness:.15}),{onBeforeCompile:h=>{h.vertexShader=h.vertexShader.replace('void main() {','varying float vH;void main() {vH=position.y+.5;');h.fragmentShader=h.fragmentShader.replace('void main() {','varying float vH;void main() {').replace('#include <color_fragment>','#include <color_fragment>\ndiffuseColor.rgb*=mix(vec3(.30,.22,.62),vec3(1.2),vH*vH);').replace('#include <dithering_fragment>',FADE)},transparent:true}),B.cells.length);B.m.castShadow=B.m.receiveShadow=true;B.m.frustumCulled=false;s.add(B.m);B.cells.forEach((c,i)=>B.m.setColorAt(i,new T.Color(1,1,1)));
  const fl=new T.Mesh(new T.PlaneGeometry(200,200),Object.assign(new T.MeshStandardMaterial({color:0x0a0e36,roughness:.45}),{transparent:true,onBeforeCompile:h=>{h.fragmentShader=h.fragmentShader.replace('#include <dithering_fragment>',FADE)}}));fl.rotation.x=-Math.PI/2;fl.receiveShadow=true;fl.renderOrder=-2;B.m.renderOrder=-1;s.add(fl);
  B.bw=3*P+P-.1;B.bd=2*P-.1; // 4 x 2 cells
  const face=tex(Math.round(B.bw/BH*1000),1000,g=>{g.imageSmoothingQuality='high';const fw=Math.round(B.bw/BH*1000);g.drawImage(mesh('hot',8.5),-fw/2,-500,fw,1000);txt(g,'$14,400',0,8,sans(330,600),C.ink,'center',-13.2,'middle')},1);B.face=face;
  B.ht=new T.CanvasTexture(mesh('hot',8.5));B.ht.colorSpace=T.SRGBColorSpace;const om=new T.MeshStandardMaterial({map:B.ht,emissiveMap:B.ht,emissive:0xffffff,emissiveIntensity:.42,color:0xb0b0b0,roughness:.35}),fm=new T.MeshBasicMaterial({map:face,toneMapped:false});
  B.k=new T.Mesh(new T.BoxGeometry(B.bw,BH,B.bd),[om,om,om,om,fm,om]);B.k.castShadow=true;s.add(B.k);
  const top=new T.Mesh(new T.PlaneGeometry(B.bw,B.bd),new T.MeshBasicMaterial({color:C.or,toneMapped:false}));
  const l=new T.DirectionalLight(0xdfe5ff,3.3);l.position.set(-16,22,10);l.castShadow=true;l.shadow.mapSize.set(2048,2048);l.shadow.radius=4;l.shadow.bias=-.0006;Object.assign(l.shadow.camera,{left:-20,right:20,top:20,bottom:-20,near:1,far:70});s.add(l);
  B.pl=new T.PointLight(0xff4f6e,0,28,1.4);s.add(B.pl);
  // landing outline
  const sh=new T.Shape();sh.moveTo(-B.bw/2-.0,-B.bd/2);sh.lineTo(B.bw/2,-B.bd/2);sh.lineTo(B.bw/2,B.bd/2);sh.lineTo(-B.bw/2,B.bd/2);const h=new T.Path();const q=.09;h.moveTo(-B.bw/2+q,-B.bd/2+q);h.lineTo(-B.bw/2+q,B.bd/2-q);h.lineTo(B.bw/2-q,B.bd/2-q);h.lineTo(B.bw/2-q,-B.bd/2+q);sh.holes.push(h);
  B.out=new T.Mesh(new T.ShapeGeometry(sh),new T.MeshBasicMaterial({color:C.or,transparent:true,toneMapped:false}));B.out.rotation.x=-Math.PI/2;B.zc=.9*P+.05*P;B.zc=(.5+1.5)/2*P;B.out.position.set(0,.03,B.zc);s.add(B.out);
  const rr2=rng(5);B.db=Array.from({length:90},()=>({a:rr2()*6.28,v:3+rr2()*9,u:3+rr2()*8,s:.05+rr2()*.13,r:rr2()*9}));B.dm=new T.InstancedMesh(new T.BoxGeometry(1,1,1),new T.MeshStandardMaterial({color:0xff8a50,emissive:0xff4f6e,emissiveIntensity:.6}),90);B.dm.frustumCulled=false;s.add(B.dm);
}
export const HIT=10.4;
const M=new T.Matrix4(),Q=new T.Quaternion(),V=new T.Vector3(),S=new T.Vector3(),col=new T.Color(),c1=new T.Color('#33363f'),c2=new T.Color('#EFEAE0'),c3=new T.Color('#FF5A1F'),EU=new T.Euler();
export function renderCity(t){
  const dt=t-HIT,y0=12,fall=seg(t,HIT-.42,HIT),by=dt>=0?BH/2+.0:lerp(y0+Math.sin((t-8.5)*1.2)*.3*seg(t,8.7,9.3),BH/2,fall*fall*fall);
  B.k.position.set(0,by,B.zc);B.k.rotation.set(0,0,0);
  B.cells.forEach((c,i)=>{let y=0,g=0;const arr=dt-c.d/17;if(dt>0&&arr>0){const e=Math.exp(-arr*5.5);y=Math.sin(arr*15)*e*(c.plot?.14:.75);g=Math.exp(-arr*6)*1.25*(1-Math.exp(-arr*22))}
    const rise=outE(seg(t,8.55+c.d*.018,9.5+c.d*.018));const h=Math.max(.02,c.h*rise+(c.street?0:y));M.compose(V.set(c.x,h/2,c.z),Q.identity(),S.set(1,h,1));B.m.setMatrixAt(i,M);
    const px=cl(c.x/P/10+.5),pz=cl((c.z/P+5)/7);if(c.plot)col.setRGB(...mixAt(['#CFE0FF','#DCD2FF','#FFC9DA'],px*.6+pz*.4).map(v=>v/255),T.SRGBColorSpace).multiplyScalar(1.3);else col.setRGB(...mixAt(['#2B49D8','#4A35D0','#8A32C8'],cl(c.x/P/34+.5+(c.r-.5)*.3)).map(v=>v/255),T.SRGBColorSpace).multiplyScalar(.42+c.r*.55);col.lerp(c3.setRGB(...mixAt(HOT,cl(c.d/20)).map(v=>v/255),T.SRGBColorSpace),cl(g));B.m.setColorAt(i,col)});B.m.instanceMatrix.needsUpdate=B.m.instanceColor.needsUpdate=true;
  B.out.material.opacity=(dt<0?seg(t,9.2,9.5)*(.55+.45*Math.cos((t-9)*Math.PI*4)):0);
  B.pl.position.set(0,by+lerp(-2,2.6,glide(seg(dt,0,.16))),B.zc+2.4);B.pl.intensity=dt>0?60+10*Math.exp(-dt*20)+300*Math.exp(-dt*5)*(1-Math.exp(-dt*22)):70*seg(t,8.7,9.4);
  B.db.forEach((d,i)=>{const k=dt>0?dt:0;const r=2+d.v*k,y=.3+d.u*k-13*k*k;M.compose(V.set(Math.cos(d.a)*r,Math.max(y,-2),B.zc+Math.sin(d.a)*r*.8),Q.setFromEuler(EU.set(d.r*k*3,d.r*k*2,0)),S.setScalar(dt>0&&y>-.1?d.s:.0001));B.dm.setMatrixAt(i,M)});B.dm.instanceMatrix.needsUpdate=true;
  // camera: starts flat on the block's face, pulls back, follows the drop, tilts up
  const u=io(seg(t,8.5,9.55)),f=io(seg(t,9.75,10.42)),up=glide(seg(t,10.8,11.5));
  const az=.62*u-.30*f+.05*(t-8.5),el=.46*u+.02*f,d0=.94/TAN+0.0,dist=lerp(lerp(d0,31,u),16.5-.5*Math.max(0,dt),f);
  let ty=lerp(lerp(by,6.0,u),1.5,f)+up*26,tz=lerp(B.zc+B.bd/2,B.zc,u),tx=0;const sh=dt>0?Math.exp(-dt*7)*.10*(1-Math.exp(-dt*60)):0;tx+=Math.sin(dt*46)*sh;ty+=Math.sin(dt*38)*sh;
  B.c.position.set(tx+Math.sin(az)*Math.cos(el)*dist,lerp(lerp(by,6.0,u),1.5,f)+Math.sin(el)*dist+up*2,tz+Math.cos(az)*Math.cos(el)*dist);B.c.setViewOffset(W,H,-(190*u+90*f)*(1-up),0,W,H);B.c.up.set(0,1,0);B.c.lookAt(tx,ty,tz);
  if(B.at!==clock.t){B.at=clock.t;B.bgT.image=mesh('night',clock.t);B.bgT.needsUpdate=true;B.s.background=B.bgT;B.s.backgroundIntensity=1}R.render(B.s,B.c);const v=new T.Vector3(0,by+BH/2+.5,B.zc).project(B.c);B.top=[(v.x+1)*W/2,(1-v.y)*H/2];return R.domElement;
}
