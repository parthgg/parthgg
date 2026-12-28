// node shoot.js <outdir> <pxPerInch> [pdf]
const {chromium}=require('playwright');(async()=>{const [o,d,pdf,...N]=process.argv.slice(2);const b=await chromium.launch();
await Promise.all((N.length?N:['haldi','sangeet','vivah']).map(async n=>{const p=await b.newPage({viewport:{width:504,height:696},deviceScaleFactor:d/96});await p.goto('file://'+__dirname+'/'+n+'.html');await p.evaluate(()=>document.fonts.ready);
await p.screenshot({path:`${o}/${n}.png`,clip:{x:12,y:12,width:480,height:672}});if(pdf=='pdf')await p.pdf({path:`${o}/${n}.pdf`,width:'5.25in',height:'7.25in',printBackground:true})}));await b.close()})()
