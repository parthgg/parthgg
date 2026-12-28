'use strict';
/* Shared helpers, poses and choreography. World is 1600x900. */
const W=1600,H=900,GY=690,D=Math.PI/180,TAU=Math.PI*2;
const lerp=(a,b,t)=>a+(b-a)*t,clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const cv=(w,h)=>{const c=document.createElement('canvas');c.width=Math.ceil(w);c.height=Math.ceil(h);return c};
const hash=n=>{const x=Math.sin(n*127.1)*43758.5453;return x-Math.floor(x)};
const n1=(x,s)=>{const i=Math.floor(x),f=x-i,u=f*f*(3-2*f);return lerp(hash(i+s*57),hash(i+1+s*57),u)};
const fbm=(x,s)=>n1(x,s)*.55+n1(x*2.1,s+3)*.27+n1(x*4.3,s+7)*.13+n1(x*9,s+9)*.05;
const vec=(p,l,a)=>[p[0]+l*Math.sin(a*D),p[1]+l*Math.cos(a*D)];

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
const LOOP=5.6,HIT=1.5,SM=3.2;
const ease=(u,p)=>p==='s'?1-Math.pow(1-u,4):u*u*(3-2*u);
function track(keys,t){let i=0;while(i<keys.length-1&&keys[i+1][0]<=t)i++;const a=keys[i],b=keys[Math.min(i+1,keys.length-1)],u=a===b?0:ease(clamp((t-a[0])/(b[0]-a[0])),b[4]);return{p:mixP(P[a[1]],P[b[1]],u),x:lerp(a[2],b[2],u),y:lerp(a[3],b[3],u)}}
const RON=[[0,'ready',610,0],[.95,'ready',610,0],[1.32,'wind',590,0],[1.46,'slash',730,0,'s'],[1.76,'slash',736,0],[2.05,'follow',740,0],[2.45,'ready',735,0],[2.95,'ready',735,0],[3.2,'air',670,150,'s'],[3.55,'ready',590,0],[LOOP,'ready',610,0]];
const BRU=[[0,'hready',1010,0],[1.46,'hready',1010,0],[1.56,'hurt',1050,0,'s'],[1.9,'hurt',1085,0],[2.35,'hready',1080,0],[2.95,'hwind',1050,0],[3.0,'hwind',1050,0],[3.2,'smash',985,0,'s'],[3.75,'smash',985,0],[4.5,'hready',1010,0],[LOOP,'hready',1010,0]];

