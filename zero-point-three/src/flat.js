// Flat scenes. Each draws one full 1920x1080 frame for time t (seconds in the film).
import {W,H,C,cl,lerp,seg,outE,out3,in3,io,io5,glide,sway,dive,rng,canvas,sans,mono,serif,rr,money,hold,txt,width,spark,head,CARD,CAM,REQ,NUM,fragAt,fullCard,doneCard,cursor,tick,cardBase,ramp,rgb,mixAt,wheel,paint,mesh,rise,back,numFill,HOT,BTN,ICE,DEEP,clock} from './core.js';
import {SHIP,MAP,film} from './timing.js';import {renderTruck,truckAt} from './truck.js';
const grow=(g,x,w,a=HOT)=>ramp(g,a,x,0,x+w,0);const DAY=['#8A35F0','#F0307A','#FF5A36'];let still;const hotStill=()=>still||(still=mesh('hot',8.5));
const fill=(g,c)=>{g.fillStyle=c;g.fillRect(0,0,W,H)};
const cam=(g,x,y,s)=>{g.translate(W/2,H/2);g.scale(s,s);g.translate(-x,-y)};
const bez=(a,b,c,d,u)=>{const v=1-u;return[0,1].map(i=>v*v*v*a[i]+3*v*v*u*b[i]+3*v*u*u*c[i]+u*u*u*d[i])};
const lod=[];// pre-drawn cards: [open, done] x people x size
export function initFlat(){for(const q of[1,.5,.22,.11]){const set=[];for(let d=0;d<2;d++)for(let i=0;i<REQ.length;i++){const[c,g]=canvas(Math.ceil(900*q),Math.ceil(640*q));g.scale(q,q);g.translate(450,300);if(d){doneCard(g,i)}else fullCard(g,i,.6);set.push(c)}lod.push({q,set})}}
const mini=(g,i,done,s)=>{const L=lod.find((l,k)=>k===lod.length-1||lod[k+1].q<s*1.05);g.drawImage(L.set[(done?REQ.length:0)+i%REQ.length],-450,-300,900,640)};
function paperGrid(g,a=1){paint(g,'dawn');g.strokeStyle=`rgba(40,48,160,${.055*a})`;g.lineWidth=1.5;g.beginPath();for(let x=0;x<=W;x+=96){g.moveTo(x,0);g.lineTo(x,H)}for(let y=12;y<=H;y+=96){g.moveTo(0,y);g.lineTo(W,y)}g.stroke()}
export function frags(g,t,drop=0){for(const f of NUM.fr){const[x,y,r]=fragAt(f,t);const d=drop,vx=(x>0?1:-1)*(300+f.g*700),yy=y-d*(260+f.g*500)+d*d*3800;if(yy>900)continue;g.save();g.translate(x+vx*d,yy);g.rotate(r+d*(f.g-.5)*9);const c=NUM.c;g.drawImage(NUM.cv,f.x,f.y,c,c,-c/2,-c/2,c+.6,c+.6);g.restore()}}
// 1 ---- the queue
// the count as rolling drums: tens and ones slide past each other and ease to a stop on 47
let od;const odo=u=>{if(!od)od=canvas(NUM.w,NUM.h);const[c,g]=od,f=sans(780,700),Y=NUM.h/2+270,P=760;g.clearRect(0,0,NUM.w,NUM.h);const a=width(g,'4',f,-40),b=width(g,'47',f,-40),x0=NUM.w/2-b/2;
  const col=(pos,x,w,blank)=>{for(let k=Math.floor(pos);k<=Math.floor(pos)+1;k++){if(blank&&k<=0)continue;txt(g,String(((k%10)+10)%10),x+w/2,Y+(k-pos)*P,f,'#000','center',0)}};
  const w4=width(g,'4',f),w7=width(g,'7',f);col(4*u,x0,w4,1);col(-4+11*u,x0+a,w7);
  g.globalCompositeOperation='source-in';g.fillStyle=numFill(g,NUM.h/2+20);g.fillRect(0,0,NUM.w,NUM.h);const q=1-seg(u,.97,1);if(q>0){g.globalCompositeOperation='destination-out';for(const[y0,y1]of[[0,130],[NUM.h,NUM.h-110]]){const m=g.createLinearGradient(0,y0,0,y1);m.addColorStop(0,`rgba(0,0,0,${q})`);m.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=m;g.fillRect(0,Math.min(y0,y1),NUM.w,Math.abs(y1-y0))}}g.globalCompositeOperation='source-over';return c};
const fly=(()=>{const r=rng(11);return Array.from({length:46},(_,i)=>{const a=i*2.399+r()*.5;return{i,t0:-.55+i*.047,x:Math.cos(a)*(620+r()*520),y:Math.sin(a)*(330+r()*330),rot:(r()-.5)*.5,v:1+r()*.35}}).map(f=>Math.abs(f.x)<640&&f.y>0?{...f,y:-f.y}:f)})();
export function queue(g,t){
  paperGrid(g);const s=lerp(1,CAM.s,io(seg(t,1.75,2.5)));g.save();cam(g,CAM.x*seg(s,1,CAM.s),CAM.y*seg(s,1,CAM.s),s);
  const shot=NUM.t0,cards=(front)=>{for(const f of[...fly].sort((a,b)=>b.t0-a.t0)){const z=5.2-(t-f.t0)*5.6*f.v;if(z<.16||z>5.2)continue;if((z<1.25)!==front)continue;const k=1/z;g.save();g.globalAlpha=seg(z,5.2,4.2)*seg(z,.16,.3);g.translate(f.x*k,f.y*k);g.rotate(f.rot*(1+.3*k));const q=.34*k;g.scale(q,q);mini(g,f.i+1,0,q);g.restore()}};
  cards(false);
  const roll=glide(seg(t,-.35,1.2)),bs=lerp(.94,1.02,sway(seg(t,-.3,shot)))-.05*glide(seg(t,1.2,1.5));
  const bx=560,by=-330;let sp=[bx,by],sr=46;
  if(t<shot){g.save();g.scale(bs,bs);g.restore();g.drawImage(odo(roll),-NUM.w/2*bs,(-NUM.h/2-20)*bs,NUM.w*bs,NUM.h*bs);
    sr=46*(1+.10*Math.sin(Math.PI*seg(t,.1,1.2))**2);const w=width(g,'47',sans(780,700),-40);sp=[w/2*bs+54,by*bs+6];}
  else frags(g,t);
  // the unread badge drops and opens into the Approve button
  const u=seg(t,shot,1.92),c0=back(out3(seg(t,1.60,2.2)),1.1),b=CARD.btn,tl=(1-c0)*-.14;
  if(t>1.6){g.save();g.translate(0,(1-c0)*620);g.rotate(tl);g.scale(lerp(.8,1,c0),lerp(.8,1,c0));cardBase(g,1);g.restore();g.save();g.translate(0,(1-c0)*620);g.rotate(tl);g.globalAlpha=seg(c0,.4,.9);fullCardNoBtn(g);g.restore()}
  if(u>0){const p=bez([580,-320],[700,-560],[330,-420],[b.x,b.y],io(u)*1);const o=back(out3(seg(t,1.88,2.28)),1.3);if(o<=0){sp=p;sr=lerp(46,34,u)}else{const ww=lerp(68,b.w,o),hh=lerp(68,b.h,o);g.fillStyle=ramp(g,BTN,b.x-ww/2,b.y-hh/2,b.x+ww/2,b.y+hh/2);rr(g,b.x-ww/2,b.y-hh/2,ww,hh,lerp(34,b.r,cl(o)));g.fill();g.save();rr(g,b.x-ww/2,b.y-hh/2,ww,hh,30);g.clip();g.globalAlpha=seg(o,.5,.95);txt(g,'Approve',b.x,b.y+15,sans(CARD.label,600),C.white,'center');g.restore();sp=null}}
  if(sp)spark(g,sp[0],sp[1],sr,t<shot?.35:.8);
  cards(true);
  const cu=io(seg(t,1.9,2.42));if(t>1.9){const p=bez([1060,760],[800,420],[420,420],[b.x+132,b.y+8],cu);cursor(g,p[0],p[1],1.15-.1*seg(t,2.44,2.5))}
  g.restore();
  head(g,[{t:'approvals',at:.12},{t:'waiting',at:.3},{t:'on',at:1.06},{t:'you.',k:1,at:1.16,a:DAY}],W/2,1000,76,C.ink,t,'center',1.5);
}
import {cardText,cardAmount} from './core.js';
function fullCardNoBtn(g){cardText(g,0);cardAmount(g,0)}
// 3 ---- inside the o: a tunnel made of the invoice itself
const tun=(()=>{const r=rng(3),s=['KESTREL SUPPLIES','12 x LAPTOP 14-INCH','$12,960.00','SETUP AND IMAGING','$960.00','DELIVERY','$480.00','PO 2041','TOTAL $14,400.00','NET 30','ENGINEERING','COST CENTRE 114','PRIYA NAIR','APPROVER: YOU'];return Array.from({length:170},(_,i)=>({s:s[i%s.length],a:i*2.39996+r()*.2,z:r()*9,o:r()<.13,r:.72+r()*.5}))})();
export function tunnel(g,t){
  paint(g,'night');const p=seg(t,3.2,5.05),tr=p*p*11+(t-3)*1.3;g.save();g.translate(W/2,H/2);g.rotate((t-3.2)*.16);
  for(const q of tun){let z=((q.z-tr)%9+9)%9+.12;const k=1/z,R=430*q.r*k;if(R>1900)continue;const a=seg(z,9,6)*seg(z,.12,.5);g.save();g.rotate(q.a);g.globalAlpha=a*(q.o?1:.62);txt(g,q.s,R,0,mono(34*k,500),rgb(q.o?mixAt(HOT,q.r-.72):mixAt(ICE,(q.r-.72)*1.9)),'left',0,'middle');g.restore()}
  for(let i=0;i<7;i++){const z=((i*1.3-tr)%9.1+9.1)%9.1+.15,k=1/z;g.strokeStyle=wheel(g,HOT,t*1.5+i);g.globalAlpha=seg(z,9,5)*.75*seg(z,.15,.6);g.lineWidth=5*k;g.beginPath();g.ellipse(0,0,330*k,390*k,0,0,7);g.stroke()}
  g.restore();const e=seg(t,3.2,4.9);spark(g,W/2+Math.sin(t*5)*26*(1-e),H/2+Math.cos(t*4)*20*(1-e),lerp(7,20,e)+2*Math.sin(t*30),1.3);
}
// 4 ---- read every line: an eye drawn with the words it is reading. Runs on real seconds.
const WORDS='KESTREL SUPPLIES   PO 2041   12 X LAPTOP 14-INCH   $12,960   SETUP AND IMAGING   $960   DELIVERY   $480   TOTAL $14,400   NET 30 DAYS   ENGINEERING   PRIYA NAIR   ';
const EA=900,EU=430,EL=400,IR=392,NR=22,LN=6,BL=9.42;
// where the eye looks, and when: left, right, left, right, then straight at us
const LOOK=[[6.9,0],[7.75,-1],[8.85,1],[9.95,-1],[11.0,1],[11.6,0]],SWP=[[7.75,8.85,1],[8.85,9.95,-1],[9.95,11.0,1]];
const lidC=x=>Math.pow(Math.max(0,1-(x/EA)**2),.82);
let eyeK;const eyeArt=()=>{if(eyeK)return eyeK;
  // the white of the eye: every line twice, unread and read
  const page=f=>{const[c,g]=canvas(EA*2,900);for(let j=0;j<NR;j++){const y=60+j*38,str=(WORDS+WORDS+WORDS).slice((j*31)%120);txt(g,str,20,y,mono(22,500),f(j),'left',1)}return c};
  const faint=page(()=>'rgba(58,65,184,.17)'),lit=(()=>{const c=page(()=>'#000'),g=c.getContext('2d');g.globalCompositeOperation='source-in';g.fillStyle=ramp(g,['#FF8A2A','#FF4A5E','#E0348F','#8A3BF0'],200,100,EA*2-200,800);g.fillRect(0,0,EA*2,900);return c})();
  // the iris: rings of whole words
  const it=WORDS.trim().split(/ {3}/),rings=[];for(let r=IR-20,j=0;r>172;j++){const fs=14+(r-170)*.085,n=Math.floor(Math.PI*2*r/(fs*.64));let q='';for(let k=j*3;q.length+it[k%it.length].length+3<=n;k++)q+=it[k%it.length]+'   ';
    const[c,g]=canvas(IR*4,IR*4);g.scale(2,2);g.translate(IR,IR);[...q].forEach((ch,i)=>{const A=i/q.length*Math.PI*2;g.save();g.rotate(A);txt(g,ch,0,-r,mono(fs,600),rgb(mixAt(['#FFC465','#FF8A4A','#FF4F86','#C26BFF','#FF4F86','#FF8A4A','#FFC465'],((A+1)/(Math.PI*2))%1)),'center');g.restore()});rings.push(c);r-=fs*1.16}
  return eyeK={faint,lit,rings}};
export function read(g,t){
  const T=clock.T,K=eyeArt(),cx=W/2,cy=H/2;paint(g,'night');
  // how open the lids are: a slow wake with a little overshoot, one blink
  const wake=glide(seg(T,6.04,7.05)),bl=glide(seg(T,BL,BL+.24))*(1-glide(seg(T,BL+.26,BL+.66))),op=wake*(1-bl);
  let li=0;while(li<LOOK.length-2&&T>=LOOK[li+1][0])li++;const lu=sway(seg(T,LOOK[li][0],LOOK[li+1][0])),look=lerp(LOOK[li][1],LOOK[li+1][1],lu);
  const gx=look*238,gy=lerp(-30,30,sway(seg(T,7.3,11)))*(1-glide(seg(T,11,11.6)))*glide(seg(T,6.9,7.75))+16*Math.sin(Math.PI*lu)**2*(li%2?1:-1);
  // dive into the pupil
  const dv=dive(seg(T,10.85,11.98)),Z=lerp(1.16,.93,glide(seg(T,6,7.3)))*(1+.05*sway(seg(T,7,11)))*Math.pow(30,dv);
  // the camera moves onto the pupil as it dives, so the light and the disc that replaces it are one thing
  const wob=Math.sin(T*3)*2,fo=glide(seg(T,10.8,11.45)),ox=gx*(1-fo),oy=(gy+wob)*(1-fo);
  g.save();g.translate(cx,cy);g.scale(Z,Z);g.translate(ox-gx,oy-gy-wob);
  const almond=()=>{g.beginPath();for(let x=-EA;x<=EA;x+=15)g.lineTo(x,-lidC(x)*EU*op);for(let x=EA;x>=-EA;x-=15)g.lineTo(x,lidC(x)*EL*op);g.closePath()};
  // lids: rows of type on the curve, sliding along it
  if(Z<2.6){const A=1-seg(Z,1.4,2.6),show=sway(seg(T,6.0,6.5));
    const along=(f,fs,cf,al,sh,slide)=>{const ft=mono(fs,500),w=fs*.6+1,n=WORDS.length;g.font=ft;g.textAlign='left';g.textBaseline='alphabetic';let i0=Math.floor(slide/w),x=-EA+sh-(slide-i0*w);for(let i=i0;x<EA-sh;i++){const y=f(x),y2=f(x+4),a=Math.atan2(y2-y,4);if(x>-EA+sh&&!(y+cy>1120||y+cy<-60)){g.save();g.translate(x,y);g.rotate(a);g.globalAlpha=al*Math.min(1,(x+EA-sh)/90,(EA-sh-x)/90);g.fillStyle=cf(x);g.fillText(WORDS[((i%n)+n)%n],0,0);g.restore()}x+=Math.max(3,w*Math.cos(a))}g.globalAlpha=1};
    const cc=x=>rgb(mixAt(['#4D63FF','#C9D8FF','#FF8FB4'],(x+EA)/(EA*2)));
    for(let j=0;j<8;j++){const al=.8*Math.pow(.74,j)*A*show,d=lerp(40,126,cl(op))+j*42*lerp(.62,1,cl(op));along(x=>-lidC(x)*(EU*op+d)-j*3,24,cc,al,j*6,(T-6)*(j%2?-46:58)+j*300);along(x=>lidC(x)*(EL*op+d+14)+j*3,24,cc,al,j*6,(T-6)*(j%2?52:-44)+j*410)}
    // what the eye says, on the lids themselves
    const say=(str,at,up)=>{const ft=sans(84,600),ls=-2.5,tw=width(g,str,ft,ls);[...str].forEach((ch,i)=>{const e=back(out3(seg(T,at+i*.03,at+i*.03+.5)),1);if(e<=0||ch===' ')return;const w=width(g,ch,ft),x=-tw/2+width(g,str.slice(0,i+1),ft,ls)-w/2,f=q=>up?-lidC(q)*(EU*op+24):lidC(q)*(EL*op+24)+62,y=f(x),a=Math.atan2(f(x+4)-y,4);g.save();g.translate(x,y);g.rotate(a);g.globalAlpha=A*cl(e*2);g.scale(1,Math.max(.01,e));txt(g,ch,-w/2,0,ft,'#FFFFFF');g.restore()})};
    say('It’s been read.',7.2,true);say('Every line.',9.98,false)}
  // the eye itself
  g.save();almond();g.clip();const wh=g.createRadialGradient(0,0,200,0,0,900);wh.addColorStop(0,'#FFFFFF');wh.addColorStop(.55,'#E8E9FF');wh.addColorStop(1,'#A9A6F2');g.fillStyle=wh;g.fillRect(-EA,-500,EA*2,1000);
  g.drawImage(K.faint,-EA,-450);const rows=NR/3,y0=-450+34;
  if(T>SWP[0][0]){g.save();g.beginPath();SWP.forEach(([a0,a1,dir],i)=>{const u=sway(seg(T,a0,a1));if(u>0)g.rect(dir>0?-EA:EA-EA*2*u,y0+i*rows*38,EA*2*u,rows*38)});g.clip();g.drawImage(K.lit,-EA,-450);g.restore()}
  g.translate(gx,gy+wob);g.scale(1-.10*(gx/238)**2,1);const sh0=g.createRadialGradient(0,0,IR*.9,0,0,IR*1.16);sh0.addColorStop(0,'rgba(60,40,170,.42)');sh0.addColorStop(1,'rgba(60,40,170,0)');g.fillStyle=sh0;g.beginPath();g.arc(0,0,IR*1.16,0,7);g.fill();
  g.fillStyle=ramp(g,['#120C40','#2A0B4E'],0,-IR,0,IR);g.beginPath();g.arc(0,0,IR,0,7);g.fill();
  const spin=(T-6)*.34+1.2*dv+.9*(1-glide(seg(T,6,7.6)));K.rings.forEach((c,j)=>{g.save();g.rotate(spin*(j%2?-1:1)*(1+j*.13));g.drawImage(c,-IR,-IR,IR*2,IR*2);g.restore()});
  const pu=164*(1+.03*Math.sin(T*3)-.08*glide(seg(T,6.9,7.7))+.16*glide(seg(T,10.9,11.5))+.12*bl);g.fillStyle='#070920';g.beginPath();g.arc(0,0,pu,0,7);g.fill();
  spark(g,0,0,58,1);g.restore();
  // shadow of the upper lid
  if(Z<6){g.save();almond();g.clip();const q=g.createLinearGradient(0,-EU*op,0,-EU*op+290);q.addColorStop(0,'rgba(20,14,80,.72)');q.addColorStop(1,'rgba(20,14,80,0)');g.fillStyle=q;g.fillRect(-EA,-500,EA*2,1000);g.restore()}
  // while the lids are shut the light still shows
  if(op<.25)spark(g,0,0,lerp(58/.93*.36,58,cl(op*4)),1.1*(1-op*4)+.01);
  g.restore();
  // the pupil fills the frame and turns out to be the total
  if(dv>0){const r=58*Z,a=sway(seg(dv,.06,.4));g.save();g.beginPath();g.arc(cx+ox*Z,cy+oy*Z,r,0,7);g.clip();g.globalAlpha=a;g.drawImage(hotStill(),0,0,W,H);g.globalAlpha=1;const fs=436*Math.pow(r/(58*.93*1.05*30),.85);if(a>.1){g.globalAlpha=seg(a,.1,.7);txt(g,'$14,400',cx+ox*Z,cy+oy*Z+10*(fs/436),sans(fs,600),C.ink,'center',-fs*.04,'middle')}g.restore()}
}
// 5 ---- type over the city
export function cityType(g,t,hit,top){
  const s=g.createLinearGradient(0,0,W*.62,0);s.addColorStop(0,`rgba(8,10,38,${.78*sway(seg(t,8.9,9.3))*(1-glide(seg(t,10.95,11.36)))})`);s.addColorStop(1,'rgba(8,10,38,0)');g.fillStyle=s;g.fillRect(0,0,W,H);
  head(g,[{t:'Is',at:8.98},{t:'there',at:9.08}],104,220,128,C.paper,t,'left',9.98);head(g,[{t:'budget?',k:1,at:9.3}],104,362,156,C.paper,t,'left',10.02);
  head(g,[{t:'It',at:hit-.02},{t:'fits.',k:1,at:hit+.04}],104,300,210,C.paper,t,'left',11.02);
  const u=seg(t,9.0,9.3)*(1-seg(t,11.0,11.15));if(u>0){g.save();g.globalAlpha=u;const v=lerp(50000,35600,outE(seg(t,hit,hit+.5)));txt(g,'IT EQUIPMENT, Q1',108,452,mono(23),'#8F97D0');txt(g,money(hold('v',v))+(t>hit?' left':''),104,520,sans(58,600),C.paper,'left',-1.5);g.fillStyle=C.ink3;rr(g,108,552,520,10,5);g.fill();g.fillStyle=ramp(g,['#6E8BFF','#C9D8FF','#FFFFFF'],108,0,628,0);rr(g,108,552,520*v/50000,10,5);g.fill();if(t>hit){g.fillStyle=ramp(g,HOT,478,0,628,0);rr(g,108+520*v/50000+4,552,520*(1-v/50000)-4,10,5);g.fill()}g.restore()}
  if(t>10.9&&top){const a=seg(t,10.92,11.4),p=io(a);spark(g,lerp(top[0]>0&&top[0]<W?top[0]:W/2,W/2,cl(p*1.3)),lerp(cl(top[1],300,1000),H/2,p),lerp(6,26.5,out3(a)),lerp(1.4,.45,sway(a)))}
}
// 6 ---- 24 checks
const CK=['Vendor is approved','Bank details match','No duplicate invoice','Order exists','Quantity matches','Price matches quote','Tax is correct','Total adds up','Right currency','Within budget','Right cost centre','Under your limit','Contract is active','Requester verified','No conflict found','Delivery address ok','Terms match','Not on hold','Policy 4.2','Policy 4.3','Policy 7.1','Two-person rule','Receipt required','Ready to pay'];
const CT=i=>11.52+i*.0675;
export function rules(g,t){
  paint(g,'night');const cn=CK.filter((_,i)=>t>=CT(i)).length,op=outE(seg(t,11.36,11.85)),cz=1+.05*(t-11.4)+.22*glide(seg(t,12.95,13.75));
  const ho=1-seg(t,13.25,13.42);
  CK.forEach((s,i)=>{const L=i<12,j=i%12,ap=outE(seg(t,11.38+j*.016,11.7+j*.016)),on=outE(seg(t,CT(i),CT(i)+.16)),y=170+j*67.5,x=L?96:W-96,d=(1-ap)*(L?-380:380);if(ap<=0)return;g.save();g.globalAlpha=ap*ho;g.translate(d,0);
    if(on>0&&on<1){g.fillStyle=ramp(g,L?HOT:[...HOT].reverse(),L?x-20:x-390,0,L?x+390:x+20,0,.5*(1-on)+.001);rr(g,L?x-20:x-390,y-34,410,52,10);g.fill()}
    txt(g,s,x+(L?44:-44),y,sans(27,500),on>0?C.paper:'#6770B4',L?'left':'right',-.3);if(on>0)tick(g,x+(L?12:-12),y-9,26,on,rgb(mixAt(HOT,j/11)),5);else{g.fillStyle='#3A4596';g.beginPath();g.arc(x+(L?12:-12),y-9,5,0,7);g.fill()}g.restore()});
  g.save();g.translate(W/2,H/2);g.scale(cz,cz);const rel=seg(t,13.1,13.34);
  for(let r=0;r<6;r++){const R=(146+r*54)*op,th=38,done=cl((t-CT(r*4))/(.0675*4)),dir=r%2?1:-1,st=dir*(2.1+r*.5);const dn=glide(cl((t-CT(r*4)+.05)/.42)),e=(st+dir*(t-11.4)*1.1)*(1-dn);const all=t>CT(r*4+3),gap=lerp(.0,.15,1)*(150/R)*1.15+.02;
    g.save();g.rotate(e-Math.PI/2);const pq=Math.max(0,t-CT(r*4+3)),pulse=1.5*Math.exp(-pq*7)*(1-Math.exp(-pq*26));
    for(let k=0;k<4;k++){const lit=t>=CT(r*4+k),la=sway(seg(t,CT(r*4+k),CT(r*4+k)+.09)),a0=gap+k*(Math.PI*2-gap*2)/4,a1=gap+(k+1)*(Math.PI*2-gap*2)/4-.035;g.strokeStyle='rgba(92,108,230,.26)';if(lit){if(la<1){g.lineWidth=th;g.lineCap='butt';g.beginPath();g.arc(0,0,R+rel*rel*r*40,a0,a1);g.stroke()}g.globalAlpha=la;g.strokeStyle=wheel(g,all?HOT:BTN,r*.9+t*.9*dir)}if(all&&pulse>.02){g.shadowColor='#FF6A7A';g.shadowBlur=60*pulse}g.lineWidth=th*(1-.0*rel);g.lineCap='butt';g.beginPath();g.arc(0,0,R+(all?pulse*10:0)+rel*rel*r*40,a0,a1);g.stroke();g.globalAlpha=1;
      if(!all){g.strokeStyle='rgba(200,210,255,.2)';g.lineWidth=2;g.beginPath();for(let m=0;m<9;m++){const a=lerp(a0,a1,(m+.5)/9);g.moveTo(Math.cos(a)*(R-th/2+4),Math.sin(a)*(R-th/2+4));g.lineTo(Math.cos(a)*(R-th/2+12),Math.sin(a)*(R-th/2+12))}g.stroke()}}
    g.restore()}
  const beat=.03*Math.sin((t-11.5)*9)**2*(1-seg(t,13,13.3)),fl=seg(t,13.24,13.78),R0=lerp(lerp(26,104,op),1500,dive(fl));
  spark(g,0,0,R0*(1+beat),fl>0?0:.45);if(fl>0){g.save();g.globalAlpha=sway(seg(fl,0,.45));g.beginPath();g.arc(0,0,R0,0,7);g.clip();g.scale(1/cz,1/cz);paint(g,'hot',-W/2,-H/2);g.restore()}if(fl<.2){g.globalAlpha=op*(1-seg(fl,0,.15));txt(g,String(hold('cn',cn)),0,10,mono(104,600),C.ink,'center',-6,'middle')}g.restore();
  if(t>13.24){g.save();g.beginPath();g.arc(W/2,H/2,R0*cz,0,7);g.clip();head(g,[{t:'Clear.',k:1,c:C.ink,at:13.3}],W/2,660,440,C.ink,t,'center',13.9);g.restore()}
}
// 7 ---- everything that used to take days
const PX=2010,PY=1170;const at=(i,j)=>[i*PX,j*PY];
const STOP=[[14.0,0,0],[14.5,1,0],[15.0,2,0],[15.5,2,1]];
const CUE=[19,20,21,SHIP];const word=(g,s,t,t0,c,kc)=>{g.save();g.beginPath();g.rect(-200,640,W+400,400);g.clip();rise(g,s,92+PAR.x,965,sans(330,600),c==='ink'?ramp(g,['#0B0E2E','#1E2FB0','#7A35E0'],92,700,1500,965):c==='lite'?ramp(g,ICE,92,700,1100,965):c,-15,t,t0-.1,360,.022,.42);g.restore()};
const PAR={x:0};const person=(g,x,y,s,c,l)=>{g.fillStyle=c;g.beginPath();g.arc(x,y,s,0,7);g.fill();txt(g,l,x,y+2,sans(s*.72,600),C.ink,'center',0,'middle')};
const P={
 '-1,0'(g){rules(g,Math.min(film(clock.T),13.88))},
 '0,0'(g,t){paint(g,'dawn');const u=io(seg(t,14.04,14.32)),y=330;const ac=(x,a,b,v)=>{g.fillStyle=C.white;g.save();g.shadowColor='rgba(38,36,130,.18)';g.shadowBlur=50;g.shadowOffsetY=20;rr(g,x,y-150,620,300,36);g.fill();g.restore();txt(g,a,x+44,y-76,sans(32,600),C.ink);txt(g,b,x+44,y-36,mono(22),C.grey);txt(g,v,x+44,y+88,sans(84,600),C.ink,'left',-3)};
   ac(110,'Your account','**** 4410',money(hold('a',lerp(50000,35600,u))));ac(1190,'Kestrel Supplies','**** 0927',money(hold('b',14400*u)));g.strokeStyle=C.line;g.lineWidth=6;g.setLineDash([2,18]);g.lineCap='round';g.beginPath();g.moveTo(760,y);g.lineTo(1160,y);g.stroke();g.setLineDash([]);word(g,'Paid.',t,14.02,'ink');g.save();g.translate(1700,870);tick(g,0,0,130,seg(t,14.2,14.36),ramp(g,HOT,-65,40,70,-50),24);g.restore()},
 '1,0'(g,t){paint(g,'night');for(let i=5;i>=0;i--){const x=1060+i*26,y=150+i*-16;g.fillStyle=i?ramp(g,[['#6E7CFF','#B04DFF'],['#5566F0','#9A3FE8'],['#4253D8','#8035CC'],['#3242B8','#642CAA'],['#263494','#4C2488']][i-1],x,y,x+700,y+470):C.paper;rr(g,x+30,y+(i?0:0)-44,240,90,18);g.fill();rr(g,x,y,700,470,24);g.fill()}
   const u=outE(seg(t,14.52,14.88)),dy=lerp(-620,-52,u);g.save();g.beginPath();g.rect(900,-900,1100,1100+80);g.clip();g.translate(1410,300+dy);g.rotate(lerp(-.3,-.03,u));g.fillStyle=C.white;rr(g,-240,-190,480,560,14);g.fill();txt(g,'Kestrel Supplies',-196,-120,sans(34,600),C.ink);txt(g,'$14,400',-196,-60,sans(48,600),C.ink);g.restore();g.fillStyle=ramp(g,['#FFFFFF','#E6EAFF','#FFDDE6'],1060,250,1760,620);rr(g,1060,250,700,370,24);g.fill();txt(g,'PO 2041',1108,350,sans(56,600),C.ink,'left',-1.5);txt(g,'Engineering / 2027 / January',1108,400,mono(25),C.grey);txt(g,'kept 7 years',1712,574,mono(25),C.grey,'right');word(g,'Filed.',t,14.52,'lite')},
 '2,0'(g,t){paint(g,'hot');const b=(t0,x,y,w,s,me,who,c)=>{const u=back(out3(seg(t,t0,t0+.34)),1.5);if(u<=0)return;g.save();g.translate(me?x+w:x,y+84);g.scale(u,u);g.translate(-(me?w:0),-84);g.fillStyle=me?ramp(g,[C.ink,'#26229A'],0,0,w,112):C.white;rr(g,0,0,w,112,40);g.fill();txt(g,s,44,70,sans(42,500),me?C.paper:C.ink,'left',-1);g.restore();if(!me)person(g,x-62,y+58,42,c,who)};
   b(15.04,760,110,800,'Priya, your laptops are approved.',1);b(15.42,300,258,420,'Already?!',0,'PN','#FFC79A');b(15.78,1030,406,530,'Finance has it too.',1);word(g,'Told.',t,15.02,C.ink)},
 '2,1'(g,t){const s=clock.T-SHIP,q=renderTruck(s);g.drawImage(q.img,0,0,W,H);
   const pill=(x,y,a,b,u,w)=>{if(u<=0)return;g.save();g.translate(x,y);g.scale(u,u);g.shadowColor='rgba(30,30,140,.28)';g.shadowBlur=36;g.shadowOffsetY=12;g.fillStyle=ramp(g,[C.ink,'#26229A'],-w/2,0,w/2,0);rr(g,-w/2,-84,w,84,42);g.fill();g.shadowColor='transparent';txt(g,a,b?-22:0,-30,sans(38,500),'#fff','center',-.8);if(b){g.strokeStyle='rgba(255,255,255,.25)';tick(g,w/2-50,-42,34,b,'#FF9A55',7)}g.restore()};
   const pop=(a,b)=>back(out3(seg(s,a,b)),1.4);pill(cl(q.from[0],210,W-210),Math.max(120,q.from[1]-14),'Kestrel Supplies',0,pop(2.7,3.1),370);pill(cl(q.pin[0],220,W-240),Math.max(120,q.pin[1]-10),'Arrives Thursday',seg(s,4.05,4.35),pop(2.5,2.9),430);
   const v=g.createLinearGradient(0,620,0,H);v.addColorStop(0,'rgba(240,236,255,0)');v.addColorStop(1,'rgba(246,240,255,.72)');g.fillStyle=v;g.fillRect(0,620,W,H-620);word(g,'Shipped.',t,15.52,'ink')},
 '0,1'(g,t){paint(g,'night');txt(g,'Budget updated',110,170,sans(64,600),C.paper,'left',-2);const u=outE(seg(t,16.1,16.8));for(let i=0;i<12;i++){const h=[300,420,360,500,460,560,520,600,640,610,690,760][i];g.fillStyle=i===11?ramp(g,[...HOT].reverse(),0,960,0,960-h*.9):ramp(g,['rgba(70,90,230,.25)','#4F63E8'].map(c=>c[0]==='#'?c:'#202A78'),0,960,0,960-h*.9);const k=outE(seg(t,16.0+i*.03,16.5+i*.03));rr(g,110+i*144,960-h*k*.9,112,h*k*.9,16);g.fill()}txt(g,money(hold('c',lerp(50000,35600,u))),1810,170,sans(64,600),ramp(g,HOT,1540,0,1810,0),'right',-2)},
 '1,1'(g,t){paint(g,'night');const T=timer(t);txt(g,T,W/2,640,mono(330,600),ramp(g,ICE,400,400,1500,640),'center',-22);txt(g,'seconds so far',W/2,780,sans(64,500),'#8F97D0','center',-1)},
 '0,2'(g,t){fill(g,ramp(g,['#FFFFFF','#EEF0FF','#FFE3E0'],0,0,W,H));txt(g,'Audit trail',110,170,sans(64,600),C.ink,'left',-2);[['0.041','Invoice read'],['0.098','Budget checked'],['0.160','24 rules passed'],['0.187','Payment sent'],['0.203','Order filed'],['0.219','Team told']].forEach((r,i)=>{const u=outE(seg(t,16.0+i*.07,16.4+i*.07)),y=330+i*122;g.globalAlpha=u;txt(g,r[0],110,y,mono(50),'#E8386F');txt(g,r[1],360,y,sans(56,500),C.ink,'left',-1.4);g.fillStyle=C.line;g.fillRect(110,y+42,1700*u,3);g.globalAlpha=1})},
 '1,2'(g,t){paint(g,'hot');txt(g,'January',110,170,sans(64,600),C.ink,'left',-2);for(let i=0;i<28;i++){const x=110+(i%7)*246,y=250+Math.floor(i/7)*196,u=outE(seg(t,15.95+i*.012,16.3+i*.012)),d=i===17;g.fillStyle=d?C.ink:'rgba(255,253,248,.28)';g.save();g.translate(x+112,y+84);g.scale(u,u);rr(g,-112,-84,224,168,26);g.fill();txt(g,String(i+1),-84,-30,sans(40,600),d?C.paper:C.ink);if(d)txt(g,'Laptops',-84,46,sans(38,600),'#FFA04A');g.restore()}},
 '2,2'(g,t){paint(g,'night');txt(g,'Waiting on you',110,170,sans(64,600),C.paper,'left',-2);const u=io(seg(t,16.5,16.9));g.save();g.beginPath();g.rect(0,260,W,720);g.clip();txt(g,'47',W/2,860-u*760,sans(700,700),'#3A4596','center',-30);txt(g,'46',W/2,860+(1-u)*760,sans(700,700),ramp(g,['#FFFFFF','#A9B8FF','#FF6A9A','#FFB347'],0,340,0,900),'center',-30);g.restore()}
};
const renderTruckHead=sh=>renderTruck(sh).head;
export function done(g,t){
  fill(g,'#050717');const T=clock.T,mv=i=>seg(T,CUE[i]-.5,CUE[i]+.32);let x=lerp(-PX,0,glide(mv(0))),y=0,z=1;for(let i=1;i<4;i++){const u=glide(mv(i));x=lerp(x,STOP[i][1]*PX,u);y=lerp(y,STOP[i][2]*PY,u)}
  const o=glide(seg(T,26.85,28.15));x=lerp(x,PX,o);y=lerp(y,PY,o);z=lerp(1,.302,o)*(1+.045*seg(t,16.6,17.7));for(let i=0;i<4;i++)z*=1-.075*Math.sin(Math.PI*mv(i))**2;
  g.save();cam(g,x+W/2,y+H/2,z);for(const k in P){const[i,j]=k.split(',').map(Number),[X,Y]=at(i,j);if(i<0&&T>19.6)continue;if(Math.abs(X-x)*z>W*1.02+2||Math.abs(Y-y)*z>H*1.05+2)continue;g.save();PAR.x=(X-x)*.16*(1-o);g.translate(X,Y);rr(g,0,0,W,H,lerp(lerp(0,46,cl((1-z)*14)),70,cl(o*3)));g.clip();const own=STOP.find(q=>q[1]===i&&q[2]===j);P[k](g,own?own[0]+clock.T-CUE[STOP.indexOf(own)]:t);g.restore()}
  // the spark is the payment, the seal, the ping and the parcel
  const K=[[13.9,760,330],[14.04,760,330],[14.3,1160,330],[14.38,1160,330],[14.58,PX+1690,330],[14.84,PX+1690,330],[15.06,2*PX+1560,112],[15.38,2*PX+1560,112]];let s,sk=1;if(t<15.38){let i=0;while(i<K.length-2&&t>K[i+1][0])i++;const u=io(seg(t,K[i][0],K[i+1][0]));s=[lerp(K[i][1],K[i+1][1],u),lerp(K[i][2],K[i+1][2],u)]}else{const sh=clock.T-SHIP,u=io(seg(t,15.38,15.66)),q=sh<4.05?(sh<.6?truckAt(Math.max(0,sh)).box:[0,0]):renderTruckHead(sh);s=[lerp(2*PX+1560,2*PX+q[0],u),lerp(112,PY+q[1],u)];sk=sh<4.05?1-seg(sh,.16,.34):back(out3(seg(sh,4.05,4.5)),1.5)*1.25}
  const onOr=Math.abs(s[0]-2*PX-1560)<330&&s[1]<200;if(onOr){g.fillStyle=C.white;g.beginPath();g.arc(s[0],s[1],44,0,7);g.fill()}if(sk>0)spark(g,s[0],s[1],(onOr?28:34)*sk,onOr?0:.5);g.restore();
}
export const timer=t=>hold('t',(.3*(t<=2.5?0:t>=18.96?1:t<8.5?lerp(0,.3,seg(t,3.2,8.5)):lerp(.3,1,seg(t,8.5,18.96)))).toFixed(3));
// 8 ---- the button comes back up
export function approved(g,t){
  const b=CARD.btn,z=CAM.s,rip=glide(seg(t,18.97,19.78));paint(g,'night');
  const ox=W/2+(b.x-CAM.x)*z,oy=H/2+(b.y-CAM.y)*z;if(rip>0){g.save();g.beginPath();g.arc(ox,oy,rip*1900,0,7);g.clip();paperGrid(g,1);g.restore();g.strokeStyle=wheel(g,HOT,-.8,ox,oy);g.globalAlpha=1-seg(t,19.1,19.5);g.lineWidth=46*(1-seg(t,19,19.5))+4;g.beginPath();g.arc(ox,oy,rip*1900,0,7);g.stroke();g.globalAlpha=1}
  g.save();cam(g,CAM.x,CAM.y,z*(1+.012*Math.exp(-Math.max(0,t-19)*8)*(t>=19?1:0)));frags(g,2.5,Math.max(0,t-19)*.85);
  if(t<19)fullCard(g,0,1,1);else{const e=doneCard(g,0,outE(seg(t,19.02,19.42)));if(t<19.34)spark(g,e[0],e[1],11,1.3);
    for(let i=0;i<14;i++){const a=i/14*6.283,u=outE(seg(t,19,19.45)),r0=lerp(60,210,u),r1=lerp(60,250,u);if(u<1){g.strokeStyle=rgb(mixAt(HOT,i/13));g.globalAlpha=1-u;g.lineWidth=6;g.lineCap='round';g.beginPath();g.moveTo(b.x+Math.cos(a)*r0*1.35,b.y+Math.sin(a)*r0*.7);g.lineTo(b.x+Math.cos(a)*r1*1.35,b.y+Math.sin(a)*r1*.7);g.stroke();g.globalAlpha=1}}}
  const lift=t>=19?0:0;cursor(g,b.x+132,b.y+8+lift,1.05+(t>=19?.1*outE(seg(t,19,19.2)):0));g.restore();
}
// 9 ---- now for everyone
const TW=840,TH=560,sd=(p,a,b)=>{const dx=b[0]-a[0],dy=b[1]-a[1],u=cl(((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy));return Math.hypot(p[0]-a[0]-dx*u,p[1]-a[1]-dy*u)};
const TK=[[-6.5,.3],[-2,5],[7.5,-5.2]];
export function wall(g,t){
  const z=CAM.s*Math.pow(.082/CAM.s,io(seg(t,19.72,20.95)))*(1-.06*seg(t,20.9,21.9)),u=seg(z,CAM.s,.1),cx=CAM.x*(1-u),cy=CAM.y*(1-u);paperGrid(g,1);
  const suck=t>21.55,cols=Math.ceil(W/TW/z/2)+1,rows=Math.ceil(H/TH/z/2)+1;g.save();cam(g,cx,cy,z);
  for(let j=-Math.min(rows,14);j<=Math.min(rows,14);j++)for(let i=-Math.min(cols,17);i<=Math.min(cols,17);i++){const me=i===0&&j===0,X=i*TW,Y=j*TH,d=Math.hypot(i,j*1.1);const nb=me?1:back(glide(seg(t,19.66+Math.min(d,5)*.045,20.16+Math.min(d,5)*.045)),.7);if(nb<=.001)continue;const f=me?1:outE(seg(t,20.45+d*.042,20.72+d*.042)),on=f>.5,inT=Math.min(sd([i*.82,j*.82],TK[0],TK[1]),sd([i*.82,j*.82],TK[1],TK[2]))<1.05;
    const q=seg(t,21.5+d*.018,22.02+d*.018);if(q>=1)continue;const e=in3(q),sh=1-outE(seg(q,0,.45))*.9,ang=e*1.6;let x=X*(1-e),y=Y*(1-e);[x,y]=[x*Math.cos(ang)-y*Math.sin(ang),x*Math.sin(ang)+y*Math.cos(ang)];
    const sx=me?1:Math.abs(Math.cos(Math.PI*f));g.save();g.translate(x,y);g.scale(Math.max(.02,sx)*sh*nb,sh*nb);
    if(q>.02||(on&&!me)||(me&&z<.16&&t>20.5)){const hu=cl((i*.82+7)/15),hc=mixAt(HOT,1-hu),dc=mixAt(['#0E1440',...DEEP],cl(.5+(i*.035-j*.05))*.62);g.fillStyle=rgb(inT?hc:dc.map((v,k)=>lerp(v,hc[k],seg(q,.05,.3))));rr(g,-380,-240,760,480,lerp(60,240,seg(q,0,.4)));g.fill();if(q<.25&&z>.05){tick(g,0,0,210,1,inT?'#FFFFFF':'rgba(170,185,255,.28)',46)}}else{const id=me?0:Math.abs(i*3+j*5+i*j)%REQ.length;mini(g,id,me,z)}g.restore()}
  if(t<20.15&&z>.5){const b=CARD.btn;g.save();g.globalAlpha=1-seg(t,19.9,20.1);cursor(g,b.x+132+300*in3(seg(t,19.75,20.1)),b.y+8+200*in3(seg(t,19.75,20.1)),1.15);g.restore()}
  g.restore();if(t>21.5){const q=seg(t,21.55,22.3);spark(g,W/2,H/2,(lerp(0,46,outE(q)))*(1-glide(seg(t,22.02,22.3))),.9*q)}
}
// 10 ---- the closing line, as type that behaves like what it says
const L0=MAP.find(m=>m[0]===22.3)[1];
const glyphs=(g,str,font,ls)=>[...str].map((c,i)=>({c,x:i?width(g,str.slice(0,i+1),font,ls)-width(g,c,font,ls):0,w:width(g,c,font,0)}));
// centre of the widest solid run in the middle of a glyph, relative to its origin
let stem;const stemOf=(font,q)=>{if(stem)return stem;const[c,g]=canvas(600,700);txt(g,q.c,100,600,font,'#000','left',0);const y=420,d=g.getImageData(0,y,600,1).data;let a=-1,best=[0,0];for(let x=0;x<600;x++){const on=d[x*4+3]>200;if(on&&a<0)a=x;if(!on&&a>=0){if(x-a>best[1]-best[0])best=[a,x];a=-1}}return stem=[(best[0]+best[1])/2-100,y-600]};
const spring=(x,f=15,d=7)=>{f*=.78;return x<=0?0:1-Math.exp(-d*x)*(Math.cos(f*x)+d/f*Math.sin(f*x))};const inB=q=>{q=cl(q);return 2.1*q*q*q-1.1*q*q};
// letters stand up off the baseline, stretch, and settle
const stand=(g,str,x,y,font,fillc,ls,s,at,st=.045,out=99)=>glyphs(g,str,font,ls).forEach((q,i)=>{const k=s-at-i*st;if(k<=0)return;const o=seg(s,out+i*.022,out+i*.022+.34),u=spring(k,17,8.5)*(1-glide(o));if(o>=1)return;g.save();g.translate(x+q.x+q.w/2,y);g.transform(1,0,(1-u)*.55,1,0,0);g.scale(1+(1-u)*.22,Math.max(.01,u));g.translate(-(x+q.x+q.w/2),-y);txt(g,q.c,x+q.x,y,font,fillc,'left',0);g.restore()});
export function line(g,t){
  const s=clock.T-L0,INK=['#0B0E2E','#1E2FB0','#6A32D8'];paperGrid(g,1);
  const f1=sans(250,600),l1=-11,fo=serif(470),f2=sans(278,600),l2=-12,fr=serif(770),OUT=1.72;
  const wy=width(g,'You',f1,l1),wc=width(g,'clicked',f1,l1),pad=64,tot=wy+62+wc+pad*2,x0=W/2-tot/2,bx=x0+wy+62,bw=wc+pad*2;
  const wr=width(g,'rest',fr,-6),dr=46,wR=wr+32+dr*2,xr=W/2-wR/2,yr=962,dot=[xr+wr+32+dr,yr-dr+2];
  // final push: the camera goes straight through the stem of the t
  const tq=glyphs(g,'rest',fr,-6)[3],st=stemOf(fr,tq),dv=[xr+tq.x+st[0],yr+st[1]];
  const z=seg(s,3.57,4.92),ze=dive(z),zs=Math.pow(95,ze),zp=glide(cl(z*1.75)),zx=lerp(W/2,dv[0],zp),zy=lerp(H/2,dv[1],zp);
  g.save();g.translate(W/2,H/2);g.scale(zs,zs);g.translate(-zx,-zy);
  // first thought. It folds away before the second one starts
  g.save();
  stand(g,'You',x0,420,f1,ramp(g,INK,x0,0,x0+wy*1.5,0),l1,s,.02,.045,OUT);
  const bk=s-.22;if(bk>0){const pop=spring(bk,16,8),pr=io(seg(s,.62,.76))*(1-.55*io(seg(s,.80,1.02))),dy=pr*26,sh=1-.02*pr;g.save();g.translate(bx+bw/2,338);const go=seg(s,OUT+.04,OUT+.5);g.scale(pop*sh*(1-glide(seg(go,.2,1))*.35),Math.max(.001,pop*sh*(1-glide(go))));g.translate(-bx-bw/2,-338);if(go<1){
    g.save();g.shadowColor=`rgba(190,40,140,${.42-.25*pr})`;g.shadowBlur=70-40*pr;g.shadowOffsetY=42-28*pr;g.fillStyle=ramp(g,['#C23A22','#B41F52','#7A1FA0'],bx,0,bx+bw,0);rr(g,bx,206+34,bw,264,80);g.fill();g.restore();
    g.fillStyle=ramp(g,BTN,bx,206,bx+bw,470);rr(g,bx,206+dy,bw,264,80);g.fill();const hi=g.createLinearGradient(0,206+dy,0,330+dy);hi.addColorStop(0,'rgba(255,255,255,.30)');hi.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=hi;rr(g,bx+10,214+dy,bw-20,120,70);g.fill();
    stand(g,'clicked',bx+pad,420+dy,f1,'#FFFFFF',l1,s,.28,.03)}g.restore()}
  // once. each letter falls and bounces
  {const ls=-6,wo=width(g,'once.',fo,ls),ox=W/2-wo/2;glyphs(g,'once.',fo,ls).forEach((q,i)=>{const k=s-.66-i*.06;if(k<=0)return;const sp=spring(k,11,8.5),bn=-(1-sp)*1000,sq=0,cx=ox+q.x+q.w/2,e=cl((s-OUT-.02-i*.03)/.56),fall=inB(e)*760;if(e>=1)return;g.save();g.translate(cx+e*e*(i-2)*90,880+bn+fall);g.rotate((i%2?.3:-.3)*(1-sp)+e*e*(i-2)*.5);g.scale(1+sq,1-sq);g.translate(-cx,-880);txt(g,q.c,ox+q.x,880,fo,ramp(g,DAY,ox,0,ox+wo,0),'left',0);g.restore()})}
  g.restore();
  // second thought
  const wn=width(g,'Nodd did the',f2,l2),xn=W/2-wn/2;stand(g,'Nodd did the',xn,395,f2,ramp(g,INK,xn,0,xn+wn,0),l2,s,2.16,.03);
  // rest. swings in heavy and comes to rest
  glyphs(g,'rest',fr,-6).forEach((q,i)=>{const k=s-2.58-i*.07;if(k<=0)return;const u=spring(k,13,7.5),sw=Math.exp(-k*4.2)*Math.sin(k*13+i*.5)*.24,cx=xr+q.x+q.w/2;g.save();g.translate(cx,yr+(1-u)*260);g.rotate(sw);g.scale(Math.max(.01,u),Math.max(.01,u));g.translate(-cx,-yr);txt(g,q.c,xr+q.x,yr,fr,ze>.3?ramp(g,DAY.map((c,n)=>rgb(mixAt([c,'#7A2BE0','#15123F'],seg(ze,.3,.8)))),xr,0,xr+wR,0):ramp(g,DAY,xr,0,xr+wR,0),'left',0);g.restore()});
  const k=s-2.86;if(k>0){const bn=-(1-spring(k,11,8.5))*900,sq=0;g.save();g.translate(dot[0],yr+2+bn);g.scale(1+sq,1-sq);g.fillStyle='#FF5A36';g.beginPath();g.arc(0,-dr,dr,0,7);g.fill();g.restore()}
  g.restore();
  if(ze>.8){g.save();g.globalAlpha=sway(seg(ze,.8,.95));paint(g,'night');g.restore()}
}
// 11 ---- Nodd
export function logo(g,t){
  const fl=outE(seg(t,24.82,25.4));paint(g,'night');
  const q=g.createRadialGradient(W/2,480,50,W/2,480,1000);q.addColorStop(0,`rgba(255,80,110,${.26*fl})`);q.addColorStop(.45,`rgba(140,60,255,${.10*fl})`);q.addColorStop(1,'rgba(90,60,255,0)');g.fillStyle=q;g.fillRect(0,0,W,H);
  const S=360,f=sans(S,600),ls=-14,x=['N','o','d','d'],w=x.map(c=>width(g,c,f,0)+ls),tot=w.reduce((a,b)=>a+b,0)-ls,y=590,z=1+.02*seg(t,25,28);
  g.save();g.translate(W/2,H/2);g.scale(z,z);g.translate(-W/2,-H/2);
  // one nod: down, up, settle
  const nod=.0+(t>25.02?Math.sin(seg(t,25.15,25.8)*Math.PI)**2+Math.sin(seg(t,26.5,27)*Math.PI)**2*.45:0);let cx=W/2-tot/2;
  x.forEach((c,i)=>{const u=outE(seg(t,24.83+i*.055,25.3+i*.055));if(i===1){const ox=cx+w[1]/2-ls/2,oy=y-S*.262;g.save();g.translate(0,nod*34);g.globalAlpha=seg(u,0,.4);g.translate(ox,oy);g.scale(1,1-.10*nod);g.rotate(nod*.16);g.scale(lerp(.3,1,u),lerp(.3,1,u));txt(g,'o',0,S*.262,f,ramp(g,ICE,-110,-110,130,130),'center',0);g.restore();const r=S*.083*back(out3(seg(t,25.0,25.4)),2);if(r>0)spark(g,ox,oy+nod*58,r,.5)}
    else{g.save();g.beginPath();g.rect(cx-40,y-S*.85,w[i]+80,S*.95);g.clip();txt(g,c,cx,y+(1-u)*S,f,ramp(g,ICE,cx,y-S*.7,cx+w[i],y+40));g.restore()}cx+=w[i]});
  head(g,[{t:'Work',at:25.72},{t:'moves',at:25.9},{t:'when',at:26.25},{t:'you',at:26.38},{t:'nod.',k:1,at:26.55}],W/2,770,74,C.paper,t,'center');g.restore();
  const e=seg(t,26.6,27.0);g.globalAlpha=e;txt(g,'0.300 s',W/2,980,mono(28),'#8F97D0','center');g.globalAlpha=1;
}
