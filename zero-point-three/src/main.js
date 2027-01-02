// The cut. One function of time: frame(f) returns a finished JPEG.
import {W,H,C,cl,seg,lerp,outE,mono,txt,canvas,initNum,rng,cursor,CARD,CAM,newFrame} from './core.js';
import {init3D,renderCard,renderCity,HIT,B} from './solid.js';
import * as F from './flat.js';
export const FPS=30,DUR=28;
const mk=()=>{const c=document.createElement('canvas');c.width=W;c.height=H;return[c,c.getContext('2d',{willReadFrequently:true})]};
const[out,g]=mk(),[por,pg]=mk();let noise=[];
function timerUI(g,t){if(t<2.56||t>18.96)return;const a=seg(t,2.56,2.75),hide=seg(t,13.2,13.32)*(1-seg(t,17.75,18));if(hide>=1)return;
  const orange=(t>7.95+.35&&t<8.72)||(t>13.5&&t<14)||(t>15&&t<15.4),light=(t>=14&&t<14.42)||t>=15.42&&t<16.1;const c=orange||light?C.ink:C.paper;
  g.save();g.globalAlpha=a*(1-hide);txt(g,F.timer(t),96,1010,mono(34,500),c,'left',-.5);txt(g,'s',206,1010,mono(34,500),c);g.globalAlpha*=.25;g.fillStyle=c;g.fillRect(250,997,260,4);g.globalAlpha*=4;g.fillStyle=orange?C.ink:C.or;g.fillRect(250,997,260*F.timer(t)/.3,4);g.restore()}
function draw(t){g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;
  if(t<2.5)F.queue(g,t);
  else if(t<4.86){F.tunnel(pg,t);g.drawImage(renderCard(t,por),0,0);if(t<2.68){g.save();g.globalAlpha=1-seg(t,2.54,2.68);cursor(g,W/2+(CARD.btn.x+132-CAM.x)*CAM.s,H/2+(CARD.btn.y+8-CAM.y)*CAM.s,1.05*CAM.s);g.restore()}}
  else if(t<4.9)F.tunnel(g,t);
  else if(t<8.5){F.read(g,t);if(t<5.1){F.tunnel(pg,t);g.globalAlpha=1-seg(t,4.9,5.1);g.drawImage(por,0,0);g.globalAlpha=1}}
  else if(t<11.4){g.drawImage(renderCity(t),0,0);F.cityType(g,t,HIT,B.top)}
  else if(t<13.96)F.rules(g,t);
  else if(t<17.5)F.done(g,t);
  else if(t<18.96){F.done(pg,t);g.drawImage(renderCard(t,por),0,0)}
  else if(t<19.72)F.approved(g,t);
  else if(t<22.3)F.wall(g,t);
  else if(t<24.82)F.line(g,t);
  else F.logo(g,t);
  timerUI(g,t);
}
const is3D=t=>(t>=2.5&&t<4.86)||(t>=8.5&&t<11.4)||(t>=17.5&&t<18.96);
const fast=t=>(t>14.3&&t<15.7)||(t>15.95&&t<16.8)||(t>19.7&&t<22.3)||(t>1.45&&t<1.8);
const acc=new Float32Array(W*H*4);
window.frame=(f,q=1,raw=0)=>{const t=f/FPS,n=q&&f!==Math.round(HIT*FPS)&&f!==Math.round(HIT*FPS)+1?(is3D(t)?(t<2.9||(t>9.3&&t<10)||t>10.7&&t<11?4:8):fast(t)?14:7):1;acc.fill(0);newFrame();
  // 180 degree shutter that never crosses a cut made on the frame boundary
  for(let k=0;k<n;k++){draw(Math.min(t+k/n*.5/FPS,DUR));const d=g.getImageData(0,0,W,H).data;if(n>1)for(let i=0;i<d.length;i++)acc[i]+=d[i];else acc.set(d)}
  const im=g.createImageData(W,H),d=im.data,hi=f-Math.round(HIT*FPS),nz=noise[f%noise.length],dark=(t>2.9&&t<8)||(t>8.7&&t<13.3)||t>25;
  for(let y=0,i=0,p=0;y<H;y++){const vy=(y/H-.5);for(let x=0;x<W;x++,i+=4,p++){const vx=(x/W-.5),v=1-(vx*vx+vy*vy)*(dark?.42:.13),z=(nz[(p*1+f*977)%nz.length])*(dark?1.5:1.15);
    let r=acc[i]/n,G=acc[i+1]/n,b=acc[i+2]/n;
    if(hi===0||hi===1){const l=(r*.3+G*.59+b*.11),or=r>150&&b<110;if(hi===0){const k=or?0:l>70?1:0;r=or?14:k?255:244;G=or?15:k?90:241;b=or?18:k?31:234}else{const k=or?1:0;r=k?255:l>70?244:14;G=k?90:l>70?241:15;b=k?31:l>70?234:18}}
    d[i]=r*v+z;d[i+1]=G*v+z;d[i+2]=b*v+z;d[i+3]=255}}
  g.putImageData(im,0,0);return out.toDataURL('image/jpeg',raw||.96).slice(23)};
(async()=>{const fs=[['Geist','Geist-Medium.ttf',500],['Geist','Geist-SemiBold.ttf',600],['Geist','Geist-Bold.ttf',700],['GeistMono','GeistMono-Medium.ttf',500],['GeistMono','GeistMono-SemiBold.ttf',600],['Serif','instrument-serif-latin-400-italic.woff2',400,'italic']];
  for(const[n,u,w,s]of fs){const f=new FontFace(n,`url(fonts/${u})`,{weight:String(w),style:s||'normal'});await f.load();document.fonts.add(f)}
  const r=rng(99);for(let k=0;k<5;k++){const a=new Float32Array(65521);for(let i=0;i<a.length;i++)a[i]=(r()+r()+r()-1.5)*3.4;noise.push(a)}
  initNum();F.initFlat();await init3D();window.ready=1})().catch(e=>{console.log('INIT',e.stack);window.ready=-1});
