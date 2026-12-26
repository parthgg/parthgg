const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});
await p.goto('file://'+__dirname+'/25-lastrun-club.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
for(const i of [1])await (await p.$('#C'+i)).screenshot({path:process.argv[2]+'/RunFurever-Last-Run-Club'+'.jpg',type:'jpeg',quality:93});await b.close()})()
