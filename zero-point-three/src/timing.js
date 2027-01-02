// The film is written in "story time" (t). This maps real seconds (T) to story time, so pauses for reading
// can be added without touching the shots. [story, real]. audio/sound.py reads the same table.
// The curve through the cues is monotone cubic (PCHIP), so the speed never changes abruptly.
export const MAP=[[0,0],[1.2,1.4],[1.5,2],[2.5,3],[3.35,4.3],[4.9,6],[8.5,12],[10.4,14.5],[10.92,15.5],[11.4,16],[13.3,18],[13.72,18.42],[13.96,18.96],[14,19],[14.5,20.5],[15,22.5],[15.5,24.5],[15.63,24.63],[15.98,29],[16.75,29.9],[17.5,31],[19,33],[19.45,33.5],[19.72,34],[20.95,35.4],[21.5,36.6],[22.3,37.5],[22.55,37.8],[24.45,41.05],[24.55,41.6],[24.82,42],[27.72,44.9]];
export const DUR=44.9,SHIP=24.5;
const H=MAP.slice(1).map((m,i)=>m[1]-MAP[i][1]),D=MAP.slice(1).map((m,i)=>(m[0]-MAP[i][0])/H[i]);
const SL=MAP.map((_,i)=>{if(i===0)return D[0];if(i===MAP.length-1)return D[i-1];const a=D[i-1],b=D[i],w1=2*H[i]+H[i-1],w2=H[i]+2*H[i-1];return a*b<=0?0:(w1+w2)/(w1/a+w2/b)});
export const film=T=>{if(T<=0)return T*D[0];let i=0;while(i<MAP.length-2&&T>=MAP[i+1][1]-1e-9)i++;const h=H[i],u=Math.min(1,(T-MAP[i][1])/h),v=1-u;return (1+2*u)*v*v*MAP[i][0]+u*v*v*h*SL[i]+u*u*(3-2*u)*MAP[i+1][0]-u*u*v*h*SL[i+1]};
