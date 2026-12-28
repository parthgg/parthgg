'use strict';
/* Fighters. Every limb is ONE continuous tube through its joints, so there are no doll seams.
   Each shape is drawn twice: once as colour, once as height. The Lamp shader then lights
   that relief: form shading, shadows cast by one body part on another, metal glints, sun rim. */
const cosi=(a,b,t)=>lerp(a,b,(1-Math.cos(Math.PI*t))/2),mid=(a,b,t=.5)=>[lerp(a[0],b[0],t),lerp(a[1],b[1],t)];
function prof(P,t){let i=0;while(i<P.length-2&&P[i+1][0]<t)i++;const a=P[i],b=P[i+1],u=clamp((t-a[0])/(b[0]-a[0]));return[cosi(a[1],b[1],u),cosi(a[2]||0,b[2]||0,u)]}
/* points -> samples {x,y,nx,ny,w}; profile rows are [t, halfWidth, sidewaysOffset] */
function tube(pts,P,N=26){const n=pts.length-1,at=t=>{const f=clamp(t)*n,i=Math.min(n-1,f|0),u=f-i,p=j=>pts[clamp(j,0,n)],a=p(i-1),b=p(i),c=p(i+1),d=p(i+2);
  return[0,1].map(k=>.5*(2*b[k]+(c[k]-a[k])*u+(2*a[k]-5*b[k]+4*c[k]-d[k])*u*u+(3*b[k]-a[k]-3*c[k]+d[k])*u*u*u))};
 const s=[];for(let i=0;i<=N;i++){const t=i/N,c=at(t),a=at(t-.02),b=at(t+.02),dx=b[0]-a[0],dy=b[1]-a[1],l=Math.hypot(dx,dy)||1,[w,o]=prof(P,t);s.push({x:c[0]+dy/l*o,y:c[1]-dx/l*o,nx:dy/l,ny:-dx/l,w})}return{s}}
const sub=(T,a,b,k=1.06,add=1)=>{const n=T.s.length-1;return{s:T.s.slice(Math.round(a*n),Math.round(b*n)+1).map(q=>({...q,w:q.w*k+add})),flat:T.flat,cut:1}};
function tpath(T,f=1){const p=new Path2D(),s=T.s;
 if(T.flat||T.cut){const e=i=>s[i];s.forEach((q,i)=>i?p.lineTo(q.x+q.nx*q.w*f,q.y+q.ny*q.w*f):p.moveTo(q.x+q.nx*q.w*f,q.y+q.ny*q.w*f));if(T.fork){const q=e(s.length-3);p.lineTo(q.x,q.y)}for(let i=s.length-1;i>=0;i--){const q=e(i);p.lineTo(q.x-q.nx*q.w*f,q.y-q.ny*q.w*f)}p.closePath();return p}
 for(let i=0;i<s.length;i++){const q=s[i],w=q.w*f;if(!T.hem||i<s.length*.7){p.moveTo(q.x+w,q.y);p.arc(q.x,q.y,w,0,TAU);p.closePath()}
  if(i){const r=s[i-1],v=r.w*f,k=[[r.x+r.nx*v,r.y+r.ny*v],[q.x+q.nx*w,q.y+q.ny*w],[q.x-q.nx*w,q.y-q.ny*w],[r.x-r.nx*v,r.y-r.ny*v]];let A=0;k.forEach((a,j)=>{const b=k[(j+1)%4];A+=a[0]*b[1]-a[1]*b[0]});if(A<0)k.reverse();k.forEach((a,j)=>j?p.lineTo(...a):p.moveTo(...a));p.closePath()}}return p}
const along=(T,o,a=0,b=1)=>{const p=new Path2D(),n=T.s.length-1;for(let i=Math.round(a*n),z=i;i<=b*n;i++){const q=T.s[i],x=q.x+q.nx*q.w*o,y=q.y+q.ny*q.w*o;i===z?p.moveTo(x,y):p.lineTo(x,y)}return p};
const spot=(T,t,o=0)=>{const n=T.s.length-1,q=T.s[Math.round(clamp(t)*n)];return[q.x+q.nx*q.w*o,q.y+q.ny*q.w*o]};
const across=(T,t,b=5,a0=1,a1=-1)=>{const n=T.s.length-1,q=T.s[Math.round(clamp(t)*n)],p=new Path2D();p.moveTo(q.x+q.nx*q.w*a0,q.y+q.ny*q.w*a0);p.quadraticCurveTo(q.x-q.ny*b*2+q.nx*q.w*(a0+a1)/2,q.y+q.nx*b*2+q.ny*q.w*(a0+a1)/2,q.x+q.nx*q.w*a1,q.y+q.ny*q.w*a1);return p};
const bl=pts=>{let X=0,Y=0;pts.forEach(p=>{X+=p[0]/pts.length;Y+=p[1]/pts.length});return f=>f===1?blob(pts):blob(pts.map(p=>[lerp(X,p[0],f),lerp(Y,p[1],f)]))};
const pl=pts=>{let X=0,Y=0;pts.forEach(p=>{X+=p[0]/pts.length;Y+=p[1]/pts.length});return f=>poly(...pts.map(p=>[lerp(X,p[0],f),lerp(Y,p[1],f)]))};
const poly=(...q)=>{const p=new Path2D();q.forEach((a,i)=>i?p.lineTo(...a):p.moveTo(...a));p.closePath();return p};
const line=(...q)=>{const p=new Path2D();p.moveTo(...q[0]);if(q.length===3)p.quadraticCurveTo(...q[1],...q[2]);else q.slice(1).forEach(a=>p.lineTo(...a));return p};
function blob(pts){const p=new Path2D(),n=pts.length;p.moveTo(...mid(pts[n-1],pts[0]));for(let i=0;i<n;i++)p.quadraticCurveTo(...pts[i],...mid(pts[i],pts[(i+1)%n]));p.closePath();return p}
/* wind-blown cloth or hair, as a flat tube */
function flow(o,len,ang,w0,w1,t,ph,amp=1,sag=0,o2={}){const N=16,c=[];let p=[...o];for(let i=0;i<=N;i++){c.push(p);const q=i/N,a=ang+sag*q*60+Math.sin(t*3.6-i*.5+ph)*24*q*amp+Math.sin(t*2.1-i*.26+ph*2)*12*q*amp;p=vec(p,len/N,a)}
 return{flat:1,...o2,s:c.map((q,i)=>{const a=c[Math.max(0,i-1)],b=c[Math.min(N,i+1)],dx=b[0]-a[0],dy=b[1]-a[1],l=Math.hypot(dx,dy)||1,u=i/N;return{x:q[0],y:q[1],nx:dy/l,ny:-dx/l,w:lerp(w0,w1,u)*(o2.leaf?Math.sin(Math.PI*clamp(.14+u*.84)):1)*(o2.root?Math.min(1,.25+u*3.2):1)+(o2.wave||0)*Math.sin(i*1.3+t*2)}})}}

const NAMES={ronin:'Ashwalker',brute:'Gatebreaker',dancer:'Tidecaller',crow:'Rookwarden'};
const INK='rgba(20,6,26,.5)',SOFT='rgba(20,6,26,.27)';
function drawFighter(c,h,who,po,t){
 const [hp,lean,hd,ffx,ffl,fbx,fbl,aU,aL,bU,bL,wa,free=0]=po,big=who==='brute',slim=who==='dancer',br=Math.sin(t*2.3)*1.5;
 /* --- drawing pair: colour + relief --- */
 const put=(s,col,z=60,o={})=>{const fn=typeof s==='function'?s:f=>tpath(s,f),p=fn(1),wm=o.d||(s.s?Math.max(...s.s.map(q=>q.w))*(s.flat?.7:1.8):26);
  c.fillStyle=col;c.fill(p);const n=o.n?o.n+2:9;for(let i=0;i<n;i++){const a=i/n*1.5,f=Math.cos(a);h.fillStyle=`rgb(${Math.min(252,z+wm*Math.sin(a))|0},${(o.m||0)*255|0},0)`;h.fill(i?fn(f):p)}return p};
 const cut=(clip,p,w=2,col=INK,dep=.22)=>{for(const g of[c,h]){g.save();if(clip)g.clip(clip);g.lineCap='round';g.lineJoin='round';g.lineWidth=g===c?w*.72:w*1.3;g.strokeStyle=g===c?col:`rgba(0,0,0,${dep*.13})`;g.stroke(p);g.restore()}};
 const trim=(clip,p,w,col,m=0)=>{for(const g of[c,h]){g.save();if(clip)g.clip(clip);g.lineCap='round';g.lineJoin='round';g.lineWidth=w;if(g===h)g.globalCompositeOperation='lighter';g.strokeStyle=g===c?col:`rgb(5,${m*255|0},0)`;g.stroke(p);g.restore()}};
 const dot=(p,r,col,z,o)=>put(f=>{const q=new Path2D();q.arc(p[0],p[1],r*f,0,TAU);return q},col,z,{d:r*1.8,n:4,...o});
 const pleats=(T,cl,n,a=.1,b=1,col=SOFT)=>{for(let i=1;i<n;i++)cut(cl,along(T,-1+2*i/n,a,b),1.7,col,.16)};
 const wraps=(T,cl,a,b,n,col=SOFT)=>{for(let i=0;i<=n;i++)cut(cl,across(T,lerp(a,b,i/n),i%2?6:-3),1.8,col,.24)};
 /* --- skeleton --- */
 const up=180-lean,hip=[0,-hp+br*.4],chest=vec(hip,big?92:slim?84:86,up),nk=vec(chest,big?24:27,up-hd*.4),head=vec(nk,big?16:19,up-hd),tl=slim?97:91,sl=slim?98:93;
 const S=big?1.12:1,fF=[ffx*S,-ffl-14],fB=[fbx*S,-fbl-14],[kF,aF]=ik([6,hip[1]+4],fF,tl,sl,-1),[kB,aB]=ik([-8,hip[1]+4],fB,tl,sl,-1);
 const sF=vec(chest,big?25:slim?9:13,270-lean),sB=vec(chest,big?24:slim?10:14,90-lean),ua=big?76:61,fa=big?74:60,eF=vec(sF,ua,aU),hF=vec(eF,fa,aL);
 const grip={ronin:-19,brute:66,crow:-62}[who];let eB,hB;if(grip!==undefined)[eB,hB]=ik(sB,vec(hF,grip,wa),ua,fa,1);else{eB=vec(sB,ua,bU);hB=vec(eB,fa,bL)}
 if(free>0&&grip!==undefined){const e=vec(sB,ua,bU),n=vec(e,fa,bL);eB=mid(eB,e,free);hB=mid(hB,n,free)}
 const lim=(a,j,b)=>[a,mid(a,j),j,mid(j,b),b],hv=(x,y)=>{const a=(lean+hd)*D,k=Math.cos(a),s=Math.sin(a);return[head[0]+x*k-y*s,head[1]+x*s+y*k]},wp=(d,s)=>vec(vec(hF,d,wa),s,wa+90);
 const wind=-88-lean*.15;
 const fist=(e,p,col,r,z)=>{const a=Math.atan2(p[0]-e[0],p[1]-e[1])/D,q=(f,s)=>vec(vec(p,f*r,a),s*r,a+90),b=put(bl([q(-.9,-.75),q(.2,-1.05),q(1.15,-.75),q(1.25,.35),q(.6,1.1),q(-.8,.8)]),col,z,{d:r*1.9});for(const s of[-.45,.02,.48])cut(b,line(q(.25,s),q(1.3,s*1.05)),1.5,INK,.2);cut(b,line(q(-.5,.5),q(.2,.75),q(.75,.35)),1.6)};
 const foot=(a,k,col,z,sole)=>{const q=(x,y)=>[a[0]+x*k,a[1]+y*k];put(bl([q(-15,13),q(-15,3),q(-9,-9),q(4,-13),q(15,-3),q(32,3),q(37,10),q(33,14),q(8,14)]),col,z,{d:22});const s=put(pl([q(-16,11),q(38,11),q(36,15.5),q(-15,15.5)]),sole,z,{d:6,n:2});return q};

 /* ================= ASHWALKER ================= */
 if(who==='ronin'){
  const TEAL='#2c8794',DEEP='#1f6675',LIN='#e8d3ae',RED='#d8432f',LEA='#6a4334',STEEL='#dfe8ea',GOLD='#e0a248',SK='#b87955';
  for(const[l,a,w,ph,sg]of[[150,wind+15,9,2,.12],[225,wind,12,0,.1]]){const T=flow(vec(nk,8,-90),l,a,w,w*1.25,t,ph,1,sg,{fork:1}),p=put(T,RED,8);pleats(T,p,4,.05,1);trim(p,along(T,0,.8,.86),30,'#f0a03e');cut(p,across(T,.79,0),1.6);cut(p,across(T,.88,0),1.6)}
  {const T=flow([hip[0]-10,hip[1]-8],108,-26+lean*.4,20,30,t,1,.4,-.2),p=put(T,DEEP,12);pleats(T,p,5);trim(p,along(T,.86),4,LIN)}
  // scabbard
  const a=[hip[0]+16,hip[1]-9],b=vec(a,140,-68),M=mid(a,b);M[1]+=7;const sc=put(tube([a,M,b],[[0,6],[1,4.5]]),'#5a1f2a',50,{m:.35});for(const u of[.12,.3,.96])trim(sc,across(tube([a,M,b],[[0,6],[1,4.5]]),u,0),6,GOLD,1);
  // legs: one hakama, joined between the knees
  const LP=[[0,23],[.28,27,2],[.5,24,1],[.72,28,-2],[.9,35,-5],[1,37,-6]],bot=(k,a)=>mid(k,a,.8);
  const leg=(o,k,a,z)=>{const L=tube(lim([o,hip[1]],k,a),[[0,12],[.5,13],[.7,14,-3],[.9,9],[1,8]]),q=foot(a,1,'#e6d6bb',z,LEA);const lp=put(sub(L,.6,1,1,0),'#d9c4a0',z);wraps(L,lp,.7,1,5);trim(null,line(q(4,-10),q(14,0),q(24,3)),3,RED);
   const H=Object.assign(tube(lim([o,hip[1]],k,bot(k,a)),LP),{hem:1}),p=put(H,z>50?TEAL:DEEP,z);pleats(H,p,6,.12,1);for(const[u,v]of[[-.9,-.15],[-.95,.1],[-.8,.3]]){const K=spot(H,.5,-.7);cut(p,line(K,[lerp(K[0],k[0],.8)+u*8,k[1]-8+v*30],[k[0]+18*(1+u),k[1]-20+v*58]),2,INK,.25)}trim(p,across(H,.965,2),4.5,LIN);cut(p,across(H,.925,2),1.4);return H};
  leg(-8,kB,aB,22);
  put(bl([[hip[0]-23,hip[1]-4],[hip[0]+22,hip[1]-6],mid([5,hip[1]],kF,.75),[0,lerp(hip[1],Math.max(kF[1],kB[1]),.72)],mid([-8,hip[1]],kB,.75)]),TEAL,46,{d:26});
  // far arm
  const slv=(s,e,hn,z)=>{const A=tube(lim(s,e,hn),[[0,13],[.2,15,1],[.5,11],[.65,12,-1],[.92,7],[1,7]]),ap=put(sub(A,.5,1,1,0),SK,z);const g=put(sub(A,.62,.95,1.05,1.2),LEA,z+3,{m:.25});wraps(A,g,.66,.92,4,INK);trim(g,along(A,.35,.63,.93),3.4,STEEL,1);trim(g,along(A,-.3,.63,.93),3.4,STEEL,1);
   const E=mid(e,hn,.42),dn=[Math.sin(t*2.6)*4-6,34+Math.cos(t*2)*3],K=Object.assign(tube(lim(s,e,E),[[0,15],[.2,18],[.5,18],[.8,21,-1],[1,23,-2]]),{hem:1}),kp=put(K,z>50?TEAL:DEEP,z+4);
   const hang=put(bl([mid(s,e,.62),e,E,[E[0]+dn[0]*.4+4,E[1]+dn[1]*.75],[E[0]+dn[0]-10,E[1]+dn[1]+6],[e[0]+dn[0]-10,e[1]+dn[1]+2],[mid(s,e,.62)[0]-6,mid(s,e,.62)[1]+18]]),z>50?TEAL:DEEP,z+2,{d:16});
   for(const u of[.3,.55,.8])cut(hang,line(mid(e,E,u),[e[0]+dn[0]*.5+u*14,e[1]+20],[e[0]+dn[0]+u*22-8,e[1]+dn[1]+4]),2,SOFT,.2);cut(kp,line(spot(K,.5,-.9),spot(K,.42,-.1),spot(K,.28,.4)),2.2,INK,.25);cut(kp,line(spot(K,.52,-.9),spot(K,.52,0),spot(K,.5,.7)),2,INK,.22);cut(kp,line(spot(K,.55,-.9),spot(K,.66,-.2),spot(K,.74,.5)),2,SOFT,.2);trim(kp,across(K,.97,3),4.5,LIN);fist(e,hn,SK,8.5,z+6)};
  slv(sB,eB,hB,26);
  // torso: crossed kimono, one form from hip to neck
  const T=tube([hip,vec(hip,34,up+3),vec(hip,70,up-3),vec(chest,8,up),nk],[[0,20],[.24,18.5],[.5,23,1],[.72,25,0],[.86,17,-1],[1,9]]),tp=put(T,TEAL,56);
  const inn=pl([spot(T,1,-.7),spot(T,.8,-.85),spot(T,.36,-.35),spot(T,.95,.6)]);put(inn,SK,96,{d:8});trim(tp,line(spot(T,1,.9),spot(T,.7,-.1),spot(T,.26,-.75)),9,LIN);cut(tp,line(spot(T,1,.9),spot(T,.7,-.1),spot(T,.26,-.75)),1.6);trim(tp,line(spot(T,.95,-1),spot(T,.7,-.75),spot(T,.5,-.5)),7,LIN);
  for(const u of[.32,.42,.54])cut(tp,line(spot(T,u,1),spot(T,u+.07,.45),spot(T,u+.2,.1)),2,SOFT,.22);
  leg(5,kF,aF,62);
  const O=sub(T,.0,.2,1.12,1.5),op=put(O,RED,96,{d:18});for(const u of[.25,.5,.75])cut(op,across(O,u,2),1.7,INK,.25);const kn=spot(O,.5,.1);const s1=flow(kn,70,8+lean*.2,7,11,t,4,.45,0,{fork:1}),s2=flow(kn,54,-14+lean*.2,6,10,t,5,.5,0,{fork:1});for(const s of[s2,s1]){const p=put(s,RED,118);pleats(s,p,3)}dot(kn,8,RED,128);
  // head
  put(bl([hv(-13,-13),hv(9,-15),hv(14,-5),hv(19,3),hv(15,7),hv(15,14),hv(6,21),hv(-11,13)]),SK,100);put(bl([hv(-17,-12),hv(-4,-13),hv(-8,6),hv(-10,17),hv(-20,14)]),'#231726',104,{d:10});
  const sf=put(bl([hv(-22,10),hv(-6,8),hv(18,5),hv(23,15),hv(12,28),hv(-10,32),hv(-24,25)]),RED,112,{d:30});for(const y of[0,7,14])cut(sf,line(hv(-22,14+y),hv(0,19+y),hv(22,10+y*.8)),2,INK,.26);
  // straw hat
  const hat=f=>{const p=new Path2D(),k=(x,y)=>hv(2+(x-2)*f,-14+(y+14)*f);p.moveTo(...k(-56,0));p.quadraticCurveTo(...k(-26,-21),...k(-3,-46));p.quadraticCurveTo(...k(2,-50),...k(7,-46));p.quadraticCurveTo(...k(28,-20),...k(60,3));p.quadraticCurveTo(...k(4,-3),...k(-56,0));p.closePath();return p};
  const ht=put(hat,'#c08a4a',128,{d:40});for(let i=-5;i<=5;i++)cut(ht,line(hv(2,-48),hv(2+i*5,-22),hv(2+i*11.5,4)),1.2,'rgba(60,24,18,.55)',.14);for(const v of[-34,-24,-15,-7])cut(ht,line(hv(-60,v+13),hv(2,v+1),hv(64,v+15)),1.5,'rgba(60,24,18,.6)',.18);trim(ht,line(hv(-55,-1),hv(2,-6),hv(59,1)),3.4,'#7a4a2c');cut(null,line(hv(-6,-4),hv(1,14),hv(9,24)),1.8,'#7d2320',.1);
  // katana
  const bd=f=>{const p=new Path2D(),k=(d,s)=>wp(d,s*f);p.moveTo(...k(14,-4.6));p.quadraticCurveTo(...k(100,-10),...k(186,9));p.quadraticCurveTo(...k(100,2),...k(14,4.6));p.closePath();return p};const bp=put(bd,STEEL,150,{d:8,m:1,over:1});c.save();c.clip(bp);c.strokeStyle='#8fa3b4';c.lineWidth=2.6;c.stroke(line(wp(14,1),wp(100,-5),wp(186,9)));c.strokeStyle='#ffffff';c.lineWidth=1.2;c.stroke(line(wp(14,3.6),wp(100,.5),wp(186,9)));c.restore();
  const hn=put(tube([wp(-36,0),wp(12,0)],[[0,5],[1,4.6]],6),'#3b1a24',150,{over:1});for(let i=0;i<6;i++)trim(hn,line(wp(-34+i*8,-5),wp(-26+i*8,5)),1.8,LIN);dot(wp(-36,0),5.5,GOLD,152,{m:1});put(pl([wp(10,-12),wp(15,-12),wp(15,12),wp(10,12)]),GOLD,160,{m:1,d:8,n:3});
  slv(sF,eF,hF,128);
  // lacquered shoulder guard, five laced rows
  const da=aU*.45;for(let i=4;i>=0;i--){const o=vec(vec(sF,-15+i*9,da),0,0),q=(x,y)=>vec(vec(o,y,da),x,da+90),w=17+i*1.7,p=put(bl([q(-w,0),q(-w*.5,-4),q(w*.5,-4),q(w,0),q(w+1,11),q(0,14),q(-w-1,11)]),i%2?'#7b2430':'#8f2c35',198-i*3,{d:14,m:.45,n:4});trim(p,line(q(-w,9),q(0,12),q(w,9)),2.2,GOLD,1);for(let j=-2;j<3;j++)trim(p,line(q(j*6,0),q(j*6.2,7)),2,LIN)}
  return{eye:[hv(9,-2),hv(16,-1)],col:'255,190,90'}}

 /* ================= GATEBREAKER ================= */
 if(big){
  const SK='#a4574a',SK2='#7d3d3d',IRON='#7d8494',GOLD='#eeb04a',CL='#7c2440',FUR='#4a2f33',BONE='#f0dcb8',LEA='#5d3932',HAIR='#e9d9c6';
  for(let i=0;i<9;i++){const T=flow(hv(-8-i%3*5,-24+i*6),128-i*6,-78+i*9+(i%2)*7,14,1,t,i*.8,.6,.06,{root:1}),p=put(T,i%2?HAIR:'#c9ad9c',10+i*2);cut(p,along(T,.25,.05,.95),1.3,SOFT,.15);cut(p,along(T,-.3,.05,.8),1.3,SOFT,.15)}
  const arm=(s,e,hn,z)=>{const A=tube(lim(s,e,hn),[[0,24],[.14,31,1],[.3,25,2],[.4,23,1],[.5,18],[.62,26,-2],[.8,20],[.95,13],[1,14]]),p=put(A,z>50?SK:SK2,z);cut(p,line(spot(A,.05,.7),spot(A,.24,.1),spot(A,.3,-.9)),2.6,INK,.3);cut(p,line(spot(A,.27,.55),spot(A,.38,.3),spot(A,.48,.5)),2.2,INK,.25);cut(p,line(spot(A,.5,-.7),spot(A,.6,-.1),spot(A,.74,.1)),2.2,INK,.25);cut(p,line(spot(A,.52,.8),spot(A,.62,.4),spot(A,.72,.4)),1.8,SOFT,.2);
   for(const u of[.3,.345])trim(p,across(A,u,5),3.6,'#ffb45c');const G=sub(A,.68,.95,1.08,2),g=put(G,LEA,z+4,{m:.3});wraps(G,g,.12,.9,4,INK);for(const u of[.08,.92])trim(g,across(G,u,3),5,GOLD,1);for(const o of[-.5,0,.5])dot(spot(G,.5,o),3.4,GOLD,z+44,{m:1});fist(e,hn,z>50?SK:SK2,16,z+8)};
  arm(sB,eB,hB,18);
  const leg=(o,k,a,z)=>{const L=tube(lim([o,hip[1]+2],k,a),[[0,33],[.25,39,2],[.5,25],[.68,27,-4],[.9,17,-1],[1,17]]);foot(a,1.45,LEA,z,'#2d1a1e');const p=put(L,z>50?SK:SK2,z);const Q=sub(L,0,.56,1.04,2),q=put(Q,z>50?CL:'#5a1830',z+3);pleats(Q,q,5,.05,1);cut(q,line(spot(Q,.98,-.8),spot(Q,.75,-.2),spot(Q,.5,.5)),2.4,INK,.26);cut(q,line(spot(Q,.98,-.6),spot(Q,.88,.1),spot(Q,.78,.8)),2.2,INK,.24);trim(q,across(Q,.94,3),6,GOLD);
   const F=sub(L,.66,.99,1.16,3),f=put(F,FUR,z+5);for(let i=0;i<18;i++){const u=.06+(i*.37%1)*.86,v=-.9+(i*.61%1)*1.8;cut(f,line(spot(F,u,v),spot(F,u+.13,v*1.03)),2.4,i%3?INK:'#8f6257',.2)}const sh=put(bl([spot(F,.02,-1.2),spot(F,.0,.1),spot(F,.5,.35),spot(F,.96,.0),spot(F,.98,-1.1),spot(F,.5,-1.25)]),IRON,z+38,{m:.9,d:22});cut(sh,line(spot(F,.05,-.5),spot(F,.95,-.55)),2,INK,.3);for(const u of[.2,.8])trim(sh,line(spot(F,u,-1.2),spot(F,u,.2)),4,GOLD,1);
   dot(k,15,IRON,z+44,{m:.9});dot(k,6,GOLD,z+66,{m:1})};
  leg(-13,kB,aB,16);
  const T=tube([hip,vec(hip,32,up+4),vec(hip,72,up-2),vec(chest,10,up),nk],[[0,35],[.22,40,-2],[.48,45,0],[.68,48,1],[.84,35,2],[1,20]]),p=put(T,SK,50,{d:76});
  // chest, abdomen, ribs
  cut(p,line(spot(T,.86,-.05),spot(T,.56,.02),spot(T,.44,-.18)),3,INK,.3);cut(p,line(spot(T,.62,-1),spot(T,.45,-.6),spot(T,.5,-.05)),3.4,INK,.34);cut(p,line(spot(T,.5,.05),spot(T,.44,.5),spot(T,.58,.95)),3.2,INK,.32);cut(p,line(spot(T,.42,-.28),spot(T,.2,-.42),spot(T,.02,-.3)),2.6,INK,.28);for(const u of[.36,.26,.16])cut(p,line(spot(T,u+.02,-.85),spot(T,u-.02,-.4),spot(T,u+.02,.12)),2.4,INK,.26);for(const u of[.42,.35,.28])cut(p,line(spot(T,u,1),spot(T,u+.03,.72),spot(T,u-.04,.42)),2.2,SOFT,.24);cut(p,line(spot(T,.95,.8),spot(T,.86,.4),spot(T,.8,-.1)),2.4,SOFT,.24);
  // ember war-paint
  for(const o of[.32,.48,.64])trim(p,line(spot(T,.76,o),spot(T,.66,o-.08),spot(T,.55,o)),3.4,'#ffb45c');
  const bt=tube([spot(T,.88,-.75),spot(T,.55,-.1),spot(T,.12,.85)],[[0,7],[1,8]],16),bb=put(bt,LEA,120,{d:12});trim(bb,along(bt,.75),1.6,GOLD);trim(bb,along(bt,-.75),1.6,GOLD);for(const u of[.2,.4,.6,.8])dot(spot(bt,u),3.6,GOLD,132,{m:1});
  leg(8,kF,aF,58);
  // shimenawa rope belt
  const R=sub(T,0,.13,1.1,3),lc=flow(spot(T,.03,-.25),112,1,25,20,t,4,.18),lp=put(lc,CL,112);pleats(lc,lp,4);trim(lp,along(lc,.9),4,GOLD);trim(lp,along(lc,-.9),4,GOLD);trim(lp,across(lc,.9,0),7,GOLD);{const q=spot(lc,.5);trim(lp,(()=>{const z=new Path2D();z.arc(q[0],q[1],11,.4,5.6);return z})(),4,GOLD);dot(q,4,GOLD,130)}
  const rp=tube([spot(R,.45,1),spot(R,.35,0),spot(R,.45,-1)],[[0,11],[.5,13],[1,11]],18),r=put(rp,'#dcb67c',134,{d:26});for(let i=0;i<13;i++)cut(r,line(spot(rp,i/13,-1),spot(rp,i/13+.1,1)),2.2,'rgba(80,35,20,.7)',.3);
  for(const u of[.24,.76]){const a=spot(rp,u,0),s=Math.sin(t*2+u*9)*3;put(pl([[a[0]-6,a[1]+8],[a[0]+7,a[1]+8],[a[0]+7+s,a[1]+22],[a[0]+14+s,a[1]+22],[a[0]+9+s*2,a[1]+42],[a[0]-3+s*2,a[1]+42],[a[0]+1+s,a[1]+27],[a[0]-7+s,a[1]+27]]),'#fbf0dc',142,{d:5,n:2})}
  // head: gilded oni mask
  put(bl([hv(-26,-24),hv(2,-32),hv(20,-20),hv(18,14),hv(-6,26),hv(-26,14)]),SK2,92);
  for(const[o,l,z]of[[-10,46,96],[13,58,132]]){const H=tube([hv(o,-20),hv(o+15,-36),hv(o+17,-30-l*.62),hv(o+6,-24-l)],[[0,10],[.45,7.5],[.8,4],[1,.8]],18),q=put(H,BONE,z,{m:.2});for(let i=1;i<8;i++)cut(q,across(H,i/11,3),1.6,'rgba(90,40,30,.6)',.26)}
  const mk=put(bl([hv(-10,-28),hv(12,-30),hv(26,-20),hv(31,-8),hv(39,2),hv(31,8),hv(34,18),hv(26,32),hv(8,34),hv(-8,18)]),GOLD,120,{m:.85,d:34});cut(mk,line(hv(2,-20),hv(18,-14),hv(33,-13)),5,'#7a2f1d',.35);cut(mk,line(hv(6,2),hv(18,8),hv(30,3)),2.6,INK,.3);cut(mk,line(hv(-2,-4),hv(4,10),hv(2,26)),2.4,INK,.26);cut(mk,line(hv(8,17),hv(20,14),hv(34,17)),7,'#2a0a12',.5);cut(mk,line(hv(10,28),hv(20,31),hv(29,26)),2,INK,.24);for(const x of[13,19,25])put(pl([hv(x-2.4,14),hv(x+2.4,14),hv(x,20)]),BONE,150,{d:4,n:2});for(const x of[11,27])put(tube([hv(x,22),hv(x+3,14),hv(x+1,4)],[[0,4.2],[.6,3],[1,.6]],8),BONE,154,{m:.2});
  // the bell hammer
  const hd2=put(tube([wp(-60,0),wp(150,0)],[[0,7],[1,7]],8),LEA,146,{over:1});for(let i=0;i<9;i++)trim(hd2,line(wp(-56+i*9,-8),wp(-48+i*9,8)),2.2,'#c99a5b');for(const d of[-58,30,98])put(pl([wp(d,-9),wp(d+7,-9),wp(d+7,9),wp(d,9)]),GOLD,156,{m:1,d:8,n:3});
  const H=pl([wp(106,-56),wp(118,-68),wp(180,-68),wp(192,-56),wp(192,56),wp(180,68),wp(118,68),wp(106,56)]),hp2=put(H,IRON,140,{m:.8,d:70,n:8,over:1});for(const s of[-1,1]){const q=put(pl([wp(102,s*30),wp(196,s*30),wp(196,s*43),wp(102,s*43)]),GOLD,196,{m:1,d:14,n:4});for(const d of[112,132,152,172,188])dot(wp(d,s*36.5),2.6,'#7a4a22',206)}{const o=wp(149,0),z=new Path2D();z.arc(o[0],o[1],19,.5,5.7);cut(hp2,z,4,INK,.4);const y=new Path2D();y.arc(o[0],o[1],9,2.4,7.6);cut(hp2,y,3.4,INK,.4)}cut(hp2,line(wp(120,-66),wp(130,-54),wp(124,-46)),2,INK,.35);cut(hp2,line(wp(180,66),wp(168,56),wp(172,46)),2,INK,.35);
  arm(sF,eF,hF,122);
  // layered iron shoulder
  for(let i=2;i>=0;i--){const da=aU*.35,o=vec(sF,-13+i*17,da),q=(x,y)=>vec(vec(o,y,da),x,da+90),w=37-i*2,g=put(bl([q(-w,3),q(-w*.6,-15),q(w*.6,-15),q(w,3),q(w,17),q(0,23),q(-w,17)]),i?'#6c7282':IRON,192-i*6,{m:.85,d:32});trim(g,line(q(-w,15),q(0,20),q(w,15)),4,GOLD,1);for(const x of[-.62,0,.62])dot(q(x*w,5),3.2,GOLD,226-i*6,{m:1});cut(g,line(q(-w*.7,-4),q(-w*.3,-7),q(0,-5)),1.6,SOFT,.2)}
  return{eye:[hv(13,-7),hv(27,-5)],col:'255,120,40'}}

 /* ================= TIDECALLER ================= */
 if(slim){
  const RO='#d96a86',RD='#a63f68',AQ='#5fe0cf',IV='#f7e3d2',HAIR='#3a2148',GOLD='#f2bb5a',SK='#c98a6a',LEG='#4b2a5c';
  const ring=(p,z)=>{const C=(r)=>{const q=new Path2D();q.arc(p[0],p[1],r,0,TAU);return q},don=f=>{const q=new Path2D(),m=23,w=6*f;q.arc(p[0],p[1],m+w,0,TAU);q.closePath();q.moveTo(p[0]+m-w,p[1]);q.arc(p[0],p[1],m-w,0,TAU,true);q.closePath();return q};
   for(let i=0;i<6;i++){const a=t*1.4+i*TAU/6,v=(r,b)=>[p[0]+Math.cos(a+b)*r,p[1]+Math.sin(a+b)*r];put(pl([v(27,-.16),v(39,.24),v(27,.24)]),IV,z,{m:1,d:5,n:2})}const g=put(don,GOLD,z,{m:1,d:14});c.lineWidth=2;c.strokeStyle='#fff3cf';c.stroke(C(27.5));for(let i=0;i<8;i++){const a=t*1.4+i*TAU/8;cut(g,line([p[0]+Math.cos(a)*18,p[1]+Math.sin(a)*18],[p[0]+Math.cos(a+.2)*28,p[1]+Math.sin(a+.2)*28]),1.6)}};
  // hair: one mass of layered locks from a high knot
  const kt=hv(-15,-20);for(let i=0;i<8;i++){const T=flow(kt,215-i*15,-66+i*7,14-i*.6,1.2,t,i*.5,.8,.16,{root:1}),p=put(T,i%3===1?'#5b3468':HAIR,6+i*3);for(const o of[-.45,0,.45])cut(p,along(T,o,.02,.95),1.1,i%2?'rgba(210,130,170,.32)':SOFT,.14)}
  // drifting shawl
  {const T=flow(vec(sB,4,0),235,-64,8,14,t,3.4,1,.22),p=put(T,AQ,4);pleats(T,p,3);trim(p,along(T,.8),2,IV)}
  {const T=flow([hip[0]-9,hip[1]-10],152,-24,15,33,t,3,.42),p=put(T,RD,12);pleats(T,p,6);trim(p,across(T,.95,0),7,GOLD)}
  const arm=(s,e,hn,z)=>{const A=tube(lim(s,e,hn),[[0,8],[.12,10.5,.5],[.3,8.6],[.5,7],[.62,8.4,-.6],[.92,5],[1,5]]),p=put(A,SK,z);const Q=sub(A,.0,.24,1.18,1.5),q=put(Q,RO,z+4);trim(q,across(Q,.92,3),3.4,GOLD);cut(q,line(spot(Q,.1,-.8),spot(Q,.5,0),spot(Q,.8,.6)),1.6,SOFT);
   const F=flow(spot(A,.58,-.2),66,-10+(e[0]>hn[0]?10:-12),9,17,t,z,.55),f=put(F,RO,z+2);pleats(F,f,4);trim(f,across(F,.93,0),4,GOLD);const G=sub(A,.56,.93,1.16,1.6),g=put(G,LEG,z+5);wraps(G,g,.15,.85,4,'rgba(255,190,120,.6)');for(const u of[.04,.96])trim(g,across(G,u,2),3.6,GOLD,1);fist(e,hn,SK,6.4,z+6)};
  arm(sB,eB,hB,20);ring(vec(hB,21,bL),30);
  const leg=(o,k,a,z)=>{const L=tube(lim([o,hip[1]+2],k,a),[[0,17],[.2,19,1],[.5,11],[.66,13,-2.5],[.9,6.5],[1,7]]);foot(a,.82,RD,z,GOLD);const p=put(L,LEG,z);cut(p,line(spot(L,.47,.7),spot(L,.52,0),spot(L,.47,-.7)),1.8,SOFT,.2);const G=sub(L,.55,.97,1.1,1.5),g=put(G,IV,z+5);cut(g,along(G,-.35,0,1),1.8,INK,.24);for(const u of[.3,.62])cut(g,across(G,u,3),1.6,SOFT,.2);for(const u of[.05,.95])trim(g,across(G,u,3),3.6,GOLD,1);dot(k,9,GOLD,z+22,{m:1});dot(k,4,AQ,z+36)};
  leg(-6,kB,aB,20);
  const T=tube([hip,vec(hip,32,up+5),vec(hip,64,up-4),vec(chest,8,up),nk,vec(nk,10,up-hd)],[[0,18,1],[.2,14],[.36,13],[.56,17.5,-2],[.7,15],[.83,8],[1,6.5]]),p=put(T,SK,56);const B=sub(T,0,.74,1.05,.8),b=put(B,RO,58);trim(b,line(spot(B,.98,.8),spot(B,.7,-.1),spot(B,.42,-.9)),5,IV);cut(b,line(spot(B,.98,.8),spot(B,.7,-.1),spot(B,.42,-.9)),1.4);trim(b,across(B,.96,3),4,GOLD);cut(b,line(spot(B,.4,1),spot(B,.55,.4),spot(B,.75,.3)),1.8,SOFT,.2);cut(b,line(spot(B,.32,1),spot(B,.44,.3),spot(B,.5,-.4)),1.8,SOFT,.2);
  put(sub(T,.8,.88,1.1,1),GOLD,86,{m:1});
  leg(5,kF,aF,60);
  {const S=flow([hip[0]+1,hip[1]-8],138,9,17,31,t,4.4,.32),q=put(S,RO,92);pleats(S,q,6);trim(q,across(S,.95,0),7,GOLD);for(let i=0;i<3;i++){const o=spot(S,.78,-.55+i*.55),z=new Path2D();z.arc(o[0],o[1],7,Math.PI*.9,Math.PI*2.4);trim(q,z,2.4,IV)}}
  const W2=sub(T,.05,.24,1.13,2),w=put(W2,AQ,98,{d:20});for(const u of[.3,.6])cut(w,across(W2,u,2),1.6,INK,.24);const kn=spot(W2,.4,-.2);for(const[l,a,q]of[[104,14,5],[84,-6,6]]){const F=flow(kn,l,a,6,9,t,q,.55,0,{fork:1}),f=put(F,AQ,112);pleats(F,f,3)}dot(kn,7.5,GOLD,122,{m:1});
  // face in profile, hair cap, tide crown
  const fc=put(bl([hv(-13,-15),hv(6,-18),hv(14,-10),hv(14.5,-3),hv(20,3),hv(14.5,6),hv(16,11),hv(12,18),hv(3,19),hv(-9,9)]),SK,92,{d:26});cut(fc,line(hv(12,9.5),hv(17,9)),2,'#8e2f45',.1);cut(fc,line(hv(6,-8),hv(11,-10.5),hv(16,-8.5)),1.8,HAIR,.1);trim(fc,line(hv(3,4),hv(10,5.5)),2,AQ);
  const hc=put(bl([hv(-21,-6),hv(-19,-24),hv(-3,-31),hv(13,-24),hv(17,-12),hv(8,-15),hv(0,-9),hv(-2,3),hv(-7,13),hv(-17,9)]),HAIR,112,{d:28});for(let i=0;i<5;i++)cut(hc,line(hv(14-i*4,-15+i*3),hv(-2-i*2,-24+i*4),hv(-17,-20+i*3)),1.2,'rgba(210,130,170,.36)',.18);{const L=flow(hv(3,-10),40,8,3.6,.8,t,1,.4);put(L,HAIR,118)}
  dot(kt,7.5,GOLD,120,{m:1});{const M=tube([hv(-12,-42),hv(-5,-29),hv(8,-28),hv(19,-41)],[[0,.6],[.5,5],[1,.6]],14);put(M,AQ,136,{m:.6});dot(hv(2,-27),4,GOLD,146,{m:1})}dot(hv(-5,7),3,GOLD,136,{m:1});
  ring(vec(hF,21,aL),134);arm(sF,eF,hF,128);
  return{eye:[hv(8,-3),hv(14,-3)],col:'140,255,230'}}

 /* ================= ROOKWARDEN ================= */
 const IN='#4b55a8',ID='#343a7c',BK='#272544',BK2='#3b3a66',BONE='#efe0c2',LEA='#6b4a3c',GOLD='#d6b04e',LIM='#c8dc62',SK='#a9785c';
 const feather=(o,L,a,w,col,z)=>{const m=vec(o,L*.5,a+3),e=vec(o,L,a),T=tube([o,m,e],[[0,w*.35],[.35,w],[.72,w*.8],[1,.6]],12),p=put({...T,flat:1},col,z,{d:9,n:3});cut(p,along(T,0,0,1),1.6,'rgba(170,175,235,.5)',.1);for(let i=2;i<7;i++){cut(p,line(spot(T,i/8,0),spot(T,i/8+.1,.95)),.9,SOFT,.14);cut(p,line(spot(T,i/8,0),spot(T,i/8+.1,-.95)),.9,SOFT,.14)}};
 // cloak: three overlapping rows fanning from the shoulders
 for(let r=0;r<3;r++)for(let i=0;i<8;i++){const a=-84+i*11+r*4-lean*.5+Math.sin(t*1.9+i*.5+r)*3.5,o=vec(vec(chest,-2+i*8-r*4,-lean-8),12,-90-lean);feather(o,[168,132,96][r]*(1-.055*Math.abs(i-3)),a,[13,12,11][r],[BK,BK2,i%2?IN:ID][r],4+r*12+i)}
 const arm=(s,e,hn,z)=>{const A=tube(lim(s,e,hn),[[0,12],[.14,15,1],[.32,12],[.5,9.5],[.63,12,-1],[.92,7],[1,7]]),p=put(A,z>50?IN:ID,z);cut(p,line(spot(A,.5,-.9),spot(A,.42,0),spot(A,.3,.6)),2,INK,.24);cut(p,line(spot(A,.52,-.9),spot(A,.5,.1),spot(A,.46,.8)),1.8,SOFT,.2);const G=sub(A,.56,.96,1.08,1.6),g=put(G,LEA,z+4);wraps(G,g,.06,.94,7,INK);trim(g,across(G,.04,3),3.4,GOLD,1);fist(e,hn,BK2,8.4,z+6);if(z>50)for(let i=0;i<3;i++)feather(spot(A,.52+i*.07,-.9),38-i*4,-50-i*10,6,i%2?BK2:BK,z-2)};
 arm(sB,eB,hB,34);
 const leg=(o,k,a,z)=>{const L=tube(lim([o,hip[1]+2],k,a),[[0,20],[.24,24,1.5],[.5,14],[.66,16,-2.5],[.9,9],[1,9]]);const q=foot(a,1.05,LEA,z,'#2b1a22');for(const x of[14,22,30])put(pl([q(x,5),q(x+7,6),q(x+10,14)]),BONE,z+26,{d:5,n:2,m:.2});const p=put(L,z>50?IN:ID,z);for(const[u,v]of[[.42,-.2],[.36,.3],[.3,.6]])cut(p,line(spot(L,.49,-.85),spot(L,u+.04,v-.3),spot(L,u,v)),2,INK,.24);const G=sub(L,.56,.98,1.1,1.6),g=put(G,LEA,z+4);wraps(G,g,.08,.95,8,INK);const kp=put(bl([spot(L,.42,.9),spot(L,.4,-.2),spot(L,.5,-1.1),spot(L,.6,-.2),spot(L,.58,.9),spot(L,.5,1.25)]),BONE,z+30,{d:14,m:.15});cut(kp,line(spot(L,.45,.4),spot(L,.55,.4)),1.8,INK,.3)};
 leg(-8,kB,aB,22);
 const T=tube([hip,vec(hip,34,up+3),vec(hip,68,up-3),vec(chest,8,up),nk],[[0,18],[.22,16.5],[.5,21,1],[.72,22],[.88,13],[1,9]]),p=put(T,IN,56);for(const u of[.3,.42,.55])cut(p,line(spot(T,u,1),spot(T,u+.05,.4),spot(T,u+.16,0)),2,SOFT,.22);const V=sub(T,.26,.8,1.05,1),v=put(V,LEA,60);cut(v,line(spot(V,1,-.1),spot(V,.5,-.2),spot(V,0,-.2)),2.4,INK,.3);for(const u of[.15,.38,.6,.82]){trim(v,line(spot(V,u,-.55),spot(V,u+.03,.2)),3,GOLD,1)}trim(v,across(V,.02,3),3.4,GOLD);
 leg(6,kF,aF,62);
 const bt=sub(T,.0,.15,1.14,2),bp=put(bt,BK2,98,{d:16});trim(bp,across(bt,.1,2),2.4,GOLD);trim(bp,across(bt,.9,2),2.4,GOLD);const F=flow(spot(bt,.4,-.1),96,2,14,10,t,4,.3,0,{fork:1}),fp=put(F,ID,104);pleats(F,fp,4);trim(fp,along(F,.88),2.6,LIM);trim(fp,along(F,-.88),2.6,LIM);dot(spot(bt,.5,-.1),7,GOLD,126,{m:1});
 for(let i=0;i<8;i++){const q=line(spot(T,.86,.9),spot(T,.55,-.3),spot(T,.86,-1)),u=(i+.5)/8,a=spot(T,.86,.9),b=spot(T,.52,-.35),d=spot(T,.86,-1),pt=k=>(1-u)*(1-u)*a[k]+2*u*(1-u)*b[k]+u*u*d[k];dot([pt(0),pt(1)],4,i===4?LIM:BONE,120)}
 // hood, bone beak mask, crest
 for(let i=0;i<5;i++)feather(hv(-4-i*4,-24+i*5),44-i*3,-128+i*15-lean-hd,7,i%2?IN:BK2,84+i*3);
 const hh=put(bl([hv(-23,-10),hv(-14,-27),hv(4,-31),hv(18,-20),hv(20,-4),hv(15,16),hv(10,30),hv(-14,32),hv(-26,16)]),ID,100,{d:40});for(const x of[0,7,14])cut(hh,line(hv(12-x,-26+x*.4),hv(-8-x,-8),hv(-6-x*.7,26)),2,INK,.24);
 const mk=f=>{const q=new Path2D(),k=(x,y)=>hv(14+(x-14)*f,-1+(y+1)*f);q.moveTo(...k(-3,-17));q.quadraticCurveTo(...k(14,-24),...k(24,-13));q.quadraticCurveTo(...k(46,-9),...k(60,19));q.quadraticCurveTo(...k(40,6),...k(22,12));q.quadraticCurveTo(...k(12,20),...k(1,13));q.closePath();return q},m=put(mk,BONE,128,{d:34,m:.15});cut(m,line(hv(20,2),hv(38,0),hv(58,17)),2.2,INK,.34);cut(m,line(hv(6,-20),hv(9,-14),hv(5,-10)),1.5,INK,.3);cut(m,line(hv(22,-10),hv(28,-7),hv(31,-3)),1.8,INK,.3);{const q=hv(11,-4);const z=new Path2D();z.ellipse(q[0],q[1],7.5,6,0,0,TAU);c.fillStyle='#1a0d20';c.fill(z);cut(null,z,2,LEA,.3)}trim(m,line(hv(1,8),hv(8,13),hv(16,11)),2.4,LIM);
 // glaive
 const sh=put(tube([wp(-134,0),wp(122,0)],[[0,4.6],[1,4.6]],10),'#7a4b36',148,{over:1});for(const d of[-134,-20,60,108])put(pl([wp(d,-6),wp(d+9,-6),wp(d+9,6),wp(d,6)]),GOLD,156,{m:1,d:8,n:3});for(let i=0;i<7;i++)cut(sh,line(wp(-10+i*9,-5),wp(-4+i*9,5)),1.6);
 for(let i=0;i<3;i++)feather(wp(112,2),46-i*6,-30-i*24+Math.sin(t*2+i)*6,6,[LIM,IN,BK2][i],150);
 const gl=f=>{const q=new Path2D(),k=(d,s)=>wp(155+(d-155)*lerp(1,f,.4),3+(s-3)*f);q.moveTo(...k(116,-8));q.quadraticCurveTo(...k(165,-24),...k(216,16));q.quadraticCurveTo(...k(168,20),...k(142,14));q.lineTo(...k(146,32));q.lineTo(...k(117,9));q.closePath();return q},gp=put(gl,'#d7e2ea',158,{m:1,d:12,over:1});c.save();c.clip(gp);c.strokeStyle='#7f92a8';c.lineWidth=2.4;c.stroke(line(wp(118,3),wp(165,-6),wp(214,16)));c.restore();
 arm(sF,eF,hF,128);
 for(let i=0;i<5;i++)feather(vec(sF,5,60+i*30),50-Math.abs(i-2)*6,-74+i*23+aU*.2,8.5,i%2?IN:BK2,196-i*2);dot(vec(sF,3,0),8,GOLD,214,{m:1});
 return{eye:[hv(9,-4),hv(14,-3)],col:'215,245,110'}}

/* ---------- Lamp: relief lighting on the GPU ---------- */
const VS='attribute vec2 a;varying vec2 v;void main(){v=a*.5+.5;gl_Position=vec4(a,0.,1.);}';
const FS=`precision highp float;varying vec2 v;uniform sampler2D C,M;uniform vec2 px,L;uniform float q,hit;
float H(vec2 p){return texture2D(M,p).r*127.*q;}float A(vec2 p){return texture2D(C,p).a;}
float hs(vec2 p){return fract(sin(dot(p,vec2(12.98,78.23)))*43758.5);}
float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hs(i),hs(i+vec2(1,0)),f.x),mix(hs(i+vec2(0,1)),hs(i+vec2(1,1)),f.x),f.y);}
void main(){vec4 c=texture2D(C,v);if(c.a<.01){gl_FragColor=vec4(0);return;}vec3 b=c.rgb/c.a;float h=H(v),ao=0.;vec2 g=vec2(0);
 for(int i=0;i<12;i++){float a=float(i)*.5236;vec2 d=vec2(cos(a),sin(a));float n=H(v+d*px*2.2*q),m=H(v+d*px*5.*q),w=H(v+d*px*10.*q);g+=d*(clamp(n-h,-9.*q,9.*q)/(2.2*q)*.45+clamp(m-h,-14.*q,14.*q)/(5.*q)*.55)/6.;ao+=clamp((w-h)/(16.*q),0.,1.)+clamp((m-h)/(12.*q),0.,1.);}
 ao/=24.;vec3 N=normalize(vec3(-g*1.15,1.));vec2 P=gl_FragCoord.xy/q;float br=ns(vec2(P.x*.10+P.y*.05,P.y*.34))*.6+ns(P*.55)*.4-.5;
 float k=dot(N,normalize(vec3(L,.42)))+br*.16,oc=0.;for(int i=1;i<11;i++){float d=float(i)*4.5*q;oc=max(oc,H(v+L*px*d)-h-d*.62);}
 float sh=1.-smoothstep(1.*q,9.*q,oc),lit=smoothstep(.42,.60,k)*sh,hi=smoothstep(.80,.93,k)*sh;
 vec4 mt=texture2D(M,v);float me=mt.g;
 vec3 dark=b*vec3(.36,.25,.42)+vec3(.030,.008,.045),mids=b*vec3(.66,.47,.56)+vec3(.02,.0,.02),day=b*vec3(1.16,.96,.80)+vec3(.05,.02,.0);
 vec3 o=mix(dark,mids,smoothstep(-.1,.45,k));o=mix(o,day,lit);o+=hi*(b*.28+vec3(.12,.07,.02));
 o*=1.-min(ao*1.5,.6);
 o+=max(dot(N,normalize(vec3(-L.x*.7,-.8,.25))),0.)*vec3(.17,.055,.035)*(1.-lit)*(1.-ao);
 float sp=pow(max(dot(N,normalize(vec3(L*.9,.95))),0.),20.);o+=me*(sp*vec3(1.,.82,.55)*(.35+.65*sh)+pow(max(N.x*L.x+N.y*L.y,0.),3.)*vec3(.35,.18,.08));
 float r1=1.-A(v+L*px*2.6*q),r2=1.-A(v+L*px*7.*q),r3=1.-A(v+vec2(-L.x,L.y*.6)*px*1.8*q);
 o+=r1*vec3(1.,.66,.30)*.95+r2*vec3(.55,.22,.06)*.5+r3*vec3(.5,.2,.1)*.35;
 o=mix(o,vec3(1.,.93,.75),hit*.75);o*=.985+br*.07;gl_FragColor=vec4(clamp(o,0.,1.)*c.a,c.a);}`;
class Lamp{constructor(w,h,ox,oy){this.w=w;this.h=h;this.ox=ox;this.oy=oy;this.c=cv(w,h);this.m=cv(w/2,h/2);this.out=cv(w,h);const g=this.gl=this.out.getContext('webgl',{premultipliedAlpha:true,alpha:true,preserveDrawingBuffer:true});if(!g)return;
  const p=this.p=g.createProgram();for(const[t,s]of[[g.VERTEX_SHADER,VS],[g.FRAGMENT_SHADER,FS]]){const o=g.createShader(t);g.shaderSource(o,s);g.compileShader(o);if(!g.getShaderParameter(o,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(o));g.attachShader(p,o)}g.linkProgram(p);g.useProgram(p);
  g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);g.enableVertexAttribArray(0);g.bindAttribLocation(p,0,'a');const l=g.getAttribLocation(p,'a');g.enableVertexAttribArray(l);g.vertexAttribPointer(l,2,g.FLOAT,false,0,0);
  this.u=n=>g.getUniformLocation(p,n);this.t=[0,1].map(i=>{const x=g.createTexture();g.activeTexture(g.TEXTURE0+i);g.bindTexture(g.TEXTURE_2D,x);for(const[k,v]of[[g.TEXTURE_MIN_FILTER,g.LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR],[g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE]])g.texParameteri(g.TEXTURE_2D,k,v);return x});
  g.uniform1i(this.u('C'),0);g.uniform1i(this.u('M'),1);g.uniform2f(this.u('px'),1/w,1/h);g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,true);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);this.U=['L','q','hit'].map(n=>this.u(n))}
 render(who,pose,t,face,s,L,hit=0){const c=this.c.getContext('2d'),m=this.m.getContext('2d');for(const g of[c,m]){g.setTransform(1,0,0,1,0,0);g.globalCompositeOperation='source-over';g.clearRect(0,0,this.w,this.h);const k=g===m?.5:1;g.setTransform(face*s*k,0,0,s*k,this.ox*k,this.oy*k)}
  const r=drawFighter(c,m,who,pose,t);if(!this.gl){this.img=this.c;return r}
  const g=this.gl,l=Math.hypot(...L)||1;[this.c,this.m].forEach((x,i)=>{g.activeTexture(g.TEXTURE0+i);g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,x)});g.uniform2f(this.U[0],L[0]/l,-L[1]/l);g.uniform1f(this.U[1],s);g.uniform1f(this.U[2],hit);g.viewport(0,0,this.w,this.h);g.clearColor(0,0,0,0);g.clear(g.COLOR_BUFFER_BIT);g.drawArrays(g.TRIANGLES,0,3);this.img=this.out;return r}
 eyes(g,r,x,y,face,s){const w=p=>[x+p[0]*face*s,y+p[1]*s],a=w(r.eye[0]),b=w(r.eye[1]);g.save();g.globalCompositeOperation='lighter';glow(g,(a[0]+b[0])/2,(a[1]+b[1])/2,13*s,r.col,.6);g.restore();g.strokeStyle='#fffbe6';g.lineWidth=2.8*s;g.lineCap='round';g.beginPath();g.moveTo(...a);g.lineTo(...b);g.stroke()}}
