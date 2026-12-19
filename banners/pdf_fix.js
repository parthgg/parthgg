const {chromium}=require('playwright');const fs=require('fs');
const meta=JSON.parse(fs.readFileSync('meta.json'));
const fix={'06B-5K-Medal-Flex-4x3ft':[48,36],'07B-10K-Medal-Flex-4x3ft':[48,36],'09B-5K-Banner-2.5x4ft-portrait':[30,48],'09C-5K-Banner-2.5x4ft-art':[30,48],'10C-10K-Banner-2.5x4ft-art':[30,48]};
(async()=>{const b=await chromium.launch();
for(const [k,[win,hin]] of Object.entries(fix)){
 const [W,H]=meta[k];const S=96*win/W;
 const p=await b.newPage({viewport:{width:1200,height:900}});
 await p.goto('file:///tmp/claude-0/s/232380136552/scratchpad/banners/'+k+'.html');
 await p.addStyleTag({content:`html,body{width:${W*S}px!important;height:${H*S}px!important;overflow:hidden}.art{transform:scale(${S});transform-origin:0 0}@page{size:${win}in ${hin}in;margin:0}`});
 await p.waitForTimeout(800);
 await p.pdf({path:`out/${k}.pdf`,width:`${win}in`,height:`${hin}in`,printBackground:true,pageRanges:'1',preferCSSPageSize:true});
 await p.close();console.log(k)}
await b.close()})()
