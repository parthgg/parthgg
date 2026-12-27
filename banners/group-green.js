const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});
await p.goto('file://'+__dirname+'/29-group-last-run-green.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(800);
for(const [i,n] of [['GD','Dark-Green'],['GL','Light-Green']])await (await p.$('#'+i)).screenshot({path:process.argv[2]+'/RunFurever-Last-Run-Group-'+n+'.jpg',type:'jpeg',quality:94});await b.close()})()
