'use strict';
/* Fight rules only: 60 fixed steps a second, no drawing. Same inputs always give the same fight.
   Any number of fighters on two teams; each one squares up to its nearest enemy (its target). */
const Sim=(()=>{
const MAIN={x0:300,x1:1300,y:690,solid:true},PLATS=[MAIN,{x0:110,x1:410,y:455},{x0:1195,x1:1490,y:415}];
const BLAST={l:-330,r:1930,t:-620,b:1230},LIVES=3,D=Math.PI/180,HANG=300,COST=30;
/* s startup, a active, r recovery (frames). lv: high / mid / low. ang in degrees (0 forward, 90 up). box is ahead of the fighter.
   push = plain hit: staggers a standing rival, pops up an airborne one. kb + grow*damage = finisher that sends them flying.
   pop = launcher. trip = knockdown. next = what the string continues into. */
const BASE={
 jab:{s:5,a:3,r:9,dmg:4,lv:'h',push:3.5,stun:17,box:[10,150,-245,-165],lunge:3,next:{punch:'cross',kick:'kick'}},
 cross:{s:6,a:3,r:12,dmg:5,lv:'h',push:4.5,stun:19,box:[10,162,-245,-160],lunge:5,next:{punch:'hook',kick:'round'}},
 hook:{s:9,a:3,r:17,dmg:8,lv:'m',kb:6,grow:.075,ang:28,box:[10,165,-240,-120],lunge:6},
 kick:{s:8,a:4,r:13,dmg:7,lv:'m',push:5.5,stun:20,box:[10,190,-200,-90],lunge:3,next:{kick:'round',punch:'cross'}},
 round:{s:10,a:4,r:19,dmg:10,lv:'h',kb:7.5,grow:.1,ang:36,box:[10,190,-290,-130],lunge:6},
 upper:{s:11,a:4,r:21,dmg:8,lv:'m',pop:18.5,box:[5,135,-300,-90],lunge:5},
 sweep:{s:13,a:4,r:21,dmg:7,lv:'l',trip:1,box:[10,200,-70,5],lunge:3},
 heavy:{s:17,a:5,r:21,dmg:13,lv:'m',kb:9,grow:.165,ang:40,box:[0,235,-310,-40],lunge:9,charge:40},
 airp:{s:5,a:5,r:10,dmg:5,lv:'h',push:4,stun:18,box:[0,150,-240,-90],next:{punch:'airk',kick:'airk'}},
 airk:{s:7,a:7,r:12,dmg:7,lv:'h',kb:6,grow:.07,ang:30,box:[0,180,-190,-20]},
 air:{s:9,a:6,r:15,dmg:9,lv:'h',kb:7,grow:.09,ang:40,box:[-30,195,-270,10]},
 rise:{s:3,a:13,r:14,dmg:8,lv:'m',kb:8,grow:.1,ang:74,box:[-30,140,-370,-60],lift:18}};
const moves=(slow,hit,far,over)=>{const o={};for(const k in BASE){const m={...BASE[k]};m.s=Math.round(m.s*slow);m.r=Math.round(m.r*slow);m.dmg=Math.round(m.dmg*hit);if(m.kb)m.kb*=1.15;if(m.grow)m.grow*=1.14;m.box=[m.box[0],m.box[1]+far,m.box[2],m.box[3]];o[k]={...m,...over[k]}}return o};
const CAST={
 ronin:{run:7.8,acc:.85,stop:.78,jump:18.4,grav:.92,wt:1,half:34,tall:238,moves:moves(1.08,1.06,4,{heavy:{...BASE.heavy}})},
 brute:{run:6.2,acc:.6,stop:.82,jump:17.6,grav:.92,wt:1.3,half:48,tall:250,moves:moves(1.12,1.2,18,{heavy:{...BASE.heavy,s:24,r:25,dmg:20,kb:12,grow:.2,ang:46,box:[20,285,-330,20],lunge:7,slam:1}})},
 dancer:{run:9,acc:1.05,stop:.76,jump:19.4,grav:.88,wt:.88,half:30,tall:236,moves:moves(.86,.82,16,{heavy:{...BASE.heavy,s:14,r:18,dmg:11,kb:8.5,grow:.155,ang:52}})},
 crow:{run:8,acc:.9,stop:.78,jump:19,grav:.88,wt:.93,half:32,tall:240,moves:moves(1.1,1.05,18,{heavy:{...BASE.heavy,s:18,r:21,dmg:13,kb:9,ang:36,box:[30,300,-300,-40]}})}};
const PERKS={fire:'Burning fists',vamp:'Soul drain',storm:'Thunder finish',titan:'Titan',wing:'Crow wings',echo:'Shadow twin',focus:'Quick shadow',stomp:'Heavy landing',thorn:'Iron will',rage:'Blood rage',swift:'Swift step',life:'Second wind'};
const KEYS=['jump','punch','kick','weapon','block','power','ult'];
const fighter=(o,i)=>({who:'ronin',team:i,lives:LIVES,hp:0,size:1,wt:1,shade:false,boss:false,level:null,x:i?1010:590,y:MAIN.y,...o,pow:{...o.pow},i,vx:0,vy:0,face:i?-1:1,gr:MAIN,rise:1+(o.pow?.wing||0),regrab:0,held:0,ledge:null,from:null,ang:0,av:0,mom:0,st:'idle',f:0,mv:null,chg:0,hit:false,dmg:o.dmg||0,nrg:o.nrg??30,inv:0,cd:0,drop:0,stop:0,stun:0,buf:{},prev:{},dir:0,run:0,coy:0,low:false,combo:0,took:0,jug:0,burn:0,twin:0,tg:-1,grab:-1});
/* create('ronin','brute',wait) for a duel, or create({fighters,queue,max,items,wait,seed}) */
const create=(a='ronin',b='brute',wait=100)=>{const o=typeof a==='object'?a:{fighters:[{who:a},{who:b}],wait},G={t:0,wait:o.wait??100,over:false,win:-1,fs:o.fighters.map(fighter),pj:[],it:[],queue:[...(o.queue||[])],max:o.max||9,items:!!o.items,itT:300,cine:0,seed:o.seed||7,ev:[]};aim(G);return G};
const rnd=G=>{G.seed=G.seed*16807%2147483647;return G.seed/2147483647};
const total=m=>m.s+m.a+m.r,out=f=>f.st==='dead',gone=f=>f.st==='dead'&&f.lives<=0;
const active=f=>{if(f.st!=='atk')return false;const m=CAST[f.who].moves[f.mv];return f.f>=m.s&&f.f<m.s+m.a};
const launch=(m,dmg,wt,chg=0)=>(m.kb+m.grow*dmg)*(1+chg*.35)/Math.sqrt(wt);
const toward=(v,t,a)=>v<t?Math.min(t,v+a):Math.max(t,v-a),lim=(v,a,b)=>Math.max(a,Math.min(b,v)),clampTo=(v,m)=>lim(v,-m,m),set=(f,s)=>{f.st=s;f.f=0};
const foes=(G,f)=>G.fs.filter(o=>o.team!==f.team&&!out(o)),tgt=(G,f)=>G.fs[f.tg]||null;
const gain=(f,n)=>{f.nrg=Math.min(100,f.nrg+n*(1+.6*(f.pow.focus||0)))};
function aim(G){for(const f of G.fs){let b=-1,bd=1e9;for(const o of G.fs)if(o.team!==f.team&&!out(o)){const d=Math.abs(o.x-f.x)+Math.abs(o.y-f.y)*.7-(o.i===f.tg?60:0);if(d<bd){bd=d;b=o.i}}f.tg=b}}
/* fighters stay squared up to each other, as in Tekken; far apart they may turn and run */
function square(G,f){const o=tgt(G,f),d=o?o.x-f.x:0;if(o&&Math.abs(d)<560&&!(f.dir&&f.dir!==f.face&&foes(G,f).length>1)){if(Math.abs(d)>14)f.face=Math.sign(d)}else if(f.dir)f.face=f.dir}
function begin(G,f,mv,keep){f.st='atk';f.mv=mv;f.f=0;f.chg=0;f.hit=false;f.low=mv==='sweep';if(!keep)square(G,f);f.mom=Math.max(0,f.vx*f.face)/CAST[f.who].run;G.ev.push({k:'wind',i:f.i,mv})}

/* ---------- powers ---------- */
const shoot=(G,f,o)=>G.pj.push({o:f.i,team:f.team,x:f.x+f.face*70,y:f.y-130,vx:0,vy:0,r:60,h:80,t:0,L:60,seen:{},...o});
function ground(x,y){let b=null;for(const p of PLATS)if(x>=p.x0-14&&x<=p.x1+14&&p.y>=y-6&&(!b||p.y<b.y))b=p;return b}
function cast(G,f){const o=tgt(G,f);
 if(f.who==='ronin')shoot(G,f,{k:'wave',vx:f.face*18,dmg:9,kb:6,grow:.065,ang:26,lv:'m',r:52,h:120,L:58});
 if(f.who==='brute'){if(!f.gr){f.vy=24;f.vx*=.3;f.dive=1}else quake(G,f,1)}
 if(f.who==='dancer')shoot(G,f,{k:'ring',vx:f.face*24,dmg:5,push:4,stun:24,lv:'h',r:46,h:52,L:74,again:15});
 if(f.who==='crow'){if(o&&Math.abs(o.x-f.x)<760){const p=o.gr||ground(o.x,o.y),s=o.x>=f.x?1:-1;if(p){G.ev.push({k:'blink',i:f.i,x:f.x,y:f.y});f.x=lim(o.x+s*(96+20*o.size),p.x0+16,p.x1-16);f.y=o.gr?p.y:Math.min(o.y,p.y-1);f.gr=o.gr?p:null;f.vx=f.vy=0;f.face=Math.sign(o.x-f.x)||f.face;f.inv=Math.max(f.inv,10);hurt(G,f,o,{dmg:6,push:4,stun:26,lv:'m',unblock:1},f.face,'power');G.ev.push({k:'blink',i:f.i,x:f.x,y:f.y})}}else for(const n of[-1,0,1])shoot(G,f,{k:'feather',vx:f.face*17,vy:n*3,dmg:4,push:4,stun:18,lv:'h',r:26,h:26,L:46})}}
const quake=(G,f,k)=>{for(const s of k===2?[-1,1]:[f.face])shoot(G,f,{k:'quake',x:f.x+s*60,y:f.y,vx:s*13,face:s,dmg:8,pop:17,lv:'l',r:44,h:90,L:46,gy:f.y});G.ev.push({k:'slam',x:f.x+f.face*(k===2?0:120),y:f.y})};
function stepShots(G){for(const p of G.pj){const f=G.fs[p.o];p.t++;
  if(p.k==='ring'){const u=p.t/p.L;if(u>.3){const dx=f.x-p.x,dy=f.y-130-p.y,d=Math.hypot(dx,dy)||1,v=Math.min(26,4+(u-.3)*48);p.vx=toward(p.vx,dx/d*v,2.6);p.vy=toward(p.vy,dy/d*v,2.2);if(u>.5&&d<60)p.t=p.L}}
  if(p.k==='feather'&&p.home){const o=foes(G,f).sort((a,b)=>Math.abs(a.x-p.x)-Math.abs(b.x-p.x))[0];if(o){p.vx=toward(p.vx,lim((o.x-p.x)*.12,-15,15),1.3);p.vy=Math.min(24,p.vy+.9)}}
  if(p.k==='vortex'){for(const o of foes(G,f)){const dx=p.x-o.x,dy=p.y-(o.y-120),d=Math.hypot(dx,dy);if(d>440||o.inv>0||o.st==='climb'||o.st==='hang')continue;const k=o.boss?.35:1;o.gr=null;if(o.st!=='hurt'){set(o,'hurt');o.ang=0;o.mv=null}o.stun=o.f+12;o.vx=o.vx*.86+dx*.022*k;o.vy=o.vy*.8+dy*.03*k-.5;o.av=.16;
     if(p.t%9===0&&d<230)hurt(G,f,o,{dmg:2,keep:1,unblock:1},1,'ult')}
   if(p.t===p.L-1)for(const o of foes(G,f)){const d=Math.hypot(p.x-o.x,p.y-(o.y-120));if(d<300)hurt(G,f,o,{dmg:9,kb:12,grow:.15,ang:58,unblock:1},f.face,'ult')}continue}
  p.x+=p.vx;p.y+=p.vy;
  if(p.k==='quake'&&!PLATS.some(q=>q.y===p.gy&&p.x>q.x0&&p.x<q.x1))p.t=p.L;
  for(const o of G.fs){if(o.team===p.team||out(o)||p.t>=p.L)continue;if(p.seen[o.i]>p.t)continue;const c=CAST[o.who],z=o.size,tall=(o.low||o.st==='down'?140:c.tall)*z;if(Math.abs(p.x-o.x)>p.r+c.half*z||p.y+(p.k==='quake'?0:p.h)<o.y-tall||p.y-p.h>o.y)continue;
   p.seen[o.i]=p.t+(p.again||999);const r=hurt(G,f,o,p,Math.sign(p.vx)||f.face,'power');if(r==='parry'){p.team=o.team;p.o=o.i;p.vx*=-1.2;p.seen={};p.t=0;break}if(r&&p.k==='feather')p.t=p.L}
  for(const b of G.it)if(b.k==='bomb'&&Math.abs(b.x-p.x)<p.r+34&&Math.abs(b.y-30-p.y)<p.h+50)smack(G,b,f,Math.sign(p.vx)||1)}
 G.pj=G.pj.filter(p=>p.t<p.L)}
function unleash(G,f){f.nrg=0;set(f,'ult');f.grab=-1;f.mv=null;f.low=false;square(G,f);G.cine=46;G.ev.push({k:'ult',i:f.i});f.inv=Math.max(f.inv,20)}
const inStage=x=>lim(x,MAIN.x0+30,MAIN.x1-30);
function ultStep(G,f){const o=tgt(G,f);f.inv=Math.max(f.inv,4);const end=()=>{set(f,'idle');f.gr=null;f.vy=0;f.inv=20};
 if(f.who==='ronin'){f.vy=0;if(f.grab<0){f.vx=f.face*44;const n=f.x+f.vx;if(o&&(o.x-f.x)*f.face>-60&&Math.abs(o.x-n)<90+30*o.size&&Math.abs(o.y-f.y)<230&&!(o.inv>0)){f.grab=o.i;f.f=0;f.vx=0;f.home=[o.x,o.y]}else if(f.f>15||(!f.gr&&n!==inStage(n))||(f.gr&&(n<f.gr.x0+20||n>f.gr.x1-20))){f.vx*=.12;f.x+=f.vx;end();return}else f.x=n;return}
  const v=G.fs[f.grab];if(out(v)){end();f.x=inStage(f.x);return}
  if(f.f%5===0&&f.f<=40){const s=(f.f/5)%2?1:-1;f.x=v.x+s*105;f.y=v.y;f.face=-s;for(const e of foes(G,f))if(Math.hypot(e.x-f.home[0],e.y-f.home[1])<270){hurt(G,f,e,{dmg:3,hold:1,unblock:1},-s,'ult')}G.ev.push({k:'cut',x:v.x,y:v.y-130,a:f.f})}
  if(f.f>=47){f.x=v.x-105*(v.x>800?-1:1);f.face=v.x>=f.x?1:-1;const h=f.home;f.x=inStage(f.x);for(const e of foes(G,f))if(Math.hypot(e.x-h[0],e.y-h[1])<290)hurt(G,f,e,{dmg:8,kb:12.5,grow:.16,ang:40,unblock:1},f.face,'ult');end()}return}
 if(f.who==='brute'){if(f.f<14){f.gr=null;f.y-=62;return}if(f.f<50){f.y=-900;if(o)f.x=inStage(toward(f.x,o.x,f.f<44?13:0));f.mark=ground(f.x,200)?.y??MAIN.y;return}
  const gy=ground(f.x,0)?.y??MAIN.y;if(f.f===50)f.y=gy-900;f.y+=110;if(f.y>=gy){f.y=gy;f.gr=PLATS.find(p=>p.y===gy);G.ev.push({k:'crater',x:f.x,y:gy});for(const e of foes(G,f)){const d=e.x-f.x;if(Math.abs(d)<330&&Math.abs(e.y-gy)<280)hurt(G,f,e,{dmg:Math.abs(d)<150?24:15,kb:12,grow:.16,ang:54,unblock:1},Math.sign(d)||f.face,'ult')}set(f,'land');f.vx=0;f.mark=null}return}
 if(f.who==='dancer'){f.vx=0;f.vy=0;if(f.f===1)shoot(G,f,{k:'vortex',x:lim(f.x+f.face*280,420,1180),y:Math.min(f.y,MAIN.y)-150,L:92});if(f.f>92)end();return}
 f.vx=0;f.vy=0;if(f.f<16)f.y-=5;if(f.f>=8&&f.f<=78&&f.f%5===0){const big=f.f>=75;shoot(G,f,{k:'feather',home:1,big,x:(o?o.x:f.x)+(rnd(G)-.5)*620,y:-60,vy:15,dmg:big?8:3,...(big?{kb:11,grow:.15,ang:50}:{push:2,stun:24}),lv:'m',unblock:1,r:big?70:32,h:big?70:36,L:80})}if(f.f>92)end()}

/* ---------- blows ---------- */
function perish(G,f,by){f.lives--;f.st==='ult'&&(f.mark=null);set(f,'dead');f.vx=f.vy=0;f.gr=null;f.burn=0;G.ev.push({k:'ko',i:f.i,x:f.x,y:f.y,lives:f.lives,shade:f.shade,by})}
function hurt(G,a,b,m,dir,src='body',ch=0){if(out(b)||b.st==='climb'||b.st==='ult'||b.inv>0||(b.st==='down'&&src==='body'))return 0;const c=CAST[b.who],x=src==='body'?(a.x+a.face*60+b.x)/2:b.x-dir*20,y=b.y-(m.lv==='l'?45:m.lv==='h'?195:140)*b.size;
 // blocking: standing stops high and mid, crouching stops high and low; a full charge or an ultimate breaks through
 const g=(b.st==='block'||b.st==='guard')&&b.gr&&b.face===-dir&&!m.unblock,ok=g&&(m.lv==='h'||(b.low?m.lv==='l':m.lv==='m'));
 if(ok&&b.st==='block'&&b.f<=7&&b.snap){gain(b,25);b.stop=6;b.inv=Math.max(b.inv,12);if(src==='body'){set(a,'stag');a.stun=40;a.vx=-dir*11;a.mv=null;a.stop=7}G.ev.push({k:'parry',i:b.i,j:a.i,x,y,face:-dir});return'parry'}
 if(ok&&ch<.95){const chip=m.charge?2:m.kb?1:0;b.dmg+=chip;gain(b,4);set(b,'guard');b.stun=m.charge?17:m.kb||m.pop?12:11;b.vx=dir*(m.charge?10:6);if(src==='body'){a.vx=-dir*3;a.stop=5}b.stop=5;if(b.pow.thorn&&src==='body'&&!a.boss){set(a,'stag');a.stun=22;a.vx=-dir*9;a.dmg+=4*b.pow.thorn;a.mv=null}G.ev.push({k:'block',i:a.i,j:b.i,x,y,face:dir,big:!!m.charge});return'block'}
 const air=!b.gr,chain=['hurt','stag','caught'].includes(b.st);b.combo=chain?b.combo+1:1;b.took=chain?b.took:0;b.jug=air&&b.st==='hurt'?b.jug+1:0;
 const P=a===b?{}:a.pow,mult=(1+.18*(P.titan||0))*(1+Math.min(.5,a.dmg/240)*(P.rage||0))*(a.shade?.55:1);
 const d=Math.max(1,Math.round(m.dmg*mult*(1+ch*.5)*(1+Math.min(1,src==='body'?a.mom:0)*.2)*(src==='ult'?1:Math.max(.4,1-.1*(b.combo-1)))));b.dmg=Math.min(999,b.dmg+d);b.took+=d;
 if(a!==b){if(src!=='ult')gain(a,d*(src==='body'?1.5:.5));gain(b,d*.8);if(P.vamp)a.dmg=Math.max(0,a.dmg-Math.ceil(d*.25*P.vamp));if(P.fire&&src!=='ult')b.burn=Math.max(b.burn,60+50*P.fire)}
 const wt=c.wt*b.wt*(1+.25*(b.pow.titan||0)),bolt=P.storm&&src==='body'&&b.combo>=3&&b.combo%3===0;if(bolt){b.dmg+=5*P.storm;G.ev.push({k:'bolt',x:b.x,y:b.y})}
 const shrug=b.boss&&b.st==='atk'&&b.gr&&!m.kb&&!m.pop&&!m.trip&&!m.hold;let v=0;if(!m.keep&&!shrug){b.face=-dir;b.mv=null;b.low=false;b.buf={}}
 const mom=src==='body'?a.mom:0,fly=(vx,vy,stun)=>{b.vx=vx;b.vy=vy;b.gr=null;b.y-=2;set(b,'hurt');b.stun=Math.round(stun);/* carried speed adds to the blow; where it lands decides how the body turns */b.vx+=dir*mom*2.5;b.av=dir*(m.trip?-.13:m.pop?.05:(m.lv==='h'?.05:.034)*Math.min(2.4,v/9+.4));if(!air)b.ang=0};
 if(m.keep||shrug)v=2;/* giants shrug off small blows mid-swing */else if(m.hold){set(b,'caught');b.stun=14;b.vx=b.vy=0;b.ang=0}
 else if(m.kb){v=launch(m,b.hp?Math.min(b.dmg,90):b.dmg,wt,ch);fly(Math.cos(m.ang*D)*v*dir,-Math.sin(m.ang*D)*v,14+v*1.1)}
 else if(m.pop||(bolt&&!m.trip)){v=12;fly(dir*2.6,-(m.pop||15)*Math.max(.6,1-b.jug*.12)/Math.sqrt(b.wt),70)}
 else if(m.trip){v=8;fly(dir*3.5,-7,60)}
 else if(air){v=6;fly(dir*(4+b.jug*.7),-Math.max(4,10.5-b.jug*1.1),60)}
 else{v=5;b.vx=dir*(m.push*1.7+mom*2.5)/Math.sqrt(b.wt);set(b,'stag');b.stun=m.stun||18}
 if(b.boss&&b.st==='stag')b.stun*=.6;
 if(!m.keep){const s=Math.min(16,Math.round(4+d*.42));if(src==='body')a.stop=s;b.stop=src==='ult'&&m.hold?0:s+1}
 G.ev.push({k:'hit',i:a.i,j:b.i,d,v,mv:src==='body'?a.mv:null,src,lv:m.lv||'m',n:b.combo,sum:b.took,x,y,big:v>19,face:dir,ang:m.ang??(m.pop?80:m.trip?20:8)});
 if(b.hp&&b.dmg>=b.hp){b.lives=1;perish(G,b,a.i)}return'hit'}
function swing(G,a){if(!active(a)||a.stop)return;const m=CAST[a.who].moves[a.mv],z=a.size,x0=a.face>0?a.x+m.box[0]*z:a.x-m.box[1]*z,x1=a.face>0?a.x+m.box[1]*z:a.x-m.box[0]*z,y0=a.y+m.box[2]*z,y1=a.y+m.box[3]*z;
 for(const b of G.it)if(b.k==='bomb'&&b.by!==a.i&&b.x>x0-30&&b.x<x1+30&&b.y>y0&&b.y-60<y1+90){smack(G,b,a,a.face,m);a.stop=4}
 if(a.hit)return[];const r=[];for(const b of G.fs){if(b.team===a.team||out(b)||b.inv>0)continue;const c=CAST[b.who],s=b.size,tall=(b.low?150:c.tall)*s;if(x1<b.x-c.half*s||x0>b.x+c.half*s||y1<b.y-tall||y0>b.y)continue;r.push([a,b,m])}return r}

/* ---------- pickups and bombs ---------- */
function smack(G,b,f,dir,m){if(b.by===f.i&&b.t<12)return;b.by=f.i;b.team=f.team;b.t=0;b.fuse=75;const w=m&&m.kb?1.25:1;b.vx=dir*17*w;b.vy=m&&m.pop?-19:-9*w;b.gr=0;G.ev.push({k:'smack',x:b.x,y:b.y-30})}
function boom(G,b){b.dead=1;G.ev.push({k:'boom',x:b.x,y:b.y-30});const a=G.fs[b.by];for(const f of G.fs){if(out(f))continue;const dx=f.x-b.x,dy=f.y-120-(b.y-30);if(Math.hypot(dx,dy)<215)hurt(G,a||f,f,{dmg:15,kb:9,grow:.13,ang:52,unblock:1},Math.sign(dx)||1,'bomb')}for(const o of G.it)if(o!==b&&o.k==='bomb'&&!o.dead&&Math.hypot(o.x-b.x,o.y-b.y)<200){o.fuse=Math.min(o.fuse??9,9)}}
function stepItems(G){if(G.items&&--G.itT<=0&&G.it.length<3){G.itT=300+rnd(G)*260|0;const u=rnd(G);G.it.push({k:u<.5?'bomb':u<.75?'heal':'orb',x:380+rnd(G)*840,y:-90,vx:0,vy:0,gr:0,t:0,life:0,by:-1})}
 for(const b of G.it){b.t++;b.life++;if(!b.gr){b.vy=Math.min(b.vy+(b.k==='bomb'?.7:.18),b.k==='bomb'?18:4.5);const py=b.y;b.x+=b.vx;b.y+=b.vy;for(const p of PLATS)if(b.vy>=0&&py<=p.y&&b.y>=p.y&&b.x>p.x0&&b.x<p.x1){b.y=p.y;if(b.by>=0&&b.vy>7){b.vy*=-.45;b.vx*=.8}else{b.vy=0;b.gr=1;b.p=p}}}else{b.x+=b.vx;b.vx*=.94;if(b.x<b.p.x0||b.x>b.p.x1)b.gr=0}
  if(b.fuse!==undefined&&--b.fuse<=0){boom(G,b);continue}
  if(b.y>1300||b.life>1000&&b.k!=='bomb'){b.dead=1;continue}if(b.k==='bomb'&&b.life>1100&&b.fuse===undefined)b.fuse=60;
  for(const f of G.fs){if(out(f)||b.dead)continue;const near=Math.abs(f.x-b.x)<CAST[f.who].half*f.size+30&&b.y>f.y-230*f.size&&b.y<f.y+30;if(!near)continue;
   if(b.k==='bomb'){if(b.by>=0&&f.team!==b.team&&b.t>2&&!(f.inv>0))boom(G,b)}else if(!f.shade){b.dead=1;if(b.k==='heal')f.dmg=Math.max(0,f.dmg-35);else gain(f,50);G.ev.push({k:'take',i:f.i,it:b.k,x:b.x,y:b.y})}}}
 G.it=G.it.filter(b=>!b.dead)}

/* ---------- acting ---------- */
function control(G,f,q){const c=CAST[f.who],b=f.buf,use=k=>{if(b[k]>0){b[k]=0;return true}return false},fast=1+.18*(f.pow.swift||0),run=c.run*fast;f.dir=(q.r?1:0)-(q.l?1:0);
 if(f.st==='ult')return;
 if(f.st==='caught'){f.vx=f.vy=0;if(f.f>f.stun){set(f,'hurt');f.stun=10;f.gr=null}return}
 if(f.st==='dodge'){f.vx*=.94;if(f.f>=18){set(f,'idle');f.vx*=.5}return}
 if(f.st==='hurt'){if(f.f>=f.stun)set(f,'idle');return}
 if(f.st==='down'){f.vx*=.9;if(f.f>=20){set(f,'up');f.inv=Math.max(f.inv,24);f.jug=0}return}
 if(f.st==='up'){f.vx*=.8;if(f.f>=13)set(f,'idle');return}
 if(f.st==='squat'){if(f.f>=4){set(f,'idle');f.vy=-c.jump;f.gr=null;f.vx=f.dir?f.dir*run*1.02:f.vx*.6;G.ev.push({k:'jump',i:f.i,x:f.x,y:f.y})}return}
 if(f.st==='hang'){if(b.jump>0||q.jump||f.f>16&&f.dir===f.face){b.jump=0;f.from=[f.x,f.y];set(f,'climb')}else if(q.d||f.f>150){set(f,'idle');f.regrab=40}return}
 if(f.st==='climb')return;
 if(f.st==='stag'||f.st==='guard'){f.vx*=.86;if(!f.gr||f.f>=f.stun)set(f,'idle');if(f.st==='idle'&&f.gr&&q.block){set(f,'block');f.snap=0}return}
 if(f.st==='land'){f.vx*=.8;if(f.f>=6)set(f,'idle');return}
 if(f.st==='cast'){if(f.gr)f.vx*=.8;const at={ronin:8,brute:11,dancer:6,crow:5}[f.who];if(f.f===at){cast(G,f);if(f.pow.echo&&!f.twin){f.twin=14}}if(f.st==='cast'&&f.f>=(f.who==='crow'?at+4:at+11))set(f,'idle');return}
 if(b.ult>0&&f.nrg>=100&&(f.st==='idle'||f.st==='block'||f.st==='atk')){b.ult=0;unleash(G,f);return}
 if(f.st==='atk'){const m=c.moves[f.mv];
  if(m.charge&&f.f===m.s-5&&q.weapon&&f.chg<m.charge){f.chg++;f.f--}
  if(f.f===m.s){G.ev.push({k:'swing',i:f.i,mv:f.mv,chg:f.chg});if(m.lunge&&f.gr)f.vx=f.face*m.lunge;if(m.lift){f.vy=-m.lift;f.vx=f.dir*6.5;f.gr=null}if(m.slam&&f.gr)G.ev.push({k:'slam',x:f.x+f.face*215*f.size,y:f.y})}
  if(f.gr)f.vx*=.84;else f.vx=clampTo(f.vx+f.dir*(f.mv==='rise'?.6:.2),run*1.02);
  // strings: once a blow has connected, the next button carries straight on, or cancels into a power
  if(f.hit&&f.f>=m.s+m.a){if(m.next)for(const k in m.next)if(b[k]>0&&!(q.d&&f.gr)){b[k]=0;begin(G,f,m.next[k],true);return}if(b.power>0&&f.nrg>=COST){b.power=0;f.nrg-=COST;set(f,'cast');return}if(b.jump>0&&f.mv==='upper'){b.jump=0;set(f,'squat');return}}
  if(f.f>=total(m)-1-(f.pow.swift?3:0)){set(f,'idle');f.low=false}return}
 if(b.block>0&&f.dir&&f.gr&&!f.cd){b.block=0;set(f,'dodge');f.low=false;f.vx=f.dir*14*fast;f.cd=34;f.inv=Math.max(f.inv,14);G.ev.push({k:'dodge',i:f.i});return}
 if(b.power>0&&f.nrg>=COST){b.power=0;f.nrg-=COST;f.low=false;square(G,f);set(f,'cast');G.ev.push({k:'cast',i:f.i});return}
 if(use('weapon')){begin(G,f,f.gr?'heavy':'air');return}
 if(use('punch')){begin(G,f,f.gr?(q.d?'upper':'jab'):'airp');return}
 if(use('kick')){begin(G,f,f.gr?(q.d?'sweep':'kick'):'airk');return}
 if(b.jump>0){if(f.gr||f.coy>0){b.jump=0;f.low=false;set(f,'squat');return}if(f.rise>0){b.jump=0;f.rise--;begin(G,f,'rise');return}}
 if(f.gr){f.low=!!q.d&&f.gr.solid;if(q.d&&!f.gr.solid&&!q.block){f.drop=12;f.gr=null;set(f,'idle');return}
  if(q.block){if(f.st!=='block'){set(f,'block');f.snap=1}const o=tgt(G,f);if(o&&Math.abs(o.x-f.x)>20)f.face=Math.sign(o.x-f.x);f.vx*=.7;return}
  if(f.st==='block')set(f,'idle');if(f.low){f.vx*=.72;return}
  square(G,f);if(f.dir)f.vx=toward(f.vx,f.dir*run*(f.dir===f.face?1:.66),f.vx*f.dir<0?c.acc*1.8:c.acc);else f.vx*=c.stop}
 else{f.st='idle';f.low=false;if(f.dir)f.vx=toward(f.vx,f.dir*run,.3)}}
function grab(G,f){if(f.regrab>0||f.gr||f.st!=='idle'||f.vy<-9)return;const h=CAST[f.who].half,HG=HANG*f.size;for(const p of PLATS)for(const e of[-1,1]){const ex=e<0?p.x0:p.x1,out=(f.x-ex)*e,drop=f.y-p.y;
  if(out<-6||out>h+34||f.vx*e>5)continue;if(p.solid?(drop>150&&drop<HG+45&&f.vy>-2):(drop>40&&drop<215)){Object.assign(f,{vx:0,vy:0,face:-e,ledge:[p,e],ang:0,av:0});if(p.solid){f.x=ex+e*h;f.y=p.y+HG;set(f,'hang');if(!f.held)f.inv=Math.max(f.inv,34);f.held=1}else{f.from=[f.x,f.y];set(f,'climb')}G.ev.push({k:'grab',i:f.i,x:ex,y:p.y});return}}}
function move(G,f){const c=CAST[f.who],h=c.half,py=f.y;
 if(f.st==='hang'||f.st==='ult'||f.st==='caught')return;
 if(f.st==='climb'){const[p,e]=f.ledge,n=p.solid?30:24,u=f.f/n,sm=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)},ex=(e<0?p.x0:p.x1)-e*52;f.y=f.from[1]+(p.y-f.from[1])*sm(u/.72);f.x=f.from[0]+(ex-f.from[0])*sm((u-.5)/.5);if(f.f>=n){f.x=ex;f.y=p.y;f.gr=p;f.rise=1+(f.pow.wing||0);f.held=0;set(f,'idle')}return}
 // bodies in the air turn with the blow that sent them
 if(f.st==='hurt'&&!f.gr){f.ang+=f.av;f.av*=.992}else if(f.st==='down'){const g=Math.PI/2,k=Math.round(f.ang/g);const to=(Math.abs(k)%2?k:(f.av>=0?k+1:k-1))*g;f.ang+=(to-f.ang)*.28}else f.ang+=(Math.round(f.ang/(2*Math.PI))*2*Math.PI-f.ang)*(f.st==='up'?.17:.2);
 if(!f.gr){const flying=f.st==='hurt';f.vy+=flying?.74+f.jug*.05:c.grav;const v=Math.hypot(f.vx,f.vy),k=1-Math.min(.06,v*(flying?.00062:.0003));f.vx*=k;f.vy*=k}
 f.x+=f.vx;if(!f.gr)f.y+=f.vy;if(f.gr)f.run+=f.vx*f.face;
 /* someone lying over the edge slips off it */
 if(f.gr&&f.st==='down'&&(f.x<f.gr.x0+30||f.x>f.gr.x1-30)){f.vx+=f.x<(f.gr.x0+f.gr.x1)/2?-1.2:1.2;if(f.x<f.gr.x0-6||f.x>f.gr.x1+6){f.gr=null;f.vy=1;set(f,'hurt');f.stun=16}}
 if(f.gr&&(f.x<f.gr.x0-14||f.x>f.gr.x1+14)){f.gr=null;f.vy=0;f.coy=6}
 if(!f.gr&&f.vy>=0)for(const p of PLATS){if(!p.solid&&f.drop>0)continue;if(py<=p.y+1&&f.y>=p.y&&f.x>=p.x0-14&&f.x<=p.x1+14){f.y=p.y;
   if(f.st==='hurt'&&f.vy>9){f.vy*=-.3;f.vx*=.66;f.av*=.5;G.ev.push({k:'land',x:f.x,y:f.y,big:1});return}
   if(f.st==='hurt'){set(f,'down');f.vx*=.75}
   const hard=f.vy>9;if(f.dive){f.dive=0;quake(G,f,2)}else if(f.pow.stomp&&hard&&f.st!=='hurt'){quake(G,f,2);for(const s of G.pj.slice(-2)){s.dmg=3+3*f.pow.stomp;s.L=16}}
   f.vy=0;f.gr=p;f.rise=1+(f.pow.wing||0);f.held=0;if(f.st==='atk'&&/^(air|airp|airk|rise)$/.test(f.mv))set(f,'land');G.ev.push({k:'land',x:f.x,y:f.y,big:hard?1:0});break}}
 grab(G,f);if(f.st==='hang'||f.st==='climb')return;
 // sides and underside of the main stone
 if(!f.gr&&f.y>MAIN.y+6&&f.y-c.tall<MAIN.y+130&&f.x>MAIN.x0-h&&f.x<MAIN.x1+h){const l=f.x-(MAIN.x0-h),r=MAIN.x1+h-f.x;if(Math.min(l,r)<70){if(l<r)f.x=MAIN.x0-h;else f.x=MAIN.x1+h;if(f.st!=='hurt')f.vx=0;else f.vx*=-.6}else{f.y=MAIN.y+130+c.tall;f.vy=Math.max(f.vy,1)}}}
function fall(G,f){if(f.boss&&f.dmg+60<f.hp){f.dmg+=60;G.ev.push({k:'ko',i:f.i,x:f.x,y:f.y,lives:f.lives,boss:1});revive(G,f);return}perish(G,f)}
function revive(G,f){Object.assign(f,{x:f.team?940:660,y:120,vx:0,vy:0,gr:null,rise:1+(f.pow.wing||0),held:0,ang:0,av:0,ledge:null,dive:0,burn:0,dmg:f.hp?f.dmg:0,combo:0,jug:0,low:false,inv:130,stop:0,cd:0,buf:{}});set(f,'idle');G.ev.push({k:'spawn',i:f.i,x:f.x,y:f.y})}
function step(G,inp){G.ev=[];
 G.fs.forEach((f,i)=>{const q=G.wait>0||G.over?{}:inp[i]||{};for(const k of KEYS){if(q[k]&&!f.prev[k])f.buf[k]=11;else if(f.buf[k]>0&&!f.stop&&!G.cine)f.buf[k]--;f.prev[k]=!!q[k]}});
 if(G.cine>0){G.cine--;return G}
 G.t++;if(G.wait>0){G.wait--;if(G.wait===0)G.ev.push({k:'go'})}aim(G);
 G.fs.forEach((f,i)=>{const q=G.wait>0||G.over?{}:inp[i]||{};
  if(out(f)){if(f.lives>0&&++f.f>70)revive(G,f);return}
  if(f.stop>0){f.stop--;return}
  f.f++;for(const k of['inv','cd','drop','coy','regrab'])if(f[k]>0)f[k]--;if(!G.wait&&!G.over)gain(f,.045);
  if(f.burn>0&&f.burn--%22===0){f.dmg+=2;G.ev.push({k:'burn',i});if(f.hp&&f.dmg>=f.hp){f.lives=1;perish(G,f);return}}
  if(f.twin>0&&--f.twin===0)if(f.who!=='crow')cast(G,f);else for(const n of[-1,0,1])shoot(G,f,{k:'feather',vx:f.face*17,vy:n*3,dmg:4,push:4,stun:18,lv:'h',r:26,h:26,L:46});
  control(G,f,q);if(f.st==='ult')ultStep(G,f);move(G,f);
  if(f.st!=='ult'&&(f.x<BLAST.l||f.x>BLAST.r||f.y>BLAST.b||f.y<BLAST.t))fall(G,f)});
 const hs=G.fs.map(f=>out(f)?[]:swing(G,f)||[]);for(const l of hs)for(const[a,b,m]of l){const r=hurt(G,a,b,m,a.face,'body',m.charge?a.chg/m.charge:0);if(r&&r!=='parry')a.hit=true}
 stepShots(G);stepItems(G);
 // bodies nudge apart on the ground
 for(let i=0;i<G.fs.length;i++)for(let j=i+1;j<G.fs.length;j++){const a=G.fs[i],b=G.fs[j];if(!a.gr||a.gr!==b.gr)continue;const n=52*(a.size+b.size)*(a.team===b.team?.8:1);if(Math.abs(a.x-b.x)<n&&![a,b].some(f=>/dodge|down|ult|dead/.test(f.st))){const s=a.x<=b.x?-1:1;a.x+=s*3.5/a.wt;b.x-=s*3.5/b.wt}}
 // reinforcements, then the result
 if(!G.over){if(G.queue.length&&G.t%40===0&&G.fs.filter(f=>f.team===1&&!gone(f)).length<G.max){let i=G.fs.findIndex(f=>f.team===1&&gone(f)&&f.f>=0);const o={team:1,...G.queue.shift()};if(i<0)i=G.fs.length;const f=fighter({...o},i);f.team=1;Object.assign(f,{x:rnd(G)<.5?430:1170,y:200,gr:null,inv:30});G.fs[i]=f;G.ev.push({k:'spawn',i,x:f.x,y:f.y})}
  for(const t of[0,1])if(G.fs.every(f=>f.team!==t||gone(f))&&!(t===1&&G.queue.length)){G.over=true;G.win=1-t;G.ev.push({k:'win',team:1-t})}}return G}

/* ---------- computer opponent ---------- */
const LEVEL={easy:{think:30,bold:.36,guard:.12,slip:.35,combo:.25},normal:{think:16,bold:.6,guard:.42,slip:.12,combo:.62},hard:{think:8,bold:.85,guard:.72,slip:.02,combo:.95}};
function bot(G,i,mem,level='normal'){const me=G.fs[i];if(!me||out(me)||me.st==='ult')return{};const L=LEVEL[me.level||level],foe=tgt(G,me),r=()=>{mem.s=(mem.s||i*77+13)*16807%2147483647;return mem.s/2147483647},q={},c=CAST[me.who];
 const over=p=>me.x>p.x0-10&&me.x<p.x1+10&&me.y<=p.y+4,safe=PLATS.some(over);mem.n=(mem.n||0)+1;
 if(me.st==='hang'){if(me.f>6+L.think*.7)q.jump=true;return q}
 if(!safe){q[me.x<800?'r':'l']=true;if(me.st==='idle'&&me.rise&&me.vy>0&&me.y>MAIN.y+70&&mem.n%5===0&&r()>L.slip*.5)q.jump=true;mem.plan=null;return q}
 if(!foe)return q;
 const dx=foe.x-me.x,dy=foe.y-me.y,ad=Math.abs(dx),to=dx>0?'r':'l',press=k=>{if(mem.n%4===0)q[k]=true},z=me.size;
 if(me.st==='atk'){const m=c.moves[me.mv];if(m.charge&&mem.hold)q.weapon=true;if(me.hit){if(mem.go===undefined)mem.go=r()<L.combo?(r()<.5?'punch':'kick'):null;if(mem.go&&m.next&&m.next[mem.go])press(mem.go);else if(mem.go&&!m.next&&me.nrg>=COST&&!me.shade)press('power')}else mem.go=undefined;return q}
 mem.go=undefined;mem.hold=false;
 if(foe.st==='atk'&&ad<300&&Math.abs(dy)<200&&me.gr){if(mem.gd===undefined)mem.gd=r()<L.guard?(r()<.14&&!me.cd?2:1):0;
  if(mem.gd===2){q[me.x>470&&me.x<1130?(dx>0?'l':'r'):to]=true;q.block=true;mem.gd=1;return q}
  if(mem.gd===1){q.block=true;if(foe.mv==='sweep'&&foe.f>4&&L.guard>.4)q.d=true;return q}}else mem.gd=undefined;
 // ultimate and powers
 if(!me.shade&&mem.n%12===0){if(me.nrg>=100&&foe.st!=='down'&&ad<430&&Math.abs(dy)<160&&r()<.3+L.bold*.5){q.ult=true;return q}
  if(me.nrg>=COST+(me.nrg<100?0:-10)&&Math.abs(dy)<150&&me.gr&&foe.inv<10&&ad>170&&ad<620&&r()<L.bold*.45){q.power=true;return q}}
 if(foe.st==='hurt'&&!foe.gr&&foe.jug<5&&ad<330&&dy>-270&&Math.abs(foe.vx)<9&&me.gr&&(mem.jg??=r()<L.combo)){if(ad>120)q[to]=true;if(ad<175&&foe.vy>0&&dy>-190)press(foe.jug>2||foe.dmg>85&&foe.jug>0?'weapon':foe.jug%2?'kick':'punch');mem.plan=null;return q}if(foe.st!=='hurt')mem.jg=undefined;
 if(!mem.plan||--mem.plan.t<=0){const p={t:L.think*(.6+r()*.8)|0,k:null,go:0},busy=G.fs.some(o=>o!==me&&o.team===me.team&&o.st==='atk');
  const bomb=G.it.find(b=>b.k==='bomb'&&b.by<0&&b.gr&&Math.abs(b.y-me.y)<20&&Math.sign(b.x-me.x)===Math.sign(dx)&&Math.abs(b.x-me.x)<200),gift=!me.shade&&G.it.find(b=>b.k!=='bomb'&&b.gr&&Math.abs(b.y-me.y)<20&&Math.abs(b.x-me.x)<ad);
  if(foe.inv>25)p.go=ad<380?-Math.sign(dx):0;
  else if(bomb&&r()<L.bold){p.go=Math.sign(dx);if(Math.abs(bomb.x-me.x)<170)p.k='kick'}
  else if(ad<(c.moves.kick.box[1]+10)*z&&Math.abs(dy)<190){if(r()<L.bold*(busy?.35:1)){const u=r(),kill=foe.dmg>75;p.go=Math.sign(dx);if(me.gr){if(kill&&u<.38)p.k='weapon';else if(u<.45)p.k='punch';else if(u<.62)p.k='kick';else if(u<.78)p.k='upper';else if(u<.9)p.k='sweep';else p.k='weapon'}else p.k=u<.5?'kick':u<.75?'punch':'weapon'}else p.go=r()<.4?-Math.sign(dx):0}
  else if(gift)p.go=Math.sign(gift.x-me.x);
  else if(dy<-140&&me.gr&&me.gr.solid&&foe.gr&&!foe.gr.solid)p.climb=1;
  else{p.go=Math.sign(dx);p.up=r()<.07;p.down=dy>150&&ad<350}mem.plan=p;p.age=0}
 const p=mem.plan;p.age++;let go=p.go;if(p.climb&&me.gr){const e=foe.x<800?PLATS[1].x1+44:PLATS[2].x0-44,d=e-me.x;if(Math.abs(d)<16){if(Math.abs(me.vx)<3&&mem.n%6===0)q.jump=true}else if(Math.abs(d)>26||mem.n%3===0)q[d>0?'r':'l']=true;return q}if(p.climb)q[foe.x<800?'l':'r']=true;
 const nx=me.x+go*70,g=me.gr||PLATS.find(over);if(g&&(nx<g.x0+20||nx>g.x1-20)&&!PLATS.some(o=>o!==g&&foe.gr===o))go=0;
 if(go)q[go>0?'r':'l']=true;if(p.down&&me.gr&&!me.gr.solid)q.d=true;if(p.up&&p.age<9)q.jump=true;
 if(p.k&&p.age>=2&&p.age<4){if(p.k==='upper'||p.k==='sweep'){q.d=!me.gr||me.gr.solid;q[p.k==='upper'?'punch':'kick']=true}else q[p.k]=true;if(p.k==='weapon')mem.hold=foe.st==='stag'||r()<.2}return q}

/* ---------- the tower: seven floors that repeat, harder each time ---------- */
const shades=(n,w,hp)=>Array.from({length:n},(_,i)=>({who:w[i%w.length],shade:true,level:'easy',lives:1,hp,size:.86,nrg:0}));
function floor(n,seed=1){const loop=(n-1)/7|0,k=(n-1)%7,up=loop,lv=['easy','normal','hard'][Math.min(2,loop+(k>4?1:0))],all=['ronin','brute','dancer','crow'],P=(...a)=>Object.fromEntries(a.map(x=>[x,1+up])),pick=i=>all[(seed+i+loop)%4];
 const duel=(who,o={})=>({who,level:lv,lives:1+Math.min(1,up),...o});
 return[
 {name:'Shades at the gate',q:shades(4+up*2,['ronin','dancer'],20+up*12),max:2},
 {name:'First duel',q:[duel(pick(0))],max:1},
 {name:'The swarm',q:shades(7+up*2,['crow','ronin','dancer'],22+up*12),max:3},
 {name:'Burning duel',q:[duel(pick(1),{pow:P('fire'),level:up?'hard':'normal'})],max:1},
 {name:'Two on one',q:[duel(pick(2),{lives:1}),duel(pick(3),{lives:1})],max:2},
 {name:'Night of shades',q:shades(10+up*3,['brute','crow','ronin','dancer'],24+up*14),max:4},
 {name:'The Gate Lord',q:[{who:'brute',boss:true,size:1.5,wt:2.4,hp:230+up*110,lives:1,level:up?'hard':'normal',pow:P('stomp'),nrg:0}],max:1}][k]}
return{create,step,bot,floor,hurt,CAST,PLATS,MAIN,BLAST,LIVES,COST,PERKS,active,launch,total,tgt,gone}})();
if(typeof module!=='undefined')module.exports=Sim;
