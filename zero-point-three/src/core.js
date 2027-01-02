// Shared helpers: time, easing, type, the spark and the request card.
export const W=1920,H=1080;
export const C={paper:'#F4F1EA',ink:'#0E0F12',or:'#FF5A1F',white:'#FFFDF8',grey:'#77736A',line:'#DDD8CC',ink2:'#1B1D22',ink3:'#2A2D34'};
export const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const lerp=(a,b,u)=>a+(b-a)*u;
export const seg=(t,a,b)=>cl((t-a)/(b-a));
export const outE=u=>u>=1?1:1-Math.pow(2,-10*u);
export const out3=u=>1-Math.pow(1-u,3);
export const in3=u=>u*u*u;
export const io=u=>u<.5?4*u*u*u:1-Math.pow(-2*u+2,3)/2;
export const io5=u=>u<.5?16*u**5:1-Math.pow(-2*u+2,5)/2;
export const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
export const canvas=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return[c,c.getContext('2d')]};
export const sans=(s,w=600)=>`${w} ${s}px Geist`;
export const mono=(s,w=500)=>`${w} ${s}px GeistMono`;
export const serif=s=>`italic 400 ${s}px Serif`;
export const rr=(g,x,y,w,h,r)=>{g.beginPath();g.roundRect(x,y,w,h,Math.max(0,Math.min(r,w/2,h/2)))};
// counters step once per frame, so motion blur never averages two different numbers
const held=new Map();export const newFrame=()=>held.clear(),hold=(k,v)=>held.has(k)?held.get(k):(held.set(k,v),v);
export const money=n=>'$'+Math.round(n).toLocaleString('en-US');
export function txt(g,s,x,y,font,color,align='left',ls=0,base='alphabetic'){g.font=font;g.fillStyle=color;g.textAlign=align;g.textBaseline=base;g.letterSpacing=ls+'px';g.fillText(s,x,y);g.letterSpacing='0px'}
export function width(g,s,font,ls=0){g.font=font;g.letterSpacing=ls+'px';const w=g.measureText(s).width;g.letterSpacing='0px';return w}
export function spark(g,x,y,r,glow=1){
  if(glow>0){const R=r*7,q=g.createRadialGradient(x,y,r*.6,x,y,R);q.addColorStop(0,`rgba(255,110,40,${.55*glow})`);q.addColorStop(.12,`rgba(255,96,34,${.34*glow})`);q.addColorStop(.3,`rgba(255,90,31,${.15*glow})`);q.addColorStop(.55,`rgba(255,90,31,${.045*glow})`);q.addColorStop(.8,`rgba(255,90,31,${.008*glow})`);q.addColorStop(1,'rgba(255,90,31,0)');g.fillStyle=q;g.beginPath();g.arc(x,y,R,0,7);g.fill()}
  g.fillStyle=C.or;g.beginPath();g.arc(x,y,r,0,7);g.fill();
}
// Headline built word by word. k=key word (serif italic, orange).
export function head(g,parts,x,y,size,color,t,align='left',out=99){
  const ls=-size*.035,sp=size*.24;
  const m=parts.map(p=>{const f=p.k?serif(size*1.14):sans(size,600);return{...p,f,w:width(g,p.t,f,p.k?-size*.015:ls)}});
  const tot=m.reduce((a,p)=>a+p.w,0)+sp*(m.length-1);
  let cx=align==='center'?x-tot/2:align==='right'?x-tot:x;const pos=[];
  for(const p of m){const u=outE(seg(t,p.at,p.at+.5)),o=in3(seg(t,out,out+.22));pos.push([cx,p.w]);
    if(u>0&&o<1){g.save();g.beginPath();g.rect(cx-size*.15,y-size*1.02,p.w+size*.34,size*1.36);g.clip();
      txt(g,p.t,cx,y+(1-u)*size*1.25-o*size*1.35,p.f,p.k?(p.c||C.or):color,'left',p.k?-size*.015:ls);g.restore()}
    cx+=p.w+sp}
  return pos;
}
// ---- request card. Local space centred on 0,0
export const CARD={w:760,h:480,r:34,btn:{x:164,y:158,w:360,h:92,r:28},label:44};
export const REQ=[['Priya Nair','Engineering','12 laptops','Kestrel Supplies','$14,400'],['Tom Alvarez','Marketing','Trade show booth','Orbit Events','$8,250'],['Mina Park','Design','Studio licences','Framewell','$3,120'],['Leo Grant','Sales','Flights to Lisbon','Airline','$1,940'],['Sara Holt','Legal','Contract review','Hale & Moor','$6,700'],['Dev Rao','Support','Headsets x 20','Kestrel Supplies','$2,380'],['Ana Costa','People','Team training','Northlight','$4,500'],['Ben Cho','Finance','Audit software','Ledgerly','$11,200'],['Ivy Wren','Product','User research','Fieldnote','$5,600']];
const AV=['#E8C9A8','#B9C7B4','#D8B7B0','#B7BFD0','#D9CFAE','#C7B8CC'];
export function cardBase(g,sh=1){const{w,h,r}=CARD;if(sh){g.save();g.shadowColor=`rgba(40,30,10,${.22*sh})`;g.shadowBlur=70;g.shadowOffsetY=34;g.fillStyle=C.white;rr(g,-w/2,-h/2,w,h,r);g.fill();g.restore()}
  g.fillStyle=C.white;rr(g,-w/2,-h/2,w,h,r);g.fill();g.strokeStyle='rgba(14,15,18,.08)';g.lineWidth=2;g.stroke()}
export function cardText(g,i=0){const q=REQ[i%REQ.length];
  g.fillStyle=AV[i%AV.length];g.beginPath();g.arc(-306,-166,36,0,7);g.fill();txt(g,q[0].split(' ').map(s=>s[0]).join(''),-306,-164,sans(26,600),C.ink,'center',0,'middle');
  txt(g,q[0],-252,-174,sans(30,600),C.ink,'left',-.6);txt(g,q[1],-252,-140,sans(24,500),C.grey);
  txt(g,'Needs approval',340,-158,mono(21),C.grey,'right');
  txt(g,q[2],-340,-52,sans(36,500),C.ink,'left',-.8);txt(g,q[3],-340,-12,sans(25,500),C.grey);
  g.fillStyle=C.line;g.fillRect(-340,84,680,2);txt(g,'Decline',-340,172,sans(34,500),C.grey)}
export function cardAmount(g,i=0){txt(g,REQ[i%REQ.length][4],344,2,sans(92,600),C.ink,'right',-4)}
export function cardBtn(g,done=0,press=0){const b=CARD.btn;g.fillStyle=done?C.ink:C.or;const k=1-press*.05;rr(g,b.x-b.w/2*k,b.y-b.h/2*k,b.w*k,b.h*k,b.r);g.fill()}
export function cardLabel(g,press=0){const b=CARD.btn,k=1-press*.05;g.save();g.translate(b.x,b.y);g.scale(k,k);txt(g,'Approve',0,15,sans(CARD.label,600),C.white,'center');g.restore()}
export function tick(g,x,y,s,u,color,lw){const p=[[-.5,.02],[-.14,.38],[.52,-.36]],a=Math.hypot(.36,.36),b=Math.hypot(.66,.74),T=a+b,d=u*T;if(u<=0)return[x+p[0][0]*s,y+p[0][1]*s];
  const P=d<a?[lerp(p[0][0],p[1][0],d/a),lerp(p[0][1],p[1][1],d/a)]:[lerp(p[1][0],p[2][0],(d-a)/b),lerp(p[1][1],p[2][1],(d-a)/b)];
  g.strokeStyle=color;g.lineWidth=lw;g.lineCap=g.lineJoin='round';g.beginPath();g.moveTo(x+p[0][0]*s,y+p[0][1]*s);if(d>a)g.lineTo(x+p[1][0]*s,y+p[1][1]*s);g.lineTo(x+P[0]*s,y+P[1]*s);g.stroke();return[x+P[0]*s,y+P[1]*s]}
export function fullCard(g,i=0,sh=1,press=0){cardBase(g,sh);cardText(g,i);cardAmount(g,i);cardBtn(g,0,press);cardLabel(g,press)}
export function doneCard(g,i=0,u=1){cardBase(g,1);cardText(g,i);cardAmount(g,i);cardBtn(g,1);const b=CARD.btn;const e=tick(g,b.x-112,b.y,40,cl(u),C.or,8);if(u>.35){g.save();g.globalAlpha*=seg(u,.35,1);txt(g,'Approved',b.x+30,b.y+14,sans(40,600),C.white,'center');g.restore()}return e}
export function cursor(g,x,y,s=1){g.save();g.translate(x,y);g.scale(s,s);g.shadowColor='rgba(0,0,0,.35)';g.shadowBlur=14;g.shadowOffsetY=6;g.beginPath();g.moveTo(0,0);g.lineTo(0,46);g.lineTo(11,36);g.lineTo(19,54);g.lineTo(28,50);g.lineTo(20,33);g.lineTo(35,33);g.closePath();g.fillStyle=C.ink;g.fill();g.shadowColor='transparent';g.lineWidth=3.2;g.strokeStyle='#fff';g.lineJoin='round';g.stroke();g.restore()}
// ---- the number that shatters. Fragments are shared by the 2D and 3D shots.
export const NUM={w:1400,h:800,c:100,t0:1.5,cv:null,fr:[]};
export function initNum(){const[c,g]=canvas(NUM.w,NUM.h);txt(g,'47',NUM.w/2,NUM.h/2+270,sans(780,700),C.ink,'center',-40);NUM.cv=c;
  const r=rng(7),d=g.getImageData(0,0,NUM.w,NUM.h).data,s=NUM.c;
  for(let y=0;y<NUM.h/s;y++)for(let x=0;x<NUM.w/s;x++){let n=0;for(let j=5;j<s;j+=10)for(let i=5;i<s;i+=10)if(d[((y*s+j)*NUM.w+x*s+i)*4+3]>128)n++;if(n<6)continue;
    const px=(x+.5)*s-NUM.w/2,py=(y+.5)*s-NUM.h/2,a=Math.atan2(py,px*.8)+(r()-.5)*.7,R=1+r()*.55;
    NUM.fr.push({x:x*s,y:y*s,px,py,tx:Math.cos(a)*760*R,ty:Math.sin(a)*470*R,rot:(r()-.5)*5,z:r()*2-1.35,g:r()})}}
export const fragAt=(f,t)=>{const u=t<NUM.t0?0:1-Math.exp(-(t-NUM.t0)*4.6);return[lerp(f.px,f.tx,u),lerp(f.py,f.ty,u)-20,f.rot*u]};
// camera used by the 2D card shots; the 3D shots start and end on exactly this framing
export const CAM={s:1.15,x:40,y:30};
