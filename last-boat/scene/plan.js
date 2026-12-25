const {chromium}=require('playwright');(async()=>{
const D='/tmp/claude-0/s/405145028845/scratchpad/assets/';
let s='';const W=3000,H=3000;
// sector grid
const rows=[[12,11,10,9,8,7],[14,15,16,17,18,19,26],[25,24,23,22,21,20,27],[38,37,36,35,34,33,32,31],[41,42,43,44,45,46,47,48]].map((r,i)=>r);
const top=[[ '',3,4,5]];
const rnd=(()=>{let a=7;return()=>{a=(a*16807)%2147483647;return a/2147483647}})();
const cw=270,ch=400;let y=760;
const cell=(x,y,n)=>{let g='';g+=`<rect x="${x+9}" y="${y+9}" width="${cw-18}" height="${ch-18}" fill="#efe3c6" fill-opacity=".5" stroke="#2c3b4d" stroke-width="3"/>`;
 // green strip
 const gx=x+cw*.36+rnd()*30;g+=`<path d="M${gx} ${y+9} q${40*(rnd()-.5)} ${ch/2} 0 ${ch-18} h${46+rnd()*22} q${40*(rnd()-.5)} ${-ch/2} 0 ${-(ch-18)}z" fill="#7d9a5c" fill-opacity=".55"/>`;
 g+=`<path d="M${x+9} ${y+ch*.52} q${cw/2} ${30*(rnd()-.5)*2} ${cw-18} 0" fill="none" stroke="#b5532f" stroke-width="5"/>`;
 for(let i=0;i<46;i++){const bx=x+20+rnd()*(cw-60),by=y+20+rnd()*(ch-50);if(bx>gx-26&&bx<gx+62)continue;g+=`<rect x="${bx}" y="${by}" width="${8+rnd()*24}" height="${5+rnd()*12}" fill="#33404f" fill-opacity=".62"/>`}
 g+=`<text x="${x+22}" y="${y+66}" font-family="SE" font-size="50" fill="#8d2f1d">${n}</text>`;return g};
[[4,3,2],[]];
const layout=[[1,[11,10,9,8,7]],[0,[14,15,16,17,18,19,26]],[0,[25,24,23,22,21,20,27]],[0,[38,37,36,35,34,33,30]],[0,[41,42,43,44,45,46,47]]];
layout.forEach(([o,r],j)=>r.forEach((n,i)=>{s+=cell(260+(i+o)*cw,820+j*ch-(j==0?0:0),n)}));
// top capitol
[4,3,2,5].forEach((n,i)=>s+=`<g transform="translate(0,0)">${cell(530+i*cw,420,[4,3,5,6][i])}</g>`);
s+=`<g fill="#8d2f1d" stroke="none"><rect x="820" y="250" width="250" height="34"/><rect x="1130" y="225" width="86" height="86"/><circle cx="1173" cy="268" r="26" fill="#efe3c6"/><rect x="1330" y="250" width="110" height="40"/></g><text x="700" y="290" font-family="SE" font-size="50" fill="#8d2f1d">1</text><text x="830" y="365" font-family="SE" font-size="34" letter-spacing="8" fill="#2c3b4d">CAPITOL COMPLEX</text>`;
// lake
s+=`<defs><filter id="w" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence baseFrequency=".012" numOctaves="4" seed="4"/><feDisplacementMap in="SourceGraphic" scale="46"/></filter><filter id="p" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="3"/><feColorMatrix values="0 0 0 0 .35 0 0 0 0 .25 0 0 0 0 .12 .28 0 0 0 -.06"/></filter><filter id="st" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".0021" numOctaves="4" seed="9"/><feColorMatrix values="0 0 0 0 .55 0 0 0 0 .36 0 0 0 0 .14 1.5 0 0 0 -.62"/></filter><radialGradient id="lg"><stop offset="0" stop-color="#3f8fa8" stop-opacity=".65"/><stop offset="1" stop-color="#1f6d8c" stop-opacity=".92"/></radialGradient></defs>`;
s+=`<path filter="url(#w)" d="M1700 470 Q1840 250 2120 250 Q2500 230 2680 420 Q2790 600 2620 760 Q2420 900 2120 860 Q1960 850 1880 800 Q1700 680 1700 470z" fill="url(#lg)" stroke="#155a77" stroke-width="7"/><text x="1960" y="545" font-family="PM" font-size="62" letter-spacing="22" fill="#f4ead2">SUKHNA</text><text x="2085" y="640" font-family="TD" font-size="70" fill="#f4ead2">सुखना झील</text>`;
// roads
for(let j=0;j<6;j++)s+=`<path d="M200 ${820+j*ch} H2210" stroke="#2c3b4d" stroke-width="13" fill="none"/>`;
for(let i=0;i<8;i++)s+=`<path d="M${260+i*cw} ${i>0&&i<6?420:1220} V2880" stroke="#2c3b4d" stroke-width="13" fill="none"/>`;
s+=`<text x="2290" y="1300" font-family="RO" font-size="170" fill="#8d2f1d">चंडीगढ़</text><text x="2300" y="1385" font-family="PM" font-size="58" letter-spacing="17" fill="#2c3b4d">CHANDIGARH</text><text x="2300" y="1450" font-family="SE" font-size="38" fill="#2c3b4d">MASTER PLAN · 1951</text><g transform="translate(2560,1800)" fill="none" stroke="#2c3b4d" stroke-width="6"><circle r="150"/><circle r="120" stroke-width="2"/><path d="M0 -190 L34 0 L0 190 L-34 0z" fill="#2c3b4d"/><path d="M0 -190 L34 0 H-34z" fill="#8d2f1d"/></g><text x="2538" y="1590" font-family="PM" font-size="60" fill="#2c3b4d">N</text><g fill="#2c3b4d"><rect x="2300" y="2120" width="130" height="18"/><rect x="2560" y="2120" width="130" height="18"/><rect x="2300" y="2120" width="400" height="18" fill="none" stroke="#2c3b4d" stroke-width="3"/><text x="2300" y="2190" font-family="SE" font-size="34">0      1      2 km</text></g>`;
s+=`<rect x="90" y="90" width="2820" height="2820" fill="none" stroke="#2c3b4d" stroke-width="5"/><rect x="112" y="112" width="2776" height="2776" fill="none" stroke="#2c3b4d" stroke-width="2"/>`;
const html=`<style>@font-face{font-family:SE;src:url(file://${D}SpecialElite-Regular.ttf)}@font-face{font-family:PM;src:url(file://${D}Poppins-Medium.ttf)}@font-face{font-family:TD;src:url(file://${D}TiroDevanagariHindi-Regular.ttf)}@font-face{font-family:RO;src:url(file://${D}RozhaOne-Regular.ttf)}body{margin:0;background:#e9dcbc}</style><svg width="${W}" height="${H}">${s}<rect width="100%" height="100%" filter="url(#st)" opacity=".6"/><rect width="100%" height="100%" filter="url(#p)"/></svg>`;
require('fs').writeFileSync(D+'plan.html',html);
const b=await chromium.launch();const p=await b.newPage({viewport:{width:W,height:H}});await p.goto('file://'+D+'plan.html');await p.waitForTimeout(1500);await p.screenshot({path:D+'plan.png'});await b.close()})()
