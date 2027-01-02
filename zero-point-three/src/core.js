// Shared helpers: time, easing, type, the spark and the request card.
export const W=1920,H=1080;
export const C={paper:'#F5F3FC',ink:'#0B0E2E',or:'#FF5660',white:'#FFFFFF',grey:'#6A6F98',line:'#DADCF0',ink2:'#151A4A',ink3:'#27307A',mute:'#8F97D0'};
export const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const lerp=(a,b,u)=>a+(b-a)*u;
export const seg=(t,a,b)=>cl((t-a)/(b-a));
// cubic-bezier timing, as in any motion tool. No move in the film starts or stops at speed.
const bz=(a,b,c,d)=>{const N=400,t=new Float64Array(N+1);let j=0;const X=s=>3*(1-s)*(1-s)*s*a+3*(1-s)*s*s*c+s**3,Y=s=>3*(1-s)*(1-s)*s*b+3*(1-s)*s*s*d+s**3;for(let i=0;i<=N;i++){const x=i/N;let lo=0,hi=1;for(let k=0;k<30;k++){const m=(lo+hi)/2;X(m)<x?lo=m:hi=m}t[i]=Y((lo+hi)/2)}return u=>{if(u<=0)return 0;if(u>=1)return 1;const v=u*N,i=Math.floor(v);return t[i]+(t[i+1]-t[i])*(v-i)}};
export const outE=bz(.26,0,.1,1),glide=bz(.45,0,.3,1),sway=bz(.42,0,.5,1),dive=bz(.6,0,.24,1);
export const out3=bz(.28,0,.36,1);
export const in3=u=>u*u*u;
export const io=bz(.5,0,.28,1);
export const io5=u=>u<.5?16*u**5:1-Math.pow(-2*u+2,5)/2;
export const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
export const canvas=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return[c,c.getContext('2d')]};
export const sans=(s,w=600)=>`${w} ${s}px Geist`;
export const mono=(s,w=500)=>`${w} ${s}px GeistMono`;
export const serif=s=>`italic 400 ${s}px Serif`;
export const rr=(g,x,y,w,h,r)=>{g.beginPath();g.roundRect(x,y,w,h,Math.max(0,Math.min(r,w/2,h/2)))};
// counters step once per frame, so motion blur never averages two different numbers
const held=new Map();export const clock={t:0,T:0};export const newFrame=t=>{held.clear();clock.t=t},hold=(k,v)=>held.has(k)?held.get(k):(held.set(k,v),v);
export const money=n=>'$'+Math.round(n).toLocaleString('en-US');
export function txt(g,s,x,y,font,color,align='left',ls=0,base='alphabetic'){g.font=font;g.fillStyle=color;g.textAlign=align;g.textBaseline=base;g.letterSpacing=ls+'px';g.fillText(s,x,y);g.letterSpacing='0px'}
export function width(g,s,font,ls=0){g.font=font;g.letterSpacing=ls+'px';const w=g.measureText(s).width;g.letterSpacing='0px';return w}
// ---- colour. One click goes from night to daybreak: cobalt dark, dawn light, and a hot spectrum for the spark.
const hex=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));
export const HOT=['#FFB347','#FF7045','#FF3F7A','#9A45FF'],BTN=['#FF7A3D','#FF4468','#C23BE8'],ICE=['#FFFFFF','#C9D8FF','#A9A2FF'],DEEP=['#1A2A9C','#3A22A8','#6A2BC4'];
export const mixAt=(a,u)=>{const v=cl(u)*(a.length-1),i=Math.min(a.length-2,Math.floor(v)),p=hex(a[i]),q=hex(a[i+1]);return p.map((x,k)=>Math.round(lerp(x,q[k],v-i)))};
export const rgb=(c,a=1)=>`rgba(${c[0]},${c[1]},${c[2]},${a})`;
export const ramp=(g,a,x0,y0,x1,y1,al=1)=>{const q=g.createLinearGradient(x0,y0,x1,y1);a.forEach((c,i)=>q.addColorStop(i/(a.length-1),al<1?rgb(hex(c),al):c));return q};
export const wheel=(g,a,ang=0,x=0,y=0)=>{const q=g.createConicGradient(ang,x,y),l=[...a,...a.slice(0,-1).reverse()];l.forEach((c,i)=>q.addColorStop(i/(l.length-1),c));return q};
// slow mesh gradients, drawn small and scaled up. [x, y, radius, colour, alpha, drift, phase]
const MESH={
  dawn:['#F1F0FF',[[.06,.02,.75,'#C9DCFF',1,.07,0],[.98,.08,.62,'#FFD3DF',.95,.08,2],[.9,1.02,.75,'#FFDDBF',1,.07,4],[.1,1.02,.6,'#DCCBFF',.9,.08,1],[.5,.5,.42,'#FFFFFF',.85,.04,3]]],
  night:['#080B26',[[.86,.02,.72,'#2340DC',.62,.10,0],[.04,.98,.66,'#5A20C8',.58,.10,2],[.72,1.08,.5,'#E0337E',.36,.12,4],[.16,0,.42,'#0F5FB8',.34,.09,1],[.46,.5,.4,'#070A22',.72,.05,3]]],
  hot:['#FF5F57',[[.04,.04,.72,'#FFBE4D',1,.06,0],[.98,.2,.6,'#FF3D86',.95,.07,2],[.92,1.04,.66,'#9B45FF',.95,.07,4],[.16,1.06,.55,'#FF7A3A',.9,.07,1],[.5,.44,.34,'#FF7E5E',.55,.05,3]]]};
export function mesh(name,t){const[c,g]=canvas(384,216),[b,l]=MESH[name];g.fillStyle=b;g.fillRect(0,0,384,216);for(const[x,y,r,k,a,d,p]of l){const X=(x+Math.sin(t*.55+p)*d)*384,Y=(y+Math.cos(t*.47+p*1.7)*d*1.2)*216,R=r*384,q=g.createRadialGradient(X,Y,0,X,Y,R),h=hex(k);for(let i=0;i<=8;i++){const u=i/8;q.addColorStop(u,rgb(h,a*Math.pow(1-u*u,2)))}g.fillStyle=q;g.fillRect(0,0,384,216)}return c}
export function paint(g,name,x=0,y=0,w=W,h=H){const c=hold('m'+name,held.get('m'+name)||mesh(name,clock.t));g.imageSmoothingEnabled=true;g.imageSmoothingQuality='high';g.drawImage(c,x,y,w,h)}
export const back=(u,k=1.4)=>u<=0?0:u>=1?1:1+(k+1)*Math.pow(u-1,3)+k*Math.pow(u-1,2);
export function spark(g,x,y,r,glow=1){
  if(glow>0){const R=r*8,q=g.createRadialGradient(x,y,r*.6,x,y,R);[[0,[255,170,80],.6],[.1,[255,110,70],.38],[.25,[255,70,110],.2],[.45,[220,60,190],.085],[.7,[130,70,255],.025],[1,[90,70,255],0]].forEach(([p,c,a])=>q.addColorStop(p,rgb(c,Math.min(1,a*glow))));g.fillStyle=q;g.beginPath();g.arc(x,y,R,0,7);g.fill()}
  const b=g.createRadialGradient(x-r*.34,y-r*.4,0,x-r*.1,y-r*.1,r*1.18);b.addColorStop(0,'#FFE7AE');b.addColorStop(.3,'#FFA64A');b.addColorStop(.66,'#FF4F62');b.addColorStop(1,'#D62FB4');g.fillStyle=b;g.beginPath();g.arc(x,y,r,0,7);g.fill();
}
// letters rise one after another behind a mask
export function rise(g,s,x,y,font,color,ls,t,at,drop,st=.016,dur=.5){for(let i=0;i<s.length;i++){const u=back(out3(seg(t,at+i*st,at+i*st+dur)),.9);if(u<=0)continue;const X=x+(i?width(g,s.slice(0,i+1),font,ls)-width(g,s[i],font,ls):0);g.save();g.translate(X,y+(1-u)*drop);g.rotate((1-u)*.10);g.translate(-X,-y);txt(g,s[i],X,y,font,color,'left',ls);g.restore()}}
// Headline built letter by letter. k=key word (serif italic, hot gradient).
export function head(g,parts,x,y,size,color,t,align='left',out=99){
  const ls=-size*.035,sp=size*.24;
  const m=parts.map(p=>{const f=p.k?serif(size*1.14):sans(size,600);return{...p,f,w:width(g,p.t,f,p.k?-size*.015:ls)}});
  const tot=m.reduce((a,p)=>a+p.w,0)+sp*(m.length-1);
  let cx=align==='center'?x-tot/2:align==='right'?x-tot:x;const pos=[];
  for(const p of m){const o=in3(seg(t,out,out+.22));pos.push([cx,p.w]);
    if(t>p.at&&o<1){g.save();g.beginPath();g.rect(cx-size*.15,y-size*1.02,p.w+size*.34,size*1.36);g.clip();
      rise(g,p.t,cx,y-o*size*1.35,p.f,p.k?(p.c||ramp(g,p.a||['#FFB347','#FF7045','#FF4F8A','#E070FF'],cx,y,cx+p.w*1.05,y-size*.5)):color,p.k?-size*.015:ls,t,p.at,size*1.25);g.restore()}
    cx+=p.w+sp}
  return pos;
}
// ---- request card. Local space centred on 0,0
export const CARD={w:760,h:480,r:34,btn:{x:164,y:158,w:360,h:92,r:28},label:44};
export const REQ=[['Priya Nair','Engineering','12 laptops','Kestrel Supplies','$14,400'],['Tom Alvarez','Marketing','Trade show booth','Orbit Events','$8,250'],['Mina Park','Design','Studio licences','Framewell','$3,120'],['Leo Grant','Sales','Flights to Lisbon','Airline','$1,940'],['Sara Holt','Legal','Contract review','Hale & Moor','$6,700'],['Dev Rao','Support','Headsets x 20','Kestrel Supplies','$2,380'],['Ana Costa','People','Team training','Northlight','$4,500'],['Ben Cho','Finance','Audit software','Ledgerly','$11,200'],['Ivy Wren','Product','User research','Fieldnote','$5,600']];
const AV=['#FFC79A','#A9E2D6','#FFB3C6','#A9C0FF','#FFE09A','#D3B6FF'];
export function cardBase(g,sh=1){const{w,h,r}=CARD;if(sh){g.save();g.shadowColor=`rgba(38,36,130,${.24*sh})`;g.shadowBlur=70;g.shadowOffsetY=34;g.fillStyle=C.white;rr(g,-w/2,-h/2,w,h,r);g.fill();g.restore()}
  g.fillStyle=C.white;rr(g,-w/2,-h/2,w,h,r);g.fill();g.strokeStyle='rgba(30,34,120,.08)';g.lineWidth=2;g.stroke()}
export function cardText(g,i=0){const q=REQ[i%REQ.length];
  g.fillStyle=AV[i%AV.length];g.beginPath();g.arc(-306,-166,36,0,7);g.fill();txt(g,q[0].split(' ').map(s=>s[0]).join(''),-306,-164,sans(26,600),C.ink,'center',0,'middle');
  txt(g,q[0],-252,-174,sans(30,600),C.ink,'left',-.6);txt(g,q[1],-252,-140,sans(24,500),C.grey);
  txt(g,'Needs approval',340,-158,mono(21),C.grey,'right');
  txt(g,q[2],-340,-52,sans(36,500),C.ink,'left',-.8);txt(g,q[3],-340,-12,sans(25,500),C.grey);
  g.fillStyle=C.line;g.fillRect(-340,84,680,2);txt(g,'Decline',-340,172,sans(34,500),C.grey)}
export function cardAmount(g,i=0){txt(g,REQ[i%REQ.length][4],344,2,sans(92,600),C.ink,'right',-4)}
export function cardBtn(g,done=0,press=0){const b=CARD.btn;const k=1-press*.05;g.fillStyle=ramp(g,done?[C.ink,'#202C8C']:BTN,b.x-b.w/2,b.y-b.h/2,b.x+b.w/2,b.y+b.h/2);rr(g,b.x-b.w/2*k,b.y-b.h/2*k,b.w*k,b.h*k,b.r);g.fill()}
export function cardLabel(g,press=0){const b=CARD.btn,k=1-press*.05;g.save();g.translate(b.x,b.y);g.scale(k,k);txt(g,'Approve',0,15,sans(CARD.label,600),C.white,'center');g.restore()}
export function tick(g,x,y,s,u,color,lw){const p=[[-.5,.02],[-.14,.38],[.52,-.36]],a=Math.hypot(.36,.36),b=Math.hypot(.66,.74),T=a+b,d=u*T;if(u<=0)return[x+p[0][0]*s,y+p[0][1]*s];
  const P=d<a?[lerp(p[0][0],p[1][0],d/a),lerp(p[0][1],p[1][1],d/a)]:[lerp(p[1][0],p[2][0],(d-a)/b),lerp(p[1][1],p[2][1],(d-a)/b)];
  g.strokeStyle=color;g.lineWidth=lw;g.lineCap=g.lineJoin='round';g.beginPath();g.moveTo(x+p[0][0]*s,y+p[0][1]*s);if(d>a)g.lineTo(x+p[1][0]*s,y+p[1][1]*s);g.lineTo(x+P[0]*s,y+P[1]*s);g.stroke();return[x+P[0]*s,y+P[1]*s]}
export function fullCard(g,i=0,sh=1,press=0){cardBase(g,sh);cardText(g,i);cardAmount(g,i);cardBtn(g,0,press);cardLabel(g,press)}
export function doneCard(g,i=0,u=1){cardBase(g,1);cardText(g,i);cardAmount(g,i);cardBtn(g,1);const b=CARD.btn;const e=tick(g,b.x-112,b.y,40,cl(u),'#FF7A55',8);if(u>.35){g.save();g.globalAlpha*=seg(u,.35,1);txt(g,'Approved',b.x+30,b.y+14,sans(40,600),C.white,'center');g.restore()}return e}
export function cursor(g,x,y,s=1){g.save();g.translate(x,y);g.scale(s,s);g.shadowColor='rgba(0,0,0,.35)';g.shadowBlur=14;g.shadowOffsetY=6;g.beginPath();g.moveTo(0,0);g.lineTo(0,46);g.lineTo(11,36);g.lineTo(19,54);g.lineTo(28,50);g.lineTo(20,33);g.lineTo(35,33);g.closePath();g.fillStyle=C.ink;g.fill();g.shadowColor='transparent';g.lineWidth=3.2;g.strokeStyle='#fff';g.lineJoin='round';g.stroke();g.restore()}
// ---- the number that shatters. Fragments are shared by the 2D and 3D shots.
export const NUM={w:1400,h:800,c:100,t0:1.5,cv:null,fr:[]};
export const numFill=(g,y=0)=>ramp(g,['#0B0E2E','#1C2BA8','#7A35E0','#FF4B7C','#FFA04A'],-0,y-330,0,y+300);
export function initNum(){const[c,g]=canvas(NUM.w,NUM.h);txt(g,'47',NUM.w/2,NUM.h/2+270,sans(780,700),numFill(g,NUM.h/2+20),'center',-40);NUM.cv=c;
  const r=rng(7),d=g.getImageData(0,0,NUM.w,NUM.h).data,s=NUM.c;
  for(let y=0;y<NUM.h/s;y++)for(let x=0;x<NUM.w/s;x++){let n=0;for(let j=5;j<s;j+=10)for(let i=5;i<s;i+=10)if(d[((y*s+j)*NUM.w+x*s+i)*4+3]>128)n++;if(n<6)continue;
    const px=(x+.5)*s-NUM.w/2,py=(y+.5)*s-NUM.h/2,a=Math.atan2(py,px*.8)+(r()-.5)*.7,R=1+r()*.55;
    NUM.fr.push({x:x*s,y:y*s,px,py,tx:Math.cos(a)*760*R,ty:Math.sin(a)*470*R,rot:(r()-.5)*5,z:r()*2-1.35,g:r()})}}
export const fragAt=(f,t)=>{const q=Math.max(0,t-NUM.t0),u=(1-Math.exp(-q*4.6))*(1-Math.exp(-q*q*160));return[lerp(f.px,f.tx,u),lerp(f.py,f.ty,u)-20,f.rot*u]};
// camera used by the 2D card shots; the 3D shots start and end on exactly this framing
export const CAM={s:1.15,x:40,y:30};
