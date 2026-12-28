'use strict';
/* Art-direction study. World is 1600x900. Everything is drawn in code: no image files.
   Rig -> parts -> per-style shading -> rim light -> composited over painted layers. */
const W=1600,H=900,GY=690,D=Math.PI/180,TAU=Math.PI*2;
const lerp=(a,b,t)=>a+(b-a)*t,clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const cv=(w,h)=>{const c=document.createElement('canvas');c.width=Math.ceil(w);c.height=Math.ceil(h);return c};
const hash=n=>{const x=Math.sin(n*127.1)*43758.5453;return x-Math.floor(x)};
const n1=(x,s)=>{const i=Math.floor(x),f=x-i,u=f*f*(3-2*f);return lerp(hash(i+s*57),hash(i+1+s*57),u)};
const fbm=(x,s)=>n1(x,s)*.55+n1(x*2.1,s+3)*.27+n1(x*4.3,s+7)*.13+n1(x*9,s+9)*.05;
const vec=(p,l,a)=>[p[0]+l*Math.sin(a*D),p[1]+l*Math.cos(a*D)];

/* ---------- styles ---------- */
const STY={
 lit:{L:[-.62,-.78],m:1.75,k:7,line:'#0b0d1c',lw:3.6,rim:'#ffe2ad',rimW:3.2,eye:'#fff3c4',trail:['#fff6da','#ff7a4f'],
  body:['#5a4a70','#1a1833'],metal:['#e8f3ee','#4d6a80'],
  ink:'#131327',gear:['#6b4a45','#1d1629']},
 sil:{L:[0,-1],k:3,line:null,lw:0,rim:'#ffb765',rimW:3,eye:'#ffdf8a',trail:['#fff2c8','#ff6a24'],
  body:['#1d0a0d','#0d0406'],metal:['#4a1d14','#120507'],ink:'#0b0305',gear:['#1d0a0d','#0b0305']},
 ink:{L:[-.7,-.7],k:4,line:'#eee2cb',lw:3.4,rim:null,rimW:0,eye:'#d2331f',trail:['#1a1614','#1a1614'],
  body:['#35302d','#161311'],metal:['#f3ead8','#4a443f'],ink:'#12100f',gear:['#57504a','#161311']}
};
/* cloth, accent per fighter; only the lit style uses all of it */
const CAST={
 ronin:{name:'Ashwalker',w:1,cloth:['#2f7f8c','#142a45'],acc:['#ff6b45','#94243f']},
 brute:{name:'Gatebreaker',w:1.75,cloth:['#8f3b4c','#33152f'],acc:['#ffc45c','#a4502f']},
 dancer:{name:'Tidecaller',w:.78,cloth:['#e58aa0','#5d2a56'],acc:['#7ff0d8','#1f7484']},
 crow:{name:'Rookwarden',w:.92,cloth:['#5a62a8','#1c1c40'],acc:['#d9ec74','#5c7a3c']}};
const col=(st,who,role)=>{const s=STY[st];
 if(s[role])return s[role];
 if(st==='lit')return CAST[who][role];
 if(st==='sil')return role==='acc'?['#5e1712','#240708']:['#1a090b','#0b0305'];
 return role==='acc'?['#d2331f','#a02013']:['#3a3431','#161311']};

/* ---------- poses: [hip, lean, head, fFx,fFl, fBx,fBl, aU,aL, bU,bL, weapon] ---------- */
const P={
 ready:[162,12,4, 50,0,-54,0, 42,98, 24,92,128],
 wind:[154,-8,14, 48,0,-66,0, 150,222, 60,120,232],
 slash:[134,36,-14, 98,0,-108,0, 82,88, -60,-30,72],
 follow:[130,40,-18, 98,0,-108,0, 24,34, -70,-40,8],
 air:[150,18,2, 46,74,-34,46, 60,110, 20,80,150],
 hready:[158,14,2, 56,0,-60,0, 30,84, 0,0,152],
 hurt:[150,-32,-30, 66,0,-46,0, 74,118, 0,0,196],
 hwind:[158,-12,16, 50,0,-66,0, 140,205, 0,0,238],
 smash:[130,42,-20, 88,0,-90,0, 62,52, 0,0,62],
 dance:[178,-6,8, 16,0,-30,0, 112,150, -76,-118,0],
 perch:[128,24,-6, 60,0,-58,0, 46,86, 0,0,158]};
const mixP=(a,b,t)=>a.map((v,i)=>lerp(v,b[i],t));

function ik(a,t,l1,l2,bend){let dx=t[0]-a[0],dy=t[1]-a[1],d=Math.hypot(dx,dy)||1,m=(l1+l2)*.995;
 if(d>m){dx*=m/d;dy*=m/d;d=m}
 const c=clamp((l1*l1+d*d-l2*l2)/(2*l1*d),-1,1),b=Math.atan2(dy,dx)+bend*Math.acos(c);
 return[[a[0]+l1*Math.cos(b),a[1]+l1*Math.sin(b)],[a[0]+dx,a[1]+dy]]}
/* a muscle: tapered, fuller near the top */
function limb(a,b,wa,wm,wb,at=.35){const p=new Path2D(),dx=b[0]-a[0],dy=b[1]-a[1],l=Math.hypot(dx,dy)||1,u=[dx/l,dy/l],n=[-u[1],u[0]];
 const q=(t,w)=>[a[0]+dx*t+n[0]*w,a[1]+dy*t+n[1]*w],A=q(0,wa),M=q(at,wm*1.12),B=q(1,wb),B2=q(1,-wb),M2=q(at+.08,-wm),A2=q(0,-wa);
 p.moveTo(...A);p.quadraticCurveTo(...M,...q(.68,lerp(wm,wb,.55)));p.lineTo(...B);
 const r=wb*.9;p.quadraticCurveTo(B[0]+u[0]*r,B[1]+u[1]*r,b[0]+u[0]*r,b[1]+u[1]*r);p.quadraticCurveTo(B2[0]+u[0]*r,B2[1]+u[1]*r,...B2);
 p.lineTo(...q(.7,-lerp(wm,wb,.6)));p.quadraticCurveTo(...M2,...A2);
 p.quadraticCurveTo(A2[0]-u[0]*wa,A2[1]-u[1]*wa,a[0]-u[0]*wa,a[1]-u[1]*wa);p.quadraticCurveTo(A[0]-u[0]*wa,A[1]-u[1]*wa,...A);p.closePath();return p}
const poly=(...pts)=>{const p=new Path2D();pts.forEach((q,i)=>i?p.lineTo(...q):p.moveTo(...q));p.closePath();return p};
const blob=(pts)=>{const p=new Path2D(),n=pts.length,m=(a,b)=>[(a[0]+b[0])/2,(a[1]+b[1])/2];p.moveTo(...m(pts[n-1],pts[0]));for(let i=0;i<n;i++)p.quadraticCurveTo(...pts[i],...m(pts[i],pts[(i+1)%n]));p.closePath();return p};
const circ=(c,r,ry=r,rot=0)=>{const p=new Path2D();p.ellipse(c[0],c[1],r,ry,rot,0,TAU);return p};
/* cloth ribbon in the wind */
function ribbon(o,len,ang,w0,w1,t,ph,amp=1,sag=0,fork=false){const N=12,c=[];let a=ang,p=[...o];
 for(let i=0;i<=N;i++){c.push([...p]);const q=i/N;a=ang+sag*q*60+Math.sin(t*4.2-i*.62+ph)*26*q*amp+Math.sin(t*2.3-i*.3+ph*2)*12*q*amp;p=vec(p,len/N,a)}
 const L=[],R=[];c.forEach((q,i)=>{const z=c[Math.min(i+1,N)],y=c[Math.max(i-1,0)],dx=z[0]-y[0],dy=z[1]-y[1],l=Math.hypot(dx,dy)||1,w=lerp(w0,w1,Math.pow(i/N,.8));L.push([q[0]-dy/l*w,q[1]+dx/l*w]);R.unshift([q[0]+dy/l*w,q[1]-dx/l*w])});
 const g=new Path2D();g.moveTo(...L[0]);for(let i=1;i<=N;i++)g.lineTo(...L[i]);if(fork)g.lineTo(...c[N-2]);R.forEach(q=>g.lineTo(...q));g.closePath();return g}

/* ---------- one fighter into ctx; origin = ground point under hips ---------- */
function figure(g,who,st,po,t,face){
 const S=STY[st],C=CAST[who],k=C.w,big=who==='brute',slim=who==='dancer';
 const [h,lean,hd,ffx,ffl,fbx,fbl,aU,aL,bU,bL,wa]=po;
 const br=Math.sin(t*2.4+k*3)*1.6;
 const part=(p,role,sh=S.k)=>{const c=col(st,who,role);
  if(S.line){g.strokeStyle=S.line;g.lineWidth=S.lw;g.lineJoin='round';g.stroke(p)}
  g.fillStyle=c[1];g.fill(p);g.save();g.clip(p);g.fillStyle=c[0];g.fill(p);sh*=S.m||1;g.translate(-S.L[0]*sh*face,-S.L[1]*sh);g.fillStyle=c[1];g.fill(p);g.restore()};
 const hip=[0,-h+br*.5],chest=vec(hip,big?98:slim?84:90,180-lean),neck=vec(chest,big?10:20,180-lean-hd*.3),head=vec(neck,big?16:20,180-lean-hd);
 const tl=slim?96:90,sl=slim?98:92;
 const fF=[ffx*(big?1.12:1),-ffl-13],fB=[fbx*(big?1.12:1),-fbl-13];
 const [kF,aF]=ik([5,hip[1]+4],fF,tl,sl,-1),[kB,aB]=ik([-7,hip[1]+4],fB,tl,sl,-1);
 const shF=vec(chest,big?20:9,250-lean),shB=vec(chest,big?20:10,70-lean+20);
 const ua=big?74:62,fa=big?76:60;
 const eF=vec(shF,ua,aU),hF=vec(eF,fa,aL);
 const grip={ronin:-17,brute:64,crow:-62}[who];let eB,hB;
 if(grip!==undefined){[eB,hB]=ik(shB,vec(hF,grip,wa),ua,fa,1)}else{eB=vec(shB,ua,bU);hB=vec(eB,fa,bL)}
 const up=180-lean,wind=-88-lean*.2;
 const foot=(a,l,role)=>part(blob([[a[0]-13*Math.sqrt(k),a[1]-9],[a[0]+7,a[1]-13],[a[0]+20*Math.sqrt(k),a[1]+1],[a[0]+35*Math.sqrt(k),a[1]+9],[a[0]+26,a[1]+14],[a[0]-14*Math.sqrt(k),a[1]+13]]),role);
 const leg=(o,kn,a,far)=>{
  if(who==='ronin'){part(limb(kn,vec(a,8,180),13,17,7),'body');foot(a,0,'gear');part(limb([o,hip[1]+2],kn,20,25,21),'cloth');
   const d=Math.atan2(a[0]-kn[0],a[1]-kn[1])/D;const e=vec(kn,60,d);part(limb(kn,e,20,24,27,.6),'cloth');part(limb(vec(kn,62,d),vec(a,10,180),11,12,9),'gear',3)}
  else if(big){part(limb([o,hip[1]],kn,31,38,24),'cloth');part(limb(kn,a,23,27,15),'body');const d=Math.atan2(a[0]-kn[0],a[1]-kn[1])/D;part(limb(vec(kn,14,d),vec(kn,72,d),26,28,20,.3),'gear');foot(a,0,'gear')}
  else if(slim){part(limb([o,hip[1]+2],kn,16,20,11),'body');part(limb(kn,a,11,14,6),'body');foot(a,0,'acc');const d=Math.atan2(a[0]-kn[0],a[1]-kn[1])/D;part(limb(vec(kn,40,d),vec(kn,82,d),13,12,8,.2),'cloth',4)}
  else{part(limb([o,hip[1]+2],kn,17,22,13),'cloth');part(limb(kn,a,12,16,7),'gear');foot(a,0,'gear')}};
 const arm=(s,e,hn)=>{const m=big?1.7:slim?.72:1;
  if(who==='ronin'){part(limb(e,hn,10,12,7),'body');for(let i=1;i<4;i++){const c=[lerp(e[0],hn[0],i/4+.1),lerp(e[1],hn[1],i/4+.1)];part(circ(c,9.5,7),'gear',3)}part(limb(s,vec(e,6,Math.atan2(e[0]-s[0],e[1]-s[1])/D),15,18,20,.5),'cloth')}
  else if(big){part(limb(s,e,22,28,17),'body');part(limb(e,hn,17,26,14),'body');part(limb([lerp(e[0],hn[0],.35),lerp(e[1],hn[1],.35)],[lerp(e[0],hn[0],.88),lerp(e[1],hn[1],.88)],25,24,18,.3),'gear')}
  else{part(limb(s,e,11*m+2,14*m,8*m),slim?'body':'cloth');part(limb(e,hn,8*m+1,11*m+1,6),slim?'cloth':'gear')}
  part(circ(hn,big?17:slim?7:9),big?'body':'gear',3)};
 const ring=(c,r)=>{const p=new Path2D();p.arc(c[0],c[1],r,0,TAU);p.closePath();p.moveTo(c[0]+r-9,c[1]);p.arc(c[0]+3,c[1]+2,r-10,0,TAU,true);p.closePath();
  if(S.line){g.strokeStyle=S.line;g.lineWidth=S.lw;g.stroke(p)}const m=col(st,who,'metal');g.fillStyle=st==='sil'?'#0d0406':m[0];g.fill(p);g.strokeStyle=st==='sil'?S.rim:col(st,who,'acc')[0];g.lineWidth=2;g.stroke(circ(c,r-1))};
 // ---- behind
 if(who==='crow'){for(let r=2;r>=0;r--)for(let i=0;i<7;i++){const a=-78+i*13-r*3+Math.sin(t*2+i*.6+r)*4,o=vec(chest,8+i*5,-lean-20),L=[150,120,82][r]*(1-.05*Math.abs(i-2));
   const b=vec(o,L,a),n=vec(b,0,0),m1=vec(vec(o,L*.6,a),13,a+90),m2=vec(vec(o,L*.6,a),13,a-90);const p=new Path2D();p.moveTo(...o);p.quadraticCurveTo(...m1,...n);p.quadraticCurveTo(...m2,...o);p.closePath();part(p,r===1?'cloth':'gear',5)}}
 if(who==='ronin'){part(ribbon([hip[0]-6,hip[1]-6],118,-34+lean*.4,18,30,t,1,.55,-.25),'cloth');
  const a=vec([hip[0]+14,hip[1]-6],-22,-66),b=vec(a,132,-66);part(limb(a,b,6,6,5),'gear',3);
  part(ribbon(vec(neck,4,-90),215,wind,9,15,t,0,1,.1,true),'acc',5);part(ribbon(vec(neck,6,-70),158,wind+12,8,11,t,2,1.1,.12,true),'acc',5)}
 if(slim){for(let i=0;i<4;i++)part(ribbon(vec(head,16,-60-i*22),190-i*24,-72+i*11,11,2.5,t,i*.8,.8,.15),i%2?'gear':'cloth',5);
  part(ribbon([hip[0]-9,hip[1]-8],138,-30,13,21,t,3,.7),'cloth')}
 if(big)for(let i=0;i<6;i++)part(ribbon(vec(head,16,-30-i*24),92-i*4,-46-i*13,15,2,t,i,.45,-.1),'gear',5);
 arm(shB,eB,hB);if(slim)ring(vec(hB,20,bL),27);
 leg(-7*k,kB,aB,true);
 // ---- torso
 const T=(d,s)=>{const c=[lerp(hip[0],chest[0],d),lerp(hip[1],chest[1],d)];return vec(c,s,90-lean)};
 if(big){part(blob([T(-.1,30),T(.3,42),T(.75,47),T(1.12,32),T(1.2,-10),T(1.1,-44),T(.6,-44),T(.2,-34),T(-.1,-28)]),'body',12);
  part(poly(T(1.1,-38),T(1.13,-16),T(.12,34),T(-.02,20)),'gear',4)}
 else if(who==='ronin'){part(blob([T(-.1,18),T(.4,18),T(.85,25),T(1.12,14),T(1.12,-15),T(.8,-22),T(.35,-15),T(-.1,-18)]),'cloth',9);part(poly(T(1.1,10),T(1.08,-3),T(.35,14),T(.3,18)),'body',3)}
 else if(slim){part(blob([T(-.12,15),T(.3,10),T(.75,18),T(1.08,10),T(1.1,-9),T(.75,-12),T(.3,-9),T(-.12,-17)]),'cloth',6)}
 else part(blob([T(-.1,16),T(.4,15),T(.85,21),T(1.12,12),T(1.12,-15),T(.7,-20),T(-.1,-16)]),'gear',7);
 leg(5*k,kF,aF,false);
 const bw=(big?37:slim?14:19);part(blob([T(-.1,bw),T(.13,bw),T(.13,-bw),T(-.1,-bw)]),'acc',4);
 if(who==='ronin')part(ribbon(T(-.05,8),88,4+lean*.2,13,19,t,4,.35),'cloth');
 if(big){part(ribbon(T(-.05,8),104,2,23,17,t,4,.25),'acc',7);part(circ(T(.02,14),12),'metal',4)}
 if(slim){part(ribbon(T(-.05,7),120,10,12,18,t,4,.5),'cloth');part(ribbon(T(-.05,0),100,-10,9,5,t,5,.6),'acc',4)}
 if(who==='crow'){part(ribbon(T(-.05,4),92,-2,12,8,t,4,.4,0,true),'cloth')}
 // ---- head
 const hv=(x,y)=>{const a=(lean+hd)*D,c=Math.cos(a),s=Math.sin(a);return[head[0]+x*c-y*s,head[1]+x*s+y*c]};
 part(limb(chest,head,big?22:9,big?24:9,big?18:8),'body',4);
 let eyeAt;
 if(who==='ronin'){part(blob([hv(-14,-14),hv(12,-16),hv(17,-2),hv(16,13),hv(5,20),hv(-12,14)]),'body',5);
  part(blob([hv(-17,6),hv(18,3),hv(20,15),hv(6,25),hv(-17,22)]),'acc',5);
  const p=new Path2D();p.moveTo(...hv(-50,-1));p.quadraticCurveTo(...hv(-20,-19),...hv(1,-41));p.quadraticCurveTo(...hv(24,-19),...hv(53,1));p.quadraticCurveTo(...hv(2,-9),...hv(-50,-1));part(p,'gear',5);eyeAt=[hv(8,-2),hv(16,-1)]}
 else if(big){part(blob([hv(-23,-22),hv(8,-29),hv(27,-14),hv(30,8),hv(20,28),hv(-4,26),hv(-24,12)]),'acc',8);
  for(const[o,l]of[[14,54],[-8,44]]){const p=new Path2D();p.moveTo(...hv(o-9,-20));p.quadraticCurveTo(...hv(o+17,-34),...hv(o+12,-24-l));p.quadraticCurveTo(...hv(o+36,-40),...hv(o+9,-15));p.closePath();part(p,'metal',5)}
  part(poly(hv(16,28),hv(20,10),hv(25,27)),'metal',2);part(poly(hv(4,29),hv(8,12),hv(13,29)),'metal',2);eyeAt=[hv(9,-5),hv(24,-1)]}
 else if(slim){part(blob([hv(-14,-16),hv(9,-18),hv(15,-4),hv(14,10),hv(4,17),hv(-10,10)]),'body',5);
  part(blob([hv(-18,-8),hv(-14,-24),hv(8,-25),hv(17,-11),hv(5,-11),hv(-7,-2),hv(-15,9)]),'cloth',6);
  const p=new Path2D();p.arc(...hv(-3,-33),17,.1*Math.PI,.95*Math.PI);p.arc(...hv(-3,-39),16.5,.9*Math.PI,.14*Math.PI,true);p.closePath();part(p,'acc',4);eyeAt=[hv(7,-3),hv(14,-3)]}
 else{part(blob([hv(-20,-14),hv(-4,-29),hv(16,-18),hv(17,8),hv(4,22),hv(-20,24)]),'cloth',7);
  const p=new Path2D();p.moveTo(...hv(-2,-14));p.quadraticCurveTo(...hv(30,-18),...hv(54,14));p.quadraticCurveTo(...hv(26,3),...hv(3,14));p.closePath();part(p,'metal',7);
  for(let i=0;i<3;i++)part(poly(hv(-8-i*5,-18+i*6),hv(-34-i*8,-36+i*14),hv(-13-i*3,-8+i*7)),'gear',3);eyeAt=[hv(7,-5),hv(16,-3)]}
 // ---- weapon + near arm
 const wp=(d,s)=>vec(vec(hF,d,wa),s,wa+90);
 if(who==='ronin'){const p=new Path2D();p.moveTo(...wp(14,-4.5));p.quadraticCurveTo(...wp(95,-9),...wp(178,9));p.quadraticCurveTo(...wp(95,3),...wp(14,4.5));p.closePath();part(p,'metal',3);part(limb(wp(-32,0),wp(12,0),4.5,4.5,4.5),'acc',2);part(poly(wp(11,-11),wp(16,-11),wp(16,11),wp(11,11)),'metal',2)}
 if(big){part(limb(wp(-52,0),wp(150,0),7,7,7),'gear',3);const a=wp(142,0);
  part(poly(wp(106,-54),wp(116,-64),wp(178,-64),wp(188,-54),wp(188,54),wp(178,64),wp(116,64),wp(106,54)),'metal',14);
  part(poly(wp(104,-34),wp(190,-34),wp(190,-22),wp(104,-22)),'acc',4);part(poly(wp(104,22),wp(190,22),wp(190,34),wp(104,34)),'acc',4)}
 if(who==='crow'){part(limb(wp(-128,0),wp(120,0),4.5,4.5,4.5),'gear',2);const p=new Path2D();p.moveTo(...wp(116,-7));p.quadraticCurveTo(...wp(160,-20),...wp(208,14));p.quadraticCurveTo(...wp(160,22),...wp(130,13));p.lineTo(...wp(134,30));p.lineTo(...wp(116,8));p.closePath();part(p,'metal',5);part(ribbon(wp(112,0),52,-70,6,3,t,1,.8),'acc',3)}
 if(slim)ring(vec(hF,20,aL),27);
 arm(shF,eF,hF);
 if(big){const c=vec(shF,8,up);part(blob([[c[0]-34,c[1]+14],[c[0]-28,c[1]-22],[c[0]+4,c[1]-32],[c[0]+33,c[1]-14],[c[0]+34,c[1]+16],[c[0]+2,c[1]+8]]),'gear',9);part(blob([[c[0]-33,c[1]+26],[c[0]-34,c[1]+4],[c[0]+2,c[1]-5],[c[0]+36,c[1]+6],[c[0]+34,c[1]+28],[c[0],c[1]+20]]),'acc',5)}
 return{eye:eyeAt,tip:wp(who==='brute'?150:178,0)}}

/* ---------- stage pieces ---------- */
function ridge(g,y,amp,f,s,fill,pines,pc){g.fillStyle=fill;g.beginPath();g.moveTo(-80,H);for(let x=-80;x<=W+80;x+=6)g.lineTo(x,y-amp*fbm(x*f,s));g.lineTo(W+80,H);g.fill();
 if(pines){const r=rng(s*99);g.fillStyle=pc||fill;for(let x=-60;x<W+60;x+=pines*(.35+r()*.9)){const hh=pines*(1.1+r()*1.7);pine(g,x,y-amp*fbm(x*f,s)+8,hh)}}}
function pine(g,x,y,h){g.beginPath();g.moveTo(x,y-h);const n=5;for(let i=1;i<=n;i++){const w=h*.05+h*.045*i,yy=y-h+h*i/n;g.lineTo(x+w,yy);g.lineTo(x+w*.45,yy-h*.03)}for(let i=n;i>=1;i--){const w=h*.05+h*.045*i,yy=y-h+h*i/n;g.lineTo(x-w*.45,yy-h*.03);g.lineTo(x-w,yy)}g.fill()}
function pagoda(g,x,y,w,n,roof,wall,win){for(let i=0;i<n;i++){const ww=w*(1-i*.17),hh=w*.3,yy=y-i*(hh+w*.12);g.fillStyle=wall;g.fillRect(x-ww*.32,yy-hh,ww*.64,hh);
  if(win){g.fillStyle=win;for(let j=-1;j<2;j++)g.fillRect(x+j*ww*.19-ww*.055,yy-hh*.72,ww*.11,hh*.5)}
  g.fillStyle=roof;g.beginPath();g.moveTo(x-ww*.64,yy-hh-w*.015);g.quadraticCurveTo(x-ww*.4,yy-hh-w*.05,x-ww*.26,yy-hh-w*.17);g.lineTo(x+ww*.26,yy-hh-w*.17);g.quadraticCurveTo(x+ww*.4,yy-hh-w*.05,x+ww*.64,yy-hh-w*.015);g.lineTo(x+ww*.4,yy-hh+w*.04);g.lineTo(x-ww*.4,yy-hh+w*.04);g.fill()}
 const top=y-n*(w*.42)+w*.05;g.fillStyle=roof;g.fillRect(x-w*.012,top-w*.22,w*.024,w*.24)}
function torii(g,x,y,w,h,c,c2){g.fillStyle=c;const t=w*.055;for(const s of[-1,1]){g.beginPath();g.moveTo(x+s*w*.4-t,y);g.lineTo(x+s*w*.36-t*.8,y-h);g.lineTo(x+s*w*.36+t*.8,y-h);g.lineTo(x+s*w*.4+t,y);g.fill();g.fillStyle=c2;g.fillRect(x+s*w*.4-t*1.4,y-h*.07,t*2.8,h*.07);g.fillStyle=c}
 g.fillRect(x-w*.46,y-h*.76,w*.92,h*.07);g.fillRect(x-t*.6,y-h*.95,t*1.2,h*.2);
 g.beginPath();g.moveTo(x-w*.62,y-h*1.09);g.quadraticCurveTo(x,y-h*.97,x+w*.62,y-h*1.09);g.lineTo(x+w*.56,y-h*.95);g.quadraticCurveTo(x,y-h*.88,x-w*.56,y-h*.95);g.fill();g.fillStyle=c2;g.beginPath();g.moveTo(x-w*.65,y-h*1.13);g.quadraticCurveTo(x,y-h*1.01,x+w*.65,y-h*1.13);g.lineTo(x+w*.61,y-h*1.06);g.quadraticCurveTo(x,y-h*.95,x-w*.61,y-h*1.06);g.fill()}
/* floating slab: flat fighting top, broken rock beneath */
function slab(g,x0,x1,y,dep,s,c){const r=rng(s),w=x1-x0,rock=(o,k)=>{g.beginPath();g.moveTo(x0-4,y+14);g.lineTo(x1+4,y+14);const n=11;for(let i=0;i<=n;i++){const u=1-i/n,e=Math.pow(Math.sin(Math.PI*clamp(u,.03,.97)),.7);g.lineTo(x0+w*u+(r()-.5)*w*.035+o,y+20+dep*k*e*(.55+r()*.6));}g.closePath();g.fill()};
 g.fillStyle=c.r2;rock(0,1);g.fillStyle=c.r1;rock(-w*.02,.62);
 g.fillStyle=c.r2;for(let i=0;i<w/26;i++){const xx=x0+r()*w,yy=y+30+r()*dep*.3;g.beginPath();g.moveTo(xx,yy);g.lineTo(xx+14+r()*30,yy-4);g.lineTo(xx+10,yy+10+r()*34);g.fill()}
 g.fillStyle=c.side;g.beginPath();g.moveTo(x0-14,y);g.lineTo(x1+14,y);g.lineTo(x1+4,y+26);g.lineTo(x0-4,y+26);g.fill();
 g.fillStyle=c.r2;for(let x=x0+20+r()*30;x<x1;x+=38+r()*56)g.fillRect(x,y+6,3,20);
 g.fillStyle=c.top;g.beginPath();g.moveTo(x0-18,y-1);for(let x=x0-18;x<=x1+18;x+=9)g.lineTo(x,y+7+r()*(c.moss||3));g.lineTo(x1+18,y-1);g.closePath();g.fill();
 g.fillStyle=c.edge;g.fillRect(x0-18,y-3,w+36,4)}
/* repaint a layer with brush strokes sampled from itself: this is what makes it look painted */
function paint(c,n,len,wid,jit,seed,flow){const g=c.getContext('2d',{willReadFrequently:true}),d=g.getImageData(0,0,c.width,c.height).data,r=rng(seed);g.lineCap='round';
 for(let i=0;i<n;i++){const k=1-i/n*.72,x=r()*c.width|0,y=r()*c.height|0,o=(y*c.width+x)*4;if(d[o+3]<250)continue;const L=len*k*(.5+r()),a=flow(x,y)+(r()-.5)*.7,x2=clamp(x+Math.cos(a)*L|0,0,c.width-1),y2=clamp(y+Math.sin(a)*L|0,0,c.height-1),e=(y2*c.width+x2)*4;
  if(d[e+3]<250||Math.abs(d[o]-d[e])+Math.abs(d[o+1]-d[e+1])+Math.abs(d[o+2]-d[e+2])>66)continue;
  const j=(r()-.5)*jit;g.globalAlpha=.3+r()*.4;g.strokeStyle=`rgb(${d[o]+j|0},${d[o+1]+j*.8|0},${d[o+2]+j*.65|0})`;g.lineWidth=wid*k*(.4+r());g.beginPath();g.moveTo(x,y);g.quadraticCurveTo((x+x2)/2+(r()-.5)*L*.3,(y+y2)/2+(r()-.5)*L*.3,x2,y2);g.stroke()}
 g.globalAlpha=1}
const grad=(g,y0,y1,...s)=>{const l=g.createLinearGradient(0,y0,0,y1);s.forEach((c,i)=>Array.isArray(c)?l.addColorStop(c[0],c[1]):l.addColorStop(i/(s.length-1),c));return l};
function glow(g,x,y,r,rgb,a){const q=g.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,`rgba(${rgb},${a})`);q.addColorStop(.4,`rgba(${rgb},${a*.4})`);q.addColorStop(1,`rgba(${rgb},0)`);g.fillStyle=q;g.fillRect(x-r,y-r,2*r,2*r)}
function soft(c,f){const s=cv(c.width/f,c.height/f),q=s.getContext('2d');q.imageSmoothingQuality='high';q.drawImage(c,0,0,s.width,s.height);const g=c.getContext('2d');g.clearRect(0,0,c.width,c.height);g.imageSmoothingEnabled=true;g.imageSmoothingQuality='high';g.drawImage(s,0,0,c.width,c.height)}
function cloud(g,x,y,s,lit,mid,seed){const r=rng(seed),b=[];for(let i=0;i<16;i++){const u=r()*2-1;b.push([x+u*s,y-(1-u*u)*s*.42*r(),s*(.16+.2*(1-Math.abs(u))*(.5+r()*.6))])}
 g.fillStyle=mid;b.forEach(q=>{g.beginPath();g.arc(q[0],q[1]+q[2]*.18,q[2],0,TAU);g.fill()});g.fillStyle=lit;b.forEach(q=>{g.beginPath();g.arc(q[0]-q[2]*.14,q[1]-q[2]*.12,q[2]*.8,0,TAU);g.fill()})}
function maple(g,x,y,s,cols,trunk,seed){const r=rng(seed);g.strokeStyle=trunk;g.lineCap='round';const tips=[];(function br(x,y,a,l,w){const x2=x+Math.cos(a)*l,y2=y+Math.sin(a)*l;g.lineWidth=w;g.beginPath();g.moveTo(x,y);g.quadraticCurveTo((x+x2)/2+(r()-.5)*l*.4,(y+y2)/2,x2,y2);g.stroke();if(l<s*.13){tips.push([x2,y2]);return}br(x2,y2,a-.3-r()*.45,l*.72,w*.66);br(x2,y2,a+.25+r()*.5,l*.74,w*.66)})(x,y,-1.65,s*.36,s*.075);
 cols.forEach((c,i)=>{g.fillStyle=c;tips.forEach(p=>{for(let k=0;k<7;k++){const a=r()*TAU,q=r()*s*.15,z=s*(.022+r()*.034)*(1.35-i*.25);g.beginPath();g.ellipse(p[0]+Math.cos(a)*q-i*s*.018,p[1]+Math.sin(a)*q*.7-i*s*.026,z*1.4,z*.8,r()*3,0,TAU);g.fill()}})})}
function bough(g,x,y,dir,s,c,leaf,seed){const r=rng(seed);g.strokeStyle=c;g.lineCap='round';let a=dir,p=[x,y];for(let i=0;i<14;i++){const q=[p[0]+Math.cos(a)*s*.09,p[1]+Math.sin(a)*s*.09];g.lineWidth=s*.05*(1-i/15);g.beginPath();g.moveTo(...p);g.lineTo(...q);g.stroke();p=q;a+=(r()-.5)*.6;if(i>2)for(let k=0;k<2;k++){const b=a+(r()-.5)*2.4,l=s*(.08+r()*.14),e=[p[0]+Math.cos(b)*l,p[1]+Math.sin(b)*l];g.lineWidth=s*.012;g.beginPath();g.moveTo(...p);g.lineTo(...e);g.stroke();g.fillStyle=leaf;for(let j=0;j<9;j++){g.beginPath();g.ellipse(e[0]+(r()-.5)*s*.15,e[1]+(r()-.5)*s*.07,s*.028*(.5+r()),s*.011,r()*3,0,TAU);g.fill()}}}}

const PLAT=[[330,1270,GY,170,5],[70,345,455,80,12],[1255,1530,415,80,23]];
function stage(st){const far=cv(W,H),mid=cv(W,H),plat=cv(W,H),fore=cv(W/2,H/2),f=far.getContext('2d',{willReadFrequently:true}),m=mid.getContext('2d',{willReadFrequently:true}),p=plat.getContext('2d',{willReadFrequently:true}),o=fore.getContext('2d');o.scale(.5,.5);
 if(st==='sil'){
  f.fillStyle=grad(f,0,720,'#260a18','#6d1a22','#c9451f','#f9933e','#ffd18a');f.fillRect(0,0,W,H);glow(f,800,400,720,'255,190,96',.75);
  const r=rng(4);for(let i=0;i<26;i++){f.globalAlpha=.16+r()*.22;f.fillStyle=i%2?'#ffb55e':'#7b1e24';const y=60+r()*420,w=160+r()*420,x=r()*W;f.beginPath();f.ellipse(x,y,w,5+r()*13,(r()-.5)*.06,0,TAU);f.fill()}f.globalAlpha=1;
  f.fillStyle='#fff0c4';f.beginPath();f.arc(800,385,232,0,TAU);f.fill();
  ridge(f,620,250,.0042,11,grad(f,380,640,'#e9793a','#ffc078'));ridge(f,660,230,.006,21,grad(f,440,680,'#b8451f','#f59a50'),22,'#b14522');
  paint(far,26000,46,13,30,2,(x,y)=>Math.sin(x*.004)*.25+(y>430?Math.cos(x*.01)*.5:0));glow(f,800,395,330,'255,240,190',.5);
  pagoda(m,300,640,150,5,'#61160f','#7d2315','#ffb256');pagoda(m,1330,650,115,4,'#61160f','#7d2315','#ffb256');
  ridge(m,740,150,.007,31,grad(m,560,800,'#6f1c14','#d9682f'),44,'#6a1a14');paint(mid,9000,26,9,22,6,()=>-.2);
  torii(m,800,GY+8,600,440,'#3b0c0e','#24070a');
  PLAT.forEach(a=>slab(p,...a,{r1:'#2b0b0e',r2:'#170508',side:'#3c1011',top:'#1d070a',edge:'#ff9a4a'}));
  bough(o,-50,40,.12,430,'#0b0305','#0b0305',3);bough(o,1660,-10,2.95,400,'#0b0305','#0b0305',8);soft(fore,5)}
 if(st==='lit'){
  f.fillStyle=grad(f,0,760,'#1c3c68','#2c7b95','#7cc7bd','#fbe0ae','#ffc48f');f.fillRect(0,0,W,H);glow(f,360,250,620,'255,240,200',.75);
  f.fillStyle='#fff6dc';f.beginPath();f.arc(360,215,74,0,TAU);f.fill();
  cloud(f,1180,470,330,'#fff0d2','#f0a894',3);cloud(f,520,560,360,'#ffe9c8','#eda28f',9);cloud(f,60,470,240,'#fff0d2','#e9a194',14);cloud(f,1560,610,300,'#ffe3c0','#df8e8a',17);
  ridge(f,720,300,.0036,41,grad(f,420,760,'#69aeb4','#d8dcb9'));
  const isl=(x,y,w,s)=>{slab(f,x-w/2,x+w/2,y,w*.62,s,{r1:'#6d95a8',r2:'#4d7892',side:'#7fa9a8',top:'#63b096',edge:'#e8f0b4',moss:10})};
  isl(1130,350,240,3);pagoda(f,1130,349,105,4,'#b8566a','#ecd4b4','#4d7892');f.fillStyle='#ffffffc0';f.fillRect(1212,356,9,250);f.fillRect(1224,356,4,190);
  isl(610,420,170,7);maple(f,610,420,120,['#c95a62','#f28f73','#ffc593'],'#6b4257',5);
  paint(far,30000,44,14,34,3,(x,y)=>Math.sin(x*.005+y*.004)*.8);
  ridge(m,800,190,.005,51,grad(m,600,860,'#2f7d84','#8ecbb2'),52,'#2a6f7d');paint(mid,10000,24,9,26,8,()=>-.4);
  // shrine on the main platform, kept mid-value so fighters stay darkest
  m.globalAlpha=.96;pagoda(m,800,GY+4,360,2,'#a94a5f','#d9a88f','#ffe9b0');
  maple(m,1180,GY+4,330,['#a93a4e','#e8604f','#ff9d6c'],'#54304a',7);maple(m,400,GY+4,210,['#a93a4e','#e8604f','#ffad77'],'#54304a',12);
  m.globalCompositeOperation='source-atop';m.fillStyle=grad(m,240,GY,'rgba(255,222,180,.42)','rgba(150,205,190,.30)');m.fillRect(0,0,W,H);m.globalCompositeOperation='source-over';m.globalAlpha=1;
  PLAT.forEach(a=>slab(p,...a,{r1:'#4c4a72',r2:'#28294f',side:'#73688a',top:'#2f8f7c',edge:'#d5f29a',moss:20}));paint(plat,9000,16,6,22,4,()=>1.2);
  p.fillStyle='#d5f29a';PLAT.forEach(a=>p.fillRect(a[0]-18,a[2]-3,a[1]-a[0]+36,4));
  bough(o,-60,20,.02,400,'#141630','#3a1a3c',5);bough(o,1660,-20,3,420,'#141630','#3a1a3c',9);soft(fore,5)}
 if(st==='ink'){
  f.fillStyle='#efe4cd';f.fillRect(0,0,W,H);const r=rng(8);
  for(let i=0;i<30;i++)glow(f,r()*W,r()*H,120+r()*260,r()<.5?'201,178,140':'255,250,236',.14);
  f.fillStyle='#cf3a24';f.beginPath();f.arc(1010,300,168,0,TAU);f.fill();
  [[560,340,.0040,61,.20],[640,320,.0052,71,.36],[730,260,.0068,83,.58]].forEach(([y,a,q,s,al])=>{const l=cv(W,H),g=l.getContext('2d');ridge(g,y,a,q,s,grad(g,y-a*.85,y+20,`rgba(38,34,32,${al})`,'rgba(38,34,32,0)'));
   // dry-brush ridge line
   g.strokeStyle=`rgba(24,20,18,${al+.18})`;for(let k=0;k<5;k++){g.lineWidth=1+r()*4;g.beginPath();let on=false;for(let x=0;x<W;x+=7){if(n1(x*.02,k+s)>.38){const yy=y-a*fbm(x*q,s)+k*4;on?g.lineTo(x,yy):g.moveTo(x,yy);on=true}else on=false}g.stroke()}f.drawImage(l,0,0)});
  const bam=(x,w,al)=>{m.fillStyle=`rgba(28,24,22,${al})`;let y=H,lean=(r()-.5)*.12;while(y>-60){const h=90+r()*50;m.beginPath();m.moveTo(x-w/2,y);m.lineTo(x-w*.42+lean*h,y-h+5);m.lineTo(x+w*.42+lean*h,y-h+5);m.lineTo(x+w/2,y);m.fill();x+=lean*h;y-=h;if(r()<.75)for(let k=0;k<5;k++){const a=.5+r()*2,l=50+r()*70;m.save();m.translate(x,y);m.rotate(a);m.beginPath();m.moveTo(0,0);m.quadraticCurveTo(l*.4,-w*.35,l,0);m.quadraticCurveTo(l*.4,w*.25,0,0);m.fill();m.restore()}}};
  [[70,20,.16],[180,28,.3],[255,15,.14],[1420,18,.16],[1500,30,.32],[1585,20,.2]].forEach(a=>bam(...a));
  {const l=cv(W,H);torii(l.getContext('2d'),800,GY+6,560,400,'#3c3632','#28231f');m.globalAlpha=.34;m.drawImage(l,0,0);m.globalAlpha=1}
  PLAT.forEach(a=>slab(p,...a,{r1:'#3a3431',r2:'#171412',side:'#efe4cd',top:'#171412',edge:'#171412'}));
  p.globalCompositeOperation='destination-out';p.lineCap='round';for(let i=0;i<900;i++){const a=PLAT[i%3===0?0:1+i%2],x=lerp(a[0],a[1],r()),y=a[2]+34+r()*a[3];p.globalAlpha=.25+r()*.5;p.lineWidth=r()*2.4;p.beginPath();p.moveTo(x,y);p.lineTo(x+20+r()*70,y+(r()-.5)*8);p.stroke()}p.globalAlpha=1;p.globalCompositeOperation='source-over';
  bough(o,-40,30,.4,640,'#1a1614','#1a1614',3);soft(fore,2.5)}
 const fresh=c=>{const n=cv(c.width,c.height);n.getContext('2d').drawImage(c,0,0);return n};return{far:fresh(far),mid:fresh(mid),plat:fresh(plat),fore}}

/* ---------- choreography, identical in all three ---------- */
const LOOP=5.6,HIT=1.5,SM=3.2;
const ease=(u,p)=>p==='s'?1-Math.pow(1-u,4):u*u*(3-2*u);
function track(keys,t){let i=0;while(i<keys.length-1&&keys[i+1][0]<=t)i++;const a=keys[i],b=keys[Math.min(i+1,keys.length-1)],u=a===b?0:ease(clamp((t-a[0])/(b[0]-a[0])),b[4]);return{p:mixP(P[a[1]],P[b[1]],u),x:lerp(a[2],b[2],u),y:lerp(a[3],b[3],u)}}
const RON=[[0,'ready',610,0],[.95,'ready',610,0],[1.32,'wind',590,0],[1.46,'slash',730,0,'s'],[1.76,'slash',736,0],[2.05,'follow',740,0],[2.45,'ready',735,0],[2.95,'ready',735,0],[3.2,'air',670,150,'s'],[3.55,'ready',590,0],[LOOP,'ready',610,0]];
const BRU=[[0,'hready',1010,0],[1.46,'hready',1010,0],[1.56,'hurt',1050,0,'s'],[1.9,'hurt',1085,0],[2.35,'hready',1080,0],[2.95,'hwind',1050,0],[3.0,'hwind',1050,0],[3.2,'smash',985,0,'s'],[3.75,'smash',985,0],[4.5,'hready',1010,0],[LOOP,'hready',1010,0]];

const buf=cv(960,740),rb=cv(960,740);
function put(g,who,st,pose,t,x,y,face,s){const q=buf.getContext('2d'),S=STY[st],ox=480,oy=560;q.setTransform(1,0,0,1,0,0);q.clearRect(0,0,960,740);q.setTransform(face*s,0,0,s,ox,oy);
 const r=figure(q,who,st,pose,t,face);
 if(S.rim){const z=rb.getContext('2d');z.globalCompositeOperation='source-over';z.clearRect(0,0,960,740);z.drawImage(buf,0,0);z.globalCompositeOperation='source-in';z.fillStyle=S.rim;z.fillRect(0,0,960,740);z.globalCompositeOperation='destination-out';z.drawImage(buf,-S.L[0]*S.rimW,-S.L[1]*S.rimW)}
 g.drawImage(buf,x-ox,y-oy);if(S.rim)g.drawImage(rb,x-ox,y-oy);
 const w=p=>[x+p[0]*face*s,y+p[1]*s],a=w(r.eye[0]),b=w(r.eye[1]);
 if(st!=='ink'){g.globalCompositeOperation='lighter';glow(g,(a[0]+b[0])/2,(a[1]+b[1])/2,24*s,st==='lit'?'255,214,130':'255,150,50',.75);g.globalCompositeOperation='source-over'}
 g.strokeStyle=S.eye;g.lineWidth=4*s;g.lineCap='round';g.beginPath();g.moveTo(...a);g.lineTo(...b);g.stroke();return w(r.tip)}

function crescent(g,x,y,r,a0,a1,th){g.beginPath();g.arc(x,y,r,a0,a1);const n=18;for(let i=n;i>=0;i--){const u=i/n,a=lerp(a0,a1,u),q=r-th*Math.sin(Math.PI*Math.pow(u,1.7));g.lineTo(x+Math.cos(a)*q,y+Math.sin(a)*q)}g.closePath()}
function star(g,x,y,n,r0,r1,seed){const r=rng(seed);g.beginPath();for(let i=0;i<n*2;i++){const a=i/n*Math.PI+r()*.16,q=i%2?r0:r1*(.45+r()*.75);g.lineTo(x+Math.cos(a)*q,y+Math.sin(a)*q)}g.closePath();g.fill()}
function fx(g,st,t){const S=STY[st];let u=(t-1.36)/.5;
 if(u>0&&u<1){const a=1-Math.pow(clamp((u-.35)/.65),2),cx=742,cy=GY-165;g.save();g.globalAlpha=a;g.translate(cx,cy);g.scale(1,.86);const e=lerp(-1.9,.62,clamp(u*5));
  g.fillStyle=S.trail[1];crescent(g,0,0,218,-2.5,e,78*a);g.fill();if(st!=='ink'){g.fillStyle=S.trail[0];crescent(g,2,0,212,-2.1,e,40*a);g.fill()}else{g.strokeStyle='#1a1614';for(let i=0;i<5;i++){g.lineWidth=2.5-i*.3;g.beginPath();g.arc(0,0,226+i*8,-2+i*.16,e-i*.14);g.stroke()}}g.restore()}
 u=(t-HIT)/.42;if(u>0&&u<1){const x=955,y=GY-178,q=1-u,b=Math.min(1,u*7);
  if(st==='sil'){g.globalCompositeOperation='lighter';glow(g,x,y,210*b,'255,170,70',.9*q);g.globalCompositeOperation='source-over';g.fillStyle='#fff4d0';star(g,x,y,9,16*q,130*b*q+20,3)}
  if(st==='lit'){g.fillStyle='#ff5b45';star(g,x,y,10,50*q,125*b*q+14,5);g.fillStyle='#ffd873';star(g,x,y,10,36*q,84*b*q+10,6);g.fillStyle='#fffbe8';star(g,x,y,8,20*q,64*q+4,7);g.strokeStyle='#fffbe8';g.lineWidth=9*q;g.beginPath();g.ellipse(x,y,50+110*u,34+80*u,.5,0,TAU);g.stroke()}
  if(st==='ink'){g.fillStyle='#d2331f';star(g,x,y,13,34*q+8,120*b*(.5+q*.5),9);const r=rng(21);for(let i=0;i<34;i++){const a=r()*TAU,d=(50+r()*150)*Math.sqrt(u);g.globalAlpha=q;g.beginPath();g.ellipse(x+Math.cos(a)*d,y+Math.sin(a)*d,3+r()*11,2+r()*5,a,0,TAU);g.fill()}g.globalAlpha=1}
  if(st!=='ink'){const r=rng(31);g.strokeStyle=S.trail[0];for(let i=0;i<20;i++){const a=-.9+r()*1.9,d=60+r()*230*u*1.4;g.lineWidth=(1+r()*4)*q;g.beginPath();g.moveTo(x+Math.cos(a)*d,y+Math.sin(a)*d);g.lineTo(x+Math.cos(a)*(d+36*q),y+Math.sin(a)*(d+36*q));g.stroke()}}}
 u=(t-SM)/.7;if(u>0&&u<1){const r=rng(41),x=668,q=1-u,c={sil:['#ffae5c','#5e1a14'],lit:['#fff0c9','#c4a7a2'],ink:['#5a524c','#1a1614']}[st];for(let i=0;i<22;i++){const s=r()<.5?-1:1,d=(20+r()*190)*Math.pow(u,.45);g.globalAlpha=q*.8;g.fillStyle=c[i%2];g.beginPath();g.arc(x+s*d,GY-4-r()*64*Math.pow(u,.6)*(1-d/300),(8+r()*21)*(.4+u)*q,0,TAU);g.fill()}
  for(let i=0;i<12;i++){const a=-Math.PI*(.12+r()*.76),v=150+r()*280;g.globalAlpha=1;g.fillStyle=STY[st].ink;const xx=x+Math.cos(a)*v*u,yy=GY+Math.sin(a)*v*u+330*u*u,z=(4+r()*9)*q;g.fillRect(xx,yy,z*1.5,z)}g.globalAlpha=1}}
const SPK={};function motes(g,st,T){if(!SPK[st]){const r=rng(77);SPK[st]=Array.from({length:st==='sil'?70:46},()=>[r()*W,r()*H,.3+r(),r()*9])}
 SPK[st].forEach(([x,y,s,p],i)=>{const dir=st==='sil'?-1:1,yy=((y+dir*T*(26+s*38))%(H+40)+H+40)%(H+40)-20,xx=((x+T*(18+s*42)+Math.sin(T*1.3+p)*26)%(W+40)+W+40)%(W+40)-20;
  if(st==='sil'){g.globalAlpha=.45+.5*Math.sin(T*5+p*3)**2;g.fillStyle=i%3?'#ffd07a':'#ff7a2c';g.beginPath();g.arc(xx,yy,1+s*2,0,TAU);g.fill()}
  else{g.globalAlpha=.9;g.fillStyle=st==='lit'?['#ff7a58','#ffb27a','#c43f52'][i%3]:i%4?'#1a1614':'#d2331f';g.beginPath();g.ellipse(xx,yy,3+s*4.5,1.5+s*2*Math.abs(Math.sin(T*2.4+p)),T*1.4+p,0,TAU);g.fill()}});g.globalAlpha=1}

function scene(c,st,T,mx=0){const g=c.getContext('2d'),B=c._b||(c._b=stage(st)),z=Math.max(c.width/W,c.height/H),t=T%LOOP;
 let sh=0;for(const[a,m]of[[HIT,11],[SM,16]]){const u=t-a;if(u>0&&u<.3)sh+=m*(1-u/.3)}
 // hitstop: a tiny freeze on contact sells the weight
 const ft=t>HIT&&t<HIT+.13?HIT:t;const sx=Math.sin(T*91)*sh,sy=Math.cos(T*77)*sh*.6;
 g.setTransform(z,0,0,z,(c.width-W*z)/2,(c.height-H*z)/2);const at=(im,d,s=1)=>g.drawImage(im,-W*.02+mx*d+sx*s,-H*.02+sy*s,W*1.04,H*1.04);
 at(B.far,-6,.2);at(B.mid,-3,.5);
 if(st!=='ink'){const rgb=st==='sil'?'255,186,112':'255,236,208';for(let i=0;i<4;i++){const x=((i*470+T*14)%(W+900))-450;g.save();g.translate(x,GY-10+i%2*70);g.scale(1,.2);glow(g,0,0,430,rgb,.42);g.restore()}}
 g.drawImage(B.plat,sx,sy);g.save();g.translate(sx,sy);
 put(g,'dancer',st,mixP(P.dance,P.ready,.12+.1*Math.sin(T*1.6)),T,222,455,1,.8);
 put(g,'crow',st,P.perch,T+2,1385,415,-1,.8);
 const b=track(BRU,ft),a=track(RON,ft);put(g,'brute',st,b.p,T,b.x,GY-b.y,-1,1.02);put(g,'ronin',st,a.p,T,a.x,GY-a.y,1,1);fx(g,st,t);g.restore();
 motes(g,st,T);g.drawImage(B.fore,mx*16-40,-30,W+80,H+60)}

/* roster line-up */
function lineup(c,st,T){const g=c.getContext('2d'),w=c.width,h=c.height,bg={lit:['#7cc7bd','#fbe0ae'],sil:['#c9451f','#ffc67c'],ink:['#e8dbc1','#f3ead7']}[st],narrow=w/h<1.25;
 g.setTransform(1,0,0,1,0,0);const l=g.createLinearGradient(0,0,0,h);l.addColorStop(0,bg[0]);l.addColorStop(1,bg[1]);g.fillStyle=l;g.fillRect(0,0,w,h);
 const F=[['ronin','ready',1],['brute','hready',-1],['dancer','dance',1],['crow','perch',-1]],cols=narrow?2:4,rows=4/cols,cw=w/cols,ch=h/rows,s=Math.min(cw/380,ch/470);
 F.forEach(([who,p,f],i)=>{const x=cw*(i%cols+.5),y=ch*(Math.floor(i/cols)+1)-58*s;g.setTransform(1,0,0,1,0,0);g.fillStyle=STY[st].ink;g.globalAlpha=.9;g.beginPath();g.ellipse(x,y+3*s,150*s,11*s,0,0,TAU);g.fill();g.globalAlpha=1;g.setTransform(s,0,0,s,x,y);put(g,who,st,P[p],T+i,0,0,f,1);
  g.setTransform(1,0,0,1,0,0);g.fillStyle=STY[st].ink;g.textAlign='center';g.font=`${Math.max(26*s,13*(c.width/c.clientWidth||1))}px "Zen Antique",Georgia,serif`;g.fillText(CAST[who].name,x,y+42*s)})}
