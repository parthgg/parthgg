// Films the real game: serves its index.html (patched in memory only) and drives physics + camera frame by frame.
import {createRequire} from 'module';import fs from 'fs';import path from 'path';import {fileURLToPath} from 'url';
const {chromium}=createRequire(import.meta.url)('playwright');
const here=path.dirname(fileURLToPath(import.meta.url));
const GAME=process.env.GAME||path.join(here,'..','parthgg-rush');
const THREE=[here,GAME].map(d=>path.join(d,'node_modules/three')).find(d=>fs.existsSync(d));
export const launch=()=>chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
export async function open(b,w,h,ds=1,touch=false){
  let html=fs.readFileSync(path.join(GAME,'index.html'),'utf8');
  const sub=(a,c)=>{if(!html.includes(a))throw Error('patch target missing: '+a);html=html.replace(a,()=>c)};
  sub('(id, me) => me ? best[id]','(id, me) => true ? best[id]');            // every racer in full detail
  sub('performance.now() / 1000 % 3600','G.t % 3600');                        // shader time follows game time
  sub('  cullFar();\n  R.render(scene, cam);','  window.__cam && window.__cam(cam, dt); cullFar();\n  R.render(scene, cam);');
  const c=await b.newContext({viewport:{width:w,height:h},deviceScaleFactor:ds,hasTouch:touch,isMobile:touch});const p=await c.newPage();
  p.on('pageerror',e=>console.log('PAGEERR',e.message));
  await p.addInitScript(()=>{let s=1234567;Math.random=()=>((s=Math.imul(s,48271)%2147483647)<0?(s+=2147483647):s)/2147483647;window.__seed=v=>{s=v};});
  await p.route('**/*',r=>{const u=r.request().url();if(u.startsWith('https://g.test'))return r.fulfill({contentType:'text/html',body:html});const m=u.match(/three@[^/]+\/(.*)$/);if(m)return r.fulfill({contentType:'text/javascript',headers:{'access-control-allow-origin':'*'},body:fs.readFileSync(path.join(THREE,m[1]))});r.abort()});
  await p.goto('https://g.test/#test');await p.waitForFunction(()=>document.body.dataset.st=='menu',null,{timeout:90000});
  await p.addScriptTag({path:path.join(here,'shots.js')});
  return p;
}
// node rig.mjs <shot> <outdir> [--sub 4] [--only 0,20,40] [--w 1920]
if(process.argv[1]===fileURLToPath(import.meta.url)){
  const [,,names,out]=process.argv,opt=(k,d)=>{const i=process.argv.indexOf('--'+k);return i<0?d:process.argv[i+1]};
  const W=+opt('w',1920),H=Math.round(W*9/16),S=+opt('sub',4),only=opt('only','')?opt('only','').split(',').map(Number):null;
  const b=await launch();
  for(const name of names.split(',')){
    const ph=name[0]=='p',p=ph?await open(b,844,390,1.5,true):await open(b,W,H);fs.mkdirSync(path.join(out,name),{recursive:true});
    const n=await p.evaluate(([n,S])=>film.begin(n,S),[name,S]);const t0=Date.now();
    for(let f=0;f<n;f++){const want=!only||only.includes(f);const d=await p.evaluate(w=>film.frame(w),want);
      if(want&&ph)await p.screenshot({path:path.join(out,name,`f${String(f).padStart(4,'0')}.jpg`),type:'jpeg',quality:93});else if(want)fs.writeFileSync(path.join(out,name,`f${String(f).padStart(4,'0')}.jpg`),Buffer.from(d.split(',')[1],'base64'));}
    console.log(name,n,'frames',((Date.now()-t0)/1000).toFixed(1)+'s',await p.evaluate(()=>film.log.join(' ')));await p.context().close();
  }
  await b.close();
}
