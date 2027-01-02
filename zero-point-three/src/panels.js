// Paid, Filed, Told. Each fills the frame, each has its own camera move. s = real seconds since the panel's cue.
// They turn into one another: Clear breaks into the dots, the full stop is the drawer, the order is a chat bubble, and a
// bubble opens onto the truck. `ex` is how far the camera has gone into the next one.
import * as T from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {newFrame,W,H,C,cl,lerp,seg,out3,outE,glide,sway,rng,canvas,sans,mono,txt,width,rr,ramp,rgb,mixAt,mesh,paint,money,hold,back,clock,HOT,ICE} from './core.js';
const col=c=>new T.Color().setRGB(...c.map(v=>v/255),T.SRGBColorSpace);
const ctex=c=>{const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=16;return t};
// once a panel has played it is only ever seen again in the overview, so its last picture is kept
const kept={},keep=(k,g,s,f)=>{if(s<3){f(g,s);return}if(!kept[k]){const[c,q]=canvas(W,H);f(q,3);kept[k]=c}g.imageSmoothingQuality='high';g.drawImage(kept[k],0,0)};

// ---- Paid: 50,000 dots, one per dollar. The spark lights exactly 14,400 of them, and they spell it
const A={},STOPC=mixAt(HOT,.95);
function initPaid(){const nx=298,ny=168,px=W/nx,py=H/ny,[c,q]=canvas(W,H);txt(q,'Paid.',W/2+4,826,sans(812,700),'#000','center',-34);const[b,bg]=canvas(W,H);bg.filter='blur(5px)';bg.drawImage(c,0,0);const d=bg.getImageData(0,0,W,H).data,P=[],r=rng(3);
  for(let j=0;j<ny;j++)for(let i=0;i<nx&&P.length<50000;i++){const x=(i+.5)*px,y=(j+.5)*py;P.push({x,y,k:d[(Math.floor(y)*W+Math.floor(x))*4+3]/255+r()*1e-4,n:r()})}
  [...P].sort((a,b)=>b.k-a.k).slice(0,14400).forEach(p=>p.on=1);A.P=P;A.hot=P.filter(p=>p.on);A.hot.forEach(p=>{const u=(p.x*.85+p.y*.5)/(W*.85+H*.5);p.b=Math.round(cl(u*1.15-.06)*39);p.d=p.x+p.n*170+(p.y-H/2)*.12});A.pal=Array.from({length:40},(_,i)=>mixAt(HOT,i/39));
  A.layer=[0,2.2].map(ph=>{const[c,g]=canvas(W*2,H*2);g.scale(2,2);for(const p of P){const u=(p.x*.85+p.y*.5)/(W*.85+H*.5),w=.5+.5*Math.sin(p.x*.008+p.y*.013+Math.sin(p.x*.004)*2+ph);g.fillStyle=rgb(mixAt(['#2C3FC8','#6E7CFF','#8B5CF0'],u),.30+.38*w);g.beginPath();g.arc(p.x,p.y,1.15+.75*w,0,7);g.fill()}return c});
  const[gl,gg]=canvas(W,H);gg.filter='blur(46px)';gg.drawImage(c,0,0);gg.filter='none';gg.globalCompositeOperation='source-in';gg.fillStyle=ramp(gg,HOT,160,200,1760,900);gg.fillRect(0,0,W,H);A.glow=gl;A.gq=canvas(W,H)[0]}
const front=s=>lerp(-260,2120,sway(seg(s,-.28,.72)));
// the spark writes the word, then sinks into its full stop
const pen=s=>{const f=front(s),u=sway(seg(s,.3,.8));return[lerp(f+40,1787,u),lerp(H/2+Math.sin(f*.0052)*210,772,u)]};
const into=(s,a,b)=>s<3?Math.pow(seg(s,a,b),2.4):0;
const paidCam=s=>{const u=Math.sin(Math.PI*glide(seg(s,-.42,.86)))**2,p=pen(s),e=into(s,.82,1.5),q=sway(cl(e*5)),z=(1+.75*u)*(1+.02*seg(s,.5,3))*Math.pow(19,e);let x=lerp(W/2,p[0],u),y=lerp(H/2,p[1],u);x=lerp(cl(x,W/2/z,W-W/2/z),1787,q);y=lerp(cl(y,H/2/z,H-H/2/z),772,q);return{z,e,x:cl(x,W/2/z,W-W/2/z),y:cl(y,H/2/z,H-H/2/z)}};
// the last frame of "Clear.", as one colour per dot
export const setClear=(draw)=>{if(A.cb)return;const[c,g]=canvas(W,H);draw(g);const d=g.getImageData(0,0,W,H).data,m=new Map();for(const p of A.P){const i=(Math.floor(p.y)*W+Math.floor(p.x))*4,k=[0,1,2].map(j=>Math.round(d[i+j]/6)*6).join();m.has(k)||m.set(k,[]);p.w=Math.hypot(p.x-W/2,(p.y-H/2)*1.2)/1150;m.get(k).push(p)}A.cb=[...m];A.ci=c};
const through=(c,p)=>[W/2+(p[0]-c.x)*c.z,H/2+(p[1]-c.y)*c.z];
export const paidSpark=s=>{const c=paidCam(s);return[...through(c,pen(s)),Math.pow(c.z,.55)*(1-sway(seg(s,.72,1.0)))]};
export const paid=(g,s)=>keep('paid',g,s,(g,s)=>{paint(g,'night');const c=paidCam(s),F=front(s);g.save();g.translate(W/2,H/2);g.scale(c.z,c.z);g.translate(-c.x,-c.y);g.imageSmoothingQuality='high';
  const m=.5+.5*Math.sin(s*1.7);g.drawImage(A.layer[0],0,0,W,H);g.globalAlpha=m*.8;g.drawImage(A.layer[1],0,0,W,H);g.globalAlpha=1;
  // its glow follows behind the spark, with a soft edge
  {const q=A.gq.getContext('2d'),e=q.createLinearGradient(F-420,0,F+60,0);q.globalCompositeOperation='copy';q.drawImage(A.glow,0,0);q.globalCompositeOperation='destination-in';e.addColorStop(0,'#000');e.addColorStop(1,'rgba(0,0,0,0)');q.fillStyle=e;q.fillRect(0,0,W,H);g.save();g.globalAlpha=.5*sway(seg(s,-.2,.9));g.globalCompositeOperation='lighter';g.drawImage(A.gq,0,0);g.restore()}
  const B=A.pal.map(()=>[]),L=(W/2)/c.z+20,V=(H/2)/c.z+20;for(const p of A.hot){if(Math.abs(p.x-c.x)>L||Math.abs(p.y-c.y)>V)continue;const u=cl((F-p.d)/230);if(u>0)B[p.b].push(p,u)}
  B.forEach((l,i)=>{g.fillStyle=rgb(A.pal[i]);g.beginPath();for(let k=0;k<l.length;k+=2){const p=l[k],u=sway(l[k+1]),r=(lerp(1.2,3.15,u)+2.6*sway(seg(c.e,.25,.7)))+2.3*Math.sin(Math.PI*u)**2;g.moveTo(p.x+r,p.y);g.arc(p.x,p.y,r,0,7)}g.fill()});
  // Clear comes apart: every dot starts as a piece of it and shrinks away from the middle out
  if(s<.3&&A.cb){for(const[k,l]of A.cb){g.fillStyle=`rgb(${k})`;g.beginPath();for(const p of l){const r=5*(1-sway(seg(s,-.5+p.w*.32+p.n*.07,-.04+p.w*.32+p.n*.07)));if(r>.05){g.moveTo(p.x+r,p.y);g.arc(p.x,p.y,r,0,7)}}g.fill()}const a=1-sway(seg(s,-.5,-.4));if(a>0){g.globalAlpha=a;g.drawImage(A.ci,0,0);g.globalAlpha=1}}
  g.restore();
  const v=14400*sway(seg(s,-.3,.85)),e=sway(seg(s,.05,.5))*(1-sway(seg(s,.82,1.12)*(s<3?1:0)));const pill=(t,x,y,al)=>{const w=width(g,t,mono(26))+52,X=al?x-w:x;g.fillStyle='rgba(8,11,38,.9)';rr(g,X,y+(1-e)*(y<500?-150:150),w,62,31);g.fill();txt(g,t,X+26,y+40+(1-e)*(y<500?-150:150),mono(26),C.paper)};
  pill('1 dot = $1',84,70);pill(money(hold('pd',v))+' to Kestrel Supplies',W-84,70,1);pill(money(50000-hold('pd',v))+' left',84,H-122);const f=sway(seg(c.e,.6,.92));if(f>0){g.globalAlpha=f;g.fillStyle=rgb(STOPC);g.fillRect(0,0,W,H);g.globalAlpha=1}});

// ---- Filed: a wall of drawers; one rolls open and takes the order
const D={},DW=2.5,DH=1.25,HX=7,HY=7;let R;
const lab=(a,b,hot)=>{const[k,q]=canvas(420,170);q.fillStyle=hot?'#FFFFFF':'#E9EAFF';rr(q,0,0,420,170,18);q.fill();txt(q,a,30,80,sans(62,600),C.ink,'left',-1.5);txt(q,b,30,138,mono(38),hot?'#E8386F':'#6A6F98');return hot?new T.MeshBasicMaterial({map:ctex(k),transparent:true,toneMapped:false}):new T.MeshStandardMaterial({map:ctex(k),roughness:.8,envMapIntensity:.3,transparent:true})};
function initFiled(renderer,env){R=renderer;const s=D.s=new T.Scene();s.environment=env;s.environmentIntensity=.55;D.c=new T.PerspectiveCamera(30,W/H,.1,200);D.bg=new T.CanvasTexture(canvas(384,216)[0]);D.bg.colorSpace=T.SRGBColorSpace;D.bg.generateMipmaps=false;D.bg.minFilter=T.LinearFilter;D.all=[];const r=rng(4),nx=13,ny=13,bx=new RoundedBoxGeometry(DW-.07,DH-.07,.5,4,.06),met=new T.MeshStandardMaterial({color:0xdfe4ff,metalness:.9,roughness:.25}),hg=new T.CapsuleGeometry(.045,.62,6,14);hg.rotateZ(Math.PI/2);const MO='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(' ');
  for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const hot=i===HX&&j===HY,x=(i-6)*DW,y=(j-6)*DH,u=i/nx*.6+j/ny*.4,G=new T.Group(),z0=!hot&&r()<.1?.14:0;G.position.set(x,y,z0);s.add(G);
    const mt=new T.MeshStandardMaterial({color:col(mixAt(['#2230A8','#3F55EA','#7448E6','#A94CD0'],cl(u+(r()-.5)*.35))),roughness:.38,metalness:.15});const m=new T.Mesh(bx,mt);m.castShadow=m.receiveShadow=true;G.add(m);const h=new T.Mesh(hg,met);h.position.set(0,-.3,.36);h.castShadow=true;G.add(h);const l=new T.Mesh(new T.PlaneGeometry(1.05,.425),lab(hot?'PO 2041':MO[(i+j*5)%12]+' '+(2026-((j*3+i)%6)),hot?'Jan 2027':'PO '+(1100+((i*71+j*197)%900)),hot));l.position.set(0,.2,.257);G.add(l);
    if(!hot){D.all.push({G,z0,d:Math.hypot((i-HX)*1.5,j-HY)});continue}
    D.hot=G;D.mt=mt;D.c0=col(STOPC);D.c1=col([255,96,90]);const side=new T.MeshStandardMaterial({color:0xff8a5a,roughness:.5,side:T.DoubleSide,emissive:0xff5a3a,emissiveIntensity:.25});for(const q of[-1,1]){const p=new T.Mesh(new T.BoxGeometry(.05,DH-.35,2.3),side);p.position.set(q*(DW/2-.09),-.1,-1.15);p.castShadow=true;G.add(p)}const bt=new T.Mesh(new T.BoxGeometry(DW-.2,.05,2.3),side);bt.position.set(0,-.55,-1.15);G.add(bt);
    for(let k=0;k<17;k++){if(k===12)continue;const f=new T.Mesh(new T.BoxGeometry(DW-.34,.98+(k%3)*.05,.028),new T.MeshStandardMaterial({color:col(mixAt(['#FFB347','#FF7045','#FF3F7A','#C9D8FF'],k/16)),roughness:.7}));f.position.set(0,.02,-2.15+k*.125);f.rotation.x=-.12;f.castShadow=true;G.add(f)}
    const pg=D.page=new T.Mesh(new T.BoxGeometry(DW-.34,1.02,.028),new T.MeshStandardMaterial({color:0xffffff,roughness:.7,emissive:0xffffff,emissiveIntensity:.25}));pg.castShadow=true;G.add(pg);const[a,q]=canvas(1080,490);q.fillStyle='#FFFFFF';q.fillRect(0,0,1080,490);txt(q,'Kestrel Supplies',50,100,sans(80,600),C.ink,'left',-2);txt(q,'$14,400',50,230,sans(120,600),'#E8386F','left',-4);txt(q,'12 laptops',1030,225,sans(62,500),C.grey,'right');const e=new T.Mesh(new T.PlaneGeometry(DW-.36,.98),new T.MeshBasicMaterial({map:ctex(a),toneMapped:false}));e.position.z=.017;pg.add(e);
    D.pl=new T.PointLight(0xffa060,0,9,1.5);D.pl.position.set(0,1.5,-.9);G.add(D.pl)}
  const wall=new T.Mesh(new T.PlaneGeometry(60,40),new T.MeshStandardMaterial({color:0x070a2a}));wall.position.z=-.1;s.add(wall);const l=new T.DirectionalLight(0xffffff,2.6);l.position.set(-7,11,12);l.castShadow=true;l.shadow.mapSize.set(4096,4096);l.shadow.radius=5;l.shadow.bias=-.0004;l.shadow.normalBias=.02;Object.assign(l.shadow.camera,{left:-18,right:18,top:18,bottom:-18,near:.5,far:120});s.add(l);
  const sh=D.shade=canvas(W,H)[0],g=sh.getContext('2d'),sd=(x1,y1,a)=>{const q=g.createLinearGradient(0,H,x1,y1);q.addColorStop(0,`rgba(8,10,38,${a})`);q.addColorStop(.5,`rgba(8,10,38,${a*.55})`);q.addColorStop(1,'rgba(8,10,38,0)');g.fillStyle=q;g.fillRect(0,0,W,H)};sd(640,500,1);sd(420,620,.8)}
const V=(a,b,u)=>a.map((v,i)=>lerp(v,b[i],u));
function poseFiled(s){const open=glide(seg(s,.18,1.0)),drop=glide(seg(s,.38,1.28)),u=glide(seg(s,-.10,1.12)),d=sway(seg(s,.7,3.4)),hot=sway(seg(s,.1,.6)),e=into(s,1.38,2.0);
  D.hot.position.z=2.3*open;D.mt.color.copy(D.c0).lerp(D.c1,hot);D.mt.emissive.setRGB(1,.05,.1);D.mt.emissiveIntensity=.35*hot;D.pl.intensity=11*open;
  D.page.position.set(0,lerp(4.6,.74,drop),-.65);D.page.rotation.set(-.12,0,.10*(1-drop));D.page.visible=s>.2;
  // the neighbours give a little as it rolls out
  for(const c of D.all){const q=seg(s,.04+c.d*.055,.74+c.d*.055);c.G.position.z=c.z0+.34*Math.exp(-c.d*.16)*Math.sin(Math.PI*q)**2}
  // camera: starts against the drawer front, swings out and up to see the wall, eases in, then goes into the white of the order
  D.hot.updateMatrixWorld(true);const pv=D.page.localToWorld(new T.Vector3(.17,.12,.03)),l=new T.Vector3(...V(V([2.5,1.25,.25],[.9,.15,0],glide(seg(s,-.05,1.12))),[1.15,.25,.3],d)),dir=new T.Vector3(...V([0,0,1],[-5.3,4.85,11.4],glide(seg(s,-.05,1.05)))).normalize();
  let dist=1.5*Math.pow(13.48/1.5,u)*(1-.08*d);const k=sway(cl(e*4));dist*=Math.pow(.25/12.5,e);l.lerp(pv,k);dir.lerp(new T.Vector3(-.1,.16,1).normalize(),sway(e)).normalize();
  D.e=e;D.c.position.copy(l).addScaledVector(dir,dist);D.c.near=Math.min(.1,dist*.2);D.c.updateProjectionMatrix();D.c.up.set(.06*Math.sin(Math.PI*u),1,0);D.c.lookAt(l);D.c.updateMatrixWorld();D.s.updateMatrixWorld()}
const proj=v=>{v.project(D.c);return[(v.x+1)*W/2,(1-v.y)*H/2]};
// the spark rides down on the order as its seal
export const filedSpark=s=>{poseFiled(Math.min(s,3));const a=D.page.localToWorld(new T.Vector3(DW/2-.17,.51,.03)),z=12.5/D.c.position.distanceTo(a);return[...proj(a),Math.min(6,Math.pow(z,.8))*sway(seg(s,.3,.6))]};
export const filed=(g,s,word)=>keep('filed',g,s,(g,s)=>{poseFiled(s);if(D.at!==clock.t){D.at=clock.t;D.bg.image=mesh('night',clock.t);D.bg.needsUpdate=true;D.s.background=D.bg}R.render(D.s,D.c);g.drawImage(R.domElement,0,0,W,H);const a=1-sway(seg(s,1.42,1.72)*(s<3?1:0));g.globalAlpha=sway(seg(s,.15,.7))*a;g.drawImage(D.shade,0,0);g.globalAlpha=a;if(a>0){g.save();g.translate(0,(1-a)*120);word(g);g.restore()}const i=1-sway(seg(s,0,.16)),o=sway(seg(D.e,.72,.95));if(i>0&&s<1){g.globalAlpha=i;g.fillStyle=rgb(STOPC);g.fillRect(0,0,W,H)}if(o>0){g.globalAlpha=o;g.fillStyle='#FFFFFF';g.fillRect(0,0,W,H)}g.globalAlpha=1});

// ---- Told: the whole frame is the conversation
const ROWS=[[150,[['Your laptops are approved.',1],['Already?!',0],['That was fast',0]]],[210,[['Finance has it too.',0],['PO 2041 is filed.',1],['12 laptops',2]]],[330,[['Told.',3],['!!!',0],['Kestrel’s on it',2]]],[170,[['Who do I thank?',0],['No one had to chase it.',1],['Yes!!',0]]],[170,[['Thursday?',2],['Arrives Thursday.',1],['Telling the team now',0]]]];
const ORD={2:[.0,-9,.22],0:[.34,.3,.42],1:[.14,.1,.26],3:[.2,.16,.32],4:[.42,.36,.46]},M=[];
function initTold(){const g=canvas(8,8)[1],gp=20;let y=(H-ROWS.reduce((a,r)=>a+r[0],0)-gp*4)/2;ROWS.forEach(([h,bs],j)=>{const Z=b=>b[1]===3?h*.9:h*.42,ws=bs.map(b=>width(g,b[0],sans(Z(b),600),-Z(b)*.035)+h*.6),sc=(W-40-gp*2)/ws.reduce((a,b)=>a+b);let x=20;bs.forEach((b,i)=>{const w=ws[i]*sc;M.push({s:b[0],k:b[1],x,y,w,h,L:i?x:x-110,Q:i===bs.length-1?x+w+110:x+w,fs:Z(b)*Math.min(1,sc),at:ORD[j][i],dir:j%2?1:-1,left:b[1]===1||b[1]===3});x+=w+gp});y+=h+gp})}
// the camera backs out of the white of "!!!", then goes into "Kestrel's on it", which opens onto the truck
export const WIN=[1.45,2.35];const winU=s=>s<3?glide(seg(s,...WIN)):0;
const toldCam=s=>{const u=glide(seg(s,-.24,1.1)),z=Math.pow(26,1-u)*(1+.02*sway(seg(s,.7,3.2))),b=M.find(b=>b.s==='!!!'),v=glide(cl(u*1.15));let c={z,a:-.10*Math.sin(Math.PI*u)**2,x:lerp(b.x+b.w*.45,W/2,v),y:lerp(b.y+b.h*.82,H/2,v)};const w=winU(s);if(w>0){const k=M.find(b=>b.s[0]==='K'),q=toldWin(s,c,k);c={z:q.w/k.w,a:0,x:k.x+k.w/2-(q.x+q.w/2-W/2)/(q.w/k.w),y:k.y+k.h/2-(q.y+q.h/2-H/2)/(q.w/k.w)}}return c};
const toldWin=(s,c,k)=>{const w=winU(s),x=W/2+(k.x-c.x)*c.z,y=H/2+(k.y-c.y)*c.z;return{x:lerp(x,0,w),y:lerp(y,0,w),w:lerp(k.w*c.z,W,w),h:lerp(k.h*c.z,H,w)}};
const at=(s,px,py)=>{const c=toldCam(s),x=(px-c.x)*c.z,y=(py-c.y)*c.z,ca=Math.cos(c.a),sa=Math.sin(c.a);return[W/2+x*ca-y*sa,H/2+x*sa+y*ca,c.z]};
export const toldWindow=s=>{const w=winU(s);if(w<=0)return null;const k=M.find(b=>b.s[0]==='K'),p=at(s,k.x+(1-1)*0+k.w/2,k.y+k.h/2),z=toldCam(s).z,W0=k.w*z,base=k.h*z,h=lerp(base,Math.max(base,H),w);return{x:p[0]-W0/2,y:p[1]-h/2,w:W0,h,r:lerp(k.h*.4*z,0,w),u:w}};
export const toldSpark=s=>{const b=M.find(b=>b.k===3),p=at(s,b.x+b.w-16,b.y+14);return[p[0],p[1],Math.pow(p[2],.6)*back(glide(seg(s,.34,.85)),1.2)]};
export const told=(g,s)=>keep('told',g,s,(g,s)=>{paint(g,'hot');const c=toldCam(s);g.save();g.translate(W/2,H/2);g.rotate(c.a);g.scale(c.z,c.z);g.translate(-c.x,-c.y);
  for(const b of M){const u=seg(s,b.at,b.at+.62);if(u<=0)continue;const e=back(glide(u),.9),{x,y,w,h,k,fs}=b,dx=b.dir*(s-1)*7;g.save();g.translate(b.left?x+w*.9:x+w*.1,y+h);g.scale(e,e);g.rotate((1-e)*(b.left?.16:-.16));g.translate(-(b.left?x+w*.9:x+w*.1)+dx,-y-h);
    g.save();g.shadowColor='rgba(110,10,90,.28)';g.shadowBlur=30*c.z;g.shadowOffsetY=12*c.z;g.fillStyle=k===0?'#FFFFFF':k===1?ramp(g,[C.ink,'#2A26A8'],x,y,x+w,y+h):k===2?ramp(g,['#C9D8FF','#B9A6FF'],x,y,x+w,y+h):ramp(g,['#14185A','#4A2BD0','#A43CF0'],x,y,x+w,y+h);const r=h*.4;g.beginPath();g.roundRect(b.L,y,b.Q-b.L,h,b.left?[r,r,16,r]:[r,r,r,16]);g.fill();g.restore();
    if(b.s[0]==='K'&&s<3)g.globalAlpha=1-sway(seg(s,1.42,1.66));txt(g,b.s,x+w/2,y+h/2+fs*.345,sans(fs,600),k===1?C.paper:k===3?ramp(g,ICE,x,y,x+w,y+h):C.ink,'center',-fs*.035);g.restore()}g.restore()});
export function initPanels(renderer,env){initPaid();initFiled(renderer,env);initTold()}
