import {Stage,W,H,rng,hex,mix,lerp,cl,ramp,curve,mask,satin,words,textW,running,rrect,needle} from './yarn.js';import{contours}from'd3-contour';
const X=x=>x-W/2,Y=y=>H/2-y,INK=hex('#3A1738'),WARM=ramp('#FFB627','#FF7A2F','#F2405A','#C42673'),COOL=ramp('#0E8C86','#19B3A0','#7FD1AE'),SANS='Instrument Sans';
let st;
// a cut piece of felt with printed art; x,y = centre on screen
function patch(x,y,w,h,z,draw,o={}){const k=o.k||2,c=mask(w*k,h*k,g=>{g.scale(k,k);draw(g)});return st.cloth(w,h,z,{x:X(x),y:Y(y),map:c,per:o.per||3.4,amp:o.amp??.34,rot:o.rot||0})}
const grad=(g,w,h,...s)=>{const l=g.createLinearGradient(0,0,w,h);s.forEach((c,i)=>l.addColorStop(i/(s.length-1),c));return l};
function rr(g,x,y,w,h,r){g.beginPath();g.roundRect(x,y,w,h,r)}
// a stitched message
function bubble(x,y,t,size,cols,thread,z,o={}){const f=`700 ${size}px Bricolage`,L=t.split('\n'),tw=Math.max(...L.map(s=>textW(s,f))),w=tw+size*1.7,h=size*(.95+1.12*L.length),pad=26,right=o.right;
  patch(x,y,w+pad*2,h+pad*2,z,g=>{g.fillStyle=grad(g,w,h,...cols);rr(g,pad,pad,w,h,Math.min(h/2,size*.95));g.fill();g.beginPath();const q=right?w+pad-size*.9:pad+size*.9,d=right?1:-1;g.moveTo(q-size*.5,pad+h-4);g.lineTo(q+d*size*.75,pad+h+22);g.lineTo(q+size*.5,pad+h-4);g.fill()},{amp:.4});
  running(st,rrect(X(x-w/2)+9,Y(y+h/2)+9,w-18,h-18,Math.min(h/2,size*.95)-9).map(p=>[p[0],p[1],z]),{len:11,gap:7,r:1.7,z:1,col:thread});
  L.forEach((s,i)=>words(st,s,X(x-textW(s,f)/2),Y(y-h/2+size*(1.27+1.12*i)),size,{wt:700,gap:2.25,r:1.55,z:z+1,lift:3,max:60,col:thread,seed:i+x|0}));return[X(x)+(right?1:-1)*(w/2-10),Y(y),z+6]}
// ---------- the knot ----------
function ball(cx,cy,cz,R,n,seed){const r=rng(seed),PAL=['#FF7A2F','#F2405A','#FFB627','#D92F72','#12A096','#FF9E5E','#2FC2AE','#FFD36B','#FF5C48','#F7EBDD','#FF8A3C','#9B2B6E'].map(hex);
  for(let i=0;i<n;i++){const k=i/n,rad=R*(.70+.30*Math.pow(k,.6)),c=PAL[Math.floor(r()*PAL.length)],c2=mix(c,PAL[Math.floor(r()*PAL.length)],.22);let a=[r()-.5,r()-.5,r()-.5],b=[r()-.5,r()-.5,r()-.5];const nrm=v=>{const l=Math.hypot(...v);return v.map(q=>q/l)};a=nrm(a);const turns=1.3+r()*2.2,N=Math.round(turns*70),P=[],w1=r()*6,w2=r()*6,f1=.5+r()*1.3,f2=.4+r()*1.6,lo=k>.9?.08+r()*.13:.03;
    for(let j=0;j<=N;j++){const t=j/70*Math.PI*2,en=Math.pow(Math.sin(Math.PI*cl(j/N,.001,.999)),.2),ax=nrm([a[0]+.75*Math.sin(f1*t*.5+w1),a[1]+.75*Math.cos(f2*t*.45+w2),a[2]+.6*Math.sin(t*.37+w2)]);let u=nrm([ax[1]*b[2]-ax[2]*b[1],ax[2]*b[0]-ax[0]*b[2],ax[0]*b[1]-ax[1]*b[0]]);const v=[ax[1]*u[2]-ax[2]*u[1],ax[2]*u[0]-ax[0]*u[2],ax[0]*u[1]-ax[1]*u[0]],ct=Math.cos(t),s=Math.sin(t),q=rad*lerp(.22,1,en)*(1+lo*Math.sin(t*f1*1.7+w2)*Math.sin(t*.6+w1));P.push([cx+(u[0]*ct+v[0]*s)*q*1.10,cy+(u[1]*ct+v[1]*s)*q,cz+(u[2]*ct+v[2]*s)*q*.72])}
    const dk=lerp(.6,1,Math.pow(k,.6));st.thread(curve(P,7).filter(p=>p[2]>6),lerp(8.5,7,r()),u=>mix(c,c2,u).map(q=>q*dk),{})}}
function knot(){st.cloth(2100,1200,0,{c:['#FFE9C9','#FFDCC4','#FFD3B0','#FBC3B4'],per:5.2});
  const C=[X(1170),Y(500),110],r=rng(5),tie=(p,ex,ey,c,bow=0,R=6.5)=>{const e=[C[0]+ex,C[1]+ey,120],m=[(p[0]+e[0])/2+bow*.3,(p[1]+e[1])/2+bow,18];st.thread(curve([[p[0],p[1],p[2]],[lerp(p[0],m[0],.45),lerp(p[1],m[1],.5)+bow*.35,12],m,[lerp(m[0],e[0],.6),lerp(m[1],e[1],.6)-bow*.2,70],e,[C[0]+ex*.6,C[1]+ey*.6,190]],6),R,c)};
  const B=[[250,150,'can’t check out',46,['#FF8A3C','#F2405A'],'#FFF3DF',0,-360,150,40],[640,92,'pay button??',38,['#FFF8EC','#FFE6CF'],'#C42673',0,-240,300,-20],[215,330,'it just stops',42,['#FFFAF0','#FFE9D2'],'#0B7A75',0,-420,40,-40],[300,510,'tried 4 times',40,['#14978F','#0B7A75'],'#FFEFD2',0,-430,-60,30],
    [1660,110,'still broken',44,['#C42673','#8E1F63'],'#FFE3C2',1,330,260,30],[1740,330,'hello??',44,['#FFC64A','#FF9A3A'],'#6B1D4E',1,420,80,30],[1735,868,'love it, but…',42,['#FFFAF0','#FFE9D2'],'#E8336B',1,290,-240,-30],[1560,1000,'where’s my order',40,['#FF7A55','#E8336B'],'#FFF3DF',1,170,-330,-30]];
  for(const[x,y,t,s,c,th,right,ex,ey,bow]of B){const p=bubble(x,y,t,s,c,hex(th),9,{right});tie(x>1000&&!right?p:[X(x)+(x<1130?1:-1)*(textW(t,`700 ${s}px Bricolage`)/2+s*.7),Y(y),14],ex,ey,hex(c[0]==='#FFF8EC'||c[0]==='#FFFAF0'?th:c[0]),bow)}
  ball(...C,352,125,11);
  // the loose end
  const n=needle(st,X(1585),Y(560),120,-.20,232,{r:12,pitch:30});st.thread(curve([[C[0]+40,C[1]+10,370],[C[0]+200,C[1]-10,330],[C[0]+330,C[1]-40,220],[n[0]-40,n[1]+14,126],[n[0],n[1],134],[n[0]+10,n[1]-12,118],[n[0]-50,n[1]-46,60],[n[0]-95,n[1]-100,14],[n[0]-60,n[1]-150,10]],5),10,u=>WARM(.0+u*.5));
  const w=words(st,'12,480',X(92),Y(868),186,{gap:3.5,lift:8,z:2,max:80,col:(u,v)=>mix(WARM(.15+u*.95),INK,.06)});words(st,'messages. And counting.',X(100),Y(968),66,{wt:700,gap:2.7,lift:4,z:2,col:INK});}
// ---------- the product ----------
function product(){st.cloth(2100,1200,0,{c:['#FF9A4D','#F65A56','#FFC061','#E0457A'],per:5.2});
  const px=120,py=74,pw=1680,ph=932,z=14;patch(960,540,pw+20,ph+20,z,g=>{g.translate(10,10);g.fillStyle=grad(g,pw,ph,'#FFFBF2','#FFF1DF');rr(g,0,0,pw,ph,44);g.fill();
    const t=(s,x,y,sz,c='#3A1738',w=500,al='left')=>{g.font=`${w} ${sz}px ${SANS}`;g.textAlign=al;g.fillStyle=c;g.fillText(s,x,y)};
    t('Themes',62,182,30,'#3A1738',600);t('12,480 messages, last 30 days',62,218,22,'#8A6277');
    t('Top cause',690,182,24,'#C42673',600);t('3,112 people are stuck at checkout. It started with app version 4.2.',690,322,25,'#6B4660');
    t('Messages about paying, per day',690,392,21,'#8A6277');t('4.2 released',1128,392,21,'#C42673',600);
    t('9 Mar',690,668,19,'#8A6277');t('23 Mar',1128,668,19,'#8A6277',500,'center');t('7 Apr',1600,668,19,'#8A6277',500,'right');t('Ana',1502,70,24,'#3A1738',600);
    const rows=[['Can’t pay','3,112'],['Late delivery','2,240'],['Waiting for a refund','1,905'],['Login codes','1,480'],['Love it','1,260'],['Everything else','2,483']];rows.forEach(([a,b],i)=>{const y=282+i*101;if(!i){g.fillStyle='#FFE2C6';rr(g,40,y-42,560,92,22);g.fill()}t(a,62,y-6,25,'#3A1738',600);t(b,576,y-6,25,i?'#6B4660':'#C42673',600,'right')});});
  running(st,rrect(X(px+14),Y(py+ph-14),pw-28,ph-28,32).map(p=>[p[0],p[1],z]),{len:17,gap:10,r:2.6,z:1,col:p=>WARM((p[0]+960)/1920)});
  words(st,'Purl',X(182),Y(154),58,{gap:2.5,lift:4,z:z+1,col:u=>WARM(.2+u*.8)});
  patch(1588,134,66,66,z+3,g=>{g.fillStyle=grad(g,66,66,'#19B3A0','#0B7A75');g.beginPath();g.arc(33,33,30,0,7);g.fill()});satin(st,40,40,X(1568),Y(114),g=>{g.font='800 32px Bricolage';g.textAlign='center';g.fillText('A',20,31)},{gap:2.2,z:z+4,lift:3,col:hex('#FFF3DF')});
  words(st,'Your Pay button is hiding.',X(810),Y(334),72,{gap:2.7,lift:5,z:z+1,max:70,col:INK});
  // theme bars, sewn
  [3112,2240,1905,1480,1260,2483].forEach((v,i)=>{const w=Math.round(v/3112*514),y=74+282+i*101+10,C=i===0?u=>WARM(u):i===4?u=>COOL(.3+u*.7):i===5?()=>hex('#D9BFAF'):u=>mix(hex('#FFB98A'),hex('#F28A8A'),u*.9);satin(st,w+6,26,X(182),Y(y),g=>{rr(g,2,3,w,20,10);g.fill()},{ang:1.25,gap:3,r:1.95,z:z+1,lift:5,col:C})});
  // the chart: gridlines and one thread
  for(let i=0;i<4;i++)running(st,Array.from({length:460},(_,k)=>[X(810+k*2),Y(718-i*72),z]),{len:5,gap:11,r:1.2,z:.5,col:hex('#E3C6B4')});
  running(st,Array.from({length:130},(_,k)=>[X(1248),Y(488+k*1.8),z]),{len:9,gap:7,r:1.7,z:.8,col:hex('#C42673')});
  const ys=[30,38,28,42,34,40,31,38,36,44,40,35,42,46,96,150,172,205,196,216,208,226,214,232,222,236];const P=ys.map((v,i)=>[X(812+i*36),Y(722-v),z+9]);
  const end=P[P.length-1],chart=curve([[X(-40),Y(1040),12],[X(300),Y(1058),14],[X(640),Y(1012),30],[X(742),Y(880),30],[X(770),Y(750),26],...P,[end[0]+70,end[1]+28,z+14],[X(1835),Y(520),40],[X(1900),Y(640),14],[X(1990),Y(690),12]],4);st.thread(chart,7,(u,p)=>WARM(cl((p[0]+960-700)/1100)));
  // what people said, pinned to the line
  const q=[['“The Pay button','isn’t there.”','App Store, Leeds'],['“I can type my card','but not pay.”','Chat, Austin'],['“Keyboard covers','everything!!”','Email, Pune']];q.forEach(([a,b,c],i)=>{const x=948+i*306,y=858,rot=[-.025,.018,-.012][i],w=282,h=150;patch(x,y,w+20,h+20,z+5,g=>{g.translate(10,10);g.fillStyle=[grad(g,w,h,'#FFE0B0','#FFC98F'),grad(g,w,h,'#FFD0C4','#FFB3AE'),grad(g,w,h,'#CDEBDC','#A9DCCB')][i];rr(g,0,0,w,h,24);g.fill();g.fillStyle='#3A1738';g.font=`600 25px ${SANS}`;g.fillText(a,24,46);g.fillText(b,24,78);g.fillStyle='#6B4660';g.font=`500 19px ${SANS}`;g.fillText(c,24,122)},{rot});
    const co=Math.cos(rot),s=Math.sin(rot);running(st,rrect(-w/2+8,-h/2+8,w-16,h-16,17).map(p=>[X(x)+p[0]*co-p[1]*s,Y(y)+p[0]*s+p[1]*co,z+5]),{len:9,gap:7,r:1.5,z:.8,col:hex(['#E5682B','#D63A5E','#0B7A75'][i])})});
}
// ---------- the name ----------
const PURL=[[-1180,-150],[-960,-110],[-780,-30],[-640,70],[-560,150],[-518,200],[-492,206],[-482,176],[-490,60],[-510,-80],[-524,-195],[-504,-240],[-476,-212],[-464,-60],[-448,90],[-414,180],[-346,210],[-280,168],[-260,95],[-292,26],[-356,0],[-416,2],[-438,-18],[-414,-40],[-340,-34],[-262,10],[-204,100],[-160,188],[-134,212],[-116,194],[-122,100],[-112,26],[-64,-10],[-4,10],[36,72],[56,150],[70,200],[92,212],[108,190],[104,100],[114,28],[156,-8],[206,24],[240,100],[262,180],[284,238],[312,240],[328,210],[362,196],[398,198],[414,164],[406,100],[410,34],[446,-6],[494,16],[548,92],[598,210],[630,320],[628,396],[596,418],[568,372],[558,240],[558,110],[576,24],[628,-8],[696,2],[766,26]];
function logo(){st.cloth(2100,1200,0,{c:['#FFB84A','#FF6F4A','#FF8A45','#D93672'],per:5.2});const k=1.02,ox=-95,oy=-10,P=curve(PURL.map(([x,y],i)=>[x*k+ox,y*k+oy,26+i*1.1]),4);
  const gw=480,gh=270,D=new Float64Array(gw*gh),S=P.filter((_,i)=>i%4===0);for(let j=0;j<gh;j++)for(let i=0;i<gw;i++){const x=i*4-W/2,y=H/2-j*4;let m=1e9;for(const p of S){const d=(p[0]-x)**2+(p[1]-y)**2;if(d<m)m=d}{const d=Math.max(0,Math.abs(x-40)-215)**2+Math.max(0,Math.abs(y+372)-14)**2;if(d<m)m=d}D[j*gw+i]=-Math.sqrt(m)}
  const tl=Array.from({length:14},(_,i)=>62+i*38);contours().size([gw,gh]).smooth(true).thresholds(tl.map(v=>-v))(D).forEach((c,ci)=>{const d=-c.value;for(const pg of c.coordinates)for(const ring of pg){let Q=ring.filter(([x,y])=>x>1&&y>1&&x<gw-1&&y<gh-1).map(([x,y])=>[x*4-W/2,H/2-y*4,0]);if(Q.length<44)continue;
      // split where the ring left the frame
      let run=[Q[0]];const go=()=>{if(run.length>8)running(st,curve(run.filter((_,i)=>i%3===0),2),{len:15,gap:10,r:2.3,z:1,col:p=>mix(hex('#FFF1D6'),WARM(cl((p[0]+960)/1920)),cl((d-60)/620)*.75)})};for(let i=1;i<Q.length;i++){if(Math.hypot(Q[i][0]-Q[i-1][0],Q[i][1]-Q[i-1][1])>30){go();run=[]}run.push(Q[i])}go()}});
  st.thread(P,25,(u,p)=>mix(hex('#FFF3DC'),hex('#FFDDB0'),cl((p[0]+700)/1400)));const e=P[P.length-1];const a=.26,n=needle(st,e[0]-26,e[1]-9,e[2]+20,a,300,{r:16,col:'#FFE0A3',pitch:30});
  const f='700 62px Bricolage',t='Pull the thread.';words(st,t,-textW(t,f)/2+40,-392,62,{wt:700,gap:2.6,lift:4,z:2,col:hex('#FFF8E8')});}
const ALL={knot,product,logo};
window.draw=k=>{st.clear();ALL[k]();const t=performance.now(),c=st.render(),o=document.createElement('canvas');o.width=W;o.height=H;const g=o.getContext('2d');g.imageSmoothingQuality='high';g.drawImage(c,0,0,W,H);console.log(k,Math.round(performance.now()-t)+'ms');return o.toDataURL('image/jpeg',.95).split(',')[1]};
(async()=>{for(const[n,f,w]of[['Bricolage','bricolage-grotesque-latin-wght-normal','200 800'],[SANS,'instrument-sans-latin-500-normal','500'],[SANS,'instrument-sans-latin-600-normal','600']]){const q=new FontFace(n,`url(/fonts/${f}.woff2)`,{weight:w});document.fonts.add(await q.load())}st=new Stage(2);window.ready=1})();
