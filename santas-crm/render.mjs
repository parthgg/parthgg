import {createRequire} from 'module';import fs from 'fs';import {execFileSync} from 'child_process';
const {chromium}=createRequire(import.meta.url)('playwright');
const FPS=30,DUR=32,TOTAL=FPS*DUR,WORKERS=4,url='file://'+process.cwd()+'/film.html';
const si=process.argv.indexOf('--stills'),stills=si>0&&process.argv[si+1].split(',').map(Number);
const dir=stills?'build/stills':'build/frames';fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir,{recursive:true});
const b=await chromium.launch();let bad=0;
async function page(){const p=await b.newPage({viewport:{width:1080,height:1350}});p.on('pageerror',e=>{bad++;console.error('PAGE',e.message)});await p.goto(url);await p.evaluate(()=>window.ready);return p}
const shot=async(p,t,f)=>{await p.evaluate(t=>window.render(t),t);await p.screenshot({path:f,type:f.endsWith('jpg')?'jpeg':'png',...(f.endsWith('jpg')?{quality:97}:{})})};
if(stills){const p=await page();for(const t of stills)await shot(p,t,`${dir}/${String(t.toFixed(2)).padStart(5,'0')}.png`)}
else await Promise.all(Array.from({length:WORKERS},async(_,w)=>{const p=await page();for(let i=w;i<TOTAL;i+=WORKERS)await shot(p,i/FPS,`${dir}/${String(i).padStart(4,'0')}.jpg`)}));
await b.close();if(bad)process.exit(1);
if(!stills)execFileSync('ffmpeg',['-y','-loglevel','error','-framerate',FPS,'-i',`${dir}/%04d.jpg`,'-i','build/audio.wav','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','slow','-crf','16','-c:a','aac','-b:a','256k','-ar','48000','-t',DUR,'-movflags','+faststart','santas-crm.mp4'],{stdio:'inherit'});
