const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});
await p.goto('file://'+process.cwd()+'/18e-stray.html');await p.waitForTimeout(1000);
for(const id of ['S1','S2']){await (await p.$('#'+id)).screenshot({path:'out/'+id+'.png'})}await b.close()})()
