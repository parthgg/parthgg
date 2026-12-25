const {chromium}=require('playwright');(async()=>{const [n,o]=process.argv.slice(2);const b=await chromium.launch();const p=await b.newPage({viewport:{width:1123,height:794},deviceScaleFactor:2});
await p.goto('file://'+__dirname+'/cert-participation.html?n='+encodeURIComponent(n));await p.waitForTimeout(800);
await p.screenshot({path:o+'.png'});await p.pdf({path:o+'.pdf',width:'297mm',height:'210mm',printBackground:true});await b.close()})()
