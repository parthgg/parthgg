const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});
await p.goto('file://'+process.cwd()+'/18b-xmas.html');await p.waitForTimeout(800);await p.screenshot({path:'out/xmas2.png'});await b.close()})()
