const {chromium}=require('playwright');const fs=require('fs');
const meta=JSON.parse(fs.readFileSync('meta.json'));const only=process.argv[2];
(async()=>{const b=await chromium.launch();
for(const [k,[W,H]] of Object.entries(meta)){ if(only&&!k.startsWith(only))continue;
 const p=await b.newPage({viewport:{width:W,height:H},deviceScaleFactor:.5});
 await p.goto('file:///tmp/claude-0/s/232380136552/scratchpad/banners/'+k+'.html');await p.waitForTimeout(800);
 await p.screenshot({path:`out/${k}-preview.png`});await p.close();}
await b.close()})()
