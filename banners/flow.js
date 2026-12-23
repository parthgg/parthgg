const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:10800,height:1350},deviceScaleFactor:2});
await p.goto('file://'+process.cwd()+'/flow.html');await p.waitForTimeout(1200);
for(let k=0;k<10;k++){await p.screenshot({path:'out/flow/'+String(k+1).padStart(2,'0')+'.png',clip:{x:k*1080,y:0,width:1080,height:1350}});}
await b.close()})()
