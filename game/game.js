'use strict';
{ /* Draws the fight, reads input, plays sound. All rules live in sim.js. */
const $=i=>document.getElementById(i),cvs=$('c'),g=cvs.getContext('2d'),still=matchMedia('(prefers-reduced-motion:reduce)').matches;
const names={ronin:'Ashwalker',brute:'Gatebreaker',dancer:'Tidecaller',crow:'Rookwarden'},ALL=Object.keys(names);
const PW={ronin:['Blade wave','Hundred cuts'],brute:['Earthquake','Falling mountain'],dancer:['Returning ring','Whirlpool'],crow:['Shadow step','Feather storm']};
const TELL={fire:'Your hits set rivals on fire.',vamp:'Heal a quarter of the damage you deal.',storm:'Every third hit in a combo calls down lightning.',titan:'Hit harder, and get knocked back less.',wing:'One more rising strike in mid-air.',echo:'Your power fires twice.',focus:'Energy fills much faster.',stomp:'Landing hard shakes the ground and launches rivals.',thorn:'Blocking a blow hurts and stuns the attacker.',rage:'The more damage you carry, the harder you hit.',swift:'Move faster and recover sooner.',life:'One extra life, right now.'};

/* ---------- poses: [hip,lean,head, frontFoot x,lift, backFoot x,lift, near arm upper,fore, far arm upper,fore, weapon] ---------- */
const Q={
 ronin:{idle:P.ready,jump:[160,6,4,36,60,-30,20,60,110,20,80,152],fall:[158,-4,10,40,22,-36,48,74,118,20,80,168],hurt:P.hurt.map((v,i)=>i===11?210:v),dodge:[104,34,-10,66,0,-70,0,20,60,0,0,250],land:[118,24,0,60,0,-62,0,40,86,0,0,110],
  light:[[156,-4,8,44,0,-60,0,6,64,0,0,222],[142,28,-10,90,0,-84,0,80,88,0,0,80],[140,32,-12,90,0,-84,0,44,40,0,0,18]],
  light2:[[140,28,-10,80,0,-80,0,16,8,0,0,-34],[162,-4,6,60,0,-70,0,122,142,0,0,146],[164,-10,10,56,0,-66,0,140,172,0,0,196]],
  heavy:[P.wind,P.slash,P.follow],air:[[156,-10,12,40,50,-36,40,130,200,0,0,226],[150,30,-8,60,40,-50,60,74,72,0,0,50],[150,34,-10,56,36,-50,60,30,20,0,0,-10]],
  rise:[[140,20,-6,50,30,-40,20,20,16,0,0,8],[178,-6,-12,22,60,-26,4,152,168,0,0,176],[176,-8,-10,24,56,-26,6,156,174,0,0,196]]},
 brute:{idle:P.hready,jump:[156,8,2,50,54,-34,18,50,104,0,0,166],fall:[154,-4,8,52,20,-40,46,66,120,0,0,178],hurt:P.hurt,dodge:[112,34,-10,66,0,-70,0,20,70,0,0,216],land:[122,26,0,64,0,-64,0,36,84,0,0,130],
  light:[[152,-6,8,50,0,-64,0,-14,62,0,0,128],[138,30,-12,86,0,-82,0,70,86,0,0,92],[140,28,-10,84,0,-80,0,56,62,0,0,66]],
  light2:[[136,30,-10,70,0,-74,0,18,14,0,0,10],[160,-8,4,58,0,-66,0,128,146,0,0,150],[160,-12,8,56,0,-66,0,140,168,0,0,186]],
  heavy:[P.hwind,P.smash,P.smash],air:[[156,-12,14,50,46,-40,36,140,200,0,0,230],[146,34,-10,60,36,-50,56,66,66,0,0,58],[146,36,-10,58,34,-50,56,50,40,0,0,30]],
  rise:[[136,22,-6,54,24,-44,16,24,22,0,0,20],[174,-6,-10,26,56,-30,4,148,164,0,0,170],[172,-8,-8,28,52,-30,6,152,170,0,0,186]]}};
/* 13th number: 1 = far arm lets go of the weapon */
Q.dancer={...Q.ronin,idle:[170,3,5,42,0,-48,0,72,122,-48,-86,0]};Q.crow={...Q.ronin,idle:[152,12,2,56,0,-58,0,44,94,0,0,140]};
const back={ronin:246,brute:204,dancer:0,crow:238},body=(who,h,l,hd,ffx,ffl,fbx,fbl,aU,aL,bU,bL,w)=>[h,l,hd,ffx,ffl,fbx,fbl,aU,aL,bU,bL,w??back[who],1];
for(const who of ALL){const q=Q[who],B=(...a)=>body(who,...a);
 q.jab=[B(156,2,6,50,0,-58,0,14,84,-10,110),B(150,18,-6,72,0,-72,0,0,96,86,90),B(154,10,0,62,0,-66,0,14,92,50,110)];
 q.cross=[B(154,2,8,58,0,-64,0,-34,60,60,120),B(144,30,-14,86,0,-86,0,86,90,-16,70),B(150,20,-6,74,0,-74,0,54,96,10,100)];
 q.hook=[B(150,-10,14,54,0,-66,0,-52,34,46,130),B(136,38,-20,92,0,-94,0,98,84,-46,10),B(140,36,-16,90,0,-90,0,66,60,-30,30)];
 q.kick=[B(164,-4,8,34,66,-30,0,10,90,34,124),B(164,-24,18,172,96,-26,0,-24,40,40,110),B(162,-10,10,70,60,-30,0,6,80,30,116)];
 q.round=[B(160,10,0,-30,60,-20,0,30,100,-20,80),B(170,-34,24,158,196,-22,0,-46,4,60,120),B(158,-14,10,96,60,-40,0,-10,60,30,110)];
 q.upper=[B(112,30,-6,64,0,-66,0,0,60,-14,34),B(172,-8,-16,44,0,-52,8,-20,60,150,168),B(168,-10,-10,44,0,-52,0,-6,70,132,160)];
 q.sweep=[B(104,14,4,40,20,-60,0,30,90,20,100),B(88,-26,24,176,2,-50,0,-46,-10,40,100),B(100,-4,10,90,10,-56,0,0,60,30,100)];
 q.airp=[B(156,0,6,40,50,-34,44,20,90,-30,80),B(150,26,-10,50,40,-50,60,10,90,78,82),B(152,18,-6,46,40,-46,54,14,90,50,90)];
 q.airk=[B(156,4,4,40,80,-30,50,20,90,20,110),B(150,-22,14,160,70,-20,84,-30,30,30,100),B(152,-8,8,90,60,-30,60,0,70,30,100)];
 q.block=B(148,-4,8,54,0,-66,0,44,152,52,158,who!=='brute'?168:176);q.guard=B(138,-14,14,60,0,-78,0,40,150,48,156,who!=='brute'?168:176);
 q.crouch=[96,24,-6,60,0,-64,0,34,104,0,0,who!=='brute'?138:160,0];q.cblock=B(94,14,0,60,0,-64,0,48,158,56,160,who!=='brute'?168:176);
 q.stag=B(148,-24,-18,66,0,-60,0,-20,40,10,70,who!=='brute'?210:200);q.down=B(150,-6,-6,40,24,-30,8,20,50,-30,-10,who!=='brute'?196:196);
 q.hang=B(172,-4,14,16,14,-14,22,14,12,96,214,who!=='brute'?14:8);q.climb=[B(172,4,10,30,40,-14,10,20,20,96,206,20),B(112,34,-10,66,52,-26,0,40,50,60,24,60)];
 q.squat=[112,28,-8,52,0,-56,0,-18,34,0,0,who!=='brute'?98:140,0];q.up=B(106,32,2,62,0,-66,0,24,52,30,44,who!=='brute'?100:150);
 q.down=B(178,-2,-6,16,0,-14,4,18,10,-34,-22,172);
 q.cast=who==='ronin'?[P.wind,P.slash]:who==='brute'?[P.hwind,P.smash]:who==='dancer'?[[150,-12,10,50,0,-66,0,-70,-40,-90,-120,0],[146,24,-8,86,0,-84,0,84,92,60,80,0]]:[[118,30,-8,60,0,-62,0,30,60,0,0,250],[140,30,-10,90,0,-84,0,72,84,0,0,84]];
 q.ult=who==='dancer'?[[180,-10,12,14,12,-24,24,130,166,-120,-160,0],[180,-4,6,20,14,-30,26,150,176,-140,-172,0]]:who==='crow'?[[176,-10,14,24,20,-30,30,140,170,0,0,180],[176,-14,18,26,20,-34,30,150,176,0,0,184]]:[P.slash,q.rise[1],P.follow,q.round[1]];
 for(const k in q)q[k]=typeof q[k][0]==='number'?[...q[k],0].slice(0,13):q[k].map(p=>[...p,0].slice(0,13))}
function pose(f,T){const q=Q[f.who],m=f.mv&&Sim.CAST[f.who].moves[f.mv],big=f.who==='brute';
 if(f.st==='atk'){const[w,s,e]=q[f.mv];if(f.f<m.s)return[mixP(q.idle,w,ease(clamp(f.f/(m.s*.6)),'s')).map((v,i)=>v+(f.chg?Math.sin(T*70+i)*f.chg*.03:0)),.55];if(f.f<m.s+m.a)return[mixP(w,s,ease(clamp((f.f-m.s+1)/3),'s')),.85];const u=(f.f-m.s-m.a)/m.r;return u<.45?[mixP(s,e,ease(u/.45,'s')),.5]:[mixP(e,q.idle,ease((u-.45)/.55)),.35]}
 if(f.st==='caught')return[q.hurt,.6];
 if(f.st==='cast'){const at={ronin:8,brute:11,dancer:6,crow:5}[f.who];return f.dive?[q.heavy[1],.6]:f.f<at?[q.cast[0],.6]:[q.cast[1],.85]}
 if(f.st==='ult'){if(f.who==='brute')return[f.f<14?q.rise[1]:q.heavy[1],.7];if(f.who==='ronin')return[f.grab<0?q.ult[0]:q.ult[(f.f/5|0)%4],.9];return[q.ult[(T*5|0)%2],.3]}
 if(f.dive)return[q.heavy[1],.6];
 if(f.st==='hurt'&&!f.gr){/* limp: arms and legs trail behind the way the body is travelling */
  const c=Math.cos(-f.ang),s=Math.sin(-f.ang),dx=-f.vx*c+f.vy*s,dy=-f.vx*s-f.vy*c,w=clamp(Math.hypot(f.vx,f.vy)/15);let a=Math.atan2(dx*f.face,dy)/D;if(a<-100)a+=360;
  const l=clamp(lerp(0,a,.45*w),-62,78),F=(o,e)=>[Math.sin((l+o)*D)*160,Math.max(0,164-Math.cos((l+o)*D)*e)],[fx1,fl1]=F(16,166),[fx2,fl2]=F(-14,150);
  return[[178,lerp(-8,-26,w),lerp(-6,-24,w),fx1,fl1,fx2,fl2,lerp(20,a+14,w),lerp(30,a-6,w),lerp(-10,a-22,w),lerp(10,a+8,w),lerp(150,a+10,w),1],.4]}
 if(f.st==='hurt')return[q.hurt,.6];
 if(f.st==='climb'){const n=f.ledge[0].solid?30:24,u=clamp(f.f/n);return[mixP(q.climb[0],q.climb[1],ease(clamp(u*1.5))),.5]}
 if(/hang|squat|up/.test(f.st)&&q[f.st]&&f.st!=='upper')return[q[f.st],f.st==='squat'?.75:.4];
 if(q[f.st]&&/stag|down/.test(f.st))return[q[f.st],f.st==='stag'?.6:.4];if(f.st==='guard'||f.st==='block')return[f.low?q.cblock:f.st==='guard'?q.guard:q.block,.6];if(f.gr&&f.low)return[q.crouch,.5];if(f.st==='dodge')return[q.dodge,.5];if(f.st==='land')return[q.land,.6];
 if(!f.gr)return[f.vy<0?q.jump:q.fall,.25];
 if(Math.abs(f.vx)>1.2){const a=f.run/(big?62:66),L=big?64:70,dir=f.vx*f.face<0?-.35:1,k=clamp(Math.abs(f.vx)/4)*dir,bob=Math.abs(Math.sin(a))*9;return[[(big?148:150)+bob-4,(big?18:24)*k,-8,Math.cos(a)*L,Math.max(0,Math.sin(a))*(big?34:46),-Math.cos(a)*L,Math.max(0,-Math.sin(a))*(big?34:46),(big?18:8)+Math.sin(a)*7,(big?92:56)+Math.sin(a)*6,0,0,big?196:212,0],.6]}
 return[q.idle,.22]}

/* ---------- sound, all synthesised ---------- */
let AC=null,out=null,noise=null,mute=false;try{mute=localStorage.getItem('sb-mute')==='1'}catch{}
function wake(){if(AC){if(AC.state==='suspended')AC.resume().catch(()=>{});return}const K=self.AudioContext||self.webkitAudioContext;if(!K)return;try{AC=new K();out=AC.createGain();out.gain.value=mute?0:.5;out.connect(AC.destination);noise=AC.createBuffer(1,AC.sampleRate,AC.sampleRate);const d=noise.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1}catch{AC=null}}
let when=0;const now=()=>AC.currentTime+when;
const env=(v,t,a=.004)=>{const n=AC.createGain(),c=now();n.gain.setValueAtTime(.0001,c);n.gain.linearRampToValueAtTime(v,c+a);n.gain.exponentialRampToValueAtTime(.0001,c+t);n.connect(out);return n};
const hiss=(f0,f1,v,t,q=1,a)=>{if(!AC)return;const s=AC.createBufferSource(),b=AC.createBiquadFilter(),c=now();s.buffer=noise;b.type='bandpass';b.Q.value=q;b.frequency.setValueAtTime(f0,c);b.frequency.exponentialRampToValueAtTime(f1,c+t);s.connect(b);b.connect(env(v,t,a));s.start(c,Math.random()*.4);s.stop(c+t)};
const tone=(f0,f1,v,t,type='sine')=>{if(!AC)return;const o=AC.createOscillator(),c=now();o.type=type;o.frequency.setValueAtTime(f0,c);o.frequency.exponentialRampToValueAtTime(f1,c+t);o.connect(env(v,t));o.start(c);o.stop(c+t)};
/* taiko and a plucked line; the busier the fight, the more of it plays */
let beat=0,beatT=0,heat=0;const RIFF=[110,0,110,131,0,147,0,131,110,0,98,0,110,0,165,147];
function drums(){if(!AC||AC.state!=='running'||mode!=='play'||paused||mute){beatT=0;return}const c=AC.currentTime;if(!beatT||beatT<c-.3)beatT=c+.05;
 while(beatT<c+.12){when=beatT-AC.currentTime;const n=beat%16,b=beat%64;if(n===0||n===6||n===10)tone(88,40,.5,.3);if(heat>.25&&(n===4||n===12)){tone(190,90,.28,.14);hiss(900,300,.14,.09)}if(heat>.5&&n%2)hiss(5200,4200,.04,.04);if(b>=60)tone(150+(b-60)*22,80,.3,.14);const p=RIFF[n];if(p&&(heat>.12||n%8===0))tone(p*(b>=32&&b<48?.8909:1),p,.07+heat*.05,.24,'triangle');beat++;beatT+=60/132/4;when=0}
 heat=Math.max(0,heat-.0016)}

/* ---------- match state ---------- */
let G=Sim.create('ronin','brute',0),mode='menu',humans=0,level='normal',mem=[],parts=[],cur=[],rot=[],sink=[],shake=0,paused=false,cam={x:800,y:470,z:1},T=0,ghost=[],endAt=0,run=null,floorN=0,chain=0,chainT=0;
const keys=new Set(),touch=new Set();
const MAP={p1:{KeyA:'l',KeyD:'r',KeyS:'d',KeyW:'jump',KeyF:'punch',KeyG:'kick',KeyH:'weapon',KeyR:'block',KeyE:'power',KeyQ:'ult'},p2:{ArrowLeft:'l',ArrowRight:'r',ArrowDown:'d',ArrowUp:'jump',Comma:'punch',Period:'kick',Slash:'weapon',KeyM:'block',KeyL:'power',KeyK:'ult'}};
const read=m=>{const q={};for(const k in m)if(keys.has(k))q[m[k]]=true;return q};
function inputs(){const own=i=>{if(humans===2)return read(i?MAP.p2:MAP.p1);const q={...read(MAP.p1),...read(MAP.p2)};if(keys.has('Space'))q.jump=true;touch.forEach(k=>q[k]=true);return q};
 return G.fs.map((f,i)=>mode!=='menu'&&i<humans?own(i):Sim.bot(G,i,mem[i]??={s:Date.now()%99991+i*37+1},mode==='menu'?'hard':level))}

/* Poses are pulled by springs, so bodies overshoot and settle. Blows kick the springs. */
let vel=[],pvx=[],ac=[];
function flex(){G.fs.forEach((f,i)=>{if(f.st==='dead'){cur[i]=null;return}const struck=f.st==='hurt'||f.st==='stag'||f.st==='guard';if(f.stop>0&&!struck||G.cine>0&&f.st!=='ult')return;
  let[p,k]=pose(f,T);ac[i]=lerp(ac[i]||0,f.gr?(f.vx-(pvx[i]||0))*f.face:0,.2);pvx[i]=f.vx;if(f.gr&&f.st==='idle'){p=[...p];p[1]+=clamp(ac[i]*26,-14,14)}
  if(!cur[i]||!vel[i]){cur[i]=p;vel[i]=p.map(()=>0);return}const v=vel[i];cur[i]=cur[i].map((c,n)=>{if(f.st==='atk'||n===12){v[n]*=.5;return lerp(c,p[n],Math.max(k,.5))}v[n]=(v[n]+(p[n]-c)*k*.36)*.64;return c+v[n]});
  if(f.st==='down'&&Math.abs(f.vx)>2.5&&G.t%3===0)dust(f.x,f.y,2,3,.8)})}
const kick=(j,o)=>{const v=vel[j];if(v)for(const n in o)v[n]+=o[n]};
/* ---------- effects ---------- */
const add=o=>{parts.push({t:0,...o});if(parts.length>320)parts.splice(0,parts.length-320)};
const spray=(x,y,n,a,sp,v,o={})=>{for(let i=0;i<(still?n/3:n);i++){const b=a+(Math.random()-.5)*sp,s=v*(.3+Math.random());add({k:'spark',x,y,vx:Math.cos(b)*s,vy:Math.sin(b)*s,L:16+Math.random()*22,w:1+Math.random()*3.6,g:.28,c:Math.random()<.5?'#fff3cf':'#ff9a3c',...o})}};
const dust=(x,y,n,v,s=1)=>{for(let i=0;i<n;i++){const d=Math.random()<.5?-1:1;add({k:'dust',x:x+d*Math.random()*24,y:y-4,vx:d*Math.random()*v,vy:-Math.random()*1.6*s,L:22+Math.random()*20,r:(8+Math.random()*16)*s})}};
const rocks=(x,y,n)=>{for(let i=0;i<n;i++){const a=-Math.PI*(.15+Math.random()*.7),v=5+Math.random()*9;add({k:'rock',x,y,vx:Math.cos(a)*v,vy:Math.sin(a)*v,L:44,r:4+Math.random()*9,a:Math.random()*6,s:Math.random()*.4-.2})}};
const ARC={heavy:[10,-165,215,-2.4,.75,72],air:[20,-150,190,-1.9,1.2,50],rise:[0,-190,205,1.25,-1.75,58]};
/* limb streaks: start, bend, end, width */
const LIMB={jab:[[10,-200],[70,-206],[150,-202],20],cross:[[-20,-190],[70,-214],[160,-198],24],hook:[[-10,-150],[70,-250],[168,-176],34],kick:[[0,-70],[90,-60],[184,-118],30],round:[[-30,-90],[110,-60],[172,-222],44],upper:[[20,-90],[150,-130],[92,-306],38],sweep:[[-10,-26],[90,14],[190,-16],28],airp:[[0,-170],[70,-190],[150,-150],24],airk:[[-10,-120],[90,-110],[178,-88],34]};
function onEvents(){for(const e of G.ev){const f=e.i!==undefined&&G.fs[e.i],q=mode!=='menu',me=f&&f.team===0&&q;
 if(e.k==='swing'){const h=e.mv==='heavy',b=f.who==='brute',w=ARC[e.mv];if(w)add({k:'arc',i:e.i,mv:e.mv,L:h?17:13,s:(b?1.18:1)*f.size,p:1+e.chg/90});else add({k:'limb',i:e.i,mv:e.mv,L:9,s:(b?1.12:1)*f.size});if(q&&!w)hiss(700,1800,.2,.12,1,.02);if(q&&w)hiss(b?300:900,b?90:2600,h?.5:.3,b?.3:.18,.8,.03)}
 if(e.k==='hit'){const lv=e.lv,w=clamp(e.d/9,.5,2);kick(e.j,lv==='h'?{2:-15*w,1:-7*w,7:-9*w,9:-12*w}:lv==='m'?{1:13*w,0:-7*w,2:9*w,9:14*w}:{0:-12*w,3:-16*w,1:7*w});if(q&&!still){const t=G.fs[e.j],last=t.lives===1&&e.v>25&&!t.shade&&!t.boss&&!G.queue.length;if(last)slowmo(.24,850);else if(e.v>21&&!t.shade)slowmo(.42,260)}heat=Math.min(1,heat+.05);flash[e.j]=G.t;if(q)add({k:'num',x:e.x+(Math.random()-.5)*50,y:e.y-50,vx:(Math.random()-.5)*3,vy:-6,g:.2,L:e.big?52:36,d:e.d,c:G.fs[e.j].team===0?'#ff8a6a':e.d>=12?'#ffc45c':'#fff6dc',z:clamp(32+e.d*1.9,36,78)});const a=-e.ang*Math.PI/180,A=e.face>0?a:Math.PI-a;add({k:'burst',x:e.x,y:e.y,L:e.big?26:18,s:e.v>9||ARC[e.mv]?clamp(.45+e.v/28,.6,1.5):.42});spray(e.x,e.y,e.big?34:16,A,1.3,e.big?19:12);shake=Math.max(shake,Math.min(20,3+e.v*.55));if(e.big&&!still)cam.punch=1;if(q){const m=mode==='play'&&(f.team===0||!run)?e.n:0;if(m>1){const b=$('h'+f.team).querySelector('.co');b.textContent=`${m} hits, ${e.sum}%${m>=14?', unreal':m>=9?', brutal':m>=6?', nice':''}`;b.style.fontSize=`${Math.min(44,24+m*1.6)}px`;b.classList.add('on');comboT[f.team]=T+1.4}hiss(e.big?1500:2300,200,.7,e.big?.25:.12,.6);tone(e.big?150:210,38,e.big?1:.6,e.big?.36:.16);if(ARC[e.mv]&&f.who!=='brute')tone(1900,1300,.12,.2,'triangle');navigator.vibrate&&touch.size&&navigator.vibrate(e.big?40:15)}}
 if(e.k==='grab'){dust(e.x,e.y,6,3,.7);if(q)tone(160,70,.35,.09)}
 if(e.k==='block'){kick(e.j,{1:-6,0:-5,9:-8});add({k:'shield',x:e.x,y:e.y,L:14,face:-e.face});spray(e.x,e.y,8,e.face>0?Math.PI:0,2,8,{c:'#d8fbff'});shake=Math.max(shake,e.big?8:3);if(q){tone(e.big?420:620,e.big?200:380,.35,.14,'square');hiss(3200,1200,.25,.08)}}
 if(e.k==='slam'){dust(e.x,e.y,22,11,1.5);rocks(e.x,e.y,13);add({k:'ring',x:e.x,y:e.y,L:20});shake=Math.max(shake,13);if(q){tone(95,28,1,.45);hiss(500,70,.6,.35)}}
 if(e.k==='jump'){dust(e.x,e.y,5,4,.7);if(q)hiss(500,1300,.13,.12)}
 if(e.k==='land'){dust(e.x,e.y,e.big?12:5,e.big?7:4,e.big?1.1:.7);if(q)tone(e.big?95:75,40,e.big?.5:.2,.12)}
 if(e.k==='dodge'&&q)hiss(1700,500,.2,.18);
 if(e.k==='spawn'){add({k:'beam',x:e.x,y:e.y,L:34,a:Math.PI/2});cur[e.i]=null;if(q&&!f.shade)tone(330,660,.2,.4,'triangle')}
 if(e.k==='ko'){const x=clamp(e.x,-120,1720),y=clamp(e.y,-120,1000);heat=1;
  if(e.shade){spray(x,y-110,26,-Math.PI/2,3,13,{c:'#5b3a8c',L:40});add({k:'burst',x,y:y-110,L:22,s:1});dust(x,y-90,8,7,1.6);shake=Math.max(shake,10);if(q){tone(300,50,.6,.4);hiss(1400,120,.6,.4)}}
  else{add({k:'ko',x,y,L:62,a:Math.atan2(450-y,800-x)});spray(x,y,44,Math.atan2(450-y,800-x),1.5,30,{L:50,g:.1});shake=24;if(q){tone(120,24,1,1.1);hiss(900,60,1,.9,.5);tone(520,130,.25,.7,'sawtooth')}}
  if(q&&f.team===1&&!e.boss){if(run)run.kos++;chain=T<chainT?chain+1:1;chainT=T+2.6;if(chain>1)say(['Double','Triple','Four in a row','Massacre'][Math.min(chain,5)-2]+' knockout',900);else if(!e.shade)say('Knockout',800)}else if(q&&f.team===0)say(e.lives?'Knocked out':'Defeated',900)}
 if(e.k==='cast'){add({k:'ring2',x:f.x,y:f.y-130,L:18,c:AURA[f.who]});if(q){tone(240,720,.3,.22,'triangle');hiss(500,2600,.25,.2)}}
 if(e.k==='ult'&&q){$('un').textContent=PW[f.who][1];$('un').className=f.team?'on b':'on';setTimeout(()=>$('un').className='',1300);cam.who=e.i;tone(70,300,.9,.7,'sawtooth');hiss(200,3200,.7,.7);tone(880,880,.2,.9,'triangle')}
 if(e.k==='parry'){add({k:'shield',x:e.x,y:e.y,L:22,face:e.face});add({k:'ring2',x:e.x,y:e.y,L:22,c:'190,245,255'});spray(e.x,e.y,22,e.face>0?0:Math.PI,2.4,14,{c:'#d8fbff'});shake=8;if(q){add({k:'txt',x:e.x,y:e.y-120,vx:0,vy:-1.6,g:0,L:44,s:'Perfect block'});if(!still)slowmo(.3,260);tone(1500,1500,.35,.5,'triangle');tone(2250,2250,.2,.6,'triangle')}}
 if(e.k==='boom'){add({k:'burst',x:e.x,y:e.y,L:30,s:2.1});add({k:'ring2',x:e.x,y:e.y,L:26,c:'255,190,110',R:260});spray(e.x,e.y,40,0,TAU,20);rocks(e.x,e.y,10);dust(e.x,e.y,16,10,2);shake=22;if(q){tone(110,24,1,.7);hiss(1200,60,1,.7,.4)}}
 if(e.k==='smack'){add({k:'burst',x:e.x,y:e.y,L:14,s:.6});if(q){tone(520,180,.6,.16,'square')}}
 if(e.k==='take'){add({k:'ring2',x:e.x,y:e.y-30,L:24,c:e.it==='heal'?'130,255,170':'110,200,255'});if(q){add({k:'txt',x:f.x,y:f.y-300,vx:0,vy:-1.4,g:0,L:46,s:e.it==='heal'?'Healed 35':'Energy'});[523,659,784].forEach((n,i)=>{when=AC?i*.07:0;tone(n,n,.25,.25,'triangle')});when=0}}
 if(e.k==='bolt'){add({k:'bolt',x:e.x,y:e.y,L:16,n:Math.random()*99});shake=Math.max(shake,12);if(q){hiss(4000,200,.9,.35,.4);tone(180,40,.8,.3)}}
 if(e.k==='blink'){for(let i=0;i<14;i++)add({k:'plume',x:e.x+(Math.random()-.5)*80,y:e.y-40-Math.random()*190,vx:(Math.random()-.5)*9,vy:-Math.random()*4,g:.12,L:30,a:Math.random()*6});if(q)hiss(2600,300,.3,.16)}
 if(e.k==='cut'){const a=e.a*1.7;add({k:'cut',x:e.x,y:e.y,a,L:14});shake=Math.max(shake,7);if(q)hiss(3400,900,.4,.1)}
 if(e.k==='crater'){dust(e.x,e.y,40,18,2.2);rocks(e.x,e.y,26);add({k:'ring',x:e.x,y:e.y,L:34,R:2});add({k:'burst',x:e.x,y:e.y-40,L:30,s:2.4});shake=34;if(q){tone(80,20,1,.9);hiss(700,40,1,.9,.4)}}
 if(e.k==='burn'&&f)spray(f.x,f.y-120,4,-Math.PI/2,1,5,{g:-.1});
 if(e.k==='go'&&q){say('Fight',650);tone(392,392,.3,.5,'triangle');tone(588,588,.25,.6,'triangle')}
 if(e.k==='win')endAt=T+(run&&e.team===0?1.1:1.6)}}
const AURA={ronin:'255,130,50',brute:'255,190,90',dancer:'70,235,205',crow:'160,120,255'};
let flash=[];let slo=1,sloT=0;const slowmo=(k,ms)=>{slo=k;sloT=performance.now()+ms};
const comboT=[0,0];let sayT=0;function say(s,ms){$('say').textContent=s;$('say').classList.add('on');clearTimeout(sayT);if(ms)sayT=setTimeout(()=>$('say').classList.remove('on'),ms)}
function tickParts(){parts=parts.filter(p=>{p.t++;if(p.vx!==undefined){p.x+=p.vx;p.y+=p.vy;p.vx*=p.k==='dust'?.9:.965;p.vy+=p.g??(p.k==='rock'?.5:0)}return p.t<p.L})}
function drawPart(p){const u=p.t/p.L,q=1-u;
 if(p.k==='arc'){const f=G.fs[p.i];if(f.st==='dead')return;const[ax,ay,r,a0,a1,th]=ARC[p.mv],SW=f.shade?['rgba(120,70,220,.35)','#7a4fd0','#b79bff','#f0e8ff']:f.who==='dancer'?['rgba(60,220,200,.35)','#2fb8a8','#8ff2e2','#f4ffff']:f.who==='crow'?['rgba(130,90,255,.35)','#6a48c8','#b79bff','#f6f0ff']:['rgba(255,110,40,.35)','#ff6f2c','#ffc25e','#fff6d8'],e=lerp(a0,a1,clamp(u*3.4)),s0=lerp(a0,a1,clamp(u*1.5-.5)),n=1-clamp((u-.35)/.65);g.save();g.translate(f.x,f.y);g.scale(f.face*p.s*p.p,p.s*p.p);g.translate(ax,ay);g.scale(1,.88);g.globalAlpha=n;for(const[c,R,t]of[[SW[0],12,1.5],[SW[1],0,1],[SW[2],-2,.66],[SW[3],-4,.34]]){g.fillStyle=c;crescent2(r+R,s0,e,th*t*n);g.fill()}g.restore()}
 if(p.k==='limb'){const f=G.fs[p.i],[a,b,c,w]=LIMB[p.mv];if(f.st==='dead')return;const at=(t,o)=>{const x=(1-t)*(1-t)*a[0]+2*t*(1-t)*b[0]+t*t*c[0],y=(1-t)*(1-t)*a[1]+2*t*(1-t)*b[1]+t*t*c[1];return[x,y+o]};g.save();g.translate(f.x,f.y);g.scale(f.face*p.s,p.s);for(const[k,col]of[[1,'rgba(255,120,50,.55)'],[.55,'rgba(255,214,140,.85)'],[.2,'#fff6d8']]){g.globalAlpha=q;g.fillStyle=col;g.beginPath();for(let i=0;i<=10;i++){const t=lerp(clamp(u*1.2-.2),1,i/10);g.lineTo(...at(t,-w*k*.5*i/10*q))}for(let i=10;i>=0;i--){const t=lerp(clamp(u*1.2-.2),1,i/10);g.lineTo(...at(t,w*k*.5*i/10*q))}g.fill()}g.restore()}
 if(p.k==='shield'){g.globalCompositeOperation='lighter';glow(g,p.x,p.y,130,'120,225,255',.6*q);g.globalCompositeOperation='source-over';g.strokeStyle='#d8fbff';g.lineWidth=7*q;g.beginPath();g.arc(p.x-p.face*40,p.y,70+40*u,p.face>0?-1:Math.PI-1,p.face>0?1:Math.PI+1);g.stroke()}
 if(p.k==='spark'){g.strokeStyle=p.c;g.lineWidth=p.w*q;g.beginPath();g.moveTo(p.x,p.y);g.lineTo(p.x-p.vx*1.7,p.y-p.vy*1.7);g.stroke()}
 if(p.k==='dust'){const R=p.r*(.5+u);g.globalAlpha=q*.7;const z=g.createRadialGradient(p.x-R*.2,p.y-R*.4,0,p.x,p.y,R);z.addColorStop(0,'rgba(255,200,130,.85)');z.addColorStop(1,'rgba(150,58,40,0)');g.fillStyle=z;g.beginPath();g.arc(p.x,p.y,R,0,TAU);g.fill()}
 if(p.k==='rock'){g.save();g.translate(p.x,p.y);g.rotate(p.a+p.t*p.s);g.fillStyle='#3a1014';g.fillRect(-p.r,-p.r*.7,p.r*2,p.r*1.4);g.fillStyle='#ff9b55';g.fillRect(-p.r,-p.r*.7,p.r*2,p.r*.35);g.restore()}
 if(p.k==='burst'){const s=p.s,b=Math.min(1,p.t/3);g.globalCompositeOperation='lighter';glow(g,p.x,p.y,250*b*s,'255,150,60',.8*q);g.globalCompositeOperation='source-over';for(const[c,a,o,d]of[['#ff6f2c',34,130,5],['#ffd36e',24,88,6],['#fffbe8',14,50,7]]){g.fillStyle=c;star(g,p.x,p.y,11,a*q*s,o*b*q*s+4,d)}g.strokeStyle='#ffe9b8';g.lineWidth=6*q;g.beginPath();g.ellipse(p.x,p.y,(40+130*u)*s,(30+96*u)*s,.5,0,TAU);g.stroke()}
 if(p.k==='ring'){g.globalAlpha=q;g.strokeStyle='#ffd08a';g.lineWidth=9*q;g.beginPath();g.ellipse(p.x,p.y,(40+230*u)*(p.R||1),10+30*u,0,0,TAU);g.stroke()}
 if(p.k==='ko'||p.k==='beam'){const ko=p.k==='ko';g.save();g.translate(p.x,ko?p.y:Sim.MAIN.y);g.rotate(ko?p.a:-Math.PI/2);g.globalCompositeOperation='lighter';const w=(ko?170:60)*Math.sin(Math.PI*Math.min(1,u*1.2+.12)),l=ko?1500:900;for(const[c,k]of[['rgba(255,90,30,.5)',1],['rgba(255,180,80,.7)',.6],['rgba(255,250,225,.95)',.26]]){const z=g.createLinearGradient(0,0,l,0);z.addColorStop(0,c);z.addColorStop(1,'rgba(255,120,40,0)');g.fillStyle=z;g.beginPath();g.moveTo(-80,-w*k*.5);g.lineTo(l,-w*k*1.3);g.lineTo(l,w*k*1.3);g.lineTo(-80,w*k*.5);g.fill()}g.restore()}
 if(p.k==='num'||p.k==='txt'){const s=p.k==='num'?p.d:p.s,z=(p.z||38)*(u<.12?1.5-u*4:1);g.globalAlpha=clamp(q*2.4);g.font=p.k==='num'?`900 ${z}px "Zen Kaku Gothic New",sans-serif`:`${z}px "Zen Antique",Georgia,serif`;g.textAlign='center';g.lineJoin='round';g.lineWidth=9;g.strokeStyle='#2a0a18';g.strokeText(s,p.x,p.y);g.fillStyle=p.c||'#d8fbff';g.fillText(s,p.x,p.y)}
 if(p.k==='ring2'){g.globalCompositeOperation='lighter';glow(g,p.x,p.y,(p.R||150)*(.5+u),p.c,.6*q);g.strokeStyle=`rgba(${p.c},${q})`;g.lineWidth=12*q;g.beginPath();g.arc(p.x,p.y,(p.R||150)*(.2+u),0,TAU);g.stroke();g.globalCompositeOperation='source-over'}
 if(p.k==='bolt'){const rr=rng(p.n*1e3|0),pts=[];for(let i=0;i<=9;i++)pts.push([p.x+(i<9?(rr()-.5)*110:0),lerp(p.y-1000,p.y,i/9)]);g.globalCompositeOperation='lighter';glow(g,p.x,p.y-90,300,'150,200,255',.8*q);for(const[c,w]of[['rgba(120,170,255,.5)',30],['#cfe6ff',12],['#fff',5]]){g.strokeStyle=c;g.lineWidth=w*q;g.beginPath();pts.forEach(a=>g.lineTo(...a));g.stroke()}g.globalCompositeOperation='source-over'}
 if(p.k==='plume'){g.save();g.translate(p.x,p.y);g.rotate(p.a+p.t*.12);g.globalAlpha=q;g.fillStyle='#2b1b52';g.beginPath();g.ellipse(0,0,20,6,0,0,TAU);g.fill();g.fillStyle='#8f6be0';g.fillRect(-18,-1,34,2);g.restore()}
 if(p.k==='cut'){g.save();g.translate(p.x,p.y);g.rotate(p.a);const l=330*Math.min(1,p.t/3);for(const[c,w]of[['#ff6f2c',26],['#ffd36e',13],['#fffbe8',6]]){g.fillStyle=c;g.beginPath();g.moveTo(-l,0);g.lineTo(0,-w*q);g.lineTo(l,0);g.lineTo(0,w*q);g.fill()}g.restore()}
 g.globalAlpha=1}
/* flying powers */
function drawShot(p){const f=G.fs[p.o],s=Math.sign(p.vx)||1,u=p.t/p.L;g.save();g.translate(p.x,p.y);
 if(p.k==='wave'){g.scale(s,1);const q=Math.min(1,(1-u)*5);g.globalCompositeOperation='lighter';glow(g,0,0,210,'255,120,40',.7*q);g.globalCompositeOperation='source-over';g.globalAlpha=q;for(const[c,R,t]of[['#ff6f2c',150,60],['#ffc25e',146,40],['#fff6d8',142,18]]){g.fillStyle=c;g.save();g.translate(-95,0);crescent2(R,-1.05,1.05,t);g.fill();crescent2(R,1.05,-1.05,t);g.fill();g.restore()}for(let i=0;i<4;i++){g.fillStyle='rgba(255,180,90,.5)';g.fillRect(-120-i*34-hash(i+p.t)*40,-90+i*52,70,4)}}
 if(p.k==='quake'){g.globalCompositeOperation='lighter';glow(g,0,-40,190,'255,130,50',.7);g.globalCompositeOperation='source-over';for(let i=0;i<4;i++){const h0=(190-i*34)*Math.sin(Math.min(1,p.t/5)*1.57)*(.8+hash(i+(p.t>>2))*.4);g.fillStyle=i%2?'#7d2c28':'#4a151a';g.beginPath();g.moveTo(-s*i*34-34,14);g.lineTo(-s*i*34+s*16,-h0);g.lineTo(-s*i*34+26,14);g.fill();g.fillStyle='#ffae62';g.beginPath();g.moveTo(-s*i*34+s*16,-h0);g.lineTo(-s*i*34-s*12,-h0*.12);g.lineTo(-s*i*34+s*6,-h0*.2);g.fill()}if(p.t%3===0)dust(p.x,p.y,2,6,1.2)}
 if(p.k==='ring'){g.globalCompositeOperation='lighter';glow(g,0,0,130,'70,235,205',.7);g.globalCompositeOperation='source-over';for(let i=1;i<5;i++){g.globalAlpha=.16*(5-i);g.strokeStyle='#5fe0cf';g.lineWidth=10;g.beginPath();g.arc(-p.vx*i*.8,-p.vy*i*.8,44,0,TAU);g.stroke()}g.globalAlpha=1;g.rotate(p.t*.5);g.strokeStyle='#7a4a12';g.lineWidth=17;g.beginPath();g.arc(0,0,44,0,TAU);g.stroke();g.strokeStyle='#ffd36e';g.lineWidth=10;g.stroke();g.fillStyle='#fff3cf';for(let i=0;i<8;i++){g.rotate(TAU/8);g.beginPath();g.moveTo(50,-7);g.lineTo(76,0);g.lineTo(50,7);g.fill()}}
 if(p.k==='feather'){const z=p.big?2.6:1;g.rotate(Math.atan2(p.vy,p.vx));g.scale(z,z);g.globalCompositeOperation='lighter';glow(g,0,0,70,'160,110,255',.7);g.globalCompositeOperation='source-over';g.fillStyle='#1d1038';g.beginPath();g.moveTo(46,0);g.quadraticCurveTo(0,-20,-50,-6);g.lineTo(-36,0);g.lineTo(-50,8);g.quadraticCurveTo(0,18,46,0);g.fill();g.strokeStyle='#c3a6ff';g.lineWidth=3;g.beginPath();g.moveTo(46,0);g.lineTo(-44,0);g.stroke()}
 if(p.k==='vortex'){const k=Math.min(1,p.t/12)*(p.t>p.L-8?1+(p.t-p.L+8)*.12:1);g.globalCompositeOperation='lighter';glow(g,0,0,360*k,'50,210,200',.75);g.globalCompositeOperation='source-over';for(let i=0;i<5;i++){g.save();g.rotate(-p.t*.17+i*TAU/5);g.strokeStyle=['#5fe0cf','#d8fbff','#2a9fa8'][i%3];g.lineCap='round';g.beginPath();for(let n=0;n<=16;n++){const a=n*.17,R=(24+n*15)*k;g.lineTo(Math.cos(a)*R,Math.sin(a)*R*.86)}g.lineWidth=9-i;g.stroke();g.restore()}g.fillStyle='#f4ffff';g.beginPath();g.arc(0,0,20*k,0,TAU);g.fill()}
 g.restore();g.globalAlpha=1}
function drawItem(b){const y=b.y-32-(b.gr&&b.k!=='bomb'?Math.abs(Math.sin(T*3))*12:0);g.save();g.translate(b.x,y);
 if(b.k==='bomb'){const hot=b.fuse!==undefined&&(b.fuse>>2)%2,on=b.by>=0;g.globalCompositeOperation='lighter';glow(g,0,0,on?130:80,'255,110,40',on?.8:.4);g.globalCompositeOperation='source-over';g.rotate(b.x*.03);g.fillStyle=hot?'#ffd36e':'#1c0a16';g.beginPath();g.arc(0,0,32,0,TAU);g.fill();g.strokeStyle='#e5532d';g.lineWidth=7;g.beginPath();g.arc(0,0,22,-2.6,-.9);g.stroke();g.fillStyle='#8a5a2a';g.fillRect(-7,-44,14,16);g.fillStyle='#fff3cf';star(g,8,-52,7,5,16+6*Math.sin(T*40),b.t)}
 else{const c=b.k==='heal'?'120,240,150':'90,190,255';g.globalCompositeOperation='lighter';glow(g,0,0,110,c,.8);g.globalCompositeOperation='source-over';g.fillStyle=`rgb(${c})`;g.beginPath();if(b.k==='heal'){for(let i=0;i<5;i++){const a=i*TAU/5-1.57+T;g.moveTo(0,0);g.ellipse(Math.cos(a)*15,Math.sin(a)*15,15,10,a,0,TAU)}}else{g.moveTo(0,-34);g.bezierCurveTo(30,0,22,26,0,26);g.bezierCurveTo(-22,26,-30,0,0,-34)}g.fill();g.fillStyle='#fff';g.beginPath();g.arc(0,b.k==='heal'?0:10,8,0,TAU);g.fill()}g.restore()}
function crescent2(r,a0,a1,th){const n=20;g.beginPath();for(let i=0;i<=n;i++){const a=lerp(a0,a1,i/n);g.lineTo(Math.cos(a)*r,Math.sin(a)*r)}for(let i=n;i>=0;i--){const u=i/n,a=lerp(a0,a1,u),q=r-th*Math.sin(Math.PI*Math.pow(u,1.6));g.lineTo(Math.cos(a)*q,Math.sin(a)*q)}g.closePath()}

/* ---------- drawing ---------- */
let qual=1,slow=0;
function size(){const d=Math.min(devicePixelRatio||1,2),k=Math.min(d,1600/Math.max(1,cvs.clientWidth))*qual,w=Math.max(2,Math.round(cvs.clientWidth*k)),h=Math.max(2,Math.round(cvs.clientHeight*k));if(cvs.width!==w||cvs.height!==h){cvs.width=w;cvs.height=h}}
function draw(){size();STG||(STG=buildStage());LMP||(LMP=new Lamp(960,740,480,560));
 const z=Math.max(cvs.width/W,cvs.height/H),VW=cvs.width/z,VH=cvs.height/z,live=G.fs.filter(f=>f.st!=='dead'&&f.y>-600);
 // camera keeps both fighters in view
 let tx=800,ty=470,tz=.95;if(live.length){const xs=live.map(f=>clamp(f.x,-60,1660)),ys=live.map(f=>clamp(f.y-120*f.size,-60,960)),x0=Math.min(...xs),x1=Math.max(...xs),y0=Math.min(...ys),y1=Math.max(...ys);tz=clamp(Math.min(VW/(x1-x0+640),VH/(y1-y0+500)),.62,1.16);tx=lerp((x0+x1)/2,800,.25);ty=lerp((y0+y1)/2,450,.4)}
 const star1=G.cine>0&&G.fs[cam.who];if(star1){tx=star1.x+star1.face*60;ty=star1.y-150;tz=1.5}
 if(cam.hold!==1){const k=still?1:star1?.2:.085;cam.x+=(tx-cam.x)*k;cam.y+=(ty-cam.y)*k;cam.z+=(tz-cam.z)*k}cam.punch=(cam.punch||0)*.86;const zm=cam.z*(1+cam.punch*.07),sh=still?0:shake,sx=Math.sin(T*91)*sh,sy=Math.cos(T*77)*sh*.7,cx=cam.x-800,cy=cam.y-470;
 g.setTransform(z,0,0,z,(cvs.width-W*z)/2,(cvs.height-H*z)/2);g.fillStyle='#8a2f1e';g.fillRect(-W,-H,W*3,H*3);
 const lay=(im,k,free)=>{const Z=1.17+(zm-1)*k*(free?1:.4),w=W*Z,h=H*Z,mx=(w-W)/2;let x=-cx*k,y=-cy*k;if(!free){x=clamp(x,-mx,mx);y=clamp(y,-mx*.5,mx*.5)}g.drawImage(im,(W-w)/2+x+sx*k,(H-h)*.6+y+sy*k,w,h)};
 const mist=(y,al,sp)=>{for(let i=0;i<5;i++){const x=((i*430+T*sp)%(W+900))-450;g.save();g.translate(x-cx*.4,y+(i%2)*26-cy*.4);g.scale(1,.17);glow(g,0,0,420,'255,176,104',al);g.restore()}};
 STG.L.forEach((l,i)=>{if(i===4){/* the gate stands on the deck, so it follows the deck's zoom */g.save();const Z=lerp(1,zm,.9);g.translate(W/2-cx*Z*.9+sx*.8,470-cy*Z*.9+sy*.8);g.scale(Z,Z);g.translate(-800,-470);g.drawImage(l.im,0,0);g.restore()}else lay(l.im,l.k);if(i===1)mist(585,.4,5);if(i===3){mist(705,.45,14);g.globalCompositeOperation='lighter';g.globalAlpha=.75+.25*Math.sin(T*.8);lay(STG.rays,.1);g.globalAlpha=1;g.globalCompositeOperation='source-over'}});
 g.globalCompositeOperation='lighter';glow(g,SUN[0]-cx*.1,SUN[1],400,'255,150,60',.3);g.globalCompositeOperation='source-over';motes(g,T,false);const tint=TINT[run?(run.n-1)%7:0];if(tint){g.globalCompositeOperation='multiply';g.fillStyle=tint;g.fillRect(-W,-H,W*3,H*3);g.globalCompositeOperation='source-over'}
 g.save();g.translate(W/2+sx,470+sy);g.scale(zm,zm);g.translate(-cam.x,-cam.y);g.drawImage(STG.deckC,0,0);
 const ulting=G.fs.find(f=>f.st==='ult');dark+=((ulting?(G.cine>0?.78:.42):0)-dark)*.2;if(dark>.01){g.fillStyle=`rgba(14,2,24,${dark})`;g.fillRect(-W,-H,W*3,H*3);if(ulting&&G.cine>0){const c=AURA[ulting.who];g.save();g.translate(ulting.x,ulting.y-140);for(let i=0;i<26;i++){g.save();g.rotate(i*TAU/26+hash(i)*.2);const o=150+((G.cine*-26+hash(i+9)*600)%500+500)%500;g.fillStyle=`rgba(${c},.55)`;g.beginPath();g.moveTo(o,0);g.lineTo(o+260,-7);g.lineTo(o+260,7);g.fill();g.restore()}g.globalCompositeOperation='lighter';glow(g,0,0,330,c,.8);g.restore()}}
 for(const f of G.fs)if(f.st==='ult'&&f.mark){g.strokeStyle='#ff5a30';g.lineWidth=8;const k=1+.08*Math.sin(T*30);g.beginPath();g.ellipse(f.x,f.mark,330*k,34*k,0,0,TAU);g.stroke();g.fillStyle='rgba(20,2,12,.6)';g.beginPath();g.ellipse(f.x,f.mark,60+f.f*3,8+f.f*.4,0,0,TAU);g.fill()}
 G.it.forEach(drawItem);
 const order=[...G.fs].sort((a,b)=>(a.team===0)-(b.team===0)||(a.st==='atk')-(b.st==='atk'));
 for(const f of order){if(f.st==='dead')continue;const i=f.i,big=f.who==='brute',s=big?.98:.96,z1=f.size;if(!cur[i]||f.y<-820)continue;
  rot[i]=f.ang;sink[i]=f.gr?Math.abs(Math.sin(f.ang))*94:0;const gh=ghost[i]??=[];
  const lx=(SUN[0]-f.x)*.8,ly=SUN[1]-(f.y-150)-170,ca=Math.cos(f.ang),sa=Math.sin(f.ang),L=[lx*ca+ly*sa,-lx*sa+ly*ca],lit=f.stop>0&&G.t-(flash[i]??-9)<4&&!still,r=f.shade?SHADE.render(f.who,cur[i],T+i*2,f.face,s,L,lit):LMP.render(f.who,cur[i],T+i*2,f.face,s,L,lit?.5:0),im=f.shade?SHADE.img:LMP.img;
  const pl=Sim.PLATS.findIndex(p=>f.x>p.x0-10&&f.x<p.x1+10&&f.y<=p.y+4);if(pl>=0){const p=PLAT[pl],y=p[2],j=Math.max(0,y-f.y),b=!pl,yf=y+(b?20:12),yb=y-(b?30:17);
   if(j<330){g.save();g.beginPath();g.moveTo(p[0]+20,yb);g.lineTo(p[1]-20,yb);g.lineTo(p[1]+12,yf);g.lineTo(p[1]+8,yf+(b?44:30));g.lineTo(p[0]-8,yf+(b?44:30));g.lineTo(p[0]-12,yf);g.clip();g.globalAlpha=.6*(1-j/330);g.transform(1,0,-(f.x-SUN[0])*.0024,-.3,f.x,y-2+j*.05);g.scale(z1,z1);if(f.shade){g.globalAlpha*=.8;g.drawImage(im,-LMP.ox,-LMP.oy,LMP.w,LMP.h)}else g.drawImage(shade(im),-LMP.ox,-LMP.oy);g.restore();g.save();g.translate(f.x,y+1);g.scale(1,.13);glow(g,0,0,(big?150:105)*z1*(1-j/420),'25,3,12',.85);g.restore()}}
  if(f.st==='dodge'||f.st==='ult'&&f.who==='ronin'){gh.push([f.x,f.y]);if(gh.length>5)gh.shift();gh.forEach(([x,y],n)=>{g.globalAlpha=.07*(n+1);g.drawImage(im,x-LMP.ox,y-LMP.oy,LMP.w,LMP.h)});if(f.st==='dodge')g.globalAlpha=.6}else gh.length=0;
  if(f.nrg>=100||f.boss){g.globalCompositeOperation='lighter';glow(g,f.x,f.y-140*z1,230*z1,AURA[f.who],.3+.12*Math.sin(T*9));g.globalCompositeOperation='source-over'}
  if(f.inv>0&&f.st!=='dodge'&&f.st!=='ult'){g.globalCompositeOperation='lighter';glow(g,f.x,f.y-140,210,'255,214,140',.28+.14*Math.sin(T*16));g.globalCompositeOperation='source-over'}
  if(f.chg>0&&f.st==='atk'){g.globalCompositeOperation='lighter';glow(g,f.x-f.face*30,f.y-240,90+f.chg*3,'255,140,50',.2+f.chg*.012);g.globalCompositeOperation='source-over'}
  const jit=f.stop>0&&f.st==='hurt'?Math.sin(G.t*2.6)*5:0;g.save();g.translate(f.x+jit,f.y);g.scale(z1,z1);g.translate(0,sink[i]-125);g.rotate(rot[i]);g.drawImage(im,-LMP.ox,125-LMP.oy,LMP.w,LMP.h);LMP.eyes(g,r,0,125,f.face,s);g.restore();g.globalAlpha=1;
  if(f.burn>0&&!still&&Math.random()<.4)add({k:'spark',x:f.x+(Math.random()-.5)*70,y:f.y-Math.random()*200*z1,vx:0,vy:-3,g:-.08,L:22,w:5,c:'#ff8a3c'});
  if(f.hp&&!f.boss){const w=74;g.fillStyle='#2a0a18';g.fillRect(f.x-w/2-3,f.y-262,w+6,11);g.fillStyle='#b79bff';g.fillRect(f.x-w/2,f.y-259,w*Math.max(0,1-f.dmg/f.hp),5)}}
 G.pj.forEach(drawShot);parts.forEach(drawPart);
 if(mode!=='menu')tags(VW,VH,zm);g.restore();
 mist(880,.3,34);motes(g,T,true);const w=W*1.12;g.drawImage(STG.fore,(W-w)/2-clamp(cx*.25,-80,80),-40-clamp(cy*.15,-30,30),w,H*1.1);
 const v=g.createRadialGradient(800,430,480,800,450,1050);v.addColorStop(0,'rgba(30,4,20,0)');v.addColorStop(1,'rgba(24,3,18,.62)');g.fillStyle=v;g.fillRect(-W,-H,W*3,H*3)}
let dark=0;const TINT=[null,'#ffdcc0','#a08ad8','#ff9c86','#a8c6ea','#7d74c8','#e8636a'],TAG=['#5fe0cf','#ffc45c'];
/* shades: flat living shadows with a sunlit edge, cheap enough for a crowd */
const SHADE={render(who,p,t,face,s,L,lit){const w=480,h=370;this.a||(this.a=cv(w,h),this.b=cv(w,h),this.n=cv(2,2),this.img=cv(w,h));const c=this.a.getContext('2d'),n=this.n.getContext('2d'),b=this.b.getContext('2d'),o=this.img.getContext('2d');
 for(const q of[c,n]){q.setTransform(1,0,0,1,0,0);q.globalCompositeOperation='source-over';q.clearRect(0,0,w,h);q.setTransform(face*s*.5,0,0,s*.5,LMP.ox*.5,LMP.oy*.5)}const r=drawFighter(c,n,who,p,t);
 const fill=(q,col)=>{q.setTransform(1,0,0,1,0,0);q.globalCompositeOperation='copy';q.drawImage(this.a,0,0);q.globalCompositeOperation='source-in';q.fillStyle=col;q.fillRect(0,0,w,h)};
 fill(b,lit?'#fff':'#ffb067');o.globalCompositeOperation='copy';const l=Math.hypot(...L)||1;o.drawImage(this.b,L[0]/l*1.6,L[1]/l*1.6);const z=b.createLinearGradient(0,120,0,290);z.addColorStop(0,'#1a0b2e');z.addColorStop(1,'#3b1a55');fill(b,lit?'#e9dcff':z);o.globalCompositeOperation='source-over';o.drawImage(this.b,0,0);return{...r,col:'190,120,255'}}};
function tags(VW,VH,zm){const hw=VW/2/zm-46,hh=VH/2/zm-46;for(const f of G.fs){if(f.st==='dead'||f.y<-600)continue;const y=f.y-(f.who==='brute'?318:304)*f.size,out=Math.abs(f.x-cam.x)>hw+40||f.y<cam.y-(470-(H-VH)/2)/zm-10||f.y-200>cam.y+hh;
  g.fillStyle=TAG[f.team];g.strokeStyle='#2a0a18';g.lineWidth=5;if(out){const x=clamp(f.x,cam.x-hw,cam.x+hw),yy=clamp(f.y-120,cam.y-hh+60,cam.y+hh-20),a=Math.atan2(f.y-120-yy,f.x-x);g.save();g.translate(x,yy);g.rotate(a);g.beginPath();g.moveTo(34,0);g.lineTo(-16,-24);g.lineTo(-6,0);g.lineTo(-16,24);g.closePath();g.stroke();g.fill();g.restore()}
  else if(f.i<humans||!run){g.beginPath();g.moveTo(f.x-13,y);g.lineTo(f.x+13,y);g.lineTo(f.x,y+16);g.closePath();g.stroke();g.fill()}}}

/* ---------- HUD, menus ---------- */
const shown=[{},{}];
function slot(i,o){const s=shown[i],b=$('h'+i),put=(k,fn)=>{if(s[k]!==o[k]){fn(o[k],s[k]);s[k]=o[k]}};
 put('n',(v,was)=>{const e=b.querySelector('.d');e.textContent=v;if(v>was&&!still&&o.unit==='%'){e.classList.remove('pop');void e.offsetWidth;e.classList.add('pop')}});
 put('heat',u=>b.querySelector('.d').style.color=`rgb(255,${lerp(243,70,u)|0},${lerp(220,40,u)|0})`);put('unit',v=>b.querySelector('em').textContent=v);put('name',v=>b.querySelector('b').textContent=v);put('sub',v=>b.querySelector('small').textContent=v);
 put('lives',v=>{const l=b.querySelector('.lv');l.innerHTML='<i></i>'.repeat(Math.max(0,v));l.setAttribute('aria-label',`${v} lives left`)});put('bar',v=>{const e=b.querySelector('.en');e.hidden=v<0;e.firstChild.style.width=`${v}%`;e.classList.toggle('full',v>=100&&o.unit==='%')});put('tip',v=>b.querySelector('.tip').textContent=v)}
function hud(){comboT.forEach((t,i)=>{if(t&&T>t){comboT[i]=0;$('h'+i).querySelector('.co').classList.remove('on')}});
 const one=(f,sub,key)=>({n:f.dmg,heat:clamp(f.dmg/150),unit:'%',name:names[f.who],sub,lives:f.lives,bar:Math.floor(f.nrg),tip:key&&f.nrg>=100?key:''}),tc=document.body.classList.contains('tch'),a=G.fs[0];
 slot(0,one(a,humans===2?'Player 1':run?`Floor ${run.n}`:'You',tc?'Ultimate ready':'Ultimate ready: Q'));$('ultb').hidden=a.nrg<100;$('pwb').classList.toggle('dim',a.nrg<Sim.COST);
 const foes=G.fs.filter(f=>f.team===1&&!Sim.gone(f)),left=foes.length+G.queue.length,b=G.fs[1];
 if(run&&run.f.q0>1)slot(1,{n:left,heat:0,unit:' left',name:run.f.name,sub:`${run.kos} knockouts`,lives:0,bar:-1,tip:''});
 else if(b&&b.boss){const v=Math.max(0,Math.ceil(100*(1-b.dmg/b.hp)));slot(1,{n:v,heat:0,unit:' health',name:run.f.name,sub:'Boss',lives:0,bar:v,tip:''})}
 else if(b)slot(1,one(b,humans===2?'Player 2':run?run.f.name:`Computer, ${level}`,humans===2?'Ultimate ready: K':''))}
const VS=['tower','easy','normal','hard','two'],opt={who:'ronin',vs:'tower',rv:'brute'};try{const o=JSON.parse(localStorage.getItem('sb-opt2'));if(o&&names[o.who]&&names[o.rv]&&VS.includes(o.vs))Object.assign(opt,o)}catch{}
let best=0;try{best=+localStorage.getItem('sb-best')||0}catch{}
const mark=()=>{document.querySelectorAll('[data-o]').forEach(b=>b.setAttribute('aria-pressed',opt[b.dataset.o]===b.value));$('who').textContent=opt.vs==='two'?'Player 1 is':'You are';$('rl').textContent=opt.vs==='two'?'Player 2 is':'Rival';$('rv').hidden=opt.vs==='tower';$('pw').textContent=`Power: ${PW[opt.who][0]}. Ultimate: ${PW[opt.who][1]}.`;$('go').textContent=opt.vs==='tower'?'Climb the tower':'Fight';$('best').textContent=best?`Your best climb: floor ${best}.`:''};
let openT=0;function show(id){for(const s of['menu','pause','end','perk'])$(s).hidden=s!==id;document.body.dataset.v=id||'play';openT=performance.now();if(id&&id!=='perk')setTimeout(()=>$(id).querySelector('.go').focus({preventScroll:true}),30)}
function fresh(g){G=g;flash=[];mem=[];cur=[];vel=[];parts=[];ghost=[];slo=1;shake=0;endAt=0;chain=0;dark=0;paused=false;mode='play';keys.clear();touch.clear();pads.clear();shown[0]={};shown[1]={};comboT.fill(0);document.querySelectorAll('.co').forEach(e=>e.classList.remove('on'));show(null);document.activeElement.blur()}
function start(){wake();const seed=Date.now()%99991+1;try{localStorage.setItem('sb-opt2',JSON.stringify(opt))}catch{}
 if(opt.vs==='tower'){humans=1;run={n:0,seed,kos:0,me:{who:opt.who,lives:3,dmg:0,nrg:30,pow:{}}};climb();return}
 run=null;humans=opt.vs==='two'?2:1;level=opt.vs==='two'?'normal':opt.vs;fresh(Sim.create({fighters:[{who:opt.who},{who:opt.rv}],items:true,seed,wait:90}));say('Ready')}
function climb(){run.n++;const F=Sim.floor(run.n,run.seed);F.q0=F.q.length;run.f=F;level='normal';const q=[...F.q],first=q.splice(0,F.max);fresh(Sim.create({fighters:[{...run.me,team:0},...first.map((f,i)=>({...f,team:1,x:1010+i*70}))],queue:q,max:F.max,items:true,seed:run.seed+run.n*31,wait:95}));say(F.name)}
/* after each floor: three abilities, take one */
function offer(){const f=G.fs[0],pow=run.me.pow;Object.assign(run.me,{dmg:Math.max(0,f.dmg-60),lives:f.lives,nrg:f.nrg});saveBest(run.n+1);const pool=Object.keys(Sim.PERKS).filter(k=>(pow[k]||0)<(k==='echo'?1:3)),three=[];while(three.length<3&&pool.length)three.push(pool.splice(Math.random()*pool.length|0,1)[0]);
 $('pt').textContent=run.n%7===0?'The Gate Lord has fallen':`Floor ${run.n} cleared`;$('ps').textContent=run.n%7===0?'The tower goes on, and everything in it is stronger. You heal 60. Choose an ability.':'You heal 60. Choose an ability to carry up the tower.';
 $('cards').replaceChildren(...three.map((k,i)=>{const b=document.createElement('button'),t=document.createElement('b'),d=document.createElement('span');b.dataset.p=k;t.textContent=Sim.PERKS[k]+(pow[k]?`, level ${pow[k]+1}`:'');d.textContent=TELL[k];b.append(t,d);return b}));mode='perk';show('perk')}
function take(k){if(mode!=='perk'||performance.now()-openT<450)return;if(k==='life')run.me.lives++;else run.me.pow[k]=(run.me.pow[k]||0)+1;[392,588,784].forEach((n,i)=>setTimeout(()=>tone(n,n,.25,.4,'triangle'),i*80));climb()}
function saveBest(n){if(n>best){best=n;try{localStorage.setItem('sb-best',n)}catch{}}}
const demo=()=>{const o=ALL.filter(w=>w!==opt.who);G=Sim.create({fighters:[{who:opt.who,nrg:80},{who:o[Math.random()*3|0],nrg:60}],items:true,wait:0,seed:Date.now()%9999+1});mem=[];cur=[];vel=[];parts=[];ghost=[]};
function menu(){mode='menu';paused=false;run=null;$('say').classList.remove('on');endAt=0;demo();mark();show('menu')}
function pause(on){if(mode!=='play'||endAt)return;paused=on;keys.clear();touch.clear();if(on){const p=run?Object.entries(run.me.pow):[];$('mine').textContent=p.length?'Your abilities: '+p.map(([k,n])=>Sim.PERKS[k]+(n>1?` ${n}`:'')).join(', ')+'.':''}show(on?'pause':null)}
function finish(){endAt=0;if(run&&G.win===0){offer();return}mode='end';const w=G.fs.find(f=>f.team===G.win&&!Sim.gone(f))||G.fs[G.win];
 if(run){saveBest(run.n);$('won').textContent=`You fell on floor ${run.n}`;$('how').textContent=`${run.kos} knockouts. Your best climb is floor ${best}.`;$('ag').textContent='Climb again'}
 else{$('ag').textContent='Rematch';$('won').textContent=`${names[w.who]} wins`;const l=`${w.lives} ${w.lives===1?'life':'lives'} left.`;$('how').textContent=humans===2?`Player ${G.win+1} takes it with ${l}`:G.win===0?`You had ${l}`:'Block just before a blow lands to stun the attacker, and save your ultimate for when their damage is high.'}
 show('end');[392,494,588].forEach((f,i)=>setTimeout(()=>tone(f,f,.22,.7,'triangle'),i*130))}
const sound=()=>{$('snd').textContent=mute?'Sound off':'Sound on';$('snd').setAttribute('aria-pressed',!mute)};
$('snd').onclick=()=>{wake();mute=!mute;if(out)out.gain.value=mute?0:.5;try{localStorage.setItem('sb-mute',mute?'1':'0')}catch{}sound();$('snd').blur()};$('pz').onclick=()=>pause(!paused);
document.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.o){opt[b.dataset.o]=b.value;mark();if(b.dataset.o==='who')demo()}if(b.dataset.p)take(b.dataset.p);const a=b.dataset.a;if(a==='start')start();if(a==='menu')menu();if(a==='resume')pause(false)});
const GAME=new Set([...Object.keys(MAP.p1),...Object.keys(MAP.p2),'Space']);
addEventListener('keydown',e=>{if(e.ctrlKey||e.metaKey||e.altKey)return;if((e.code==='Escape'||e.code==='KeyP')&&!e.repeat){pause(!paused);return}if(mode==='perk'&&/^Digit[123]$/.test(e.code)){$('cards').children[+e.code[5]-1]?.click();return}if(mode==='play'&&!paused&&GAME.has(e.code)){e.preventDefault();keys.add(e.code);wake()}});
addEventListener('keyup',e=>keys.delete(e.code));addEventListener('blur',()=>{keys.clear();touch.clear();pause(true)});document.addEventListener('visibilitychange',()=>{if(document.hidden)pause(true)});
/* touch pad: a finger may slide from one arrow to the next */
const pads=new Map(),sync=()=>{touch.clear();pads.forEach(k=>k&&k.split(' ').forEach(x=>touch.add(x)));document.querySelectorAll('#pad [data-k]').forEach(b=>b.classList.toggle('on',[...pads.values()].includes(b.dataset.k)))};
const under=e=>document.elementFromPoint(e.clientX,e.clientY)?.closest('#pad [data-k]')?.dataset.k||'';
$('pad').addEventListener('pointerdown',e=>{e.preventDefault();wake();try{e.target.releasePointerCapture(e.pointerId)}catch{}pads.set(e.pointerId,under(e));sync()});
addEventListener('pointermove',e=>{if(pads.has(e.pointerId)){const k=under(e);if(k!==pads.get(e.pointerId)){pads.set(e.pointerId,k);sync()}}});for(const n of['pointerup','pointercancel'])addEventListener(n,e=>{if(pads.delete(e.pointerId))sync()});$('pad').addEventListener('contextmenu',e=>e.preventDefault());

/* ---------- loop: fixed steps, free-running drawing ---------- */
let last=0,acc=0;
function frame(n){const dt=Math.min(100,n-last);if(last&&n-last<300){slow=n-last>30?slow+1:Math.max(0,slow-1);if(slow>50&&qual>.45){qual-=.2;slow=0}}last=n;
 if(n>sloT)slo=Math.min(1,slo+.08);if(!paused){T+=dt/1000*slo;acc=Math.min(acc+dt*slo,84);while(acc>=1000/60){acc-=1000/60;tick()}}drums();draw();if(mode==='play'||mode==='end')hud();if(endAt&&T>endAt)finish();if(!self.HOLD)requestAnimationFrame(frame)}
function tick(){if(mode==='perk')return;Sim.step(G,inputs());onEvents();flex();tickParts();shake*=.86;if(mode==='menu'&&G.over&&G.t%200===0)demo()}
self.GAME={fit,opt,start,climb,take,finish,get run(){return run},get mode(){return mode},get G(){return G},tick,draw,hud,adv(n){for(let i=0;i<n;i++){T+=1/60;tick();if(i%8===7)draw()}draw();hud()}};
$('pause').append($('keys').cloneNode(true));$('pause').lastChild.removeAttribute('id');
function fit(){const w=innerWidth,h=innerHeight,tc=matchMedia('(hover:none) and (pointer:coarse)').matches,rt=tc&&h>w,o=$('g'),a=rt?h:w,c=rt?w:h;document.body.classList.toggle('tch',tc);document.body.classList.toggle('box',!tc&&h>w*.72);document.body.classList.toggle('short',c<520);
 o.style.cssText=`width:${a}px;height:${c}px;--w:${a/100}px;`+(rt?`transform:translateX(${w}px) rotate(90deg)`:'')}
addEventListener('resize',fit);fit();
menu();sound();requestAnimationFrame(frame);
}
