'use strict';
/* The Ember arena: painted layers, each kept separate so the camera can give them depth. */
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
/* repaint a layer with brush strokes sampled from itself: this is what makes it look painted */
function paint(c,n,len,wid,jit,seed,flow){const g=c.getContext('2d',{willReadFrequently:true}),d=g.getImageData(0,0,c.width,c.height).data,r=rng(seed);g.lineCap='round';
 for(let i=0;i<n;i++){const k=1-i/n*.72,x=r()*c.width|0,y=r()*c.height|0,o=(y*c.width+x)*4;if(d[o+3]<250)continue;const L=len*k*(.5+r()),a=flow(x,y)+(r()-.5)*.7,x2=clamp(x+Math.cos(a)*L|0,0,c.width-1),y2=clamp(y+Math.sin(a)*L|0,0,c.height-1),e=(y2*c.width+x2)*4;
  if(d[e+3]<250||Math.abs(d[o]-d[e])+Math.abs(d[o+1]-d[e+1])+Math.abs(d[o+2]-d[e+2])>66)continue;
  const j=(r()-.5)*jit;g.globalAlpha=.3+r()*.4;g.strokeStyle=`rgb(${d[o]+j|0},${d[o+1]+j*.8|0},${d[o+2]+j*.65|0})`;g.lineWidth=wid*k*(.4+r());g.beginPath();g.moveTo(x,y);g.quadraticCurveTo((x+x2)/2+(r()-.5)*L*.3,(y+y2)/2+(r()-.5)*L*.3,x2,y2);g.stroke()}
 g.globalAlpha=1}
const grad=(g,y0,y1,...s)=>{const l=g.createLinearGradient(0,y0,0,y1);s.forEach((c,i)=>Array.isArray(c)?l.addColorStop(c[0],c[1]):l.addColorStop(i/(s.length-1),c));return l};
function glow(g,x,y,r,rgb,a){const q=g.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,`rgba(${rgb},${a})`);q.addColorStop(.4,`rgba(${rgb},${a*.4})`);q.addColorStop(1,`rgba(${rgb},0)`);g.fillStyle=q;g.fillRect(x-r,y-r,2*r,2*r)}
function soft(c,f){const s=cv(c.width/f,c.height/f),q=s.getContext('2d');c.getContext('2d').setTransform(1,0,0,1,0,0);q.imageSmoothingQuality='high';q.drawImage(c,0,0,s.width,s.height);const g=c.getContext('2d');g.clearRect(0,0,c.width,c.height);g.imageSmoothingEnabled=true;g.imageSmoothingQuality='high';g.drawImage(s,0,0,c.width,c.height)}
function bough(g,x,y,dir,s,c,leaf,seed){const r=rng(seed);g.strokeStyle=c;g.lineCap='round';let a=dir,p=[x,y];for(let i=0;i<14;i++){const q=[p[0]+Math.cos(a)*s*.09,p[1]+Math.sin(a)*s*.09];g.lineWidth=s*.05*(1-i/15);g.beginPath();g.moveTo(...p);g.lineTo(...q);g.stroke();p=q;a+=(r()-.5)*.6;if(i>2)for(let k=0;k<2;k++){const b=a+(r()-.5)*2.4,l=s*(.08+r()*.14),e=[p[0]+Math.cos(b)*l,p[1]+Math.sin(b)*l];g.lineWidth=s*.012;g.beginPath();g.moveTo(...p);g.lineTo(...e);g.stroke();g.fillStyle=leaf;for(let j=0;j<9;j++){g.beginPath();g.ellipse(e[0]+(r()-.5)*s*.15,e[1]+(r()-.5)*s*.07,s*.028*(.5+r()),s*.011,r()*3,0,TAU);g.fill()}}}}

function crescent(g,x,y,r,a0,a1,th){g.beginPath();g.arc(x,y,r,a0,a1);const n=18;for(let i=n;i>=0;i--){const u=i/n,a=lerp(a0,a1,u),q=r-th*Math.sin(Math.PI*Math.pow(u,1.7));g.lineTo(x+Math.cos(a)*q,y+Math.sin(a)*q)}g.closePath()}
function star(g,x,y,n,r0,r1,seed){const r=rng(seed);g.beginPath();for(let i=0;i<n*2;i++){const a=i/n*Math.PI+r()*.16,q=i%2?r0:r1*(.45+r()*.75);g.lineTo(x+Math.cos(a)*q,y+Math.sin(a)*q)}g.closePath();g.fill()}

const SUN=[800,372];
const PLAT=[[300,1300,GY,170,5],[120,400,455,84,12],[1205,1480,415,84,23]];
/* a stone deck you can see the top of: back edge, paving in perspective, carved front, hanging rock */
function deck(g,x0,x1,y,dep,s,big){const r=rng(s),w=x1-x0,bk=big?30:17,fr=big?20:12,cx=(x0+x1)/2,ins=big?46:22,face=big?44:30,yb=y-bk,yf=y+fr;
 const rock=(sc,col,o)=>{const q=grad(g,yf,yf+dep*1.2,...col);g.fillStyle=q;g.beginPath();g.moveTo(x0+8,yf+face-6);g.lineTo(x1-8,yf+face-6);for(let i=0;i<=26;i++){const u=1-i/26,e=Math.pow(Math.sin(Math.PI*clamp(u,.02,.98)),.8);g.lineTo(x0+10+(w-20)*u+(r()-.5)*w*.02+o,yf+face+dep*sc*e*(.62+r()*.5))}g.closePath();g.fill()};
 rock(1,['#3a0f14','#160409'],0);rock(.66,['#54181a','#260a10'],-w*.02);rock(.34,['#6b2320','#3a1015'],w*.015);
 for(let i=0;i<w/11;i++){const x=x0+24+r()*(w-48),e=Math.sin(Math.PI*(x-x0)/w),yy=yf+face+r()*dep*.62*e,l=8+r()*24;g.fillStyle=r()<.5?'rgba(255,140,70,.16)':'rgba(10,0,8,.4)';g.beginPath();g.moveTo(x,yy);g.lineTo(x+l*.7,yy-l*.25);g.lineTo(x+l*.4,yy+l*(.6+r()));g.fill()}
 g.strokeStyle='#1a060b';for(let i=0;i<w/60;i++){let x=x0+30+r()*(w-60),yy=yf+face;g.lineWidth=1.4+r()*2;g.beginPath();g.moveTo(x,yy);for(let k=0;k<5;k++){x+=(r()-.5)*14;yy+=10+r()*16;g.lineTo(x,yy)}g.stroke()}
 g.fillStyle=grad(g,yf,yf+face,'#6e2a22','#3a1216');g.fillRect(x0-8,yf,w+16,face);
 g.fillStyle='#240a10';g.fillRect(x0-8,yf+face-7,w+16,7);const bw=big?56:42;const nb=Math.round((w+16)/bw);for(let b=0,x=x0-8;b<nb;b++,x=x0-8+b*(w+16)/nb){g.fillStyle='rgba(20,4,10,.75)';g.fillRect(x,yf+8,2.4,face-14);g.strokeStyle='rgba(255,150,80,.22)';g.lineWidth=2;g.strokeRect(x+9,yf+13,bw-16,face-25);g.beginPath();g.arc(x+bw/2,yf+face/2,(face-25)*.32,.4,5.4);g.stroke()}
 // top face catches the sun
 g.fillStyle=grad(g,yb,yf,'#ffb765','#c4603a','#74302a');g.beginPath();g.moveTo(x0+ins,yb);g.lineTo(x1-ins,yb);g.lineTo(x1+12,yf);g.lineTo(x0-12,yf);g.fill();
 g.save();g.clip();const v=x=>lerp(cx,x,(w-2*ins)/(w+24));for(let x=x0-12;x<=x1+12;x+=big?62:44){g.strokeStyle='rgba(60,14,18,.55)';g.lineWidth=1.8;g.beginPath();g.moveTo(v(x),yb);g.lineTo(x,yf);g.stroke()}for(const u of[.28,.6]){g.beginPath();g.moveTo(x0-20,lerp(yb,yf,u));g.lineTo(x1+20,lerp(yb,yf,u));g.stroke()}
 for(let i=0;i<w/5;i++){g.fillStyle=r()<.5?'rgba(255,220,150,.18)':'rgba(50,8,18,.2)';const yy=yb+r()*(yf-yb);g.fillRect(x0+r()*w,yy,8+r()*34,1.2+r()*2)}g.restore();
 g.fillStyle='#ffd796';g.fillRect(x0+ins,yb-1.5,w-2*ins,3);g.fillStyle='#ff9b55';g.fillRect(x0-12,yf-1.5,w+24,3.5);
 // moss and grass on the lip
 for(let i=0;i<w/9;i++){const x=x0-8+r()*w,l=4+r()*13;g.strokeStyle=r()<.35?'#e08a3e':'#3a1a1c';g.lineWidth=1.6;g.beginPath();g.moveTo(x,yf+2);g.quadraticCurveTo(x+3,yf-l*.6,x+(r()-.3)*12,yf-l);g.stroke()}}
function lantern(g,x,y,s){g.fillStyle='#2b0d12';g.beginPath();g.moveTo(x-20*s,y);g.lineTo(x+20*s,y);g.lineTo(x+13*s,y-12*s);g.lineTo(x+7*s,y-12*s);g.lineTo(x+7*s,y-54*s);g.lineTo(x+18*s,y-62*s);g.lineTo(x-18*s,y-62*s);g.lineTo(x-7*s,y-54*s);g.lineTo(x-7*s,y-12*s);g.lineTo(x-13*s,y-12*s);g.fill();g.fillStyle='#ffd37a';g.fillRect(x-13*s,y-88*s,26*s,26*s);g.fillStyle='#2b0d12';for(const k of[-14,-2,11])g.fillRect(x+k*s,y-90*s,4*s,30*s);g.beginPath();g.moveTo(x-32*s,y-86*s);g.quadraticCurveTo(x-12*s,y-94*s,x-8*s,y-110*s);g.lineTo(x+8*s,y-110*s);g.quadraticCurveTo(x+12*s,y-94*s,x+32*s,y-86*s);g.fill();glow(g,x,y-75*s,90*s,'255,180,80',.55)}
function buildStage(){const L=[],add=(k,fn,p)=>{const c=cv(W,H),g=c.getContext('2d',{willReadFrequently:true});fn(g,c);const n=cv(W,H);n.getContext('2d').drawImage(c,0,0);L.push({k,im:n})};
 add(.06,(f,c)=>{f.fillStyle=grad(f,0,720,'#1f0a1e','#5e1526','#b83a20','#f58a3a','#ffd08a');f.fillRect(0,0,W,H);glow(f,...SUN,760,'255,190,96',.75);const r=rng(4);
  for(let i=0;i<46;i++){const y=40+r()*440,w=120+r()*400,x=r()*W;f.globalAlpha=.14+r()*.2;f.fillStyle=y<200?(i%2?'#a8324a':'#3a0f28'):(i%2?'#ffc173':'#8a2226');for(let k=0;k<4;k++){f.beginPath();f.ellipse(x+(r()-.5)*w,y+(r()-.5)*16,w*(.3+r()*.6),4+r()*14,(r()-.5)*.05,0,TAU);f.fill()}}f.globalAlpha=1;
  paint(c,22000,50,14,30,2,(x,y)=>Math.sin(x*.004)*.25);f.fillStyle='#fff1c8';f.beginPath();f.arc(...SUN,218,0,TAU);f.fill();glow(f,...SUN,340,'255,238,180',.6);
  f.fillStyle='rgba(224,104,48,.5)';for(const[x,y,w]of[[690,455,260],[930,500,300],[800,540,380]]){f.beginPath();f.ellipse(x,y,w,7,0,0,TAU);f.fill()}});
 add(.14,(g,c)=>{ridge(g,600,270,.0042,11,grad(g,340,640,'#e06f35','#ffc27a'));ridge(g,640,210,.0058,16,grad(g,420,660,'#cc5528','#ffb266'));paint(c,13000,40,11,24,3,(x,y)=>.5+Math.cos(x*.012)*.9)});
 add(.26,(g,c)=>{pagoda(g,330,622,122,5,'#8f2a19','#a63c1f','#ffc56c');ridge(g,680,210,.006,21,grad(g,450,700,'#a63a1e','#f09048'),24,'#9c361d');paint(c,8000,28,8,22,5,()=>-.3)});
 add(.42,(g,c)=>{pagoda(g,1290,662,150,5,'#571310','#742115','#ffb95e');pagoda(g,150,700,130,3,'#571310','#742115','#ffb95e');ridge(g,752,170,.007,31,grad(g,560,810,'#641812','#cf6330'),50,'#5e1713');paint(c,7000,24,8,20,6,()=>-.2)});
 add(.72,g=>{torii(g,800,GY-14,640,452,'#4a1013','#2c080d');
  // depth on the gate: sunlit inner edges, rope with paper streamers
  g.globalCompositeOperation='source-atop';for(const s of[-1,1]){g.strokeStyle='rgba(255,140,60,.75)';g.lineWidth=7;g.beginPath();g.moveTo(800+s*(256-36),GY);g.lineTo(800+s*(230-28),GY-452);g.stroke();g.strokeStyle='rgba(20,2,8,.35)';for(let i=0;i<9;i++){g.lineWidth=2;g.beginPath();g.moveTo(800+s*(232+i*6),GY);g.lineTo(800+s*(208+i*5),GY-450);g.stroke()}}g.globalCompositeOperation='source-over';
  g.lineCap='round';g.strokeStyle='#6d2a1a';g.lineWidth=19;g.beginPath();g.moveTo(585,GY-338);g.quadraticCurveTo(800,GY-262,1015,GY-338);g.stroke();g.strokeStyle='#c4703a';g.lineWidth=3;for(let i=0;i<42;i++){const u=i/42,x=lerp(585,1015,u),y=GY-338+76*2*u*(1-u);g.beginPath();g.moveTo(x-5,y+8);g.lineTo(x+7,y-8);g.stroke()}
  g.fillStyle='#ffe0a8';for(const u of[.2,.4,.6,.8]){const x=lerp(585,1015,u),y=GY-330+152*u*(1-u);g.beginPath();g.moveTo(x-7,y);g.lineTo(x+7,y);g.lineTo(x+7,y+18);g.lineTo(x+15,y+18);g.lineTo(x+9,y+44);g.lineTo(x-4,y+44);g.lineTo(x+1,y+25);g.lineTo(x-7,y+25);g.fill()}});
 const deckC=cv(W,1150),d=deckC.getContext('2d');deck(d,...PLAT[1],false);deck(d,...PLAT[2],false);deck(d,...PLAT[0],true);lantern(d,376,GY-14,.92);lantern(d,1224,GY-14,.92);
 const fore=cv(W/2,H/2),o=fore.getContext('2d');o.scale(.5,.5);bough(o,-60,40,.1,450,'#0b0307','#12050a',3);bough(o,1660,-10,2.95,430,'#0b0307','#12050a',8);o.fillStyle='#0b0307';const r=rng(6);for(let i=0;i<60;i++){const l=i<30,x=l?r()*230:W-r()*230,hh=(60+r()*110)*(1-Math.abs((l?x:W-x))/330);o.beginPath();o.moveTo(x-7,H);o.quadraticCurveTo(x,H-hh*.6,x+(r()-.5)*70,H-hh);o.quadraticCurveTo(x+8,H-hh*.5,x+8,H);o.fill()}soft(fore,3.5);
 const rays=cv(W/2,H/2),y=rays.getContext('2d');y.scale(.5,.5);y.translate(...SUN);for(let i=0;i<19;i++){const a=i/19*TAU+.2*hash(i),w=.03+.06*hash(i+5),l=1000,q=y.createRadialGradient(0,0,200,0,0,l);q.addColorStop(0,'rgba(255,196,110,.17)');q.addColorStop(1,'rgba(255,150,70,0)');y.fillStyle=q;y.beginPath();y.moveTo(0,0);y.lineTo(Math.cos(a-w)*l,Math.sin(a-w)*l);y.lineTo(Math.cos(a+w)*l,Math.sin(a+w)*l);y.fill()}soft(rays,4);
 return{L,deckC,fore,rays}}

const T0=['#fff6d8','#ff6f2c'];
function fx(g,t){let u=(t-1.36)/.5;
 if(u>0&&u<1){const a=1-Math.pow(clamp((u-.35)/.65),2),e=lerp(-1.9,.62,clamp(u*5));g.save();g.globalAlpha=a;g.translate(742,GY-168);g.scale(1,.86);g.globalCompositeOperation='lighter';g.fillStyle='rgba(255,110,40,.4)';crescent(g,0,0,232,-2.6,e,104*a);g.fill();g.globalCompositeOperation='source-over';g.fillStyle=T0[1];crescent(g,0,0,218,-2.5,e,66*a);g.fill();g.fillStyle='#ffc25e';crescent(g,1,0,215,-2.3,e,44*a);g.fill();g.fillStyle=T0[0];crescent(g,2,0,212,-2.1,e,24*a);g.fill();g.restore()}
 u=(t-HIT)/.42;if(u>0&&u<1){const x=962,y=GY-178,q=1-u,b=Math.min(1,u*7);g.globalCompositeOperation='lighter';glow(g,x,y,250*b,'255,150,60',.85*q);g.globalCompositeOperation='source-over';g.fillStyle='#ff6f2c';star(g,x,y,11,34*q,128*b*q+12,5);g.fillStyle='#ffd36e';star(g,x,y,11,24*q,86*b*q+9,6);g.fillStyle='#fffbe8';star(g,x,y,8,14*q,48*q+4,7);g.strokeStyle='#ffe9b8';g.lineWidth=6*q;g.beginPath();g.ellipse(x,y,40+130*u,30+96*u,.5,0,TAU);g.stroke();
  const r=rng(31);for(let i=0;i<34;i++){const a=-1.2+r()*2.4,d=50+r()*270*Math.sqrt(u);g.strokeStyle=i%2?T0[0]:'#ff9a3c';g.lineWidth=(1+r()*3.6)*q;const X=x+Math.cos(a)*d,Y=y+Math.sin(a)*d+90*u*u;g.beginPath();g.moveTo(X,Y);g.lineTo(X+Math.cos(a)*34*q,Y+Math.sin(a)*34*q);g.stroke()}}
 u=(t-SM)/.8;if(u>0&&u<1){const r=rng(41),x=668,q=1-u;g.globalCompositeOperation='lighter';glow(g,x,GY-10,220,'255,130,50',.7*q*q);g.globalCompositeOperation='source-over';for(let i=0;i<34;i++){const s=r()<.5?-1:1,d=(16+r()*220)*Math.pow(u,.45),R=(9+r()*24)*(.4+u)*q,X=x+s*d,Y=GY-2-r()*70*Math.pow(u,.6)*(1-d/320);if(R<1)continue;const z=g.createRadialGradient(X-R*.2,Y-R*.4,0,X,Y,R);z.addColorStop(0,'rgba(255,196,120,.9)');z.addColorStop(1,'rgba(150,58,40,.12)');g.fillStyle=z;g.globalAlpha=q;g.beginPath();g.arc(X,Y,R,0,TAU);g.fill()}g.globalAlpha=1;
  for(let i=0;i<16;i++){const a=-Math.PI*(.12+r()*.76),v=170+r()*330,X=x+Math.cos(a)*v*u,Y=GY+Math.sin(a)*v*u+380*u*u,z=(5+r()*11)*q;g.save();g.translate(X,Y);g.rotate(u*9*r());g.fillStyle='#3a1014';g.fillRect(-z,-z*.7,z*2,z*1.4);g.fillStyle='#ff9b55';g.fillRect(-z,-z*.7,z*2,z*.35);g.restore()}}}
let MO;function motes(g,T,near){MO||(MO=(r=>Array.from({length:90},()=>[r()*W,r()*H,r(),r()*9]))(rng(77)));MO.forEach(([x,y,s,p],i)=>{const n=i%9===0;if(n!==near)return;const k=n?5:1+s*1.8,Y=((y-T*(26+s*40)*(n?2:1))%(H+40)+H+40)%(H+40)-20,X=((x+T*(18+s*40)+Math.sin(T*1.3+p)*26)%(W+40)+W+40)%(W+40)-20;g.globalAlpha=n?.32:.45+.5*Math.sin(T*5+p*3)**2;g.fillStyle=i%3?'#ffd07a':'#ff7a2c';g.beginPath();g.arc(X,Y,n?6+s*7:k,0,TAU);g.fill()});g.globalAlpha=1}

let STG,LMP;
function scene(c,T,mx=0,my=0){STG||(STG=buildStage());LMP||(LMP=new Lamp(960,740,480,560));const g=c.getContext('2d'),z=Math.max(c.width/W,c.height/H),t=T%LOOP,ft=t>HIT&&t<HIT+.13?HIT:t,a=track(RON,ft),b=track(BRU,ft);
 let sh=0;for(const[q,m]of[[HIT,9],[SM,15]]){const u=t-q;if(u>0&&u<.3)sh+=m*(1-u/.3)}const sx=Math.sin(T*91)*sh,sy=Math.cos(T*77)*sh*.6;
 // camera: follows the fight, leans in on contact; far layers move least
 const pu=Math.exp(-Math.pow((t-HIT-.12)/.32,2)),cx=((a.x+b.x)/2-820)*.2+mx*22+Math.sin(T*.5)*12,cy=my*10+Math.sin(T*.37)*5,zm=1.035+.045*pu;
 const lay=(im,k,s=1)=>{const Z=1+(zm-1)*k+.04,w=W*Z,h=H*Z;g.drawImage(im,(W-w)/2-cx*k*s+sx*k,(H-h)*.62-cy*k*s+sy*k,w,h)};
 const mist=(y,al,sp,rgb='255,176,104')=>{for(let i=0;i<5;i++){const x=((i*430+T*sp)%(W+900))-450;g.save();g.translate(x,y+(i%2)*26);g.scale(1,.17);glow(g,0,0,420,rgb,al);g.restore()}};
 g.setTransform(z,0,0,z,(c.width-W*z)/2,(c.height-H*z)/2);STG.L.forEach((l,i)=>{lay(l.im,l.k);if(i===1)mist(585,.42,5,'255,205,130');if(i===2)mist(640,.42,9);if(i===3){mist(705,.5,14);g.globalCompositeOperation='lighter';g.globalAlpha=.75+.25*Math.sin(T*.8);lay(STG.rays,.1);g.globalAlpha=1;g.globalCompositeOperation='source-over'}});
 // sunlight bleeding over the gate
 g.globalCompositeOperation='lighter';glow(g,SUN[0]-cx*.1,SUN[1],400,'255,150,60',.34);g.globalCompositeOperation='source-over';motes(g,T,false);
 const Z=zm+.04-.0;g.save();g.translate(W/2,H*.62);g.scale(Z,Z);g.translate(-W/2-cx+sx,-H*.62-cy+sy);g.drawImage(STG.deckC,0,0);
 const F=[['dancer',mixP(P.dance,P.ready,.12+.1*Math.sin(T*1.6)),262,455,0,1,.8,PLAT[1]],['crow',P.perch,1345,415,0,-1,.8,PLAT[2]],['brute',b.p,b.x,GY,b.y,-1,1.02,PLAT[0]],['ronin',a.p,a.x,GY,a.y,1,1,PLAT[0]]];
 F.forEach(([who,p,x,y,j,f,s,pl],i)=>{const big=pl===PLAT[0],L=[(SUN[0]-x)*.9,SUN[1]-(y-j-150)-170],r=LMP.render(who,p,T+i*2,f,s,L,who==='brute'&&t>HIT&&t<HIT+.09?1:0),X=x,Y=y-j,yf=y+(big?20:12),yb=y-(big?30:17);
  // the sun is behind them, so shadows fall toward us over deck, lip and front wall
  g.save();g.beginPath();g.moveTo(pl[0]+20,yb);g.lineTo(pl[1]-20,yb);g.lineTo(pl[1]+12,yf);g.lineTo(pl[1]+8,yf+(big?44:30));g.lineTo(pl[0]-8,yf+(big?44:30));g.lineTo(pl[0]-12,yf);g.clip();g.globalAlpha=.62*(1-j/420);g.filter='none';const k=(X-SUN[0])*.0011;g.transform(1,0,-k*2.2,-.3,X,y-2+j*.05);g.drawImage(shade(LMP.img),-LMP.ox,-LMP.oy);g.restore();
  g.save();g.translate(X,y+1);g.scale(1,.13);glow(g,0,0,(who==='brute'?150:105)*s*(1-j/500),'25,3,12',.85);g.restore();
  g.drawImage(LMP.img,X-LMP.ox,Y-LMP.oy);LMP.eyes(g,r,X,Y,f,s)});
 fx(g,t);g.restore();
 mist(860,.34,34,'255,140,80');motes(g,T,true);const w=W+130+90*(zm-1)*10;g.drawImage(STG.fore,(W-w)/2-cx*1.5+sx*1.4,-34-cy*1.6,w,H*w/W*.985);
 const v=g.createRadialGradient(800,430,480,800,450,1050);v.addColorStop(0,'rgba(30,4,20,0)');v.addColorStop(1,'rgba(24,3,18,.62)');g.fillStyle=v;g.fillRect(0,0,W,H)}
let SHD;function shade(im){SHD||(SHD=cv(im.width/2,im.height/2));const g=SHD.getContext('2d');g.globalCompositeOperation='copy';g.drawImage(im,0,0,SHD.width,SHD.height);g.globalCompositeOperation='source-in';g.fillStyle='#22060f';g.fillRect(0,0,SHD.width,SHD.height);SHD2||(SHD2=cv(im.width,im.height));const h=SHD2.getContext('2d');h.globalCompositeOperation='copy';h.drawImage(SHD,0,0,im.width,im.height);return SHD2}let SHD2;

/* ---------- portraits: large, with a sun you can move ---------- */
const BACK={},POR={ronin:['ready',1,-10],brute:['hready',1,-38],dancer:['dance',1,0],crow:['perch',1,-14]};let LP;
function portrait(c,who,T,sun){const w=c.width,h=c.height,g=c.getContext('2d'),s=Math.min(w/440,h/465),lw=Math.ceil(w),lh=Math.ceil(h);
 if(!LP||LP.w!==lw||LP.h!==lh)LP=new Lamp(lw,lh,lw/2,lh*.9);
 const key=who+w;let B=BACK[key];if(!B){B=BACK[key]=cv(w,h);const q=B.getContext('2d',{willReadFrequently:true});q.fillStyle=grad(q,0,h,...{ronin:['#4a1226','#c2461f','#ffbf74'],brute:['#2c0d24','#8a2024','#f08a3c'],dancer:['#6b1a2c','#e0672c','#ffd08a'],crow:['#1f0a1e','#6d1a2a','#e8773a']}[who]);q.fillRect(0,0,w,h);const z=w/900;q.save();q.scale(z,z);q.translate(0,h/z-930);ridge(q,880,190,.007,who.length*9,'rgba(110,28,26,.55)',46,'rgba(90,20,22,.6)');q.fillStyle='rgba(110,28,26,.55)';q.fillRect(0,900,900,60);q.restore();paint(B,5000,40*z+8,9*z+3,26,9,x=>Math.sin(x*.006)*.4)}
 g.setTransform(1,0,0,1,0,0);g.drawImage(B,0,0);const X=sun[0]*w,Y=sun[1]*h;g.fillStyle='#fff0c6';g.beginPath();g.arc(X,Y,w*.115,0,TAU);g.fill();g.globalCompositeOperation='lighter';glow(g,X,Y,w*.55,'255,176,90',.6);g.globalCompositeOperation='source-over';
 const x=w/2+POR[who][2]*s,y=h*.9;g.save();g.translate(x,y+4*s);g.scale(1,.12);glow(g,0,0,170*s,'25,3,12',.95);g.restore();
 LP.ox=x;LP.oy=y;const r=LP.render(who,P[POR[who][0]],T,POR[who][1],s,[X-x,Y-(y-150*s)]);g.drawImage(LP.img,x-LP.ox,y-LP.oy);LP.eyes(g,r,x,y,POR[who][1],s)}
