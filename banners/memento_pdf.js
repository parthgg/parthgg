const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:800,height:1200}});
for (const f of process.argv.slice(2)){
 await p.goto('file:///tmp/claude-0/s/232380136552/scratchpad/banners/'+f+'.html');
 await p.addStyleTag({content:'@page{size:8in 12in;margin:0}'});
 await p.waitForTimeout(800);
 await p.pdf({path:'out/'+f+'.pdf',width:'8in',height:'12in',scale:0.96,printBackground:true,preferCSSPageSize:true});
 console.log(f);}
await b.close()})()
