// node render.mjs --out DIR [--frames 0,30,60 | --from A --to B] [--workers 4] [--draft]   (skips frames already on disk)
import http from 'http';import fs from 'fs';import path from 'path';import {createRequire} from 'module';
let pw;try{pw=createRequire(import.meta.url)('playwright')}catch{pw=createRequire('/')('playwright')}
const a=process.argv.slice(2),o=(k,d)=>{const i=a.indexOf('--'+k);return i<0?d:a[i+1]},root=path.dirname(new URL(import.meta.url).pathname);
const dir=o('out','build/frames'),W=+o('workers',4),q=a.includes('--draft')?0:1;fs.mkdirSync(dir,{recursive:true});
const S=http.createServer((r,s)=>{const f=path.join(root,decodeURI(r.url.split('?')[0]).replace(/\.\./g,''));fs.readFile(f.endsWith('/')?f+'index.html':f,(e,d)=>{s.writeHead(e?404:200,{'content-type':f.endsWith('.js')?'text/javascript':'text/html'});s.end(d)})}).listen(0);
const list=o('frames')?o('frames').split(',').map(Number):Array.from({length:+o('to',1859)-+o('from',0)+1},(_,i)=>i+ +o('from',0));
const todo=list.filter(f=>o('frames')||!fs.existsSync(`${dir}/${String(f).padStart(4,'0')}.jpg`));const t0=Date.now();
await Promise.all(Array.from({length:Math.min(W,todo.length)},async()=>{const b=await pw.chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage();
  p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>{if(!/GPU stall|GL Driver/.test(m.text()))console.log(m.text().slice(0,400))});
  await p.goto(`http://localhost:${S.address().port}/index.html`);await p.waitForFunction(()=>window.ready,null,{timeout:180000});
  while(todo.length){const f=todo.shift();try{const d=await p.evaluate(([f,q])=>frame(f,q),[f,q]);const n=`${dir}/${String(f).padStart(4,'0')}.jpg`;fs.writeFileSync(n+'.tmp',Buffer.from(d,'base64'));fs.renameSync(n+'.tmp',n)}catch(e){console.log('frame',f,e.message.slice(0,500))}}
  await b.close()}));
S.close();console.log(`${list.length} frames, ${((Date.now()-t0)/1000).toFixed(1)}s`);
