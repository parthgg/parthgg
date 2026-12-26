// usage: node all.js people.json outdir [template.html]
const {chromium}=require('playwright'),fs=require('fs');(async()=>{const [j,o,t='cert-participation.html']=process.argv.slice(2);const L=JSON.parse(fs.readFileSync(j));fs.mkdirSync(o,{recursive:true});
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1123,height:794}});await p.goto('file://'+__dirname+'/'+t+'?n=Test');await p.waitForTimeout(1000);
for(const x of L){await p.evaluate(n=>setName(n),x.name);await p.pdf({path:o+'/'+x.file,width:'297mm',height:'210mm',printBackground:true})}
await b.close()})()
