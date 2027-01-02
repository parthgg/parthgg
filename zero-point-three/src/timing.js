// The film is written in "story time" (t). This maps real seconds (T) to story time, so pauses for reading
// can be added without touching the shots. [story, real]. audio/sound.py reads the same table.
// The curve through the cues is monotone cubic (PCHIP), so the speed never changes abruptly.
export const MAP=[[0,0],[1.2,1.4],[1.5,2],[2.5,3],[3.35,4.3],[4.9,6],[8.5,12],[10.4,14.5],[10.92,15.5],[11.4,16],[13.3,18],[13.72,18.42],[13.96,18.96],[14,19],[14.32,19.32],[14.33,19.83],[14.63,20.13],[14.83,20.83],[15.13,21.13],[15.33,22.33],[15.63,22.63],[15.98,27],[16.75,27.9],[17.5,29],[19,31],[19.45,31.5],[19.72,32],[20.95,33.4],[21.5,34.6],[22.3,35.5],[22.55,35.8],[24.45,39.05],[24.55,39.6],[24.82,40],[27.72,42.9]];
export const DUR=42.9,SHIP=22.5;
const H=MAP.slice(1).map((m,i)=>m[1]-MAP[i][1]),D=MAP.slice(1).map((m,i)=>(m[0]-MAP[i][0])/H[i]);
const SL=MAP.map((_,i)=>{if(i===0)return D[0];if(i===MAP.length-1)return D[i-1];const a=D[i-1],b=D[i],w1=2*H[i]+H[i-1],w2=H[i]+2*H[i-1];return a*b<=0?0:(w1+w2)/(w1/a+w2/b)});
export const film=T=>{if(T<=0)return T*D[0];let i=0;while(i<MAP.length-2&&T>=MAP[i+1][1]-1e-9)i++;const h=H[i],u=Math.min(1,(T-MAP[i][1])/h),v=1-u;return (1+2*u)*v*v*MAP[i][0]+u*v*v*h*SL[i]+u*u*(3-2*u)*MAP[i+1][0]-u*u*v*h*SL[i+1]};
