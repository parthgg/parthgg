import fs from 'fs';import {geoContains} from 'd3-geo';import {feature} from 'topojson-client';
const w=JSON.parse(fs.readFileSync('node_modules/world-atlas/land-110m.json'));
const land=feature(w,w.objects.land);const N=9000,out=[];
for(let i=0;i<N;i++){const y=1-2*(i+.5)/N,lat=Math.asin(y)*180/Math.PI,lon=((i*137.50776405)%360)-180;
 if(lat>-60&&geoContains(land,[lon,lat]))out.push([+lon.toFixed(2),+lat.toFixed(2)]);}
fs.writeFileSync('assets/dots.js','window.DOTS='+JSON.stringify(out));
for(const k of [600,700,800])fs.copyFileSync(`node_modules/@fontsource/sora/files/sora-latin-${k}-normal.woff2`,`assets/sora-${k}.woff2`);
console.log(out.length);
