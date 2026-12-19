const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();
const p=await b.newPage({viewport:{width:800,height:1200},deviceScaleFactor:1});
for (const s of process.argv.slice(2)){
 await p.goto('file:///tmp/claude-0/s/232380136552/scratchpad/banners/16-memento-'+s+'.html');
 await p.waitForTimeout(500);
 await p.screenshot({path:'out/16-memento-'+s+'.png'});}
await b.close()})()
