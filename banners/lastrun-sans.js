const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});
await p.goto('file://'+__dirname+'/22-lastrun-sans.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
for(const i of [1,2,3,4])await (await p.$('#V'+i)).screenshot({path:process.argv[2]+'/RunFurever-Last-Run-Sans-'+i+'.jpg',type:'jpeg',quality:93});await b.close()})()
