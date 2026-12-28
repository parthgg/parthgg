'use strict';
/* Fight rules only: 60 fixed steps a second, no drawing. Same inputs always give the same fight. */
const Sim=(()=>{
const MAIN={x0:300,x1:1300,y:690,solid:true},PLATS=[MAIN,{x0:110,x1:410,y:455},{x0:1195,x1:1490,y:415}];
const BLAST={l:-330,r:1930,t:-520,b:1230},LIVES=3;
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
 rise:{s:5,a:12,r:18,dmg:9,lv:'m',kb:8,grow:.1,ang:74,box:[-30,140,-370,-60],lift:17.5}};
const moves=(slow,hit,far,over)=>{const o={};for(const k in BASE){const m={...BASE[k]};m.s=Math.round(m.s*slow);m.r=Math.round(m.r*slow);m.dmg=Math.round(m.dmg*hit);if(m.kb)m.kb*=1.15;if(m.grow)m.grow*=1.14;m.box=[m.box[0],m.box[1]+far,m.box[2],m.box[3]];o[k]={...m,...over[k]}}return o};
const CAST={
 ronin:{run:6.6,acc:.62,stop:.8,jump:18,grav:.92,wt:1,half:34,tall:238,moves:moves(1,1,0,{heavy:{...BASE.heavy}})},
 brute:{run:5.2,acc:.42,stop:.85,jump:17.4,grav:.92,wt:1.3,half:48,tall:250,moves:moves(1.22,1.3,22,{heavy:{...BASE.heavy,s:26,r:28,dmg:20,kb:12,grow:.2,ang:46,box:[20,285,-330,20],lunge:7,slam:1}})}};
const KEYS=['jump','punch','kick','weapon','block'],D=Math.PI/180;
const fighter=(who,i)=>({who,i,x:i?1010:590,y:MAIN.y,vx:0,vy:0,face:i?-1:1,gr:MAIN,rise:1,regrab:0,ledge:null,ang:0,av:0,mom:0,st:'idle',f:0,mv:null,chg:0,hit:false,dmg:0,lives:LIVES,inv:0,cd:0,drop:0,stop:0,stun:0,buf:{},prev:{},dir:0,run:0,coy:0,low:false,combo:0,took:0,jug:0});
const create=(a='ronin',b='brute',wait=100)=>({t:0,wait,over:false,win:-1,fs:[fighter(a,0),fighter(b,1)],ev:[]});
const total=m=>m.s+m.a+m.r;
const active=f=>{if(f.st!=='atk')return false;const m=CAST[f.who].moves[f.mv];return f.f>=m.s&&f.f<m.s+m.a};
const launch=(m,dmg,wt,chg=0)=>(m.kb+m.grow*dmg)*(1+chg*.35)/Math.sqrt(wt);
function begin(G,f,mv,keep){f.st='atk';f.mv=mv;f.f=0;f.chg=0;f.hit=false;f.low=mv==='sweep';if(!keep)square(G,f);f.mom=Math.max(0,f.vx*f.face)/CAST[f.who].run;G.ev.push({k:'wind',i:f.i,mv})}
/* fighters stay squared up to each other, as in Tekken; far apart they may turn and run */
function square(G,f){const o=G.fs[1-f.i],d=o.x-f.x;if(o.st!=='dead'&&Math.abs(d)<560){if(Math.abs(d)>14)f.face=Math.sign(d)}else if(f.dir)f.face=f.dir}
const set=(f,s)=>{f.st=s;f.f=0};
function control(G,f,q){const c=CAST[f.who],b=f.buf,use=k=>{if(b[k]>0){b[k]=0;return true}return false};f.dir=(q.r?1:0)-(q.l?1:0);
 if(f.st==='dodge'){f.vx*=.94;if(f.f>=20){set(f,'idle');f.vx*=.5}return}
 if(f.st==='hurt'){if(f.f>=f.stun)set(f,'idle');return}
 if(f.st==='down'){f.vx*=.9;if(f.f>=30){set(f,'up');f.inv=Math.max(f.inv,30);f.jug=0}return}
 if(f.st==='up'){f.vx*=.8;if(f.f>=20)set(f,'idle');return}
 if(f.st==='squat'){if(f.f>=4){set(f,'idle');f.vy=-c.jump;f.gr=null;f.vx=f.dir?f.dir*c.run*1.02:f.vx*.6;G.ev.push({k:'jump',i:f.i,x:f.x,y:f.y})}return}
 if(f.st==='hang'){if(b.jump>0||q.jump||f.f>16&&f.dir===f.face){b.jump=0;f.from=[f.x,f.y];set(f,'climb')}else if(q.d||f.f>150){set(f,'idle');f.regrab=40}return}
 if(f.st==='climb')return;
 if(f.st==='stag'||f.st==='guard'){f.vx*=.86;if(!f.gr||f.f>=f.stun)set(f,'idle');if(f.st==='idle'&&f.gr&&q.block)set(f,'block');return}
 if(f.st==='land'){f.vx*=.8;if(f.f>=7)set(f,'idle');return}
 if(f.st==='atk'){const m=c.moves[f.mv];
  if(m.charge&&f.f===m.s-5&&q.weapon&&f.chg<m.charge){f.chg++;f.f--}
  if(f.f===m.s){G.ev.push({k:'swing',i:f.i,mv:f.mv,chg:f.chg});if(m.lunge&&f.gr)f.vx=f.face*m.lunge;if(m.lift){f.vy=-m.lift;f.vx=f.dir*6;f.gr=null}if(m.slam&&f.gr)G.ev.push({k:'slam',x:f.x+f.face*215,y:f.y})}
  if(f.gr)f.vx*=.84;else f.vx=clampTo(f.vx+f.dir*(f.mv==='rise'?.55:.16),c.run*1.02);
  // strings: once a blow has connected, the next button carries straight on
  if(f.hit&&m.next&&f.f>=m.s+m.a)for(const k in m.next)if(b[k]>0&&!(q.d&&f.gr)){b[k]=0;begin(G,f,m.next[k],true);return}
  if(f.f>=total(m)-1){set(f,'idle');f.low=false}return}
 // free to act
 if(b.block>0&&f.dir&&f.gr&&!f.cd){b.block=0;set(f,'dodge');f.low=false;f.vx=f.dir*13;f.cd=44;f.inv=Math.max(f.inv,14);G.ev.push({k:'dodge',i:f.i});return}
 if(use('weapon')){if(!f.gr&&q.jump&&f.rise){f.rise=0;begin(G,f,'rise')}else begin(G,f,f.gr?'heavy':'air');return}
 if(use('punch')){begin(G,f,f.gr?(q.d?'upper':'jab'):'airp');return}
 if(use('kick')){begin(G,f,f.gr?(q.d?'sweep':'kick'):'airk');return}
 if(b.jump>0&&(f.gr||f.coy>0)){b.jump=0;f.low=false;f.gr=f.gr||null;set(f,'squat');return}
 if(f.gr){f.low=!!q.d&&f.gr.solid;if(q.d&&!f.gr.solid&&!q.block){f.drop=12;f.gr=null;set(f,'idle');return}
  if(q.block){if(f.st!=='block')set(f,'block');const foe=G.fs[1-f.i];if(Math.abs(foe.x-f.x)>20)f.face=Math.sign(foe.x-f.x);f.vx*=.7;return}
  if(f.st==='block')set(f,'idle');if(f.low){f.vx*=.72;return}
  square(G,f);if(f.dir)f.vx=toward(f.vx,f.dir*c.run*(f.dir===f.face?1:.62),f.vx*f.dir<0?c.acc*1.8:c.acc);else f.vx*=c.stop}
 else{f.st='idle';f.low=false;if(f.dir)f.vx=toward(f.vx,f.dir*c.run,.24)}}
const toward=(v,t,a)=>v<t?Math.min(t,v+a):Math.max(t,v-a),clampTo=(v,m)=>Math.max(-m,Math.min(m,v));
const HANG=300;
function grab(G,f){if(f.regrab>0||f.gr||f.st!=='idle'||f.vy<-9)return;const h=CAST[f.who].half;for(const p of PLATS)for(const e of[-1,1]){const ex=e<0?p.x0:p.x1,out=(f.x-ex)*e,drop=f.y-p.y;
  if(out<-6||out>h+34||f.vx*e>5)continue;if(p.solid?(drop>150&&drop<HANG+45&&f.vy>-2):(drop>40&&drop<215)){Object.assign(f,{vx:0,vy:0,face:-e,ledge:[p,e],ang:0,av:0});if(p.solid){f.x=ex+e*h;f.y=p.y+HANG;set(f,'hang');if(!f.held)f.inv=Math.max(f.inv,34);f.held=1}else{f.from=[f.x,f.y];set(f,'climb')}G.ev.push({k:'grab',i:f.i,x:ex,y:p.y});return}}}
function move(G,f){const c=CAST[f.who],h=c.half,py=f.y;
 if(f.st==='hang')return;
 if(f.st==='climb'){const[p,e]=f.ledge,n=p.solid?30:24,u=f.f/n,sm=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)},ex=(e<0?p.x0:p.x1)-e*52;f.y=f.from[1]+(p.y-f.from[1])*sm(u/.72);f.x=f.from[0]+(ex-f.from[0])*sm((u-.5)/.5);if(f.f>=n){f.x=ex;f.y=p.y;f.gr=p;f.rise=1;f.held=0;set(f,'idle')}return}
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
   const hard=f.vy>9;f.vy=0;f.gr=p;f.rise=1;f.held=0;if(f.st==='atk'&&/^(air|airp|airk|rise)$/.test(f.mv))set(f,'land');G.ev.push({k:'land',x:f.x,y:f.y,big:hard?1:0});break}}
 grab(G,f);if(f.st==='hang'||f.st==='climb')return;
 // sides and underside of the main stone
 if(!f.gr&&f.y>MAIN.y+6&&f.y-c.tall<MAIN.y+130&&f.x>MAIN.x0-h&&f.x<MAIN.x1+h){const l=f.x-(MAIN.x0-h),r=MAIN.x1+h-f.x;if(Math.min(l,r)<70){if(l<r)f.x=MAIN.x0-h;else f.x=MAIN.x1+h;if(f.st!=='hurt')f.vx=0;else f.vx*=-.6}else{f.y=MAIN.y+130+c.tall;f.vy=Math.max(f.vy,1)}}}
function strike(G,a,b){if(!active(a)||a.hit||a.stop||b.st==='dead'||b.st==='down'||b.st==='climb'||b.inv>0)return;const m=CAST[a.who].moves[a.mv],c=CAST[b.who],x0=a.face>0?a.x+m.box[0]:a.x-m.box[1],x1=a.face>0?a.x+m.box[1]:a.x-m.box[0],tall=b.low?150:c.tall;
 if(x1<b.x-c.half||x0>b.x+c.half||a.y+m.box[3]<b.y-tall||a.y+m.box[2]>b.y)return;return{a,b,m}}
function land(G,h){const{a,b,m}=h,c=CAST[b.who],ch=m.charge?a.chg/m.charge:0,x=(a.x+a.face*60+b.x)/2;a.hit=true;
 // blocking: standing stops high and mid, crouching stops high and low; a fully charged weapon breaks through
 const guarding=(b.st==='block'||b.st==='guard')&&b.gr&&b.face===-a.face,ok=guarding&&(m.lv==='h'||(b.low?m.lv==='l':m.lv==='m'));
 if(ok&&ch<.95){const chip=m.charge?2:m.kb?1:0;b.dmg+=chip;set(b,'guard');b.stun=m.charge?17:m.kb||m.pop?12:11;b.vx=a.face*(m.charge?10:6);a.vx=-a.face*3;a.stop=5;b.stop=5;G.ev.push({k:'block',i:a.i,j:b.i,x,y:b.y-(m.lv==='l'?50:165),face:a.face,big:!!m.charge});return}
 const air=!b.gr,chain=b.st==='hurt'||b.st==='stag';b.combo=chain?b.combo+1:1;b.took=chain?b.took:0;b.jug=air&&b.st==='hurt'?b.jug+1:0;
 const d=Math.max(1,Math.round(m.dmg*(1+ch*.5)*(1+Math.min(1,a.mom)*.2)*Math.max(.4,1-.1*(b.combo-1))));b.dmg=Math.min(999,b.dmg+d);b.took+=d;let v=0;b.face=-a.face;b.mv=null;b.low=false;b.buf={};
 const fly=(vx,vy,stun)=>{b.vx=vx;b.vy=vy;b.gr=null;b.y-=2;set(b,'hurt');b.stun=Math.round(stun);/* carried speed adds to the blow; where it lands decides how the body turns */b.vx+=a.face*a.mom*2.5;b.av=a.face*(m.trip?-.13:m.pop?.05:(m.lv==='h'?.05:.034)*Math.min(2.4,v/9+.4));if(!air)b.ang=0};
 if(m.kb){v=launch(m,b.dmg,c.wt,ch);fly(Math.cos(m.ang*D)*v*a.face,-Math.sin(m.ang*D)*v,14+v*1.1)}
 else if(m.pop){v=12;fly(a.face*2.6,-m.pop*Math.max(.6,1-b.jug*.12),70)}
 else if(m.trip){v=8;fly(a.face*3.5,-7,60)}
 else if(air){v=6;v=6;fly(a.face*(4+b.jug*.7),-Math.max(4,10.5-b.jug*1.1),60)}
 else{v=5;b.vx=a.face*(m.push*1.7+a.mom*2.5);set(b,'stag');b.stun=m.stun}
 const s=Math.min(16,Math.round(4+d*.42));a.stop=s;b.stop=s+1;
 G.ev.push({k:'hit',i:a.i,j:b.i,d,v,mv:a.mv,n:b.combo,sum:b.took,x,y:b.y-(m.lv==='l'?45:m.lv==='m'?140:195),big:v>19,face:a.face,ang:m.ang??(m.pop?80:m.trip?20:8)})}
function step(G,inp){G.ev=[];G.t++;if(G.wait>0){G.wait--;if(G.wait===0)G.ev.push({k:'go'})}
 G.fs.forEach((f,i)=>{const q=G.wait>0||G.over?{}:inp[i]||{};for(const k of KEYS){if(q[k]&&!f.prev[k])f.buf[k]=11;else if(f.buf[k]>0&&!f.stop)f.buf[k]--;f.prev[k]=!!q[k]}
  if(f.st==='dead'){if(f.lives>0&&++f.f>70){Object.assign(f,{x:i?940:660,y:120,vx:0,vy:0,gr:null,rise:1,held:0,ang:0,av:0,ledge:null,dmg:0,combo:0,jug:0,low:false,inv:130,stop:0,cd:0,buf:{},face:i?-1:1});set(f,'idle');G.ev.push({k:'spawn',i,x:f.x,y:f.y})}return}
  if(f.stop>0){f.stop--;return}
  f.f++;for(const k of['inv','cd','drop','coy','regrab'])if(f[k]>0)f[k]--;control(G,f,q);move(G,f);
  if(f.x<BLAST.l||f.x>BLAST.r||f.y>BLAST.b||f.y<BLAST.t){f.lives--;G.ev.push({k:'ko',i,x:f.x,y:f.y,lives:f.lives});set(f,'dead');f.vx=f.vy=0;f.gr=null;if(f.lives<=0&&!G.over){G.over=true;G.win=1-i;G.ev.push({k:'win',i:1-i})}}});
 const[a,b]=G.fs;const hs=[strike(G,a,b),strike(G,b,a)].filter(Boolean);hs.forEach(h=>land(G,h));
 // bodies nudge apart on the ground
 if(a.gr&&a.gr===b.gr&&a.st!=='dodge'&&b.st!=='dodge'&&Math.abs(a.x-b.x)<104&&a.st!=="down"&&b.st!=="down"){const s=a.x<=b.x?-1:1;a.x+=s*3.5;b.x-=s*3.5}return G}

/* ---------- computer opponent ---------- */
const LEVEL={easy:{think:30,bold:.36,guard:.12,slip:.35,combo:.25},normal:{think:16,bold:.6,guard:.42,slip:.12,combo:.62},hard:{think:8,bold:.85,guard:.72,slip:.02,combo:.95}};
function bot(G,i,mem,level='normal'){const L=LEVEL[level],me=G.fs[i],foe=G.fs[1-i],r=()=>{mem.s=(mem.s||i*77+13)*16807%2147483647;return mem.s/2147483647},q={},c=CAST[me.who];
 const over=p=>me.x>p.x0-10&&me.x<p.x1+10&&me.y<=p.y+4,safe=PLATS.some(over);mem.n=(mem.n||0)+1;
 if(me.st==='hang'){if(me.f>6+L.think*.7)q.jump=true;return q}
 if(!safe){q[me.x<800?'r':'l']=true;if(me.st==='idle'&&me.rise&&me.vy>0&&me.y>MAIN.y+70&&mem.n%5===0&&r()>L.slip*.5){q.jump=true;q.weapon=true}mem.plan=null;return q}
 if(foe.st==='dead')return q;
 const dx=foe.x-me.x,dy=foe.y-me.y,ad=Math.abs(dx),to=dx>0?'r':'l',press=k=>{if(mem.n%4===0)q[k]=true};
 // mid-string: carry it on if the last blow landed
 if(me.st==='atk'){const m=c.moves[me.mv];if(m.charge&&mem.hold)q.weapon=true;if(me.hit&&m.next){if(mem.go===undefined)mem.go=r()<L.combo?(r()<.5?'punch':'kick'):null;if(mem.go&&m.next[mem.go])press(mem.go)}else mem.go=undefined;return q}
 mem.go=undefined;mem.hold=false;
 // guard on sight of an attack
 if(foe.st==='atk'&&ad<300&&Math.abs(dy)<200&&me.gr){if(foe.f<=4&&mem.saw!==foe.mv+G.t){if(mem.gd===undefined)mem.gd=r()<L.guard?(r()<.12&&!me.cd?2:1):0}
  if(mem.gd===2){q[me.x>470&&me.x<1130?(dx>0?'l':'r'):to]=true;q.block=true;mem.gd=1;return q}
  if(mem.gd===1){q.block=true;if(foe.mv==='sweep'&&foe.f>4&&L.guard>.4)q.d=true;return q}}else mem.gd=undefined;
 // juggle a launched rival
 if(foe.st==='hurt'&&!foe.gr&&foe.jug<5&&ad<330&&dy>-270&&Math.abs(foe.vx)<9&&me.gr&&(mem.jg??=r()<L.combo)){if(ad>120)q[to]=true;if(ad<175&&foe.vy>0&&dy>-190)press(foe.jug>2||foe.dmg>85&&foe.jug>0?'weapon':foe.jug%2?'kick':'punch');mem.plan=null;return q}if(foe.st!=='hurt')mem.jg=undefined;
 if(!mem.plan||--mem.plan.t<=0){const p={t:L.think*(.6+r()*.8)|0,k:null,go:0};
  if(foe.inv>25)p.go=ad<380?-Math.sign(dx):0;
  else if(ad<c.moves.kick.box[1]+10&&Math.abs(dy)<190){if(r()<L.bold){const u=r(),kill=foe.dmg>75;p.go=Math.sign(dx);if(me.gr){if(kill&&u<.38)p.k='weapon';else if(u<.45)p.k='punch';else if(u<.62)p.k='kick';else if(u<.78)p.k='upper';else if(u<.9)p.k='sweep';else p.k='weapon'}else p.k=u<.5?'kick':u<.75?'punch':'weapon'}else p.go=r()<.4?-Math.sign(dx):0}
  else if(dy<-140&&me.gr&&me.gr.solid&&foe.gr&&!foe.gr.solid){/* walk under the ledge, then leap for it */p.climb=1}else{p.go=Math.sign(dx);p.up=r()<.07;p.down=dy>150&&ad<350}mem.plan=p;p.age=0}
 const p=mem.plan;p.age++;let go=p.go;if(p.climb&&me.gr){const e=foe.x<800?PLATS[1].x1+44:PLATS[2].x0-44,d=e-me.x;if(Math.abs(d)<16){if(Math.abs(me.vx)<3&&mem.n%6===0)q.jump=true}else if(Math.abs(d)>26||mem.n%3===0)q[d>0?'r':'l']=true;return q}if(p.climb)q[foe.x<800?'l':'r']=true;const nx=me.x+go*70,g=me.gr||PLATS.find(over);if(g&&(nx<g.x0+20||nx>g.x1-20)&&!PLATS.some(o=>o!==g&&foe.gr===o))go=0;
 if(go)q[go>0?'r':'l']=true;if(p.down&&me.gr&&!me.gr.solid)q.d=true;if(p.up&&(p.age<9||p.age>24&&p.age<30))q.jump=true;
 if(p.k&&p.age>=2&&p.age<4){if(p.k==='upper'||p.k==='sweep'){q.d=!me.gr||me.gr.solid;q[p.k==='upper'?'punch':'kick']=true}else q[p.k]=true;if(p.k==='weapon')mem.hold=foe.st==='stag'||r()<.2}return q}
return{create,step,bot,CAST,PLATS,MAIN,BLAST,LIVES,active,launch,total}})();
if(typeof module!=='undefined')module.exports=Sim;
