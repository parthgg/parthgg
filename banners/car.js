const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});
for(let k=1;k<=10;k++){const n=String(k).padStart(2,'0');await p.goto('file://'+process.cwd()+'/car'+n+'.html');await p.waitForTimeout(500);
await p.screenshot({path:'out/carousel/'+n+'.png'});}await b.close()})()
