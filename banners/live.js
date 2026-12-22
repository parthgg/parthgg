const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});
await p.goto('file://'+process.cwd()+'/17-photos-live.html');await p.waitForTimeout(800);
await p.screenshot({path:'out/RunFurever-Event-Photos-Live-1080x1350.png'});await b.close()})()
