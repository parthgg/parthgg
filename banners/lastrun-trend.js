const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});
await p.goto('file://'+__dirname+'/24-lastrun-trend.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
for(const i of [1,2,3,4])await (await p.$('#T'+i)).screenshot({path:process.argv[2]+'/RunFurever-Last-Run-Trend-'+i+'.jpg',type:'jpeg',quality:93});await b.close()})()
