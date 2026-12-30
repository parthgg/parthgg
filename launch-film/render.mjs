// node render.mjs stills 0.1,0.6 out.jpg   |   node render.mjs frames <from> <to>
import {createRequire} from 'module';import fs from 'fs';import {spawnSync} from 'child_process';import http from 'http';import path from 'path';import {fileURLToPath} from 'url';
const {chromium}=createRequire(import.meta.url)('playwright'),dir=path.dirname(fileURLToPath(import.meta.url)),[,,mode,a,b]=process.argv;
const srv=http.createServer((q,r)=>{const f=path.join(dir,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);r.end();return}r.writeHead(200,{'content-type':f.endsWith('html')?'text/html':f.endsWith('jpg')?'image/jpeg':'font/woff2'});r.end(d)})});await new Promise(r=>srv.listen(0,r));
const br=await chromium.launch(),p=await br.newPage({viewport:{width:1920,height:1080}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto(`http://localhost:${srv.address().port}/film.html?render`);await p.evaluate(()=>Promise.all([900,600].map(w=>document.fonts.load(w+' 40px U'))));
const out=mode=='stills'?'stills':'frames';if(mode=='stills')fs.rmSync(out,{recursive:true,force:true});fs.mkdirSync(out,{recursive:true});
const list=mode=='stills'?a.split(',').map((t,i)=>[+t,i]):Array.from({length:b-a},(_,i)=>[(+a+i)/30,+a+i]);
for(const [t,i] of list){await p.evaluate(t=>seek(t),t);await p.screenshot({path:`${out}/f${String(i).padStart(4,'0')}.jpg`,type:'jpeg',quality:96})}
if(mode=='stills')spawnSync('ffmpeg',['-y','-loglevel','error','-i','stills/f%04d.jpg','-vf',`scale=640:-1,tile=4x${Math.ceil(list.length/4)}`,'-frames:v','1',b],{stdio:'inherit'});
if(errs.length)console.log('PAGE ERRORS',errs);else console.log('ok',list.length);await br.close();srv.close();
