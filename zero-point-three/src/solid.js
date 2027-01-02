// The two real 3D scenes: the exploded card (into and out of the "o") and the budget city.
import * as T from 'three';
import opentype from 'opentype.js';
import {W,H,C,cl,lerp,seg,outE,out3,in3,io,io5,rng,canvas,sans,mono,txt,rr,CARD,CAM,NUM,fragAt,cardBase,cardText,cardAmount,money} from './core.js';
let R,env;const FOV=30,TAN=Math.tan(FOV/2*Math.PI/180),D0=5.4/TAN;
export const A={},B={};
const tex=(w,h,f,sc=2)=>{const[c,g]=canvas(w*sc,h*sc);g.scale(sc,sc);g.translate(w/2,h/2);f(g);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;t.generateMipmaps=true;return t};
const flat=(w,h,f,sc)=>{const m=new T.Mesh(new T.PlaneGeometry(w/100,h/100),new T.MeshBasicMaterial({map:tex(w,h,f,sc),transparent:true,toneMapped:false,depthWrite:false}));return m};
function roundShape(w,h,r){const s=new T.Shape(),x=-w/2,y=-h/2;s.moveTo(x+r,y);s.lineTo(x+w-r,y);s.quadraticCurveTo(x+w,y,x+w,y+r);s.lineTo(x+w,y+h-r);s.quadraticCurveTo(x+w,y+h,x+w-r,y+h);s.lineTo(x+r,y+h);s.quadraticCurveTo(x,y+h,x,y+h-r);s.lineTo(x,y+r);s.quadraticCurveTo(x,y,x+r,y);return s}
export async function init3D(){
  R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setSize(W,H,false);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.toneMapping=T.ACESFilmicToneMapping;R.toneMappingExposure=1.05;
  // studio: dark room with soft strip lights, for reflections
  const es=new T.Scene();es.background=new T.Color(0x08080a);const strip=(x,y,z,w,h,c,i)=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({color:new T.Color(c).multiplyScalar(i),side:T.DoubleSide}));m.position.set(x,y,z);m.lookAt(0,0,0);es.add(m)};
  strip(0,9,2,14,4,0xfff4e6,9);strip(-10,2,5,2,9,0xffffff,7);strip(10,1,3,1.6,9,0xffd0b0,6);strip(0,-9,4,12,2,0xff6a30,2);strip(3,4,10,3,1,0xffffff,8);
  env=new T.PMREMGenerator(R).fromScene(es,.02).texture;
  const font=opentype.parse(await(await fetch('fonts/Geist-SemiBold.ttf')).arrayBuffer());
  initCard(font);initCity();
}
function initCard(font){
  const s=A.s=new T.Scene();s.environment=env;s.environmentIntensity=.75;A.c=new T.PerspectiveCamera(FOV,W/H,.004,200);
  // backdrop: paper outside the ripple, ink inside it (or the reverse on release)
  A.bg=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:{r:{value:0},c:{value:new T.Vector2(.58,.35)},tm:{value:0}},
    vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,1.,1.);}',
    fragmentShader:`varying vec2 v;uniform float r,tm;uniform vec2 c;void main(){vec2 p=(v-c)*vec2(1.7778,1.);float d=length(p);vec3 P=vec3(.957,.945,.918),K=vec3(.055,.059,.071);
      float e=smoothstep(r+.004,r-.004,d);vec3 k=K+vec3(.06,.028,.016)*exp(-d*d*2.2);vec3 o=mix(P,k,e);
      float w=exp(-pow((d-r)*26.,2.))*step(.001,r)*smoothstep(2.4,.2,r);o=mix(o,vec3(1.,.353,.122),w);
      for(int i=1;i<4;i++){float q=r-float(i)*.13;float l=smoothstep(.0045,.0,abs(d-q))*step(0.,q)*smoothstep(2.2,.4,r)*.5;o=mix(o,vec3(1.,.353,.122),l);}
      gl_FragColor=vec4(o,1.);}`}));A.bg.frustumCulled=false;A.bg.renderOrder=-10;s.add(A.bg);
  // card body
  const body=new T.ExtrudeGeometry(roundShape(CARD.w/100,CARD.h/100,.34),{depth:.1,bevelEnabled:true,bevelSize:.012,bevelThickness:.012,bevelSegments:2,curveSegments:16});body.translate(0,0,-.112);
  A.base=new T.Group();A.base.add(new T.Mesh(body,new T.MeshStandardMaterial({color:0xcfc8ba,roughness:.6})));const face=flat(CARD.w,CARD.h,g=>cardBase(g,0));face.position.z=.004;A.base.add(face);
  const sh=new T.Mesh(new T.ShapeGeometry(roundShape(7.58,4.78,.33),16),new T.ShadowMaterial({opacity:.24,transparent:true}));sh.position.z=.008;sh.receiveShadow=true;A.base.add(sh);s.add(A.base);
  A.text=flat(CARD.w,CARD.h,g=>cardText(g,0));A.amt=flat(CARD.w,CARD.h,g=>cardAmount(g,0));A.chip=flat(420,150,g=>{g.fillStyle=C.white;rr(g,-210,-75,420,150,30);g.fill()});s.add(A.chip);A.chip.renderOrder=1;A.amt.renderOrder=2;s.add(A.text,A.amt);
  // thin glass panes that carry the lifted type
  const pane=()=>{const m=new T.Mesh(new T.ShapeGeometry(roundShape(7.6,4.8,.34),16),new T.MeshPhysicalMaterial({color:0xffffff,transparent:true,opacity:.0,roughness:.06,metalness:0,clearcoat:1,side:T.DoubleSide,depthWrite:false}));s.add(m);return m};A.p1=pane();A.p2=pane();
  // button and extruded letters
  const b=CARD.btn;const bg=new T.ExtrudeGeometry(roundShape(b.w/100-.06,b.h/100-.06,.26),{depth:.3,bevelEnabled:true,bevelSize:.03,bevelThickness:.05,bevelSegments:5,curveSegments:20});bg.translate(0,0,-.35);
  A.btnM=new T.MeshPhysicalMaterial({color:0xff4a10,roughness:.38,envMapIntensity:.4,clearcoat:.6,clearcoatRoughness:.12,emissive:0xff3c08,emissiveIntensity:.28});A.btn=new T.Mesh(bg,A.btnM);A.btn.castShadow=A.btn.receiveShadow=true;s.add(A.btn);
  const size=CARD.label/100,tw=font.getAdvanceWidth('Approve',size);A.let=new T.Group();
  const white=new T.MeshPhysicalMaterial({color:0xfffaf0,roughness:.22,clearcoat:1,clearcoatRoughness:.05,emissive:0xfff3e0,emissiveIntensity:.25});
  font.getPaths('Approve',-tw/2,.15,size).forEach((p,i)=>{const sp=new T.ShapePath();for(const c of p.commands){if(c.type==='M')sp.moveTo(c.x,-c.y);else if(c.type==='L')sp.lineTo(c.x,-c.y);else if(c.type==='Q')sp.quadraticCurveTo(c.x1,-c.y1,c.x,-c.y);else if(c.type==='C')sp.bezierCurveTo(c.x1,-c.y1,c.x2,-c.y2,c.x,-c.y)}
    const shapes=sp.toShapes(font.outlinesFormat==='cff'),geo=new T.ExtrudeGeometry(shapes,{depth:.12,bevelEnabled:true,bevelSize:.0035,bevelThickness:.008,bevelSegments:3,curveSegments:24});const m=new T.Mesh(geo,white);m.castShadow=true;A.let.add(m);m.userData.i=i;
    if(i===4){const hs=new T.Shape(shapes[0].holes[0].getPoints(40));const hg=new T.ShapeGeometry(hs);hg.computeBoundingBox();const bb=hg.boundingBox;A.o=new T.Vector3((bb.min.x+bb.max.x)/2,(bb.min.y+bb.max.y)/2,0);
      A.portT=new T.CanvasTexture(canvas(W,H)[0]);A.portT.generateMipmaps=false;A.portT.minFilter=T.LinearFilter;
      A.port=new T.Mesh(hg,new T.ShaderMaterial({uniforms:{m:{value:A.portT},k:{value:1}},vertexShader:'void main(){gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`uniform sampler2D m;uniform float k;void main(){vec3 c=texture2D(m,gl_FragCoord.xy/vec2(${W}.,${H}.)).rgb;gl_FragColor=vec4(mix(vec3(1.,.353,.122),c,k),1.);}`}));A.port.position.z=.02;A.let.add(A.port)}});
  s.add(A.let);
  // frozen fragments of the 47
  const nt=new T.CanvasTexture(NUM.cv);nt.colorSpace=T.SRGBColorSpace;A.fr=NUM.fr.map(f=>{const g=new T.Group(),c=NUM.c/100;for(let k=0;k<5;k++){const p=new T.PlaneGeometry(c,c),uv=p.attributes.uv;for(let i=0;i<4;i++)uv.setXY(i,(f.x+uv.getX(i)*NUM.c)/NUM.w,1-(f.y+(1-uv.getY(i))*NUM.c)/NUM.h);
      const m=new T.Mesh(p,k===4?A.fm||(A.fm=new T.MeshStandardMaterial({map:nt,alphaTest:.5,side:T.DoubleSide,roughness:.35,metalness:.1})):A.fs||(A.fs=new T.MeshStandardMaterial({map:nt,alphaTest:.5,side:T.DoubleSide,roughness:.5})));m.position.z=-k*.045;g.add(m)}s.add(g);return g});
  const l=A.key=new T.DirectionalLight(0xfff1df,2.6);l.position.set(-5,8,10);l.castShadow=true;l.shadow.mapSize.set(2048,2048);l.shadow.radius=6;l.shadow.bias=-.0004;Object.assign(l.shadow.camera,{left:-6,right:6,top:5,bottom:-5,near:1,far:30});s.add(l);
  A.rim=new T.PointLight(0xff5a1f,0,14,1.6);s.add(A.rim);
}
// ex: explode 0..1, rip: ripple radius, portal: 2D canvas seen through the o
export function renderCard(t,portal){
  const back=t>12,b=CARD.btn;let ex,az,el,dist,foc,px,py,rip,inv=0;const oz=[];
  if(!back){const u=io(seg(t,2.52,3.4)),v=seg(t,3.35,4.86),w=io(cl(v*1.25));ex=outE(seg(t,2.52,3.5));
    az=lerp(-.56*u-.05*seg(t,2.5,4),0,w);el=lerp(.24*u,0,w);const d1=lerp(D0/CAM.s,12.6,u);dist=d1*Math.pow(.07/d1,Math.pow(v,1.35));foc=lerp(u*.5,1,io(seg(t,3.0,3.9)));rip=outE(seg(t,2.5,3.35))*2.3+seg(t,2.5,2.56)*.05;
  }else{const v=seg(t,17.5,18.96),e=1-Math.pow(1-v,2.1);ex=1-io(seg(t,18.15,18.93));const d1=D0/CAM.s;dist=.07*Math.pow(d1/.07,e);az=.62*Math.sin(Math.PI*seg(t,17.9,18.96))*1;el=.26*Math.sin(Math.PI*seg(t,17.9,18.96));foc=1-io(seg(t,18.0,18.95));rip=2.4}
  const press=back?1:outE(seg(t,2.5,2.56));
  A.base.position.z=-.85*ex;A.text.position.z=.012-.75*ex;A.amt.position.z=.03+.95*ex;A.chip.position.set(1.66,.3,.02+.93*ex);A.chip.material.opacity=ex;A.p1.position.z=.35*ex;A.p2.position.z=1.7*ex;A.p1.material.opacity=.05*ex;A.p2.visible=false;
  // type flips from ink to paper once its card falls away behind it
  A.text.visible=A.amt.visible=true;
  const bz=.05+.38*ex;A.btn.position.set(b.x/100,-b.y/100,bz);A.btn.scale.setScalar(1-.05*press);
  A.let.position.set(b.x/100,-b.y/100,bz+.13*ex);A.let.children.forEach(m=>{if(m.userData.i!=null)m.position.z=ex*.035*Math.sin(m.userData.i*1.7+t*1.5)*(m.userData.i===4?0:1)});A.let.scale.setScalar(1-.05*press);
  A.port.material.uniforms.k.value=back?1:seg(t,2.9,3.5);
  A.fr.forEach((g,i)=>{const f=NUM.fr[i],[x,y,r]=fragAt(f,2.5),q=ex;g.position.set(x/100*(1+.12*q),-y/100*(1+.1*q),-.3+f.z*3.2*q);g.rotation.set(q*(f.g-.5)*2.2+t*.04,q*(f.g*7%1-.5)*2.4+t*.05,-r)});
  const dark=ex;A.fm.color.set(C.ink).lerp(new T.Color(0xffffff),0);A.fm.color.setRGB(1,1,1);A.fm.emissive.setRGB(.10*dark,.10*dark,.105*dark);A.fs.emissive.setRGB(.035*dark,.03*dark,.03*dark);
  A.rim.position.set(b.x/100-.6,-b.y/100+1.2,1.6);A.rim.intensity=26*ex;
  const o=A.o,tx=lerp(CAM.x/100,b.x/100+o.x*.95,foc),ty=lerp(-CAM.y/100,-b.y/100+o.y*.95,foc),tz=lerp(0,A.let.position.z+.06,foc);
  A.c.position.set(tx+Math.sin(az)*Math.cos(el)*dist,ty+Math.sin(el)*dist,tz+Math.cos(az)*Math.cos(el)*dist);A.c.near=Math.min(.6,dist*.12);A.c.far=60;A.c.updateProjectionMatrix();A.c.up.set(Math.sin(az*.18),1,0);A.c.lookAt(tx,ty,tz);
  A.bg.material.uniforms.r.value=rip;
  A.portT.image=portal;A.portT.needsUpdate=true;R.render(A.s,A.c);return R.domElement;
}
// ---------------- city
const P=1.15,N=46,BH=2.3;
function initCity(){const s=B.s=new T.Scene();s.background=new T.Color(C.ink);s.fog=new T.Fog(C.ink,20,52);s.environment=env;s.environmentIntensity=.5;B.c=new T.PerspectiveCamera(FOV,W/H,.1,200);
  const r=rng(21);B.cells=[];for(let j=0;j<N;j++)for(let i=0;i<N;i++){const x=i-N/2+.5,z=j-N/2+.5;const plot=Math.abs(x)<5&&z>-5&&z<1.9;const street=!plot&&(Math.abs(x)<6&&z>-6&&z<5||i%7===3||j%6===2);if(plot&&Math.abs(x)<2&&z>-.2)continue;
      const d=Math.hypot(x,z);const h=plot?BH:street?.08:.5+Math.pow(r(),2.2)*(2.2+d*.24);B.cells.push({x:x*P,z:z*P,h,plot,street,d:Math.hypot(x,z-.9)*P,r:r()})}
  B.m=new T.InstancedMesh(new T.BoxGeometry(P-.09,1,P-.09),new T.MeshStandardMaterial({roughness:.42,metalness:.12}),B.cells.length);B.m.castShadow=B.m.receiveShadow=true;B.m.frustumCulled=false;s.add(B.m);B.cells.forEach((c,i)=>B.m.setColorAt(i,new T.Color(1,1,1)));
  const fl=new T.Mesh(new T.PlaneGeometry(200,200),new T.MeshStandardMaterial({color:0x0c0d10,roughness:.5}));fl.rotation.x=-Math.PI/2;fl.receiveShadow=true;s.add(fl);
  B.bw=3*P+P-.1;B.bd=2*P-.1; // 4 x 2 cells
  const face=tex(Math.round(B.bw/BH*1000),1000,g=>{g.fillStyle=C.or;g.fillRect(-2000,-1000,4000,2000);txt(g,'$14,400',0,8,sans(330,600),C.ink,'center',-13.2,'middle')},1);B.face=face;
  const om=new T.MeshStandardMaterial({color:0xff4a10,roughness:.4,emissive:0xff3c08,emissiveIntensity:.35}),fm=new T.MeshBasicMaterial({map:face,toneMapped:false});
  B.k=new T.Mesh(new T.BoxGeometry(B.bw,BH,B.bd),[om,om,om,om,fm,om]);B.k.castShadow=true;s.add(B.k);
  const top=new T.Mesh(new T.PlaneGeometry(B.bw,B.bd),new T.MeshBasicMaterial({color:C.or,toneMapped:false}));
  const l=new T.DirectionalLight(0xffe9d0,3.4);l.position.set(-16,22,10);l.castShadow=true;l.shadow.mapSize.set(2048,2048);l.shadow.radius=4;l.shadow.bias=-.0006;Object.assign(l.shadow.camera,{left:-20,right:20,top:20,bottom:-20,near:1,far:70});s.add(l);
  B.pl=new T.PointLight(0xff5a1f,0,26,1.5);s.add(B.pl);
  // landing outline
  const sh=new T.Shape();sh.moveTo(-B.bw/2-.0,-B.bd/2);sh.lineTo(B.bw/2,-B.bd/2);sh.lineTo(B.bw/2,B.bd/2);sh.lineTo(-B.bw/2,B.bd/2);const h=new T.Path();const q=.09;h.moveTo(-B.bw/2+q,-B.bd/2+q);h.lineTo(-B.bw/2+q,B.bd/2-q);h.lineTo(B.bw/2-q,B.bd/2-q);h.lineTo(B.bw/2-q,-B.bd/2+q);sh.holes.push(h);
  B.out=new T.Mesh(new T.ShapeGeometry(sh),new T.MeshBasicMaterial({color:C.or,transparent:true,toneMapped:false}));B.out.rotation.x=-Math.PI/2;B.zc=.9*P+.05*P;B.zc=(.5+1.5)/2*P;B.out.position.set(0,.03,B.zc);s.add(B.out);
  const rr2=rng(5);B.db=Array.from({length:90},()=>({a:rr2()*6.28,v:3+rr2()*9,u:3+rr2()*8,s:.05+rr2()*.13,r:rr2()*9}));B.dm=new T.InstancedMesh(new T.BoxGeometry(1,1,1),new T.MeshStandardMaterial({color:0xff5a1f,emissive:0xff3c08,emissiveIntensity:.5}),90);B.dm.frustumCulled=false;s.add(B.dm);
}
export const HIT=10.4;
const M=new T.Matrix4(),Q=new T.Quaternion(),V=new T.Vector3(),S=new T.Vector3(),col=new T.Color(),c1=new T.Color('#33363f'),c2=new T.Color('#EFEAE0'),c3=new T.Color('#FF5A1F'),EU=new T.Euler();
export function renderCity(t){
  const dt=t-HIT,y0=12,fall=seg(t,HIT-.42,HIT),by=dt>=0?BH/2+.0:lerp(y0+Math.sin((t-8.5)*1.2)*.3*seg(t,8.7,9.3),BH/2,fall*fall*fall);
  B.k.position.set(0,by,B.zc);B.k.rotation.set(0,0,0);
  B.cells.forEach((c,i)=>{let y=0,g=0;const arr=dt-c.d/17;if(dt>0&&arr>0){const e=Math.exp(-arr*5.5);y=Math.sin(arr*15)*e*(c.plot?.14:.75);g=Math.exp(-arr*6)*1.1}
    const rise=outE(seg(t,8.55+c.d*.018,9.5+c.d*.018));const h=Math.max(.02,c.h*rise+(c.street?0:y));M.compose(V.set(c.x,h/2,c.z),Q.identity(),S.set(1,h,1));B.m.setMatrixAt(i,M);
    col.copy(c.plot?c2:c1).multiplyScalar(c.plot?1:.95+c.r*.9).lerp(c3,cl(g));B.m.setColorAt(i,col)});B.m.instanceMatrix.needsUpdate=B.m.instanceColor.needsUpdate=true;
  B.out.material.opacity=(dt<0?seg(t,9.2,9.5)*(.55+.45*Math.cos((t-9)*Math.PI*4)):0);
  B.pl.position.set(0,by+(dt>0?2.6:-2),B.zc+2.4);B.pl.intensity=dt>0?60+260*Math.exp(-dt*5):70*seg(t,8.7,9.4);
  B.db.forEach((d,i)=>{const k=dt>0?dt:0;const r=2+d.v*k,y=.3+d.u*k-13*k*k;M.compose(V.set(Math.cos(d.a)*r,Math.max(y,-2),B.zc+Math.sin(d.a)*r*.8),Q.setFromEuler(EU.set(d.r*k*3,d.r*k*2,0)),S.setScalar(dt>0&&y>-.1?d.s:.0001));B.dm.setMatrixAt(i,M)});B.dm.instanceMatrix.needsUpdate=true;
  // camera: starts flat on the block's face, pulls back, follows the drop, tilts up
  const u=io(seg(t,8.5,9.55)),f=io(seg(t,9.75,10.42)),up=in3(seg(t,10.95,11.4));
  const az=.62*u-.30*f+.05*(t-8.5),el=.46*u+.02*f,d0=.94/TAN+0.0,dist=lerp(lerp(d0,31,u),16.5-.5*Math.max(0,dt),f);
  let ty=lerp(lerp(by,6.0,u),1.5,f)+up*26,tz=lerp(B.zc+B.bd/2,B.zc,u),tx=0;const sh=dt>0?Math.exp(-dt*9)*.32:0;tx+=Math.sin(t*95)*sh;ty+=Math.cos(t*81)*sh;
  B.c.position.set(tx+Math.sin(az)*Math.cos(el)*dist,lerp(lerp(by,6.0,u),1.5,f)+Math.sin(el)*dist+up*2,tz+Math.cos(az)*Math.cos(el)*dist);B.c.setViewOffset(W,H,-(190*u+90*f)*(1-up),0,W,H);B.c.up.set(0,1,0);B.c.lookAt(tx,ty,tz);
  R.render(B.s,B.c);const v=new T.Vector3(0,by+BH/2+.5,B.zc).project(B.c);B.top=[(v.x+1)*W/2,(1-v.y)*H/2];return R.domElement;
}
