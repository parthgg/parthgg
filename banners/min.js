const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});
await p.goto('file://'+process.cwd()+'/18d-min.html');await p.waitForTimeout(1000);
for(const id of ['M1','M2','M3']){await (await p.$('#'+id)).screenshot({path:'out/'+id+'.png'})}await b.close()})()
