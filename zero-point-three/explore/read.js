// Still directions for the "It's been read" shot (6-10 s).
import * as T from 'three';
import opentype from 'opentype.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {W,H,C,cl,lerp,seg,rng,canvas,sans,mono,serif,txt,width,rr,ramp,rgb,mixAt,mesh,paint,HOT,BTN,ICE,spark,clock,newFrame} from '../src/core.js';
let R,env,font;
const col=c=>new T.Color().setRGB(...c.map(v=>v/255),T.SRGBColorSpace);
const ctex=c=>{const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=16;return t};
const bgOf=n=>{const[c,g]=canvas(W,H);paint(g,n);return ctex(c)};
const big=(g,w,h,n)=>{g.imageSmoothingQuality='high';g.drawImage(mesh(n,3),0,0,w,h)};
async function init(){
  R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setSize(W*1.5,H*1.5,false);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.toneMapping=T.ACESFilmicToneMapping;
  const es=new T.Scene();es.background=new T.Color(0x0a0a14);const st=(x,y,z,w,h,c,i)=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({color:new T.Color(c).multiplyScalar(i),side:T.DoubleSide}));m.position.set(x,y,z);m.lookAt(0,0,0);es.add(m)};
  st(0,9,2,14,4,0xe8ecff,7);st(-10,2,5,2,9,0x8fa8ff,8);st(10,1,3,1.6,9,0xff9ac0,7);st(3,4,10,3,1,0xffffff,6);env=new T.PMREMGenerator(R).fromScene(es,.02).texture;
  font=opentype.parse(await(await fetch('/fonts/Geist-SemiBold.ttf')).arrayBuffer());
}
const scene=(bg,ei,fov=30)=>{const s=new T.Scene();s.background=bgOf(bg);s.environment=env;s.environmentIntensity=ei;return[s,new T.PerspectiveCamera(fov,W/H,.05,200)]};
function word(str,size,depth,mats,ls=0){const g=new T.Group();let x=0;for(const ch of str){const p=font.getPath(ch,x,0,size),sp=new T.ShapePath();for(const c of p.commands){if(c.type==='M')sp.moveTo(c.x,-c.y);else if(c.type==='L')sp.lineTo(c.x,-c.y);else if(c.type==='Q')sp.quadraticCurveTo(c.x1,-c.y1,c.x,-c.y);else if(c.type==='C')sp.bezierCurveTo(c.x1,-c.y1,c.x2,-c.y2,c.x,-c.y)}
    if(ch!==' '){const geo=new T.ExtrudeGeometry(sp.toShapes(false),{depth,bevelEnabled:true,bevelSize:size*.008,bevelThickness:size*.012,bevelSegments:3,curveSegments:14});const m=new T.Mesh(geo,typeof mats==='function'?mats(x):mats);m.castShadow=true;m.receiveShadow=!(m.material[1]&&m.material[1].emissiveIntensity>.1);g.add(m)}x+=font.getAdvanceWidth(ch,size)+ls}g.userData.w=x;return g}
const sun=(s,i,x,y,z,q=12,c=0xffffff)=>{const l=new T.DirectionalLight(c,i);l.position.set(x,y,z);l.castShadow=true;l.shadow.mapSize.set(4096,4096);l.shadow.radius=7;l.shadow.bias=-.0005;l.shadow.normalBias=.02;Object.assign(l.shadow.camera,{left:-q,right:q,top:q,bottom:-q,near:.5,far:80});s.add(l);return l};
const shot=(g,s,c)=>{R.render(s,c);g.imageSmoothingQuality='high';g.drawImage(R.domElement,0,0,W,H)};
const scr=(v,c)=>{const p=v.clone().project(c);return[(p.x+1)*W/2,(1-p.y)*H/2]};
const title=(g,x,y,col1=C.paper,sz=92)=>{txt(g,'It’s been',x,y,sans(sz,600),col1,'left',-sz*.035);const w=width(g,'It’s been ',sans(sz,600),-sz*.035);const rw=width(g,'read.',serif(sz*1.16),-1);txt(g,'read.',x+w,y,serif(sz*1.16),ramp(g,HOT,x+w,0,x+w+rw,0),'left',-1)};
// ---- a laptop
let kb;function keys(){if(kb)return kb;const[c,g]=canvas(1280,840);g.fillStyle='#C9CDEA';g.fillRect(0,0,1280,840);g.fillStyle='#1A1E4A';rr(g,90,60,1100,430,20);g.fill();for(let r=0;r<6;r++){const n=r===5?0:14,y=72+r*68;for(let i=0;i<n;i++){g.fillStyle='#2B3070';rr(g,102+i*77.4,y,69,60,9);g.fill()}if(r===5)[[1,100],[1,100],[1,100],[4,400],[1,100],[1,100],[1,100]].reduce((x,[,w])=>{g.fillStyle='#2B3070';rr(g,x,y,w*1.07-8,60,9);g.fill();return x+w*1.07},102)}
  g.fillStyle='#B4B9E0';rr(g,400,530,480,270,22);g.fill();return kb=ctex(c)}
function laptop(screen,open=108,body=0xd5d8f2){const L=new T.Group(),m=new T.MeshStandardMaterial({color:body,metalness:.55,roughness:.32});const b=new T.Mesh(new RoundedBoxGeometry(3.2,.13,2.12,5,.06),m);b.castShadow=b.receiveShadow=true;L.add(b);
  const k=new T.Mesh(new T.PlaneGeometry(3.06,1.98),new T.MeshStandardMaterial({map:keys(),roughness:.5,metalness:.2}));k.rotation.x=-Math.PI/2;k.position.y=.0665;k.receiveShadow=true;L.add(k);
  const h=new T.Group();h.position.set(0,.05,-1.04);h.rotation.x=-(open-90)*Math.PI/180;const l=new T.Mesh(new RoundedBoxGeometry(3.2,2.08,.075,5,.035),m);l.position.y=1.04;l.castShadow=true;h.add(l);
  const bz=new T.Mesh(new T.PlaneGeometry(3.12,2.0),new T.MeshStandardMaterial({color:0x0b0e2e,roughness:.25}));bz.position.set(0,1.04,.0385);h.add(bz);const sc=new T.Mesh(new T.PlaneGeometry(2.98,1.86),new T.MeshBasicMaterial({map:screen,toneMapped:false}));sc.position.set(0,1.05,.041);h.add(sc);L.add(h);L.userData={h,sc};return L}
const D={};
// 1: an old computer that eats the invoice and looks at it
D.a=g=>{const[s,c]=scene('hot',.8,28);const body=new T.MeshStandardMaterial({color:0xe9e8ff,roughness:.42}),dk=new T.MeshStandardMaterial({color:0x1a1e55,roughness:.35});const K=new T.Group();s.add(K);
  const bx=(w,h,d,r,m,x,y,z)=>{const q=new T.Mesh(new RoundedBoxGeometry(w,h,d,8,r),m);q.position.set(x,y,z);q.castShadow=q.receiveShadow=true;K.add(q);return q};
  bx(5.2,4.5,3.6,.42,body,0,2.75,0);bx(4.5,3.4,.3,.3,dk,0,3.02,1.72);bx(4.0,.55,2.9,.16,body,0,.25,0);bx(6.0,.34,2.0,.14,body,0,.0,3.5);bx(2.6,.14,.3,.06,dk,0,5.0,-.15);
  for(let a=0;a<4;a++)for(let b=0;b<14;b++){const hot=(a*14+b)%11===3;bx(.35,.17,.35,.06,hot?new T.MeshStandardMaterial({color:col(mixAt(HOT,b/13)),roughness:.4}):new T.MeshStandardMaterial({color:0xc9c8f4,roughness:.5}),-2.6+b*.4,.2,2.85+a*.42)}
  for(let b=0;b<9;b++)bx(.9,.05,.05,.02,dk,1.65,.82+b*0,1.8);bx(.17,.17,.1,.05,new T.MeshBasicMaterial({color:0xff5a50}),-2.05,.88,1.8);
  // screen: one big eye, looking at the line it is on
  const[sc,q]=canvas(1640,1200);q.fillStyle='#0A0D33';q.fillRect(0,0,1640,1200);q.drawImage(mesh('night',3),0,0,1640,1200);const ex=820,ey=590;
  for(let k=0;k<11;k++){q.globalAlpha=.20;txt(q,['KESTREL SUPPLIES  PO 2041','12 X LAPTOP 14-INCH  $12,960','SETUP AND IMAGING  $960','DELIVERY  $480   NET 30','TOTAL  $14,400   APPROVER: YOU'][k%5],60+(k%3)*60,110+k*105,mono(70,500),'#8FA2FF')}q.globalAlpha=1;
  q.save();q.beginPath();q.ellipse(ex,ey,600,420,0,0,7);q.fillStyle='#FFFFFF';q.shadowColor='rgba(120,140,255,.9)';q.shadowBlur=90;q.fill();q.shadowBlur=0;q.clip();
  const ix=ex-40,iy=ey-118;q.fillStyle=ramp(q,HOT,ix-270,iy-270,ix+270,iy+270);q.beginPath();q.arc(ix,iy,285,0,7);q.fill();for(let a=0;a<72;a++){q.save();q.translate(ix,iy);q.rotate(a/72*Math.PI*2);q.fillStyle='rgba(11,14,46,.20)';q.fillRect(150,-3,118,6);q.restore()}q.fillStyle=C.ink;q.beginPath();q.arc(ix,iy,150,0,7);q.fill();q.fillStyle='#fff';q.beginPath();q.arc(ix+72,iy-70,46,0,7);q.fill();q.restore();
  q.globalAlpha=.10;q.fillStyle='#000';for(let y=0;y<1200;y+=8)q.fillRect(0,y,1640,3);q.globalAlpha=1;const vg=q.createRadialGradient(820,600,500,820,600,1050);vg.addColorStop(0,'rgba(5,6,30,0)');vg.addColorStop(1,'rgba(5,6,30,.75)');q.fillStyle=vg;q.fillRect(0,0,1640,1200);
  const sg=new T.PlaneGeometry(4.0,2.92,40,30);{const P=sg.attributes.position;for(let i=0;i<P.count;i++){const x=P.getX(i)/2,y=P.getY(i)/1.46;P.setZ(i,.20*(1-x*x*.5)*(1-y*y*.5))}sg.computeVertexNormals()}
  const sm=new T.Mesh(sg,new T.MeshBasicMaterial({map:ctex(sc),toneMapped:false}));sm.position.set(0,3.02,1.80);K.add(sm);const gl=new T.Mesh(sg,new T.MeshPhysicalMaterial({transparent:true,opacity:.10,roughness:.05,color:0xffffff,depthWrite:false}));gl.position.copy(sm.position).z+=.01;K.add(gl);
  // the invoice, feeding in through the top
  const[pc,o]=canvas(900,2400);o.fillStyle='#fff';o.fillRect(0,0,900,2400);['Invoice','Kestrel','Supplies','PO 2041','12 laptops','$12,960','Setup  $960','Delivery  $480','$14,400'].forEach((w,i)=>{const z=[120,150,150,120,150,150,110,110,190][i];txt(o,w,70,210+i*255,sans(z,600),i<3?rgb(mixAt(HOT,i/2)):C.ink,'left',-z*.03);o.fillStyle='#D9DBF4';o.fillRect(70,262+i*255,760,4)});
  const n=70,pg=new T.PlaneGeometry(2.3,1,1,n),P=pg.attributes.position,cv=new T.CatmullRomCurve3([[0,4.9,-.15],[0,6.1,-.12],[.0,7.1,.25],[.0,7.75,1.2],[.0,7.55,2.35],[0,6.95,3.0]].map(a=>new T.Vector3(...a)));for(let i=0;i<=n;i++){const v=cv.getPointAt(i/n);for(const k of[0,1]){P.setXYZ(i*2+k,(k?1:-1)*1.15,v.y,v.z);pg.attributes.uv.setXY(i*2+k,k,1-(1-i/n))}}
  for(let i=0;i<=n;i++)for(const k of[0,1])pg.attributes.uv.setXY(i*2+k,k,i/n);pg.computeVertexNormals();const pt=ctex(pc);const pm=new T.Mesh(pg,new T.MeshStandardMaterial({map:pt,emissiveMap:pt,emissive:0xffffff,emissiveIntensity:.25,roughness:.7,side:T.DoubleSide}));pm.castShadow=pm.receiveShadow=true;K.add(pm);
  const fl=new T.Mesh(new T.PlaneGeometry(80,80),new T.ShadowMaterial({color:0x5a1060,opacity:.42}));fl.rotation.x=-Math.PI/2;fl.position.y=-.17;fl.receiveShadow=true;s.add(fl);
  sun(s,2.6,-6,11,9,10,0xfff2ea);const b=new T.PointLight(0x7f8cff,16,8,1.6);b.position.set(0,2.6,4.2);s.add(b);
  K.rotation.y=-.44;K.position.x=2.6;c.position.set(0,5.4,20.4);c.lookAt(0,3.3,0);shot(g,s,c);const f=sans(218,600);txt(g,'It’s',120,470,f,C.ink,'left',-9);txt(g,'been',120,670,f,C.ink,'left',-9);txt(g,'read.',112,880,serif(270),'#FFFFFF','left',-4)};
// 2: twelve laptops, one word across all the screens
D.b=g=>{const[s,c]=scene('dawn',.9,26);const nx=4,ny=3,sw=640,sh=400;const[im,q]=canvas(nx*sw,ny*sh);big(q,nx*sw,ny*sh,'hot');txt(q,'read.',nx*sw/2-30,ny*sh/2+318,serif(1420),C.ink,'center',-30);
  const M=new T.MeshStandardMaterial();for(let y=0;y<ny;y++)for(let x=0;x<nx;x++){const[t,tg]=canvas(sw,sh);tg.drawImage(im,x*sw,y*sh,sw,sh,0,0,sw,sh);const L=laptop(ctex(t),97,0xe4e6fa);L.position.set((x-1.5)*3.42,(1-y)*2.3-.95,(y-1)*.9);L.rotation.y=(x-1.5)*-.07;s.add(L);
    if(x===0){const sl=new T.Mesh(new RoundedBoxGeometry(14.6,.12,2.7,4,.05),new T.MeshStandardMaterial({color:0xf4f3ff,roughness:.6}));sl.position.set(0,L.position.y-.13,L.position.z+.05);sl.castShadow=sl.receiveShadow=true;s.add(sl)}}
  sun(s,2.2,-5,10,12,10,0xffffff);c.position.set(-2.6,1.7,18.2);c.lookAt(-.12,.12,0);shot(g,s,c)};
// 3: an eye drawn with the words it is reading
D.c=g=>{paint(g,'night');const cx=W/2,cy=H/2+4,words='KESTREL SUPPLIES   PO 2041   12 X LAPTOP 14-INCH   $12,960   SETUP AND IMAGING   $960   DELIVERY   $480   TOTAL $14,400   NET 30 DAYS   ENGINEERING   PRIYA NAIR   ';
  const lid=(k,x)=>{const u=(x-cx)/900;return Math.pow(Math.max(0,1-u*u),.82)*k};const almond=()=>{g.beginPath();for(let x=cx-900;x<=cx+900;x+=10)g.lineTo(x,cy-lid(430,x));for(let x=cx+900;x>=cx-900;x-=10)g.lineTo(x,cy+lid(400,x));g.closePath()};
  const along=(f,fs,c,al,off)=>{g.globalAlpha=al;let i=off,x=f.x0;const ft=mono(fs,500);while(x<f.x1){const ch=words[i++%words.length],w=width(g,ch,ft,1),y=f.y(x),y2=f.y(x+4);g.save();g.translate(x,y);const a=Math.atan2(y2-y,4);g.rotate(a);txt(g,ch,0,0,ft,c(x));g.restore();x+=Math.max(2,(w+1)*Math.cos(a))}g.globalAlpha=1};
  // lids: rows of type that follow the curve
  for(let j=0;j<9;j++){const k=430+34+j*44,k2=400+56+j*44,al=.85*Math.pow(.74,j),cc=x=>rgb(mixAt(['#4D63FF','#C9D8FF','#FF8FB4'],x/W));along({x0:cx-900+j*6,x1:cx+900-j*6,y:x=>cy-lid(k,x)-j*3},25,cc,al,j*17);along({x0:cx-900+j*6,x1:cx+900-j*6,y:x=>cy+lid(k2,x)+j*3},25,cc,al,j*23+9)}
  g.save();almond();g.clip();const wh=g.createRadialGradient(cx,cy,200,cx,cy,900);wh.addColorStop(0,'#FFFFFF');wh.addColorStop(.55,'#E4E6FF');wh.addColorStop(1,'#A9A6F2');g.fillStyle=wh;g.fillRect(0,0,W,H);
  for(let j=0;j<22;j++)along({x0:cx-900,x1:cx+900,y:x=>cy-400+j*40+Math.sin((x-cx)/300)*4},20,()=>'#3A41B8',.13,j*31);
  const ir=392;g.fillStyle=ramp(g,['#120C40','#2A0B4E'],0,cy-ir,0,cy+ir);g.beginPath();g.arc(cx,cy,ir,0,7);g.fill();
  for(let r=ir-20,j=0;r>172;j++){const fs=14+(r-170)*.085,n=Math.floor(Math.PI*2*r/(fs*.64)),IT=words.trim().split(/ {3}/);let rs='';for(let k=j*3;rs.length+IT[k%IT.length].length+3<=n;k++)rs+=IT[k%IT.length]+'   ';for(let i=0;i<n;i++){const a=i/n*Math.PI*2+j*.37,ch=rs[i]||' ';g.save();g.translate(cx,cy);g.rotate(a);g.globalAlpha=.82+.18*Math.sin(a*3+j);txt(g,ch,0,-r,mono(fs,600),rgb(mixAt(['#FFC465','#FF8A4A','#FF4F86','#C26BFF','#FF4F86','#FF8A4A','#FFC465'],((a+1)/(Math.PI*2))%1)),'center');g.restore()}r-=fs*1.16}
  g.fillStyle='#070920';g.beginPath();g.arc(cx,cy,164,0,7);g.fill();const sh=g.createLinearGradient(0,cy-430,0,cy-150);sh.addColorStop(0,'rgba(20,14,80,.75)');sh.addColorStop(1,'rgba(20,14,80,0)');g.fillStyle=sh;g.fillRect(0,0,W,H);
  spark(g,cx,cy,58,1);g.restore();};
// 4: the invoice as a city of type, lit only by what is reading it
D.d=g=>{const[s,c]=scene('night',.10,30);s.background=new T.Color(0x07092a);s.fog=new T.Fog(0x0b0a38,15,34);
  const fl=new T.Mesh(new T.PlaneGeometry(90,90),new T.MeshStandardMaterial({color:0x4a3fa8,roughness:.8}));fl.rotation.x=-Math.PI/2;fl.receiveShadow=true;s.add(fl);
  const rows=['Net 30 days','Engineering','Kestrel Supplies','PO 2041  Priya Nair','12 laptops  $12,960','Setup $960  Delivery','Total $14,400'];const SP=[1.05,3.35];
  rows.forEach((w,i)=>{const z=(i-4)*2.45;const t=word(w,1.9,.62,x=>{const X=x-9.2,rd=i<4||(i===4&&X<SP[0]-.2),k=rd?col(mixAt(HOT,cl((X+9)/17))):col([126,134,232]);return[new T.MeshStandardMaterial({color:k,roughness:.42,emissive:k,emissiveIntensity:rd?.55:.02}),new T.MeshStandardMaterial({color:rd?k:col([92,98,210]),roughness:.6,emissive:k,emissiveIntensity:rd?.12:0})]},-.05);t.rotation.x=-Math.PI/2;t.position.set(-9.2+(i%2)*.5,0,z+.5);s.add(t)});
  const P=new T.Vector3(SP[0]-.1,.62,.95);const pl=new T.PointLight(0xffa066,120,17,1.55);pl.position.copy(P).setY(1.25);pl.castShadow=true;pl.shadow.mapSize.set(2048,2048);pl.shadow.bias=-.002;pl.shadow.radius=4;s.add(pl);const d=new T.DirectionalLight(0x5b6cff,.9);d.position.set(-6,8,-5);s.add(d);
  c.position.set(-1.5,10,10.4);c.lookAt(-.6,0,-.9);c.rotation.z+=.09;c.updateMatrixWorld();shot(g,s,c);const[x,y]=scr(P,c);spark(g,x,y,30,1.15)};
// 5: the invoice as one long ribbon, and the light runs along it
D.e=g=>{const[s,c]=scene('dawn',1.0,30);const V=(x,y,z)=>new T.Vector3(x,y,z);const cv=new T.CatmullRomCurve3([V(-12,-1.5,-5),V(-7.4,-2.2,-1),V(-3.6,-1.7,1.6),V(.6,.2,1.9),V(2.5,2.7,0),V(.5,4.0,-1.8),V(-2.2,2.6,-1.6),V(-1.6,.2,.2),V(2,-1.4,1.9),V(5.6,-.6,1.2),V(8.6,1.8,-2),V(13,3.6,-6)],false,'centripetal');
  const N=900,len=cv.getLength(),hw=.98,U=.63;const TX=8192,TY=Math.min(900,Math.round(TX*hw*2/len));const[tc,q]=canvas(TX,TY);q.fillStyle=ramp(q,['#FFFFFF','#F3F1FF','#FFF3F0'],0,0,TX,0);q.fillRect(0,0,TX,TY);q.fillStyle=ramp(q,['#7A2BEF','#F02C78','#FF5A30','#FF8A1E'],0,0,TX*U,0);q.fillRect(0,0,TX*U,TY);
  const line=(y,fs,str,fn)=>{let x=40,i=0;while(x<TX){const w=str[i++%str.length],l=width(q,w,fn(fs),-fs*.02);const split=x+l/2<TX*U;txt(q,w,x,y,fn(fs),split?'#FFFFFF':C.ink,'left',-fs*.02);x+=l+fs*.7}};
  line(TY*.60,TY*.44,['Kestrel Supplies','PO 2041','12 laptops','$12,960','Setup','$960','Delivery','$480','Total','$14,400'],z=>sans(z,600));line(TY*.86,TY*.13,['NET 30 DAYS','ENGINEERING','PRIYA NAIR','COST CENTRE 114','INVOICE 88-1407'],z=>mono(z,500));line(TY*.17,TY*.085,['IT EQUIPMENT Q1','ORDER 2041','14-INCH','QTY 12'],z=>mono(z,500));
  const ps=[],uv=[],ix=[];let nrm=V(0,1,0);const side=[];for(let i=0;i<=N;i++){const u=i/N,p=cv.getPointAt(u),t=cv.getTangentAt(u);nrm.sub(t.clone().multiplyScalar(nrm.dot(t))).normalize();const want=V(0,.35,1).sub(t.clone().multiplyScalar(t.z+.35*t.y)).normalize();nrm.lerp(want,.03).normalize();const b=t.clone().cross(nrm).normalize();side.push([p.clone(),b.clone(),nrm.clone()]);for(const k of[1,-1]){ps.push(p.x+b.x*hw*k,p.y+b.y*hw*k,p.z+b.z*hw*k);uv.push(u,k>0?0:1)}if(i<N){const j=i*2;ix.push(j,j+2,j+1,j+1,j+2,j+3)}}
  const ge=new T.BufferGeometry();ge.setAttribute('position',new T.Float32BufferAttribute(ps,3));ge.setAttribute('uv',new T.Float32BufferAttribute(uv,2));ge.setIndex(ix);ge.computeVertexNormals();const mp=ctex(tc);
  const m=new T.Mesh(ge,new T.MeshStandardMaterial({map:mp,emissiveMap:mp,emissive:0xffffff,emissiveIntensity:.72,color:0x6a6a78,toneMapped:false,roughness:.6,side:T.DoubleSide}));m.castShadow=m.receiveShadow=true;s.add(m);
  sun(s,1.9,-4,9,9,11);const wl=new T.Mesh(new T.PlaneGeometry(60,40),new T.ShadowMaterial({color:0x4a3fd0,opacity:.10}));wl.position.z=-7;wl.receiveShadow=true;s.add(wl);
  c.position.set(.2,1.4,15.5);c.lookAt(.2,.95,0);c.updateMatrixWorld();shot(g,s,c);const[p,,n]=side[Math.round(U*N)];const[x,y]=scr(p.clone().add(n.clone().multiplyScalar(.3)),c);spark(g,x,y,34,1)};
// 6: nothing but type: the line being read opens up, the rest wait
D.f=g=>{paint(g,'night');const rows=[['KESTREL SUPPLIES',74],['PO 2041',112],['12 LAPTOPS',560],['SETUP $960',138],['DELIVERY $480',96],['TOTAL $14,400',66]];let y=0;const sum=rows.reduce((a,r)=>a+r[1],0),k=H/sum;const f=sans(400,700);
  rows.forEach(([w,h0],i)=>{const h=h0*k,rd=i<2,cur=i===2;g.font=f;const m=g.measureText(w),x0=-m.actualBoundingBoxLeft,bw=m.actualBoundingBoxRight+m.actualBoundingBoxLeft,asc=m.actualBoundingBoxAscent,cap=Math.max(asc,284),pad=cur?34:Math.max(8,h*.12);g.letterSpacing='0px';
    const draw=(fill)=>{g.save();g.translate(26,y+h-pad);g.scale((W-52)/bw,(h-pad*2)/cap);txt(g,w,m.actualBoundingBoxLeft,0,f,fill,'left',0);g.restore()};
    if(rd||cur){const ex=cur?W*.60:W;g.save();g.beginPath();g.rect(0,y,ex,h);g.clip();const o=document.createElement('canvas');o.width=W;o.height=H;big(o.getContext('2d'),W,H,'hot');g.drawImage(o,0,0);draw(C.ink);g.restore();if(cur){g.save();g.beginPath();g.rect(ex,y,W-ex,h);g.clip();draw(ramp(g,['#8FA2FF','#C9D8FF'],0,y,0,y+h));g.restore();const b=g.createLinearGradient(ex,0,ex+300,0);b.addColorStop(0,'rgba(255,80,130,.55)');b.addColorStop(1,'rgba(160,60,255,0)');g.fillStyle=b;g.fillRect(ex,y,300,h);g.fillStyle='#FFF1DC';g.fillRect(ex-4,y,8,h)}}
    else draw(rgb(mixAt(['#6E80FF','#4A3CC8'],(i-3)/2)));if(i){g.fillStyle='rgba(8,11,38,.9)';g.fillRect(0,y-2,W,4)}y+=h})};
const out=document.createElement('canvas');out.width=W;out.height=H;const G=out.getContext('2d');
window.draw=(k,jpg)=>{newFrame(8);clock.t=8;G.setTransform(1,0,0,1,0,0);G.globalAlpha=1;D[k](G);const d=G.getImageData(0,0,W,H),r=rng(5);for(let i=0;i<d.data.length;i+=4){const z=(r()-.5)*7;d.data[i]+=z;d.data[i+1]+=z;d.data[i+2]+=z}G.putImageData(d,0,0);return out.toDataURL('image/jpeg',.95).slice(23)};
(async()=>{for(const[n,f,w,s]of[['Geist','Geist-Medium.ttf',500],['Geist','Geist-SemiBold.ttf',600],['Geist','Geist-Bold.ttf',700],['GeistMono','GeistMono-Medium.ttf',500],['GeistMono','GeistMono-SemiBold.ttf',600],['Serif','instrument-serif-latin-400-italic.woff2',400,'italic']]){const q=new FontFace(n,`url(/fonts/${f})`,{weight:w,style:s||'normal'});await q.load();document.fonts.add(q)}await init();window.ready=1})();
