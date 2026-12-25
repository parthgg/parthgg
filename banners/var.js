const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});
await p.goto('file://'+process.cwd()+'/18c-var.html');await p.waitForTimeout(1000);
for(const id of ['A','B','C','D']){await (await p.$('#'+id)).screenshot({path:'out/var'+id+'.png'})}await b.close()})()
