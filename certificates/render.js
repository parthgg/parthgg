const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1123,height:794},deviceScaleFactor:3});
const u='file://'+process.cwd()+'/cert.html';
for(const [q,o] of [['','blank'],['?n=Participant%20Name&d=5K','sample']]){await p.goto(u+q);await p.waitForTimeout(800);
await p.screenshot({path:o+'.png'});await p.pdf({path:o+'.pdf',width:'297mm',height:'210mm',printBackground:true});}
await b.close()})()
